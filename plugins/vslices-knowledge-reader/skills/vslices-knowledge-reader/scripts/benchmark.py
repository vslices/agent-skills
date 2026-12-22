"""Reproducible baseline: separate processes, synthetic documents, warm OS cache."""
import argparse,json,statistics,subprocess,sys,tempfile,time
from pathlib import Path

def run(reader,root,mode,operation,strict=False):
    cmd=[sys.executable,str(reader),'--registry',str(root/'registry.json'),'--root',str(root),'--mode',mode]
    if strict:cmd.append('--strict')
    start=time.perf_counter()
    result=json.loads(subprocess.check_output(cmd+operation))
    elapsed=(time.perf_counter()-start)*1000
    return elapsed,result

def corpus(root,n):
    ident='12345678-1234-4234-8234-123456789abc'
    registry={'schemaVersion':2,'targets':['a'],'ids':{'a':ident},'artifacts':{}}
    for i in range(n):
        name=f'doc-{i}'
        registry['artifacts'][name]={'kind':'document','target':ident,'perspective':None}
        doc={'schemaVersion':'1.0.0','revision':1,'artifact':{'id':name,'kind':'document','targetId':ident},'responsibility':{'target':'Alpha','typelessReason':'specific','question':{'text':'What?'}},'continuity':'example','rootId':'root','questions':[],'references':[],'rootAnswer':{'id':'answer','fragments':[{'id':f'f-{j}','text':'payment approval '+str(i)+' '+('context '*40),'sources':[{'kind':'text','locator':'synthetic-fixture'}]} for j in range(10)]}}
        (root/(name+'.json')).write_text(json.dumps(doc))
    (root/'registry.json').write_text(json.dumps(registry))

def semantic(result):
    return {k:v for k,v in result.items() if k!='cache'}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--sizes',nargs='+',type=int,default=[100,1000,10000])
    p.add_argument('--repeat',type=int,default=5)
    p.add_argument('--reader',type=Path,default=Path(__file__).with_name('reader.py'))
    p.add_argument('--legacy-reader',type=Path,required=True)
    p.add_argument('--observed-reader',type=Path,required=True)
    args=p.parse_args()
    for n in args.sizes:
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            corpus(root,n)
            op=['get-fragment','doc-0','f-0']
            for label,reader,mode in [('A',args.reader,'native'),('B',args.legacy_reader,'auto'),('C',args.observed_reader,'auto'),('D1',args.reader,'auto')]:
                import shutil
                shutil.rmtree(root/'.knowledge-reader',ignore_errors=True)
                cold,result=run(reader,root,mode,op)
                expected=semantic(result)
                assert not result['diagnostics'],result['diagnostics'][:3]
                assert result['result']['status']=='found',result
                assert result['result']['matches'][0]['fragment']['text']=='payment approval 0 '+('context '*40),result
                if label=='A':baseline=expected
                assert expected==baseline
                times=[]
                for _ in range(args.repeat):
                    t,r=run(reader,root,mode,op)
                    assert semantic(r)==baseline
                    times.append(t)
                search_t,search_result=run(reader,root,mode,['search','payment'])
                assert search_result['result']['total']>0,search_result
                if label=='A':search_baseline=semantic(search_result)
                assert semantic(search_result)==search_baseline
                print(json.dumps({'documents':n,'variant':label,'cold_ms':round(cold,2),'warm_median_ms':round(statistics.median(times),2),'warm_samples_ms':times,'search_ms':round(search_t,2),'warm_io':r.get('cache',{}),'cache_bytes':sum(f.stat().st_size for f in (root/'.knowledge-reader').glob('*') if f.is_file())}),flush=True)

if __name__=='__main__':main()
