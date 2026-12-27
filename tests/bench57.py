"""Run in either source directory. Uses only a throwaway data directory."""
import concurrent.futures as cf, tempfile, os, sys, time, statistics, json, secrets
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'tests'))
from test_web import Client,storage
def stats(values):
    return dict(mean=round(statistics.mean(values),3),p95=round(sorted(values)[(len(values)*95-1)//100],3))
rounds=int(os.getenv('PS_BENCH_ROUNDS','32'))
if not 1<=rounds<=1024:raise ValueError('PS_BENCH_ROUNDS must be between 1 and 1024')
with tempfile.TemporaryDirectory() as td:
    os.environ['PHYSICSTART_DATA']=td
    clients=[Client() for _ in range(8)]
    for i,c in enumerate(clients):c.login('tester'+str(i),secrets.token_hex(12),True)
    urls=['/','/?p=profile','/?p=theory&b=8','/?p=find&s=van+toc','/?p=book','/api']
    def run(c,u):
        t=time.perf_counter()
        c.req(u,{'op':'tick','csrf':c.csrf,'seconds':'5'} if u=='/api' else None)
        return 1000*(time.perf_counter()-t)
    report={}
    original=storage.connect
    import sqlite3
    changes=[]
    class Meter(sqlite3.Connection):
        def close(self):
            changes.append(self.total_changes)
            super().close()
    def connect(p):
        c=sqlite3.connect(p,factory=Meter,timeout=8)
        c.row_factory=sqlite3.Row;c.execute("PRAGMA trusted_schema=OFF");return c
    storage.connect=connect
    def size():return sum(p.stat().st_size for p in Path(td).glob('*.sqlite3'))
    report['empty']=size()
    for url in urls:
        for c in clients:run(c,url)
        changes.clear()
        report[url]=dict(**stats([run(c,url) for _ in range(8) for c in clients]),writes=sum(changes))
    report['bytes']=size()
    changes.clear()
    with cf.ThreadPoolExecutor(8) as pool:
        t=time.perf_counter()
        values=list(pool.map(lambda c:[run(c,u) for _ in range(rounds) for u in urls],clients))
        report['parallel']=dict(**stats(sum(values,[])),count=sum(map(len,values)),writes=sum(changes),wall=round(time.perf_counter()-t,2))
    report['end']=size()
    print(json.dumps(report))
