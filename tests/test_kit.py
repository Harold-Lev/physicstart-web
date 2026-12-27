"""Account boundaries, optimistic concurrency, exports, quotas, and restores."""
import tempfile,unittest,os,json,secrets,concurrent.futures as cf
from pathlib import Path
from unittest.mock import patch
from contextlib import closing
from test_web import Client,storage,manage
from test_five import api

def call(c,tool='flash',op='list',status=200,**params):
    if 'changes' in params:params['changes']=json.dumps(params['changes'],ensure_ascii=False)
    return json.loads(c.req('/tools-data',dict(op=op,tool=tool,csrf=c.csrf,**params),status))

def record(kind,body,key=None):
    return dict(id=key or secrets.token_hex(12),title='Vật lí',kind=kind,version=0,body=body)

class Tools(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.path=Path(tmp.name)
        env=patch.dict(os.environ,PHYSICSTART_DATA=tmp.name+'/db',PHYSICSTART_MAIL=tmp.name+'/absent');env.start();self.addCleanup(env.stop)
        self.pw=secrets.token_urlsafe(15)
        self.a,self.b,self.other=Client(),Client(),Client()
        self.a.login('student',self.pw,True);self.b.login('student',self.pw);self.other.login('second',self.pw,True)
        self.deck=record('deck',dict(folder='Lớp 10',description='Đo lường'))
        self.card=record('card',dict(deck=self.deck['id'],front='Tốc độ',back='m/s',due=100,count=1,state=1))
    def test_session_and_conflict(self):
        a,b,c=self.a,self.b,self.other
        self.assertTrue(call(a,op='write',changes=[self.deck,self.card])['saved'])
        self.assertIn('1 thẻ cần ôn',b.req())
        key=self.card['id']
        item=call(b,op='get',ids=key)['items'][0]
        self.assertEqual(item['body']['front'],'Tốc độ')
        self.assertFalse(call(c,op='get',ids=key)['items'])
        self.assertFalse(call(c)['items'])
        def review(args):
            client,n=args
            return call(client,op='write',changes=[dict(item,body=dict(item['body'],count=n))])
        with cf.ThreadPoolExecutor(2) as pool:
            result=list(pool.map(review,[(a,2),(b,3)]))
        self.assertEqual(sum(bool(x.get('saved')) for x in result),1)
        self.assertEqual(sum(bool(x.get('conflict')) for x in result),1)
        self.assertEqual(call(a,op='get',ids=key)['items'][0]['version'],2)
        a.req('/tools-data',dict(op='list',tool='flash',csrf=b.csrf),403)
        a.req('/tools-data',status=405)
        Client().req('/tools-data',dict(op='list',tool='flash'),403)
        with closing(storage.accounts()) as db,db:db.execute("UPDATE sessions SET expires=0")
        call(b,status=403)
    def test_backup_export_erase(self):
        a=self.a
        call(a,op='write',changes=[self.deck,self.card])
        for kind,body in [('graph',dict(curves=[dict(expr='sin(x)')],rows=[])),('pad',dict(pages=[dict(items=[])],index=0))]:
            item=record(kind,body)
            call(a,kind,'write',changes=[dict(item,book=True,title='<b>hình</b>')])
            self.assertEqual(call(self.b,kind,'get',ids=item['id'])['items'][0]['body'],body)
        self.assertIn('&lt;b&gt;hình&lt;/b&gt;',a.req('/?p=book&tab=saved'))
        self.assertNotIn('hình&lt;',self.other.req('/?p=book&tab=saved'))
        self.assertEqual(len(json.loads(a.req('/export'))['tools']),4)
        manage.backup(self.path/'z.zip');manage.restore(self.path/'z.zip',self.path/'restored')
        os.environ['PHYSICSTART_DATA']=str(self.path/'restored')
        call(self.b,status=403)
        a.login('student',self.pw);self.b.login('student',self.pw);self.other.login('second',self.pw)
        self.assertEqual(len(call(self.b)['items']),2)
        self.assertEqual(len(json.loads(a.req('/export'))['tools']),4)
        a.req('/settings',dict(op='delete',current=self.pw,confirm='delete',csrf=a.csrf),303)
        self.assertFalse(storage.student_path(1).exists())
        call(self.b,status=403)
        self.assertFalse(call(self.other)['items'])
    def test_controls_validation_quota(self):
        a=self.a
        self.assertIn('Công cụ học tập',a.req('/?p=help'))
        self.assertIn('tool=pad',a.req('/?p=find&s=giay+nhap'))
        call(a,op='write',changes=[self.deck,dict(self.card,body={})],status=400)
        self.assertFalse(call(a)['items'])
        call(a,op='write',changes=[dict(self.card,body=dict(self.card['body'],front=' '))],status=400)
        call(a,'graph','write',changes=[record('graph',dict(curves=[],rows=[[2,3]]*1001))],status=400)
        call(a,'pad','write',changes=[record('pad',dict(pages=[]))],status=400)
        with closing(storage.accounts()) as db:storage.change_role(db,'second','admin')
        self.other.login('second',self.pw)
        self.other.post('settings','settings',**dict(storage.DEFAULTS,pad=0,tool_kb=64))
        self.assertNotIn('data-tool="pad"',a.req('/?p=tools'))
        call(a,'pad',status=403)
        call(a,'flash','write',changes=[self.deck]+[record('card',dict(self.card['body'],front='a'*4000)) for i in range(18)],status=413)
        self.assertFalse(call(a)['items'])
        self.assertIn('Tình trạng hệ thống',self.other.req('/admin?tab=health'))
        self.assertNotIn('Đo lường',self.other.req('/admin?tab=health'))
    def test_pref_and_book_link(self):
        doc=record('pref',dict(mode='RAD',digits=8),'pref-calc')
        call(self.a,'calc','write',changes=[doc])
        self.assertEqual(call(self.b,'calc','get',ids='pref-calc')['items'][0]['body']['mode'],'RAD')
        graph=record('graph',dict(curves=[dict(expr='x²')],rows=[]))
        call(self.a,'graph','write',changes=[dict(graph,book=True)])
        self.assertIn('open='+graph['id'],self.b.req('/?p=book&tab=saved'))
        call(self.b,'graph','write',changes=[dict(graph,version=1,erase=True)])
        self.assertNotIn('open='+graph['id'],self.a.req('/?p=book&tab=saved'))
