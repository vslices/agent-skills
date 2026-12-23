import json,subprocess,sys,tempfile,unittest
from pathlib import Path
from benchmark import corpus,run,semantic

class TemporalTests(unittest.TestCase):
    def test_branch_dirty_and_snapshot_guard(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            corpus(root,2)
            reader=Path(__file__).with_name('reader.py')
            def git(*args):
                subprocess.check_output(['git','-C',str(root),*args],stderr=subprocess.STDOUT)
            git('init','-b','main')
            git('config','user.email','test@example.invalid')
            git('config','user.name','Reader test')
            git('add','.')
            git('commit','-m','initial')
            op=['get-fragment','doc-0','f-0']
            _,first=run(reader,root,'auto',op)
            git('checkout','-b','other')
            path=root/'doc-0.json'
            doc=json.loads(path.read_text())
            doc['rootAnswer']['fragments'][0]['text']='different branch'
            path.write_text(json.dumps(doc))
            git('add','doc-0.json')
            git('commit','-m','different content same revision')
            _,native=run(reader,root,'native',op)
            _,auto=run(reader,root,'auto',op)
            self.assertEqual(semantic(native),semantic(auto))
            self.assertNotEqual(first['snapshot'],auto['snapshot'])
            self.assertEqual(auto['cache']['reads'],1)
            cmd=[sys.executable,str(reader),'--root',str(root),'--registry',str(root/'registry.json'),'--expect-snapshot',first['snapshot'],*op]
            result=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(result.returncode,1)
            self.assertEqual(json.loads(result.stdout)['error'],'snapshot-changed')
            git('checkout','main')
            _,back=run(reader,root,'auto',op)
            self.assertEqual(semantic(first),semantic(back))
            doc=json.loads(path.read_text())
            doc['revision']=2
            path.write_text(json.dumps(doc))
            _,dirty=run(reader,root,'auto',op)
            self.assertNotEqual(dirty['snapshot'],back['snapshot'])
            _,strict=run(reader,root,'auto',op,strict=True)
            self.assertEqual(semantic(strict),semantic(dirty))
            _,cached=run(reader,root,'cached',op)
            self.assertEqual(semantic(cached),semantic(dirty))
