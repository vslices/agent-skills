"""Performance regression: paired warm-cache/native CLI measurements."""
import argparse,json,statistics,tempfile
from pathlib import Path
from benchmark import corpus,run,semantic

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sizes',nargs='+',type=int,default=[100,1000,10000])
    parser.add_argument('--repeat',type=int,default=9)
    args=parser.parse_args()
    if args.repeat<5 or any(n<1 for n in args.sizes):
        parser.error('require at least five pairs and positive corpus sizes')
    reader=Path(__file__).with_name('reader.py')
    failures=[]
    for n in args.sizes:
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            corpus(root,n)
            operations=[['get-fragment','doc-0','f-0'],['get-answer',f'doc-{n-1}','answer'],['overview'],['search','payment','--limit','10']]
            for op in operations:
                cold,expected=run(reader,root,'native',op)
                assert not expected['diagnostics'],expected
                if op[0].startswith('get-'):
                    assert expected['result']['status']=='found',expected
                elif op[0]=='search':
                    assert expected['result']['total']>0,expected
                _,warm=run(reader,root,'auto',op)
                assert semantic(warm)==semantic(expected)
                for mode in ('auto','cached'):
                    pairs=[]
                    for i in range(args.repeat):
                        times={}
                        for m in (('native',mode) if i%2==0 else (mode,'native')):
                            elapsed,result=run(reader,root,m,op)
                            assert semantic(result)==semantic(expected),(n,op,m)
                            if m==mode:
                                assert result['cache']['reads']==0,(n,op,m,result['cache'])
                            times[m]=elapsed
                        pairs.append(times)
                    ratio=statistics.median(x[mode]/x['native'] for x in pairs)
                    passed=ratio<1
                    print(json.dumps({'documents':n,'operation':op,'mode':mode,'median_ratio':ratio,'passed':passed,'pairs_ms':pairs}),flush=True)
                    if not passed:failures.append((n,op,mode,ratio))
    if failures:raise SystemExit('Warm-cache performance regressions: '+repr(failures))

if __name__=='__main__':main()
