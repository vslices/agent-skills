"""Focused deterministic checks of metadata format and validator boundaries."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import subprocess
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'plugins/vslices-development-guide/skills/vslices-development-guide/scripts'))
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

    def test_feedback_contract(self):
        ref={'kind':'direct','locator':'notes.md','text':'evidence'}
        f={'id':'f','kind':'knowledge-not-located','target':{'path':'A.cs','symbol':'N.T'},
           'claim':'Known direct evidence','sources':[ref],
           'interpretation':'Meaning','disposition':'document',
           'search':{'status':'not-searched'}}
        report={'schemaVersion':'1.0.0','findings':[f]}
        self.assertIs(m.validate_feedback(report),report)
        self.assertIsNotNone(m.validate_feedback({'schemaVersion':'1.0.0','findings':[]}))
        for mutate in (
            lambda r: r['findings'].append(deepcopy(r['findings'][0])),
            lambda r: r['findings'][0].update(sources=[]),
            lambda r: r['findings'][0].update(kind='vacancy'),
            lambda r: r['findings'][0].update(search={'status':'not-located'}),
            lambda r: r['findings'][0]['target'].update(path='../outside.cs'),
            lambda r: r['findings'][0]['target'].update(path='C:/outside.cs'),
        ):
            with self.subTest(mutate=mutate):
                value=deepcopy(report);mutate(value)
                with self.assertRaises(ValueError):
                    m.validate_feedback(value)
        f['search']={'status':'not-located','scope':'docs','query':'evidence',
                     'method':'lexical-v1','snapshot':'a'*64,'completeDeclared':False,
                     'diagnostics':[],'total':0}
        m.validate_feedback(report)
        f['search']['total']=1
        with self.assertRaises(ValueError):
            m.validate_feedback(report)
        f['search']['reason']='Examined returned candidate; different meaning.'
        m.validate_feedback(report)
        f['search']['diagnostics']=['scope-error']
        with self.assertRaises(ValueError):
            m.validate_feedback(report)
        f['search']['status']='incomplete'
        m.validate_feedback(report)
        f.update(kind='vacancy',sources=[],disposition='investigate')
        m.validate_feedback(report)
        f.update(kind='realization-decision',decision='Local implementation choice',disposition='review')
        m.validate_feedback(report)
        del f['decision']
        with self.assertRaises(ValueError):
            m.validate_feedback(report)

    def test_direct_only_and_feedback_cli_without_reader(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            code=root/'A.cs'
            code.write_text('namespace N; class T {}')
            source=root/'notes.md'
            source.write_text('Direct evidence')
            import hashlib
            ref={'kind':'direct','locator':source.name,'text':'Direct evidence',
                 'digest':hashlib.sha256(source.read_bytes()).hexdigest()}
            self.obj['codeSha256']=hashlib.sha256(code.read_bytes()).hexdigest()
            self.obj['correspondences'][0]['sources']=[ref]
            meta=root/'A.cs.meta.json'
            meta.write_text(json.dumps(self.obj))
            feedback=root/'development-feedback.json'
            report={'schemaVersion':'1.0.0','findings':[{'id':'f','kind':'knowledge-not-located',
                    'target':{'path':'A.cs','symbol':'N.T'},'claim':'Direct evidence',
                    'sources':[ref],'interpretation':'Meaning','disposition':'document',
                    'search':{'status':'not-searched'}}]}
            feedback.write_text(json.dumps(report))
            command=[sys.executable,m.__file__,'--code-root',str(root),'--direct-root',str(root),
                     '--file','A.cs','--feedback',str(feedback)]
            def run():
                before={p.name:p.read_bytes() for p in root.iterdir()}
                proc=subprocess.run(command,capture_output=True,text=True)
                self.assertEqual(before,{p.name:p.read_bytes() for p in root.iterdir()})
                return proc.returncode,json.loads(proc.stdout)
            rc,data=run()
            self.assertEqual(rc,0,data)
            self.assertIsNone(data['snapshot'])
            self.assertEqual(data['feedback'][0]['findings'][0]['id'],'f')
            # A supplied documentary observation with no accessible KR scope
            # is review-required, not a fabricated not-found or invalid metadata.
            self.obj['correspondences'][0]['sources']=[{'kind':'document','artifactId':'a','fragmentId':'f',
                                                        'revision':1,'digest':'b'*64}]
            meta.write_text(json.dumps(self.obj))
            rc,data=run()
            self.assertEqual(rc,2,data)
            self.assertEqual(data['files'][0]['correspondences'][0]['sources'][0]['diagnostics'][0]['code'],
                             'document-unverified')
            report['findings'][0]['sources']=[]
            feedback.write_text(json.dumps(report))
            rc,data=run()
            self.assertEqual(rc,1,data)
            self.assertEqual(data['feedback'][0]['diagnostics'][0]['code'],'invalid-feedback')

if __name__=='__main__':
    unittest.main()
