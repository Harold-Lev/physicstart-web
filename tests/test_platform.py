import os,secrets,tempfile,unittest,json
from contextlib import closing
from unittest.mock import patch
from test_web import Client,storage
from platform57 import schema

class Platform(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        env=patch.dict(os.environ,PHYSICSTART_DATA=tmp.name,PHYSICSTART_GOOGLE=tmp.name+'/disabled');env.start();self.addCleanup(env.stop)
        self.a=Client();self.b=Client();self.pw=secrets.token_hex(12)
        self.a.login('first',self.pw,True);self.b.login('second',self.pw,True)
    def write(self,path,code=200,**kw):
        data=dict(csrf=self.a.csrf,rid=secrets.token_hex(12));data.update(kw)
        return json.loads(self.a.req('/api/v1/'+path,data,code))
    def test_api(self):
        self.assertFalse(json.loads(Client().req('/api/v1/profile',status=401))['ok'])
        self.write('notes',403,csrf='bad')
        rid=secrets.token_hex(12)
        for i in range(2):self.write('notes',rid=rid,op='free',note='Ghi nhớ')
        self.write('notes',409,rid=rid,op='free',note='Ghi nhớ khác')
        self.assertEqual(len(json.loads(self.a.req('/api/v1/notes'))['data']['items']),1)
        self.assertFalse(json.loads(self.b.req('/api/v1/notes'))['data']['items'])
        self.write('profile',op='profile',grade=11)
        self.assertEqual(json.loads(self.a.req('/api/v1/profile'))['data']['grade'],11)
        self.write('settings',op='reading',width=720)
        self.write('sync',403,op='tick',scope='someone',seconds=1)
        for x in ('workspace','settings','bookmarks','flashcards','graphs','drawings','analytics','sync','storage'):
            self.assertTrue(json.loads(self.a.req('/api/v1/'+x))['ok'])
        self.a.req('/api/v1/notes',{'csrf':self.a.csrf,'op':'free'},400)
    def test_policy(self):
        with closing(storage.accounts()) as db:storage.change_role(db,'second','admin')
        self.b.login('second',self.pw)
        for mode in ('service','update','admin','hide','on'):
            self.b.post('module','settings',module='graph',mode=mode,message='Kiểm tra',eta='18h')
            code=200 if mode=='on' else 403
            self.a.req('/?p=tools&tool=graph',status=code)
            self.a.req('/api/v1/graphs',status=code)
            self.b.req('/admin?tab=settings')
            self.b.req('/api/v1/graphs',status=200 if mode=='admin' else code)
        self.a.post('module','settings',403,module='book',mode='hide')
        self.b.post('module','settings',module='book',mode='service')
        self.a.req('/?p=book',status=403)
        self.write('notes',403,op='free',note='test')
        tutor=self.a.req('/?p=tutor')
        for label in ['Giải thích dễ hiểu hơn','Cho mình ví dụ','Gợi ý bước tiếp theo','Kiểm tra đáp án','Xem lời giải đầy đủ','>Vật lí 10<']:
            self.assertNotIn(label,tutor)
    def test_interrupt(self):
        def fail(db):
            db.execute('CREATE TABLE crash57(n INTEGER)')
            raise RuntimeError()
        with closing(storage.accounts()) as db,patch.dict(schema.STEPS,main=schema.STEPS['main']+[(56,fail)]):
            with self.assertRaises(RuntimeError):schema.ensure(db,'main')
            self.assertEqual(schema.version(db,'main'),55)
            self.assertFalse(db.execute("SELECT 1 FROM sqlite_master WHERE name='crash57'").fetchone())
            self.assertEqual(db.execute("SELECT status FROM schema_log WHERE version=56").fetchone()[0],'failed')
    def test_delta(self):
        c=Client();c.login('first',self.pw)
        self.write('notes',op='free',note='A')
        def get(path):return json.loads(c.req('/api/v1/'+path))['data']
        cursor=get('sync')['cursor']
        self.write('notes',op='edit',id=1,version=1,note='B')
        self.write('notes',409,op='edit',id=1,version=1,note='C')
        self.assertEqual(len(get('sync?since='+str(cursor))['items']),1)
        self.write('notes',op='bulk',ids=1,action='trash')
        self.write('notes',409,op='edit',id=1,version=2,note='E')
        self.assertEqual(get('sync')['items'][0]['gone'],1)
        self.write('workspace',op='patch',version=0,id='home',body='{"list":true}')
        self.write('workspace',op='patch',version=0,id='home',body='{"size":2}',base='{}')
        self.write('workspace',409,op='patch',version=1,id='home',body='{"size":3}',base='{}')
        self.assertEqual(get('workspace')['items']['home']['body'],dict(list=True,size=2))
        batch=[dict(path='notes',fields=dict(op='free',rid=secrets.token_hex(12),note=str(i))) for i in range(5)]
        for _ in range(2):self.write('sync',op='batch',items=json.dumps(batch))
        self.assertEqual(len(get('notes')['items']),5)
    def test_workspace(self):
        for p in ['/', '/?p=workspace','/?p=help']:
            self.assertIn('Workspace',self.a.req(p))
        for p in ['theory&b=8','tools&tool=graph','notepad','tutor','book']:
            self.assertIn('inPane57',self.a.req('/?p='+p+'&pane=1'))
        self.a.req('/?p=profile&pane=1',status=403)
        key='layout-'+secrets.token_hex(12)
        self.write('workspace',op='patch',version=0,id=key,body='{"name":"test"}')
        self.assertNotIn(key,self.b.req('/api/v1/workspace'))
        self.write('workspace',op='erase',id=key,version=1)
        self.assertNotIn(key,self.a.req('/api/v1/workspace'))
    def test_big_data(self):
        with closing(storage.accounts()) as db,db:
            storage.attach(db,1)
            db.executemany("INSERT INTO margin(grade,num,note,version,stamp,kind,quote) VALUES(10,1,?,1,?,'free','')",[(str(i),i+1) for i in range(5000)])
            self.assertEqual(db.execute('PRAGMA pupil.integrity_check').fetchone()[0],'ok')
        last=json.loads(self.a.req('/api/v1/notes?offset=4980&limit=25'))['data']
        self.assertEqual(len(last['items']),20)
        self.assertIsNone(last['next'])
        self.assertEqual(len(json.loads(self.a.req('/api/v1/sync?since=0&limit=1000'))['data']['items']),100)
    def test_parallel_and_merge(self):
        import concurrent.futures
        rid=secrets.token_hex(12)
        with concurrent.futures.ThreadPoolExecutor(4) as p:
            responses=list(p.map(lambda i:self.write('notes',op='free',note='A',rid=rid),range(8)))
        self.assertTrue(all(r['ok'] for r in responses))
        self.assertEqual(len(json.loads(self.a.req('/api/v1/notes'))['data']['items']),1)
        self.write('notes',op='edit',version=1,id=1,color='yellow',note='A')
        self.write('notes',op='edit',version=1,id=1,color='',note='B',baseNote='A',baseColor='')
        latest=json.loads(self.a.req('/api/v1/notes?id=1'))['data']['items'][0]
        self.assertEqual((latest['color'],latest['note']),('yellow','B'))
