"""Published data boundaries, version safety and opt-in snapshots on temporary databases."""
import json,unittest,tempfile,os,copy
from unittest.mock import patch
from contextlib import closing
from test_web import Client
import storage,lab62
class Lessons(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        context=patch.dict(os.environ,PHYSICSTART_DATA=td.name)
        context.start()
        self.addCleanup(context.stop)
        self.student=Client()
        self.admin=Client()
        self.student.login('reader62','SessionExample62',True)
        self.admin.login('author62','SessionExample63',True)
        with closing(storage.accounts()) as db,db:
            db.execute("UPDATE users SET role='admin' WHERE name='author62'")
        self.s=json.dumps(lab62.read('seeds')['10-01']['scene'])
    def write(self,c,op,status=200,**kw):
        res=c.req('/lab-api',dict(op=op,csrf=c.csrf,**kw),status)
        if status==200:return json.loads(res)
    def limits(self,sync,share,cap=10):
        return self.write(self.admin,'cloud.limits',sync=sync,share=share,user=cap,total=cap*2)
    def test_publish(self):
        s,a=self.student,self.admin
        self.assertIn('PhysicStart v6.2',Client().req('/login'))
        self.assertIn('v6.2',Client().req('/?p=about'))
        for _ in range(3):
            data=json.loads(s.req('/lab-api?op=list'))['list']
            self.assertEqual(len(data),15)
            self.assertTrue(all('scene' not in x for x in data))
        self.assertEqual([d['id'] for d in data if d['grade']==11 and 12 in d['lessons']],['11-03','11-05'])
        self.assertFalse(any(d['available'] for d in data if d['grade']>10))
        self.assertIn('10-04',s.req('/?p=theory&b=12'))
        self.assertNotIn('11-03',s.req('/?p=theory&b=12'))
        a.req('/lab-api',dict(op='hide',id='10-01',rev=1,csrf='wrong'),403)
        for op in ('hide','publish','create','edit','restore','draft','admin','cloud.limits'):self.write(s,op,403,id='10-01')
        d=json.loads(a.req('/lab-api?op=edit&id=10-01'))['doc']
        d['title']='Bản thử có <b>chữ</b>'
        self.write(a,'draft',id='10-01',rev=1,doc=json.dumps(d))
        self.assertNotIn('Bản thử',s.req('/lab-api?op=get&id=10-01'))
        self.write(a,'hide',409,id='10-01',rev=1)
        self.write(a,'hide',id='10-01',rev=2)
        for url in ['/?p=lab&id=10-01&mode=observe','/lab-api?op=get&id=10-01','/lab-api?op=cover&id=10-01']:
            s.req(url,status=404)
        self.assertNotIn('10-01',s.req('/lab-api?op=list'))
        self.write(a,'restore',id='10-01',rev=3,version=1)
        self.assertEqual(json.loads(s.req('/lab-api?op=get&id=10-01'))['version'],2)
    def test_validate(self):
        a=self.admin
        d=copy.deepcopy(lab62.read('seeds')['10-01'])
        for case in ('port','id','ref','nan','unit','kind'):
            x=copy.deepcopy(d)
            if case=='port':x['scene']['links'][0][1]=100
            if case=='id':x['scene']['o'][0]['k']=122
            if case=='ref':x['steps'][0]['target']=1000
            if case=='nan':x['scene']['o'][0]['p']['x']=float('nan')
            if case=='unit':x['unit']=''
            if case=='kind':x['kind']='execute'
            self.write(a,'publish',400,id='10-01',rev=1,doc=json.dumps(x))
        self.write(a,'draft',413,id='10-01',doc='x'*810000,rev=1)
    def test_cloud(self):
        a,s=self.admin,self.student
        self.write(s,'cloud.save',403,data=self.s)
        self.limits(1,0,1)
        self.write(s,'cloud.save',413,data=self.s)
        self.limits(1,0)
        first=self.write(s,'cloud.save',data=self.s)
        self.write(s,'cloud.share',403,data=self.s,days=1,confirm='yes')
        self.write(a,'cloud.get',404,key=first['key'])
        active=self.write(s,'cloud.save',key=first['key'],rev=1,data=self.s)
        self.assertEqual(active['rev'],2)
        fork=self.write(s,'cloud.save',key=first['key'],rev=1,data=self.s)
        self.assertTrue(fork['conflict'])
        self.assertNotEqual(first['key'],fork['key'])
        self.assertEqual(len(self.write(s,'cloud.list')['rows']),2)
        self.limits(0,1)
        self.write(s,'cloud.get',403,key=first['key'])
        self.write(s,'cloud.share',400,data=self.s,days=1)
        x=json.loads(self.s)
        x.update(note='personal note',name='personal name',data=['personal email'])
        res=self.write(s,'cloud.share',data=json.dumps(x),days=1,confirm='yes')
        self.write(a,'cloud.delete',key=res['key'])
        snapshot=self.write(a,'cloud.view',token=res['token'])
        self.assertNotIn('personal',str(snapshot))
        self.write(s,'cloud.delete',key=res['key'])
        self.write(a,'cloud.view',404,token=res['token'])
        res=self.write(s,'cloud.share',data=self.s,days=1,confirm='yes')
        with closing(storage.accounts()) as db,db:db.execute('UPDATE lab62_private SET expiry=1 WHERE expiry>0')
        self.write(a,'cloud.view',404,token=res['token'])
        with closing(storage.accounts()) as db,db:
            db.execute("DELETE FROM users WHERE name='reader62'")
            self.assertEqual(db.execute('SELECT count(*) FROM lab62_private').fetchone()[0],0)

