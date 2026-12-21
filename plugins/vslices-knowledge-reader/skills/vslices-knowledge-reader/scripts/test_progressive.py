import json,tempfile,unittest
from pathlib import Path
from benchmark import corpus,run,semantic

class ProgressiveTests(unittest.TestCase):
    def test_focused_expansion_preserves_context(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            corpus(root,20)
            path=root/'doc-0.json'
            doc=json.loads(path.read_text())
            source={'kind':'text','locator':'rule-source'}
            doc['rootAnswer']['fragments'][0]['text']='Applicant initiates payment'
            doc['rootAnswer']['fragments'][1]['text']='Only internal applicants'
            doc['rootAnswer']['fragments'][2]['text']='Exception requires approval'
            for f in doc['rootAnswer']['fragments'][:3]:
                f['sources']=[source]
            doc['rootLimitation']={'status':'partial','reason':'Other programs not examined','sources':[source]}
            path.write_text(json.dumps(doc))
            reader=Path(__file__).with_name('reader.py')
            for mode in ('native','auto','cached'):
                _,focused=run(reader,root,mode,['get-fragment','doc-0','f-0'])
                _,expanded=run(reader,root,mode,['get-answer','doc-0','answer'])
                _,whole=run(reader,root,mode,['get-artifact','doc-0'])
                self.assertEqual(focused['snapshot'],expanded['snapshot'])
                self.assertEqual(expanded['snapshot'],whole['snapshot'])
                f=focused['result']['matches'][0]
                a=expanded['result']['matches'][0]
                self.assertEqual(f['fragment'],a['answer']['fragments'][0])
                self.assertEqual(f['answerId'],a['answer']['id'])
                self.assertEqual(f['siblingFragmentIds'],[x['id'] for x in a['answer']['fragments'][1:]])
                self.assertEqual(a['answer']['fragments'][1]['text'],'Only internal applicants')
                self.assertEqual(a['answer']['fragments'][2]['text'],'Exception requires approval')
                self.assertEqual(a['answer']['fragments'][2]['sources'],[source])
                self.assertEqual(f['questionPath'][0]['limitation'],doc['rootLimitation'])
                self.assertLess(len(json.dumps(focused['result'])),len(json.dumps(whole['result'])))
                if mode=='native': baseline=[semantic(x) for x in (focused,expanded,whole)]
                else:self.assertEqual(baseline,[semantic(x) for x in (focused,expanded,whole)])
