"""DS-10: review preparation is evidence transport, not an inferred verdict."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from artifacts import operate as register
from targets import operate as target
from interrogation import start_document, answer_fragments, add_question, limit
from composition import (start_nexus, start_path, add_point, connect_points,
                         add_reference, node_reference)
from provenance import cite_json
from persistence import save, load
from validation import read_json
from diagnostics import prepare_review, record_review, DiagnosticError


class DiagnosticsTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir=Path(tmp.name)
        self.registry=self.dir/'targets.json'
        target(self.registry,'create','payment')
        register(self.registry,'register','doc','document','payment','behavior')
        register(self.registry,'register','nexus','nexus','payment')
        register(self.registry,'register','path','path',targets=['payment'])
        self.source={'schemaVersion':'1.0.0','contextId':'ctx','revision':5,'topics':[{
            'id':'topic','questions':[{'id':'q','currentAnswerId':'current','answers':[
                {'id':'old','state':'Rejected','effect':'answersQuestion','text':'Todos los pagos.',
                 'author':'agente','history':[]},
                {'id':'current','state':'Partial','effect':'answersQuestion','text':'Solo pagos externos.',
                 'author':'usuario','history':[{'text':'Regla anterior'}]},
                {'id':'proposal','state':'Absorbed','effect':'answersQuestion','text':'Propuesta integrada.',
                 'absorbedInto':'current','history':[]}
            ]}]}]}
        self.pointer='/topics/0/questions/0/answers/'
        self.refs=[cite_json('semantic-pressure','ctx.json',self.source,self.pointer+str(i)+'/text') for i in range(3)]
        self.snapshots=[('ctx.json',self.source)]
        kw={'snapshots':dict(self.snapshots)}
        doc=start_document(self.registry,'doc','Documentar pagos')
        doc=answer_fragments(doc,None,[{'text':'Todos los pagos.','sources':[self.refs[0]]},
                                        {'text':'Solo pagos externos.','sources':[self.refs[1]]}],**kw)
        doc=add_question(doc,'¿Cuál es el límite?','Organizar límite')
        doc=limit(doc,doc['questions'][0]['id'],'conflicting','Posiciones distintas',positions=[
            {'text':'Posición histórica','sources':[self.refs[0]]},
            {'text':'Posición aceptada','sources':[self.refs[1]]}],**kw)
        nexus=start_nexus(self.registry,'nexus','Componer pagos','capability')
        nexus=add_reference(nexus,node_reference(nexus),doc,node_reference(doc,'fragment',doc['rootAnswer']['fragments'][0]['id']),
                            'composes','Regla de pago',[self.refs[2]],**kw)
        path=start_path(self.registry,'path','Recorrer pagos','domain-context')
        path=add_point(path,None,'Pago',[self.refs[1]],**kw)
        path=add_point(path,None,'Autorización',[self.refs[2]],**kw)
        a,b=[p['id'] for p in path['points']]
        path=connect_points(path,a,b,'requires',[self.refs[1]],**kw)
        self.files={i['artifact']['id']:self.dir/(i['artifact']['id']+'.json') for i in (doc,nexus,path)}
        self.instances={i['artifact']['id']:save(self.files[i['artifact']['id']],i) for i in (doc,nexus,path)}
        self.reg=read_json(self.registry)

    def prepare(self, instances=None, snapshots=None, **kw):
        return prepare_review(self.reg,self.instances if instances is None else instances,
                              snapshots=self.snapshots if snapshots is None else snapshots,**kw)

    def find_evidence(self, packet, source):
        return next(e for e in packet['evidence'] if e['citation']==source)

    def finding(self, packet, verdict='needs-revision', dimension='authority', **kw):
        unit=next(u for u in packet['units'] if u['kind']=='fragment')
        finding={'unitId':unit['id'],'dimension':dimension,'verdict':verdict,
                 'reason':'La fuente registra la alternativa como rechazada.',
                 'evidenceIds':unit['evidenceIds'],'relatedUnitIds':[]}
        finding.update(kw)
        return {'reviewDigest':packet['reviewDigest'],'reviewer':'reviewer-explicit','findings':[finding]}

    def test_units_and_read_only(self):
        before={p:p.read_bytes() for p in self.dir.iterdir()}
        packet=self.prepare()
        self.assertEqual(packet['status'],'review-required')
        self.assertEqual(packet['structuralValidation']['status'],'valid')
        self.assertEqual({u['kind'] for u in packet['units']},
                         {'responsibility','fragment','limitation','position','point','connection','reference'})
        self.assertEqual(len(packet['evidence']),3)
        self.assertNotIn('verdict',str(packet))
        self.assertEqual(packet,self.prepare(dict(reversed(list(self.instances.items())))))
        self.assertEqual(before,{p:p.read_bytes() for p in self.dir.iterdir()})
        ref=next(u for u in packet['units'] if u['kind']=='reference')
        self.assertEqual(ref['context']['endpoints']['to']['text'],'Todos los pagos.')

    def test_model_states_not_verdicts(self):
        packet=self.prepare()
        rejected,partial,absorbed=[self.find_evidence(packet,r) for r in self.refs]
        self.assertEqual(rejected['modelContext'][0]['state'],'Rejected')
        self.assertEqual(rejected['modelContext'][0]['selectedRecord']['id'],'current')
        self.assertIn('review-source-state',rejected['signals'])
        self.assertIn('review-partial-qualification',partial['signals'])
        self.assertEqual(absorbed['modelContext'][0]['absorbedInto'],'current')
        self.assertIn('review-source-state',absorbed['signals'])
        self.assertEqual(rejected['resolution'],'exact')
        self.assertEqual(rejected['value'],'Todos los pagos.')

    def test_history_consequence_invalidation_and_modeling_state(self):
        changed=deepcopy(self.source)
        current=changed['topics'][0]['questions'][0]['answers'][1]
        current['state']='Answered'; current['effect']='invalidatesQuestion'
        proposal=changed['topics'][0]['questions'][0]['answers'][2]
        proposal['state']='Pending'; proposal.pop('absorbedInto')
        changed['pendingConsequences']=[{'id':'c','state':'Approved','text':'Implementar'}]
        citations=[cite_json('semantic-pressure','changed',changed,self.pointer+'1/history/0/text'),
                   cite_json('semantic-pressure','changed',changed,'/pendingConsequences/0/text'),
                   cite_json('semantic-pressure','changed',changed,self.pointer+'2/text')]
        models=[]
        for kind,modelkind in [('work-semantics-modeling','work-semantics'),
                               ('system-realizations-modeling','system-realizations')]:
            model={'kind':modelkind,'schemaVersion':'1.0.0','contextId':kind,'revision':1,
                   'elements':[{'id':'e','currentInterpretationId':'i','interpretations':[
                       {'id':'i','state':'Defined','effect':'invalidatesElement','value':{'name':'Example'}}]}]}
            models.append((kind,model))
            citations.append(cite_json(kind,kind,model,'/elements/0/interpretations/0/value'))
        packet=self.prepare(snapshots=self.snapshots+[('changed',changed)]+models,extra_citations=citations)
        for c,signal in zip(citations,['review-historical-passage','review-consequence-not-realization',
                                      'review-source-state','review-invalidation-effect','review-invalidation-effect']):
            self.assertIn(signal,self.find_evidence(packet,c)['signals'])
        self.assertEqual(len(packet['extraEvidenceIds']),5)

    def test_later_candidate_uses_anchor_not_position(self):
        later=deepcopy(self.source); later['revision']=6
        q=later['topics'][0]['questions'][0]
        q['answers'].reverse()
        q['answers'][1]['text']='Solo pagos externos autorizados.'
        packet=self.prepare(snapshots=self.snapshots+[('ctx.json',later)])
        evidence=self.find_evidence(packet,self.refs[1])
        self.assertIn('review-source-revision',evidence['signals'])
        candidate=evidence['laterCandidates'][0]
        self.assertEqual(candidate['value'],'Solo pagos externos autorizados.')
        self.assertEqual(candidate['citation']['revision'],6)
        self.assertEqual(candidate['status'],'context-changed')
        self.assertEqual(candidate['anchorId'],'current')
        old=self.find_evidence(packet,self.refs[0])['laterCandidates'][0]
        self.assertEqual(old['citation']['pointer'],self.pointer+'2/text')

    def test_conflicting_same_revision_missing_and_ambiguous_anchor(self):
        same=deepcopy(self.source); same['topics'][0]['questions'][0]['answers'][0]['text']='Diferente'
        later=deepcopy(self.source); later['revision']=6
        answers=later['topics'][0]['questions'][0]['answers']
        answers.append(deepcopy(answers[0]))
        p=self.prepare(snapshots=self.snapshots+[('ctx.json',same),('ctx.json',later)])
        self.assertEqual({c['status'] for c in self.find_evidence(p,self.refs[0])['laterCandidates']},
                         {'divergent-same-revision','anchor-not-unique'})
        p=self.prepare(snapshots=[('ctx.json',later)])
        e=self.find_evidence(p,self.refs[0])
        self.assertEqual(e['resolution'],'unverified')
        self.assertNotIn('value',e)
        self.assertIn('exact-source-unavailable',e['signals'])

    def test_no_unreviewed_questions_treated_as_debt(self):
        register(self.registry,'register','empty','document','payment','context')
        item=start_document(self.registry,'empty','Solo contexto')
        item=add_question(item,'¿Qué otra perspectiva?','Organizar')
        item=save(self.dir/'empty.json',item)
        self.reg=read_json(self.registry)
        p=self.prepare({'empty':item})
        self.assertEqual(len(p['units']),1)
        self.assertEqual(p['units'][0]['kind'],'responsibility')
        outcome=record_review(p,{'reviewDigest':p['reviewDigest'],'reviewer':'r','findings':[]})
        self.assertEqual(outcome['unreviewedUnits'],1)
        self.assertEqual(outcome['status'],'review-recorded')

    def test_record_explicit_findings_and_reject_stale(self):
        p=self.prepare(); review=self.finding(p)
        outcome=record_review(p,review)
        self.assertEqual(outcome['verdictCounts']['needs-revision'],1)
        self.assertEqual(outcome['reviewedUnits'],1)
        self.assertEqual(outcome['unreviewedUnits'],len(p['units'])-1)
        changed=deepcopy(self.instances)
        changed['doc']['rootAnswer']['fragments'][0]['text']='Changed'
        q=self.prepare(changed)
        with self.assertRaisesRegex(DiagnosticError,'stale-review'):
            record_review(q,review)
        p['units'][0]['content']={'tampered':True}
        with self.assertRaisesRegex(DiagnosticError,'review-packet-digest-mismatch'):
            record_review(p,review)

    def test_invalid_finding_and_missing_evidence(self):
        p=self.prepare(snapshots=[])
        with self.assertRaisesRegex(DiagnosticError,'exact-or-manual-evidence-required'):
            record_review(p,self.finding(p,verdict='faithful'))
        result=record_review(p,self.finding(p,verdict='unverified'))
        self.assertEqual(result['verdictCounts']['unverified'],1)
        with self.assertRaisesRegex(DiagnosticError,'unknown-or-duplicate-review-evidence'):
            record_review(p,self.finding(p,evidenceIds=['invented']))
        with self.assertRaisesRegex(DiagnosticError,'unknown-finding-subject-or-verdict'):
            record_review(p,self.finding(p,dimension='sufficiency'))

    def test_manual_non_json_review_explicit(self):
        instances=deepcopy(self.instances)
        instances['doc']['rootAnswer']['fragments'][0]['sources']=[{'kind':'markdown','locator':'notes.md#rule'}]
        packet=self.prepare(instances)
        unit=next(u for u in packet['units'] if u['kind']=='fragment')
        eid=unit['evidenceIds'][0]
        with self.assertRaisesRegex(DiagnosticError,'exact-or-manual-evidence-required'):
            record_review(packet,self.finding(packet,verdict='faithful'))
        result=record_review(packet,self.finding(packet,verdict='faithful',
            manualEvidence=[{'evidenceId':eid,'passage':'Reviewer reports inspecting the rule section.'}]))
        self.assertEqual(result['verdictCounts']['faithful'],1)
        self.assertEqual(packet['structuralValidation']['status'],'unverified')

    def test_extra_citations_for_omitted_qualifications(self):
        extra=cite_json('semantic-pressure','ctx.json',self.source,self.pointer+'1/state')
        p=self.prepare(extra_citations=[extra])
        ident=self.find_evidence(p,extra)['id']
        self.assertIn(ident,p['extraEvidenceIds'])
        self.assertEqual(record_review(p,self.finding(p,evidenceIds=[ident]))['verdictCounts']['needs-revision'],1)
        bad={**extra,'pointer':'/missing'}
        with self.assertRaisesRegex(DiagnosticError,'invalid-extra-evidence'):
            self.prepare(extra_citations=[bad])

    def test_focused_review_retains_scope_validation(self):
        full=self.prepare()
        packet=self.prepare(focus=['nexus'])
        self.assertEqual(packet['scope'],full['scope'])
        self.assertEqual(packet['structuralValidation'],full['structuralValidation'])
        self.assertEqual({u['artifactId'] for u in packet['units']},{'nexus'})
        self.assertEqual(len(packet['evidence']),1)
        self.assertNotEqual(packet['reviewDigest'],full['reviewDigest'])
        with self.assertRaisesRegex(DiagnosticError,'unknown-review-focus'):
            self.prepare(focus=['missing'])

    def test_invalid_structural_scope_and_cli(self):
        instances=deepcopy(self.instances); instances['doc']['rootId']='invalid'
        with self.assertRaisesRegex(DiagnosticError,'invalid-structural-scope'):
            self.prepare(instances)
        source=self.dir/'ctx.json';source.write_text(json.dumps(self.source),encoding='utf-8')
        cmd=[sys.executable,str(Path(__file__).with_name('diagnostics.py'))]
        args=['prepare','--registry',str(self.registry),'--source','ctx.json',str(source),*map(str,self.files.values())]
        result=subprocess.run(cmd+args,capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        packet=json.loads(result.stdout);pp=self.dir/'packet.json';pp.write_text(json.dumps(packet))
        review=self.dir/'review.json';review.write_text(json.dumps(self.finding(packet)))
        result=subprocess.run(cmd+['record',str(pp),str(review)],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        self.assertEqual(json.loads(result.stdout)['status'],'review-recorded')
