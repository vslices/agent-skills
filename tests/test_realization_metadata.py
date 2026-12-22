"""Focused deterministic checks of metadata format and validator boundaries."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import realization_metadata as m


class Contract(unittest.TestCase):
    def setUp(self):
        self.obj = {'schemaVersion':'1.0.0','codeSha256':'a'*64,
                    'correspondences':[{'target':{'symbol':'N.T'},
                       'sources':[{'kind':'document','artifactId':'a','fragmentId':'f',
                                   'revision':1,'digest':'b'*64,
                                   'pointer':'/a~1b/~0','fragmentSha256':'c'*64,
                                   'grid':{'contextId':'c','elementId':'e','interpretationId':'i'}}],
                       'interpretation':'Synthetic only'}]}

    def test_exact_shape(self):
        self.assertIs(m.validate_metadata(self.obj),self.obj)
        for mutate in (
            lambda c: c.update(extra=True),
            lambda c: c.update(schemaVersion='2.0.0'),
            lambda c: c.update(codeSha256='A'*64),
            lambda c: c.update(correspondences=[]),
            lambda c: c['correspondences'][0].update(interpretation=' '),
            lambda c: c['correspondences'][0].update(sources=[]),
            lambda c: c['correspondences'][0]['sources'][0].update(revision=True),
            lambda c: c['correspondences'][0]['sources'][0].update(fragmentSha256='bad'),
            lambda c: c['correspondences'][0]['sources'][0].update(kind='unknown'),
            lambda c: c['correspondences'][0]['sources'][0]['grid'].pop('interpretationId'),
        ):
            with self.subTest(mutate=mutate):
                c=deepcopy(self.obj)
                mutate(c)
                with self.assertRaises(ValueError):
                    m.validate_metadata(c)

    def test_direct_and_decision(self):
        c=self.obj['correspondences'][0]
        c['sources']=[{'kind':'direct','locator':'notes.md','text':'passage'}]
        m.validate_metadata(self.obj)
        c['sources']=[]
        c['decision']='Local implementation choice'
        m.validate_metadata(self.obj)
        c['sources']=[{'kind':'direct','locator':'notes.md','text':'','digest':'c'*64}]
        with self.assertRaises(ValueError):
            m.validate_metadata(self.obj)

    def test_pointer_rfc6901(self):
        value={'a/b':{'~':[0,{'text':'value'}]}}
        self.assertEqual(m.resolve_pointer(value,'/a~1b/~0/1/text'),'value')
        self.assertIs(m.resolve_pointer(value,''),value)
        for p in ('a','/a~2b','/a~1b/~0/01','/a~1b/~0/-','/a~1b/~0/2'):
            with self.subTest(pointer=p),self.assertRaises(ValueError):
                m.resolve_pointer(value,p)

    def test_duplicate_json(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'metadata.json'
            for raw in ('{"a":1,"a":2}','{"a":NaN}'):
                p.write_text(raw)
                with self.assertRaises(ValueError):
                    m.read_json(p)

    def test_symbol_subset_not_compiler(self):
        def inspect(raw,target=None):
            items=[]
            m.symbol_observation(Path('source.cs'), target or {'symbol':'N.T'},items,raw.encode())
            return {x['code'] for x in items}
        self.assertEqual(inspect('namespace N; // class Fake\n public record T;'),{'symbol-textual-match'})
        self.assertEqual(inspect('namespace N; class X { class T {} }'),{'symbol-not-located'})
        self.assertEqual(inspect('namespace N; class T {} class T {}'),{'symbol-ambiguous'})
        self.assertEqual(inspect('namespace N; #if X\nclass T {}\n#endif'),{'symbol-not-verifiable'})
        self.assertEqual(inspect('namespace N; class T {}',{'symbol':'N.T','member':'Write()'}),
                         {'symbol-textual-match','member-not-verifiable'})
        self.assertEqual(inspect('namespace N { class T {} }'),{'symbol-not-verifiable'})

    def test_association_limits(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve()
            path=root/'A.cs'
            path.write_text('namespace N; class T {}')
            meta=root/'A.cs.meta.json'
            meta.write_text(json.dumps(self.obj))
            with self.assertRaises(ValueError):
                m.local_path(root,'../outside.cs')
            self.assertEqual(m.local_path(root,'A.cs'),path)
            # Does not consult the reader for a rejected association.
            result=m.validate_file(root,'../outside.cs',None)
            self.assertEqual(result['diagnostics'][0]['severity'],'invalid')
            (root/'B.cs').symlink_to(path)
            self.assertEqual(m.validate_file(root,'B.cs',None)['diagnostics'][0]['severity'],'invalid')

if __name__=='__main__':
    unittest.main()
