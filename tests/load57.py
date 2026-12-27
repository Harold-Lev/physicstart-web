from pathlib import Path
import json,time,statistics,os,tempfile,sys,random
sys.path.insert(0,str(Path.cwd()/'tests'))
from test_web import Client
from test_kit import call,record
random.seed(52)
with tempfile.TemporaryDirectory() as td:
 os.environ['PHYSICSTART_DATA']=td
 clients=[Client() for i in range(8)]
 for i,c in enumerate(clients):c.login('sample'+str(i),'Test-only-52-demo',True)
 def size():return sum(f.stat().st_size for f in Path(td).glob('*.sqlite3'))
 data={'empty':size()}
 times=[]
 for c in clients:
  deck=record('deck',dict(folder='Vật lí 10'))
  cards=[record('card',dict(deck=deck['id'],front='Câu ôn tập số '+str(n),back='Thông tin ghi nhớ của thẻ '+str(n),grade='10',hint='Gợi ý',state=3,count=4,due=1000,gap=2,days={'20000':3})) for n in range(100)]
  pad=record('pad',dict(pages=[dict(items=[dict(type='pen',color='#112244',label='',width=4,dx=0,dy=0,rotation=0,scale=1,points=[[random.randrange(1100),random.randrange(760),1] for j in range(100)]) for k in range(20)],paper='grid')],index=0))
  plot=record('graph',dict(curves=[dict(expr='x²+5',visible=True,color='#112244',lo='',hi='')],rows=[[i,2*i+1] for i in range(100)],limits=[-1,100,-1,201],mode='table',grid=True,pins=[],range=[0,5]))
  for kind,changes in [('flash',[deck,*cards]),('pad',[pad]),('graph',[plot])]:
   assert call(c,kind,'write',changes=changes)['saved']
  t=time.perf_counter()
  for n in range(15):
   row=cards[n];row['version']=1;row['body']['count']+=1
   assert call(c,'flash','write',changes=[row])['saved']
  times.append(1000*(time.perf_counter()-t)/15)
 data['full']=size()
 data['payload']=sum(r['bytes'] for r in json.loads(clients[0].req('/export'))['tools'])
 data['reviews']=statistics.mean(times)
 data['home']=[]
 for i in range(8):
  for c in clients:
   t=time.perf_counter();page=c.req('/');data['home'].append(1000*(time.perf_counter()-t));assert '100 thẻ cần ôn' in page
 data['home']=statistics.median(data['home'])
 print(json.dumps(data))
