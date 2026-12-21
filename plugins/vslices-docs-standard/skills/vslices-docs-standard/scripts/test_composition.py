"""Integration with the normative inventories and registered independent artifacts."""
from copy import deepcopy
from pathlib import Path
import json
import tempfile
import unittest
from unittest.mock import patch

from artifacts import operate as register
from targets import load, operate as target
from interrogation import start_document, add_question, answer, answer_fragments, limit
from provenance import cite_json, resolve_json
from composition import (composition_inventory, definition, start_nexus, start_path,
                         add_defined_path_question, add_point, connect_points,
                         node_reference, resolve_node, add_reference, validate_reference)

class CompositionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.registry = Path(tmp.name) / 'registry.json'
        for key in ('payments', 'authorization', 'transfer'):
            target(self.registry, 'create', key)
        self.ids = load(self.registry)[4]
        register(self.registry, 'register', 'behavior', 'document', 'authorization', 'behavior')
        register(self.registry, 'register', 'consistency', 'document', 'authorization', 'consistency')
        register(self.registry, 'register', 'capability', 'nexus', 'authorization')
        register(self.registry, 'register', 'service', 'nexus', 'transfer')
        register(self.registry, 'register', 'domain', 'path', targets=['payments','authorization','transfer'])
        register(self.registry, 'register', 'impact', 'path', targets=['authorization','transfer'])
        self.continuity = 'Organize supplied payment rules, capabilities and service relations.'
        self.source = {
            'rule':'External transfers require authorization.',
            'invariant':'Internal transfers are exempt.',
            'capability':'The payment domain enables authorization.',
            'service':'The transfer service uses authorization.',
            'context':'Payments include transfer authorization.',
            'open':'The source explicitly leaves other domain capabilities open.',
        }
        self.snapshots = {'payments.json': self.source}
        self.refs = {k: [cite_json('json','payments.json',self.source,'/'+k)] for k in self.source}

    def nexus(self, ident='capability', typ='capability'):
        return start_nexus(self.registry, ident, self.continuity, typ)

    def path(self, ident='domain', typ='domain-context'):
        return start_path(self.registry, ident, self.continuity, typ)

    def document(self, ident='behavior'):
        doc = start_document(self.registry, ident, self.continuity)
        key = 'rule' if ident == 'behavior' else 'invariant'
        return answer(doc, None, self.source[key], self.refs[key], snapshots=self.snapshots)

    def test_all_registered_definitions(self):
        data = composition_inventory()
        self.assertEqual(len(data['nexus']), 15)
        self.assertEqual(len(data['continuity-paths']), 19)
        before = self.registry.read_bytes()
        for d in data['nexus']:
            instance = self.nexus(typ=d['type'])
            self.assertNotIn('rootId', instance)
            self.assertEqual(instance['questions'], [])
            self.assertEqual(instance['responsibility']['definition']['blob'], d['blob'])
        for d in data['continuity-paths']:
            instance = self.path(typ=d['type'])
            self.assertEqual(instance['responsibility']['question']['id'], d['question']['id'])
            self.assertEqual(instance['questions'], [])
            self.assertEqual(instance['points'], [])
            self.assertEqual(instance['connections'], [])
        self.assertEqual(self.registry.read_bytes(), before)

    def test_invalid_inventory_recommendation(self):
        data = composition_inventory()
        data['nexus'][0]['recommendations'][0]['document'] = 'not-registered'
        with patch('composition.SNAPSHOT') as snapshot:
            snapshot.read_text.return_value = json.dumps(data)
            with self.assertRaisesRegex(ValueError,'invalid-composition-inventory'):
                composition_inventory()

    def test_wrong_family_and_type(self):
        for create, ident, typ in [(self.nexus,'behavior','capability'),
                                   (self.path,'capability','domain-context'),
                                   (self.path,'domain','invented'),
                                   (self.nexus,'capability','invented')]:
            with self.subTest(ident=ident,typ=typ), self.assertRaises(ValueError):
                create(ident,typ)

    def test_nexus_without_mandatory_question_or_type(self):
        nexus = start_nexus(self.registry, 'capability', self.continuity, None,
                            purpose='Compose special perspectives on authorization',
                            reason='The sources organize a cross-cutting subject, not a capability or service.')
        self.assertNotIn('type', nexus['responsibility'])
        self.assertEqual(nexus['artifact']['targetId'], self.ids['authorization'])
        self.assertNotIn('rootId', nexus)
        with self.assertRaisesRegex(ValueError,'explicit-question-required'):
            answer(nexus,None,'Invented root.',self.refs['rule'],snapshots=self.snapshots)
        nexus = add_question(nexus,'Which perspectives belong together?','Organize existing composition')
        q = nexus['questions'][0]['id']
        nexus = answer(nexus,q,'Authorization is relevant to the transfer service.',self.refs['service'],snapshots=self.snapshots)
        self.assertIn('id', nexus['questions'][0]['answer']['fragments'][0])
        self.assertNotIn('rootAnswer', nexus)

    def test_select_deep_normative_path_without_checklist(self):
        path = self.path(typ='business-scenario')
        self.assertEqual(path['questions'], [])
        with self.assertRaisesRegex(ValueError,'unknown-defined-child'):
            add_defined_path_question(path,'processes','Not a direct child')
        path = add_defined_path_question(path,'work-lines','Select relevant line')
        q = path['questions'][0]['id']
        path = add_defined_path_question(path,'processes','Select process',q)
        path = add_defined_path_question(path,'flows','Select flow',path['questions'][-1]['id'])
        self.assertEqual([q['definitionId'] for q in path['questions']],['work-lines','processes','flows'])
        self.assertEqual(path['questions'][1]['parent'],q)
        self.assertEqual(len(path['questions']), 3)
        self.assertNotIn('rootLimitation',path)

    def test_path_points_edges_and_qualifications(self):
        path = self.path()
        path = add_defined_path_question(path,'domain-capabilities','Organize capabilities')
        q = path['questions'][0]['id']
        path = add_point(path,path['rootId'],'Payments',self.refs['context'],target_id=self.ids['payments'],snapshots=self.snapshots)
        path = add_point(path,q,'Authorization',self.refs['capability'],target_id=self.ids['authorization'],snapshots=self.snapshots)
        root, child = [p['id'] for p in path['points']]
        original = deepcopy(path)
        path = connect_points(path,root,child,'habilita',self.refs['capability'],snapshots=self.snapshots)
        self.assertEqual(original['connections'],[])
        self.assertEqual(path['connections'][0]['from'],root)
        self.assertEqual(path['connections'][0]['to'],child)
        self.assertEqual(resolve_json(path['connections'][0]['sources'][0],self.source),self.source['capability'])
        self.assertNotIn('rootAnswer',path)
        with self.assertRaisesRegex(ValueError,'path-answers-use-graph'):
            answer(path,q,self.source['rule'],self.refs['rule'],snapshots=self.snapshots)
        path = limit(path,q,'partial',self.source['open'],self.refs['open'],snapshots=self.snapshots)
        self.assertEqual(path['questions'][0]['limitation']['status'],'partial')
        self.assertEqual(len(path['points']),2)

    def test_path_rejects_invalid_points_edges(self):
        path = self.path()
        with self.assertRaisesRegex(ValueError,'unknown-path-participant'):
            add_point(path,None,'Missing',self.refs['context'],target_id='missing',snapshots=self.snapshots)
        with self.assertRaisesRegex(ValueError,'sources-required'):
            add_point(path,None,'Unsupported',[])
        with self.assertRaisesRegex(ValueError,'invalid-connection-endpoints'):
            connect_points(path,'missing','other','connect',self.refs['rule'],snapshots=self.snapshots)
        with self.assertRaisesRegex(ValueError,'partial-point-required'):
            limit(path,None,'partial','Partial.',self.refs['open'],snapshots=self.snapshots)

    def test_graph_convergence_and_multiple_points(self):
        path = self.path()
        for label,key in [('Payments','context'),('Authorization','capability'),('Transfer service','service')]:
            path = add_point(path,None,label,self.refs[key],snapshots=self.snapshots)
        a,b,c = [p['id'] for p in path['points']]
        path = connect_points(path,a,b,'habilita',self.refs['capability'],snapshots=self.snapshots)
        path = connect_points(path,c,b,'utiliza',self.refs['service'],snapshots=self.snapshots)
        self.assertEqual([e['to'] for e in path['connections']],[b,b])
        with self.assertRaisesRegex(ValueError,'duplicate-connection'):
            connect_points(path,c,b,'utiliza',self.refs['service'],snapshots=self.snapshots)

    def test_shared_fragment_and_non_ownership(self):
        doc = self.document()
        fragment = doc['rootAnswer']['fragments'][0]['id']
        ref = node_reference(doc,'fragment',fragment)
        nexus = self.nexus()
        other = self.nexus('service','service-consumption')
        original_doc = deepcopy(doc)
        nexus = add_reference(nexus,node_reference(nexus),doc,ref,'composes','Authorization behavior',self.refs['rule'],snapshots=self.snapshots)
        other = add_reference(other,node_reference(other),doc,ref,'uses','Transfer consumption',self.refs['service'],snapshots=self.snapshots)
        path = self.path()
        path = add_point(path,None,'Authorization',self.refs['capability'],snapshots=self.snapshots)
        path = add_reference(path,node_reference(path,'point',path['points'][0]['id']),nexus,node_reference(nexus),'orients','Capability perspective',self.refs['capability'],snapshots=self.snapshots)
        path = add_reference(path,node_reference(path,'question',path['rootId']),doc,node_reference(doc,'answer',doc['rootAnswer']['id']),'explains','Authorization rule',self.refs['rule'],snapshots=self.snapshots)
        instances = [doc,nexus,other,path]
        for i in instances:
            for r in i['references']:
                validate_reference(r,instances)
        self.assertEqual(nexus['references'][0]['to'],other['references'][0]['to'])
        self.assertEqual(doc,original_doc)
        self.assertEqual(resolve_node(doc,ref)['text'],self.source['rule'])
        self.assertNotIn('text',nexus['references'][0]['to'])
        # Omitting one independent composition does not remove its destination.
        validate_reference(other['references'][0],[doc,other])

    def test_reference_missing_or_wrong_kind_and_stable_edits(self):
        doc = self.document()
        nexus = self.nexus()
        fragment = doc['rootAnswer']['fragments'][0]
        ref = node_reference(doc,'fragment',fragment['id'])
        src = node_reference(nexus)
        with self.assertRaisesRegex(ValueError,'unknown-or-ambiguous-reference-node'):
            add_reference(nexus,src,doc,{**ref,'kind':'answer'},'composes','Wrong node kind',self.refs['rule'],snapshots=self.snapshots)
        nexus = add_reference(nexus,src,doc,ref,'composes','Rule',self.refs['rule'],snapshots=self.snapshots)
        edge = nexus['references'][0]
        with self.assertRaisesRegex(ValueError,'duplicate-reference'):
            add_reference(nexus,src,doc,ref,'composes','Duplicate',self.refs['rule'],snapshots=self.snapshots)
        for scope in ([nexus],[nexus,doc,doc]):
            with self.assertRaisesRegex(ValueError,'unknown-or-ambiguous-reference-artifact'):
                validate_reference(edge,scope)
        edited = answer_fragments(doc,None,[{**fragment,'text':'Authorization is required for external transfers.'}],snapshots=self.snapshots)
        validate_reference(edge,[nexus,edited])
        replaced = answer(doc,None,self.source['rule'],self.refs['rule'],snapshots=self.snapshots)
        with self.assertRaisesRegex(ValueError,'unknown-or-ambiguous-reference-node'):
            validate_reference(edge,[nexus,replaced])

    def test_stale_provenance_rejected_without_mutation(self):
        path = self.path()
        doc = self.document()
        nexus = self.nexus()
        original_path, original_nexus = deepcopy(path), deepcopy(nexus)
        changed = {"payments.json": {**self.source, "context": "Changed context."}}
        with self.assertRaisesRegex(ValueError, 'source-reference-mismatch'):
            add_point(path, None, 'Payments', self.refs['context'], snapshots=changed)
        with self.assertRaisesRegex(ValueError, 'source-reference-mismatch'):
            add_reference(nexus, node_reference(nexus), doc, node_reference(doc),
                          'composes', 'Rule', self.refs['rule'], snapshots=changed)
        self.assertEqual(path, original_path)
        self.assertEqual(nexus, original_nexus)
