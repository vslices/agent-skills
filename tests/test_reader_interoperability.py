"""KR-11: actual writer APIs, independent reader process."""
import json, subprocess, sys, tempfile, unittest
from pathlib import Path
from skill_location import resolve_skill

ROOT=Path(__file__).resolve().parents[1]
def scripts(skill):
    return resolve_skill(skill)/'scripts'
sys.path.insert(0,str(scripts('vslices-docs-standard')))
from artifacts import operate as register
from targets import operate as target
from interrogation import start_document, answer_fragments, add_question, limit
from composition import start_nexus,start_path,add_point,connect_points,node_reference,add_reference
from persistence import save
from provenance import cite_json

READER=scripts('vslices-knowledge-reader')/'reader.py'

class ReaderInteroperability(unittest.TestCase):
    def test_writer_reader_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            registry=root/'registry.json'
            target(registry,'create','payment')
            register(registry,'register','doc','document','payment','behavior')
            register(registry,'register','nexus','nexus','payment')
            register(registry,'register','path','path',targets=['payment'])
            evidence={'rules':[{'id':'rule','text':'Internal applicants only'},{'id':'exception','text':'Exception requires approval'}]}
            (root/'source.json').write_text(json.dumps(evidence))
            sources=[cite_json('json','source.json',evidence,f'/rules/{i}/text') for i in range(2)]
            snapshots={'source.json':evidence}
            doc=start_document(registry,'doc','Payment knowledge')
            doc=answer_fragments(doc,None,[{'text':evidence['rules'][i]['text'],'sources':[sources[i]]} for i in range(2)],snapshots=snapshots)
            doc=add_question(doc,'Other programs?','Scope')
            doc=answer_fragments(doc,doc['questions'][0]['id'],[{'text':'Internal applicants only','sources':[sources[0]]}],snapshots=snapshots)
            doc=limit(doc,doc['questions'][0]['id'],'partial','Other programs not examined',[sources[0]],snapshots=snapshots)
            f=doc['rootAnswer']['fragments'][0]
            nexus=start_nexus(registry,'nexus','Payment knowledge','capability')
            nexus=add_reference(nexus,node_reference(nexus),doc,node_reference(doc,'fragment',f['id']),'composes','Payment rule',[sources[0]],snapshots=snapshots)
            path=start_path(registry,'path','Payment knowledge','domain-context')
            for label in ('Payment','Approval'):
                path=add_point(path,None,label,[sources[0]],snapshots=snapshots)
            a,b=[p['id'] for p in path['points']]
            path=connect_points(path,a,b,'requires',[sources[0]],snapshots=snapshots)
            for instance in (doc,nexus,path):
                save(root/(instance['artifact']['id']+'.json'),instance)
            ref=root/'ref.json'
            ref.write_text(json.dumps(sources[0]))
            before={p.name:p.read_bytes() for p in root.iterdir() if p.is_file()}
            operations=[
                ['target-artifacts','payment'],
                ['get-fragment','doc',f['id']],
                ['get-answer','doc',doc['rootAnswer']['id']],
                ['get-questions','doc'],
                ['get-perspectives','nexus'],
                ['get-incoming','doc',f['id'],'--kind','fragment'],
                ['traverse','path',a],
                ['source-passage',str(ref),'--source-snapshot','source.json',str(root/'source.json')],
                ['source-inverse',str(ref)],
            ]
            def run(mode,op,expected=None):
                cmd=[sys.executable,str(READER),'--registry',str(registry),'--root',str(root),'--mode',mode]
                if expected:cmd+=['--expect-snapshot',expected]
                result=json.loads(subprocess.check_output(cmd+op))
                self.assertEqual(result['diagnostics'],[])
                result.pop('cache')
                return result
            baseline=[run('native',op) for op in operations]
            digest=baseline[0]['snapshot']
            for mode in ('auto','cached'):
                self.assertEqual([run(mode,op,digest) for op in operations],baseline)
            results=[x['result'] for x in baseline]
            self.assertEqual(len(results[0]['artifacts']),3)
            self.assertEqual(results[1]['matches'][0]['fragment'],f)
            self.assertEqual(results[2]['matches'][0]['answer'],doc['rootAnswer'])
            self.assertEqual(results[3]['matches'][1]['limitation']['status'],'partial')
            self.assertEqual(results[4]['result'][0]['destination']['status'],'found')
            self.assertEqual(results[5]['references'][0]['declaredBy'],'nexus')
            self.assertEqual([p['id'] for p in results[6]['result']['points']],[a,b])
            self.assertEqual(results[7]['status'],'verified')
            self.assertEqual(results[7]['value'],evidence['rules'][0]['text'])
            self.assertEqual(results[8]['status'],'found')
            self.assertEqual({p.name:p.read_bytes() for p in root.iterdir() if p.is_file()},before)

if __name__=='__main__':unittest.main()
