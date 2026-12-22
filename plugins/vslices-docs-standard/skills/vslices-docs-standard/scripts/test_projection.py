"""DS-09: deterministic, navigable and non-destructive Markdown views."""
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import unquote
from uuid import uuid4

from artifacts import operate as register
from targets import operate as target
from interrogation import start_document, add_question, answer, answer_fragments, limit
from composition import (start_nexus, start_path, add_defined_path_question, add_point,
                         connect_points, add_reference, node_reference, composition_inventory)
from provenance import cite_json
from persistence import save, load
from vocabulary import inventory
from projection import project_files, ProjectionError, anchor


class ProjectionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.registry = self.dir / 'targets.json'
        self.root = self.dir / 'views'
        target(self.registry, 'create', 'payment', name='Pagos')
        register(self.registry,'register','doc','document','payment','behavior')
        register(self.registry,'register','other','document','payment','consistency')
        register(self.registry,'register','nexus','nexus','payment')
        register(self.registry,'register','path','path',targets=['payment'])
        self.snapshot = {'schemaVersion':'1.0.0','contextId':'context','revision':5,
                         'topics':[{'id':'topic','text':'Regla de autorización.'}]}
        self.refs = [cite_json('semantic-pressure','context.json',self.snapshot,'/topics/0/text')]
        self.snapshots = [('context.json',self.snapshot)]
        kw = {'snapshots':dict(self.snapshots)}
        self.doc = start_document(self.registry,'doc','Organizar pagos.')
        self.doc = answer_fragments(self.doc,None,[{'text':'Regla de autorización.','sources':self.refs},
                                                   {'text':'Excepción explícita.','sources':self.refs}],**kw)
        self.doc = add_question(self.doc,'¿Cuándo?','Organizar regla')
        self.doc = add_question(self.doc,'¿Excepción?','Organizar excepción',self.doc['questions'][0]['id'])
        self.doc = limit(self.doc,self.doc['questions'][1]['id'],'conflicting','Dos posiciones',positions=[
            {'text':'Una posición','sources':self.refs},{'text':'Otra posición','sources':self.refs}],**kw)
        self.other = answer(start_document(self.registry,'other','Organizar coherencia.'),None,'Invariante.',self.refs,**kw)
        self.doc = add_reference(self.doc,node_reference(self.doc),self.other,node_reference(self.other),
                                 'depends-on','La regla depende de la invariante',self.refs,**kw)
        self.doc = add_reference(self.doc,node_reference(self.doc,'question',self.doc['rootId']),self.other,
                                 node_reference(self.other,'answer',self.other['rootAnswer']['id']),
                                 'explains','Vínculo granular',self.refs,**kw)
        self.nexus = start_nexus(self.registry,'nexus','Componer conocimiento.','capability')
        self.nexus = add_reference(self.nexus,node_reference(self.nexus),self.doc,
                                   node_reference(self.doc,'fragment',self.doc['rootAnswer']['fragments'][0]['id']),
                                   'composes','Regla de pago',self.refs,**kw)
        self.path = start_path(self.registry,'path','Organizar recorrido.','domain-context')
        self.path = add_defined_path_question(self.path,'domain-capabilities','Organizar capacidad')
        self.path = add_point(self.path,None,'Pago',self.refs,target_id=self.path['artifact']['targetIds'][0],**kw)
        self.path = add_point(self.path,self.path['questions'][0]['id'],'Autorización',self.refs,**kw)
        a,b = [p['id'] for p in self.path['points']]
        self.path = connect_points(self.path,a,b,'requires',self.refs,**kw)
        self.path = connect_points(self.path,b,a,'supports',self.refs,**kw)
        self.path = add_reference(self.path,node_reference(self.path,'point',b),self.nexus,node_reference(self.nexus),
                                  'orients','Composición',self.refs,**kw)
        self.instances = {i['artifact']['id']:i for i in (self.doc,self.other,self.nexus,self.path)}
        self.files = {k:self.dir/(k+'.json') for k in self.instances}
        for k,i in self.instances.items():
            self.instances[k] = save(self.files[k],i)
        self.names = {'doc':'documents/regla pago.md','other':'documents/invariante.md',
                      'nexus':'nexus/overview.md','path':'paths/recorrido.md'}
        self.mappings = [(self.files[k],v) for k,v in self.names.items()]

    def project(self, mappings=None, **kwargs):
        return project_files(self.registry,self.root,self.mappings if mappings is None else mappings,
                             snapshots=kwargs.pop('snapshots',self.snapshots),**kwargs)

    def read(self, k):
        return (self.root/self.names[k]).read_text(encoding='utf-8')

    def test_all_families_and_links(self):
        result = self.project(complete=True)
        self.assertEqual(result['validation']['status'],'valid')
        doc,nexus,path = [self.read(k) for k in ('doc','nexus','path')]
        self.assertTrue(doc.startswith('---\nartifact:\n  kind: document\n'))
        self.assertIn('Regla de autorización',doc)
        self.assertIn('Dos posiciones',doc)
        self.assertIn('Una posición',doc)
        self.assertIn('Otra posición',doc)
        self.assertIn('Pregunta superior:',doc)
        self.assertNotIn('Regla de autorización',nexus)
        self.assertIn('Perspectivas y referencias',nexus)
        self.assertIn('Conexiones del recorrido',path)
        self.assertIn('Pagos',path)
        self.assertNotIn('artifact:\n  kind:',nexus)
        self.assertNotIn('artifact:\n  kind:',path)
        self.assertIn('../documents/regla%20pago.md#ds-fragment-',nexus)
        # Every generated Markdown link to a view or anchor resolves in the explicit set.
        for k in self.names:
            text = self.read(k)
            anchors = re.findall(r'<a name="([^"]+)"></a>',text)
            self.assertEqual(len(anchors),len(set(anchors)))
            for url in re.findall(r'\]\(([^)]+)\)',text):
                file,_,fragment = url.partition('#')
                if not fragment:
                    self.assertTrue(((self.root/self.names[k]).parent/unquote(file)).exists())
                    continue
                dest = (self.root/self.names[k]).parent/unquote(file) if file else self.root/self.names[k]
                self.assertIn(f'<a name="{fragment}"></a>',dest.read_text(encoding='utf-8'))

    def test_frontmatter_only_direct_typed_documents(self):
        self.project()
        header = self.read('doc').split('---\n',2)[1]
        self.assertIn('target: "invariante.md"',header)
        self.assertIn('relation: "depends-on"',header)
        self.assertNotIn('Vínculo granular',header)
        self.assertIn('Vínculo granular',self.read('doc'))

    def test_exact_sources_deduplicated(self):
        self.project()
        doc = self.read('doc')
        self.assertEqual(doc.count('**S1**'),1)
        self.assertGreater(doc.count('[S1]('),3)
        self.assertIn(json.dumps(self.refs[0],ensure_ascii=False,sort_keys=True,indent=2),doc)
        self.assertIn('SHA256:',doc)

    def test_deterministic_noop_check_and_canonical_untouched(self):
        before = {p:p.read_bytes() for p in [self.registry,*self.files.values()]}
        self.assertEqual(self.project(check=True)['status'],'outdated')
        self.assertFalse(self.root.exists())
        self.project()
        files = {p:p.read_bytes() for p in self.root.rglob('*.md')}
        mtimes = {p:p.stat().st_mtime_ns for p in files}
        result = self.project(list(reversed(self.mappings)),snapshots=[])
        self.assertEqual(result['validation']['status'],'unverified')
        self.assertTrue(all(o['status']=='unchanged' for o in result['outputs']))
        self.assertEqual(files,{p:p.read_bytes() for p in files})
        self.assertEqual(mtimes,{p:p.stat().st_mtime_ns for p in files})
        self.assertEqual(before,{p:p.read_bytes() for p in before})
        self.assertEqual(self.project(check=True)['status'],'current')

    def test_revision_change_preserves_anchor_and_refreshes(self):
        self.project()
        before = load(self.files['doc'])
        f = before['rootAnswer']['fragments'][0]
        changed = deepcopy(before)
        changed['rootAnswer']['fragments'][0]['text'] = 'Regla revisada.'
        save(self.files['doc'],changed,previous=before)
        self.assertEqual(self.project(check=True)['status'],'outdated')
        result = self.project()
        self.assertIn('Regla revisada',self.read('doc'))
        self.assertIn(anchor('fragment',f['id']),self.read('doc'))
        self.assertIn(anchor('fragment',f['id']),self.read('nexus'))
        self.assertEqual({o['artifactId']:o['status'] for o in result['outputs']}['nexus'],'unchanged')

    def test_partial_scope_no_fabricated_link(self):
        result=self.project([(self.files['nexus'],self.names['nexus'])])
        self.assertEqual(result['validation']['status'],'unverified')
        text=self.read('nexus')
        self.assertIn('fuera del alcance proyectado',text)
        self.assertNotIn('../documents/',text)
        with self.assertRaisesRegex(ProjectionError,'invalid-projection-scope'):
            self.project([(self.files['nexus'],self.names['nexus'])],complete=True)

    def test_invalid_scope_and_protected_outputs(self):
        self.root.mkdir()
        human=self.root/'manual.md'; human.write_text('Manual',encoding='utf-8')
        with self.assertRaisesRegex(ProjectionError,'not-managed-projection'):
            self.project([(self.files['doc'],'manual.md'),(self.files['other'],'another.md')])
        self.assertEqual(human.read_text(),'Manual')
        self.assertFalse((self.root/'another.md').exists())
        self.project()
        dest=self.root/self.names['doc']; dest.write_text(dest.read_text()+'Manual edit',encoding='utf-8')
        with self.assertRaisesRegex(ProjectionError,'projection-manually-modified'):
            self.project()
        self.assertTrue(dest.read_text().endswith('Manual edit'))

    def test_forbidden_path_and_invalid_node(self):
        for path in ('../outside.md','/absolute.md','file.json','bad\\file.md'):
            with self.subTest(path=path),self.assertRaises(ProjectionError):
                self.project([(self.files['doc'],path)])
        previous=load(self.files['doc']); broken=deepcopy(previous)
        broken['questions'][0]['parent']=str(uuid4())
        save(self.files['doc'],broken,previous=previous)
        with self.assertRaisesRegex(ProjectionError,'invalid-projection-scope'):
            self.project()
        self.assertFalse(self.root.exists())

    def test_typeless_and_deep_questions(self):
        register(self.registry,'register','custom','document','payment',typeless=True)
        doc=start_document(self.registry,'custom','Organizar caso',question='¿Qué caso?',reason='Perspectiva propia')
        parent=None
        for n in range(9):
            doc=add_question(doc,'Pregunta '+str(n),'Organizar',parent)
            parent=doc['questions'][-1]['id']
        register(self.registry,'register','custom-nexus','nexus','payment')
        nexus=start_nexus(self.registry,'custom-nexus','Componer',purpose='Perspectiva',reason='Composición propia')
        register(self.registry,'register','custom-path','path',targets=['payment'])
        path=start_path(self.registry,'custom-path','Recorrer',None,question='¿Ruta?',reason='Recorrido propio')
        pairs=[]
        for i in (doc,nexus,path):
            ident=i['artifact']['id']; f=self.dir/(ident+'.json')
            save(f,i); pairs.append((f,ident+'.md'))
        self.project(pairs)
        text=(self.root/'custom.md').read_text()
        self.assertNotIn('artifact:\n  kind:',text)
        self.assertIn('Perspectiva propia',text)
        self.assertIn(anchor('question',parent),text)
        self.assertIn('**Pregunta 8**',text)
        self.assertIn('Propósito: Perspectiva',(self.root/'custom-nexus.md').read_text())
        self.assertIn('Recorrido propio',(self.root/'custom-path.md').read_text())

    def test_escaping_untrusted_content(self):
        previous=load(self.files['doc']); changed=deepcopy(previous)
        changed['rootAnswer']['fragments'][0]['text']='<script>alert(1)</script>\n# Fake\n    indented\n[evil](https://example.com)'
        save(self.files['doc'],changed,previous=previous)
        self.project()
        text=self.read('doc')
        self.assertNotIn('<script>',text)
        self.assertNotIn('\n# Fake',text)
        self.assertIn('&nbsp;&nbsp;&nbsp;&nbsp;indented',text)
        self.assertNotIn('[evil](https://example.com)',text)

    def test_all_registered_types(self):
        pairs = []
        canonical = inventory()
        comp = composition_inventory()
        for family, entries in (('document',canonical['documents']),('nexus',comp['nexus']),
                                ('path',comp['continuity-paths'])):
            for entry in entries:
                typ = entry['type']
                ident = family + '-' + typ
                if family == 'document':
                    register(self.registry,'register',ident,family,'payment',typ)
                    item = start_document(self.registry,ident,'Organizar')
                elif family == 'nexus':
                    register(self.registry,'register',ident,family,'payment')
                    item = start_nexus(self.registry,ident,'Organizar',typ)
                else:
                    register(self.registry,'register',ident,family,targets=['payment'])
                    item = start_path(self.registry,ident,'Organizar',typ)
                source = self.dir / (ident+'.json')
                save(source,item)
                pairs.append((source,family+'/'+typ+'.md'))
        result = self.project(pairs,complete=True)
        self.assertEqual(len(result['outputs']),61)
        self.assertEqual(result['validation']['status'],'valid')

    def test_duplicate_and_symlink_paths(self):
        with self.assertRaisesRegex(ProjectionError,'duplicate-projection-mapping'):
            self.project([(self.files['doc'],'same.md'),(self.files['other'],'same.md')])
        self.root.mkdir()
        outside = self.dir/'outside'
        outside.mkdir()
        (self.root/'linked').symlink_to(outside, target_is_directory=True)
        with self.assertRaisesRegex(ProjectionError,'projection-symlink-not-supported'):
            self.project([(self.files['doc'],'linked/doc.md')])
        self.assertFalse((outside/'doc.md').exists())

    def test_cli_check_and_write(self):
        cmd=[sys.executable,str(Path(__file__).with_name('projection.py')),'--registry',str(self.registry),
             '--output-root',str(self.root),'--artifact',str(self.files['nexus']),self.names['nexus']]
        r=subprocess.run(cmd+['--check'],capture_output=True,text=True)
        self.assertEqual(r.returncode,2,r.stderr+r.stdout)
        r=subprocess.run(cmd,capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr+r.stdout)
        r=subprocess.run(cmd+['--check'],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr+r.stdout)
