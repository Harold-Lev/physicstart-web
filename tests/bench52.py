"""Run from root of a release. Disposable WSGI benchmark, no HTTP or mail."""
import sys,os,tempfile,statistics,time,json,concurrent.futures as cf
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'tests'))
from test_web import Client
def stats(values):
    return {k:round(v,3) for k,v in dict(mean=statistics.mean(values),median=statistics.median(values),p95=sorted(values)[(len(values)*95-1)//100]).items()}
with tempfile.TemporaryDirectory() as d:
    os.environ['PHYSICSTART_DATA']=d
    users=[Client() for _ in range(8)]
    for i,c in enumerate(users): c.login('bench'+str(i),'TmpBench-only-4589',True)
    urls=['/','/?p=profile','/?p=theory&b=8','/?p=find&s=van+toc','/?p=book','/api']
    def run(c,u):
        t=time.perf_counter()
        result=c.req(u,{'op':'tick','csrf':c.csrf,'seconds':'5'} if u=='/api' else None)
        return 1000*(time.perf_counter()-t)
    data={}
    for u in urls:
        for c in users:run(c,u)
        data[u]=stats([run(c,u) for _ in range(8) for c in users])
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        t=time.perf_counter()
        values=[f.result() for f in [pool.submit(lambda c:[run(c,u) for _ in range(3) for u in urls],c) for c in users]]
        data['parallel']={**stats(sum(values,[])),'wall':round(time.perf_counter()-t,3)}
    data['bytes']=sum(p.stat().st_size for p in Path(d).rglob('*') if p.is_file())
    print(json.dumps(data))
