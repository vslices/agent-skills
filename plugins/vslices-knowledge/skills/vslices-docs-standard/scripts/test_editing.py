"""DS-08: localized mutations, retained evidence and reference-safe commits."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from artifacts import operate as register
from targets import operate as target
from interrogation import start_document, add_question, answer_fragments, limit
from composition import (start_nexus, start_path, add_point, connect_points, add_reference,
                         node_reference, add_defined_path_question)
from provenance import cite_json
from persistence import save, load
from editing import edit_file, EditError, apply_operations


class EditingTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.registry = self.dir / 'targets.json'
        target(self.registry, 'create', 'payment')
        register(self.registry, 'register', 'doc', 'document', 'payment', 'behavior')
        register(self.registry, 'register', 'nexus', 'nexus', 'payment')
        register(self.registry, 'register', 'path', 'path', targets=['payment'])
        self.old = {'rule': 'Regla anterior', 'exception': 'Excepción'}
        self.new = {'rule': 'Regla revisada', 'exception': 'Excepción'}
        self.old_ref = [cite_json('json', 'source', self.old, '/rule')]
        self.exception = [cite_json('json', 'source', self.old, '/exception')]
        self.new_ref = [cite_json('json', 'source', self.new, '/rule')]
        self.sources = [('source', self.old), ('source', self.new)]
        kw = {'snapshots': {'source': self.old}}
        doc = start_document(self.registry, 'doc', 'Documentar pagos')
        doc = answer_fragments(doc, None, [{'text': self.old['rule'], 'sources': self.old_ref},
                                            {'text': self.old['exception'], 'sources': self.exception}], **kw)
        doc = add_question(doc, '¿Cuándo?', 'Organizar caso')
        doc = add_question(doc, '¿Excepción?', 'Organizar excepción', doc['questions'][0]['id'])
        doc = limit(doc, None, 'partial', 'Límite explícito', self.exception, **kw)
        nexus = start_nexus(self.registry, 'nexus', 'Componer pagos', 'capability')
        fragment = doc['rootAnswer']['fragments'][0]['id']
        nexus = add_reference(nexus, node_reference(nexus), doc, node_reference(doc, 'fragment', fragment),
                              'composes', 'Perspectiva de regla', self.old_ref, **kw)
        path = start_path(self.registry, 'path', 'Recorrer pagos', 'domain-context')
        path = add_defined_path_question(path, 'domain-capabilities', 'Capacidad')
        path = add_point(path, None, 'Pago', self.old_ref, **kw)
        path = add_point(path, path['questions'][0]['id'], 'Excepción', self.exception, **kw)
        a,b = [p['id'] for p in path['points']]
        path = connect_points(path, a,b,'requires',self.old_ref, **kw)
        self.files = {i['artifact']['id']: self.dir / (i['artifact']['id']+'.json')
                      for i in (doc,nexus,path)}
        self.instances = {i['artifact']['id']: save(self.files[i['artifact']['id']], i) for i in (doc,nexus,path)}

    def run_edit(self, kind, ops, *, sources=None, complete=True, scope=None, apply=True):
        kwargs = dict(snapshots=self.sources if sources is None else sources, complete=complete)
        paths = list(self.files.values()) if scope is None else scope
        preview = edit_file(self.registry, self.files[kind], paths, ops, **kwargs)
        if not apply:
            return preview
        result = edit_file(self.registry, self.files[kind], paths, ops,
                           expected=preview['baseSha256'], apply=True, **kwargs)
        self.assertEqual(result['status'], 'applied')
        return result

    def fragment_update(self):
        return {'op':'update','kind':'fragment','id':self.instances['doc']['rootAnswer']['fragments'][0]['id'],
                'data':{'text':self.new['rule'],'sources':self.new_ref}}

    def test_fragment_edit_preserves_siblings_limit_and_incoming_ref(self):
        before = self.instances['doc']
        other_bytes = {k: p.read_bytes() for k,p in self.files.items() if k != 'doc'}
        result = self.run_edit('doc',[self.fragment_update()], sources=[('source', self.new)])
        after = load(self.files['doc'])
        self.assertEqual(after['revision'],2)
        self.assertEqual(after['rootAnswer']['id'],before['rootAnswer']['id'])
        self.assertEqual(after['rootAnswer']['fragments'][0]['id'], before['rootAnswer']['fragments'][0]['id'])
        self.assertEqual(after['rootAnswer']['fragments'][1], before['rootAnswer']['fragments'][1])
        self.assertEqual(after['rootLimitation'],before['rootLimitation'])
        self.assertEqual(after['questions'],before['questions'])
        self.assertEqual(result['validation']['status'],'unverified')  # retained historic citations
        self.assertEqual(len(result['incomingReviewCandidates']),1)
        self.assertEqual(result['incomingReviewCandidates'][0]['artifactId'],'nexus')
        self.assertEqual(other_bytes,{k:p.read_bytes() for k,p in self.files.items() if k != 'doc'})

    def test_preview_stale_and_noop(self):
        op = self.fragment_update()
        initial = self.files['doc'].read_bytes()
        preview = self.run_edit('doc',[op],apply=False)
        self.assertEqual(self.files['doc'].read_bytes(),initial)
        self.run_edit('doc',[op])
        with self.assertRaisesRegex(ValueError,'stale-instance'):
            edit_file(self.registry,self.files['doc'],self.files.values(),[op],snapshots=self.sources,
                      apply=True,expected=preview['baseSha256'])
        current = self.files['doc'].read_bytes()
        result = self.run_edit('doc',[op])
        self.assertEqual(result['revision'],2)
        self.assertEqual(result['changes'],[])
        self.assertEqual(self.files['doc'].read_bytes(),current)

    def test_touched_evidence_requires_exact_snapshot(self):
        op = self.fragment_update()
        with self.assertRaisesRegex(EditError,'changed-evidence-not-verified'):
            self.run_edit('doc',[op],sources=[('source',self.old)])
        del op['data']['sources']
        with self.assertRaisesRegex(EditError,'changed-content-requires-sources'):
            self.run_edit('doc',[op])
        self.assertEqual(load(self.files['doc']),self.instances['doc'])

    def test_remove_referenced_fragment_blocked_then_explicit_unlink(self):
        fragment = self.instances['doc']['rootAnswer']['fragments'][0]
        remove = {'op':'remove','kind':'fragment','id':fragment['id'],'reason':'Retirar regla'}
        with self.assertRaisesRegex(EditError,'removal-requires-complete-scope'):
            self.run_edit('doc',[remove],complete=False)
        with self.assertRaisesRegex(EditError,'candidate-invalid') as err:
            self.run_edit('doc',[remove])
        self.assertIn('unknown-or-ambiguous-reference-node',
                      {d['code'] for d in err.exception.report['diagnostics']})
        self.assertEqual(load(self.files['doc']),self.instances['doc'])
        self.run_edit('nexus',[{'op':'remove','kind':'reference','id':self.instances['nexus']['references'][0]['id'],
                               'reason':'Retirar perspectiva explícita'}])
        self.run_edit('doc',[remove])
        after = load(self.files['doc'])
        self.assertEqual(after['rootAnswer']['fragments'], self.instances['doc']['rootAnswer']['fragments'][1:])

    def test_reparent_and_delete_question_without_cascade(self):
        doc = self.instances['doc']
        a,b = [q['id'] for q in doc['questions']]
        delete = {'op':'remove','kind':'question','id':a,'reason':'Reorganizar'}
        with self.assertRaisesRegex(EditError,'candidate-invalid'):
            self.run_edit('doc',[delete])
        self.run_edit('doc',[{'op':'update','kind':'question','id':b,'data':{'parent':doc['rootId']}},delete])
        after = load(self.files['doc'])
        self.assertEqual(after['questions'],[{**doc['questions'][1],'parent':None}])
        self.assertEqual(after['rootAnswer'],doc['rootAnswer'])

    def test_cycle_and_defined_question_protected(self):
        a,b = [q['id'] for q in self.instances['doc']['questions']]
        with self.assertRaisesRegex(EditError,'candidate-invalid'):
            self.run_edit('doc',[{'op':'update','kind':'question','id':a,'data':{'parent':b}}])
        question = self.instances['path']['questions'][0]
        with self.assertRaisesRegex(EditError,'defined-question-responsibility-fixed'):
            self.run_edit('path',[{'op':'update','kind':'question','id':question['id'],'data':{'text':'Falsa'}}])
        self.run_edit('path',[{'op':'update','kind':'question','id':question['id'],'data':{'reason':'Nuevo motivo'}}])
        self.assertEqual(load(self.files['path'])['questions'][0]['definitionId'],question['definitionId'])

    def test_add_question_answer_fragment_and_limit(self):
        doc = self.instances['doc']
        self.run_edit('doc',[{'op':'add','kind':'question','data':{'text':'¿Quién?','reason':'Organizar','parent':None}}])
        question = load(self.files['doc'])['questions'][-1]
        self.run_edit('doc',[{'op':'add','kind':'answer','parent':question['id'],'data':{'fragments':[
            {'text':'Actor','sources':self.new_ref}]}}])
        answer = load(self.files['doc'])['questions'][-1]['answer']
        self.run_edit('doc',[{'op':'add','kind':'fragment','parent':answer['id'],'data':{'text':'Otro','sources':self.exception}},
                             {'op':'set-limitation','id':question['id'],'data':{'status':'partial','reason':'Explícito',
                                                                               'sources':self.old_ref}}])
        after = load(self.files['doc'])
        self.assertEqual(after['questions'][-1]['answer']['id'],answer['id'])
        self.assertEqual(len(after['questions'][-1]['answer']['fragments']),2)
        self.assertEqual(after['rootAnswer'],doc['rootAnswer'])
        self.assertEqual(after['questions'][-1]['limitation']['status'],'partial')
        with self.assertRaisesRegex(EditError,'remove-answer-explicitly'):
            self.run_edit('doc',[{'op':'set-limitation','id':question['id'],'data':{'status':'unknown','reason':'Cambio',
                                                                                   'sources':self.new_ref}}])
        self.run_edit('doc',[{'op':'remove','kind':'answer','id':answer['id'],'reason':'Retirar respuesta'},
                             {'op':'set-limitation','id':question['id'],'data':{'status':'unknown','reason':'Cambio',
                                                                               'sources':self.new_ref}}])
        self.assertNotIn('answer',load(self.files['doc'])['questions'][-1])

    def test_graph_edit_and_explicit_edge_removal(self):
        path = self.instances['path']
        point,edge = path['points'][0],path['connections'][0]
        self.run_edit('path',[{'op':'update','kind':'point','id':point['id'],'data':{'label':'Pago revisado','sources':self.new_ref}},
                              {'op':'update','kind':'connection','id':edge['id'],'data':{'relation':'permits','sources':self.new_ref}}])
        after = load(self.files['path'])
        self.assertEqual(after['points'][0]['id'],point['id'])
        self.assertEqual(after['connections'][0]['id'],edge['id'])
        self.assertEqual(after['points'][1],path['points'][1])
        remove = {'op':'remove','kind':'point','id':point['id'],'reason':'Retirar'}
        with self.assertRaisesRegex(EditError,'candidate-invalid'):
            self.run_edit('path',[remove])
        self.run_edit('path',[{'op':'remove','kind':'connection','id':edge['id'],'reason':'Retirar relación'},remove])
        self.assertEqual(load(self.files['path'])['points'],path['points'][1:])

    def test_reference_update_requires_resolved_target(self):
        ref = self.instances['nexus']['references'][0]
        op = {'op':'update','kind':'reference','id':ref['id'],'data':{'relation':'explains','sources':self.new_ref}}
        with self.assertRaises(ValueError):
            self.run_edit('nexus',[op],complete=False,scope=[])
        self.run_edit('nexus',[op])
        updated = load(self.files['nexus'])['references'][0]
        self.assertEqual(updated['id'],ref['id'])
        self.assertEqual(updated['to'],ref['to'])

    def test_invalid_operation_and_atomic_failure_keep_original(self):
        before = self.files['doc'].read_bytes()
        ops = [self.fragment_update(),{'op':'update','kind':'question','id':'missing','data':{'text':'Nada'}}]
        with self.assertRaises(EditError):
            self.run_edit('doc',ops)
        self.assertEqual(self.files['doc'].read_bytes(),before)
        with patch('persistence.os.replace',side_effect=OSError('simulated')):
            with self.assertRaises(OSError):
                self.run_edit('doc',[self.fragment_update()])
        self.assertEqual(self.files['doc'].read_bytes(),before)

    def test_add_graph_and_reference_with_explicit_ids(self):
        path = self.instances['path']
        self.run_edit('path',[{'op':'add','kind':'point','data':{'questionId':path['rootId'],'label':'Otra',
                                                               'sources':self.new_ref}}])
        point = load(self.files['path'])['points'][-1]
        self.run_edit('path',[{'op':'add','kind':'connection','data':{'from':path['points'][0]['id'],'to':point['id'],
                                                                     'relation':'includes','sources':self.new_ref}},
                              {'op':'add','kind':'reference','data':{'from':{'artifactId':'path','kind':'point','nodeId':point['id']},
                                                                     'to':node_reference(self.instances['nexus']),
                                                                     'relation':'orients','reason':'Componer','sources':self.new_ref}}])
        after = load(self.files['path'])
        self.assertEqual(len(after['points']),3)
        self.assertEqual(len(after['connections']),2)
        self.assertEqual(after['references'][0]['to']['artifactId'],'nexus')

    def test_cli_preview_and_apply(self):
        ops = self.dir/'ops.json'
        ops.write_text(json.dumps([self.fragment_update()]),encoding='utf-8')
        source = self.dir/'source.json'
        source.write_text(json.dumps(self.new),encoding='utf-8')
        cmd = [sys.executable,str(Path(__file__).with_name('editing.py')),'--registry',str(self.registry),
               '--operations',str(ops),'--source','source',str(source),'--scope',str(self.files['nexus']),
               str(self.files['doc'])]
        preview = subprocess.run(cmd,capture_output=True,text=True)
        self.assertEqual(preview.returncode,0,preview.stdout+preview.stderr)
        self.assertEqual(json.loads(preview.stdout)['status'],'preview')
        applied = subprocess.run(cmd+['--apply','--expect',json.loads(preview.stdout)['baseSha256']],
                                 capture_output=True,text=True)
        self.assertEqual(applied.returncode,0,applied.stdout+applied.stderr)
        self.assertEqual(load(self.files['doc'])['revision'],2)

    def test_operations_preserve_input(self):
        previous = deepcopy(self.instances['doc'])
        candidate = apply_operations(previous,[self.fragment_update()],snapshots=self.sources)
        self.assertEqual(previous,self.instances['doc'])
        self.assertNotEqual(previous,candidate)
