"""Isolated v5 acceptance tests. No credentials and no network access."""
import unittest,os,json,tempfile,re,secrets,concurrent.futures as cf
from unittest.mock import patch
from contextlib import closing
from urllib.parse import urlencode
from test_web import Client,Forms,storage
from test_study import T,read_notes
import mailer,journal
from access import hash_token
from storage import now

def api(c,op,status=200,**f):
    return json.loads(c.req('/api',dict(op=op,csrf=c.csrf,**f),status))
def sql(query,*args):
    with closing(storage.accounts()) as db,db:return db.execute(query,args).fetchall()
def value(query,*args):return sql(query,*args)[0][0]
class Suite(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        p=patch.dict(os.environ,PHYSICSTART_DATA=tmp.name,PHYSICSTART_MAIL=tmp.name+'/absent')
        p.start();self.addCleanup(p.stop)
        self.pw=secrets.token_urlsafe(15)
        self.c=Client();self.c.login('learner',self.pw,True)
    def dummy(self):
        self.mail=[]
        def transport(cfg,to,k,code):
            self.mail.append((to,k,code));return 'OK'
        for p in (patch('mailer.config',return_value={'otp_key':secrets.token_hex(32)}),patch('mailer.deliver',side_effect=transport)):
            p.start();self.addCleanup(p.stop)
    def link(self,c,email):
        return c.req('/email',dict(csrf=c.csrf,op='link',email=email,old=self.pw),303)
    def verify(self,c,code):
        return c.req('/email',dict(csrf=c.csrf,op='verify',code=code),303)
    def test_signup_link_change_and_security(self):
        c=self.c;self.dummy()
        email='first@example.org'
        d=Client();csrf=Forms(d.req('/register')).forms[0]['csrf']
        fields=dict(csrf=csrf,name='second',email=email,password=self.pw)
        d.req('/register',dict(fields,again='different'),400)
        self.assertIn('sent',d.req('/register',dict(fields,again=self.pw),303))
        d.csrf=Forms(d.req('/settings')).forms[0]['csrf']
        code=self.mail[-1][2];self.assertRegex(code,r'^[0-9]{6}$')
        self.assertIsNone(value('SELECT email FROM people WHERE uid=2'))
        self.assertNotEqual(value('SELECT digest FROM codes'),code)
        self.assertIn('invalid',self.verify(c,code))
        self.assertIn('linked',self.verify(d,code))
        self.assertIn('invalid',self.verify(d,code))
        self.assertIn('failed',self.link(c,email.upper()))
        self.assertNotIn(email,d.req('/settings'))
        self.link(d,'new@example.org')
        self.assertEqual(value('SELECT email FROM people WHERE uid=2'),email)
        self.verify(d,self.mail[-1][2])
        self.assertEqual(self.mail[-1],(email,'address',''))
        d.req('/settings',dict(op='delete',current=self.pw,confirm='delete',csrf=d.csrf),303)
        self.assertEqual(self.mail[-1][1],'deleted')
    def test_otp_lifetime_attempts_resend(self):
        c=self.c;self.dummy();email='student@example.org'
        self.link(c,email);first=self.mail[-1][2]
        self.assertIn('failed',self.link(c,email))
        self.assertEqual(len(self.mail),1)
        sql('UPDATE codes SET sent=sent-61')
        self.link(c,email);second=self.mail[-1][2]
        if first!=second:self.assertIn('invalid',self.verify(c,first))
        for _ in range(5):self.verify(c,'000000' if second!='000000' else '000001')
        self.assertEqual(value('SELECT tries FROM codes'),5)
        self.assertIn('invalid',self.verify(c,second))
        sql('UPDATE codes SET sent=sent-61')
        self.link(c,email);sql('UPDATE codes SET expires=0')
        self.assertIn('invalid',self.verify(c,self.mail[-1][2]))
        self.assertIsNone(value('SELECT email FROM people'))
    def test_recovery_and_revocation(self):
        c=self.c;second=Client();second.login('learner',self.pw)
        self.dummy();email='account@example.org'
        self.link(c,email);self.verify(c,self.mail[-1][2])
        g=Client();csrf=Forms(g.req('/forgot')).forms[0]['csrf']
        def submit(op,status=200,**kw):return g.req('/forgot',dict(op=op,csrf=csrf,**kw),status)
        pw=secrets.token_urlsafe(12)
        submit('finish',password=pw,again=pw)
        self.assertEqual(value('SELECT count(*) FROM sessions'),2)
        with patch('recovery.time.sleep'):
            self.assertEqual(submit('request',email='nobody@example.org'),submit('request',email=email))
        code=self.mail[-1][2]
        foreign=Client();pre=Forms(foreign.req('/forgot')).forms[0]['csrf']
        self.assertNotIn('Mật khẩu mới',foreign.req('/forgot',dict(op='verify',csrf=pre,code=code)))
        self.assertIn('Mật khẩu mới',submit('verify',code=code))
        self.assertNotIn('Mật khẩu mới',submit('verify',code=code))
        self.assertEqual(submit('finish',303,password=pw,again=pw),'/login')
        self.assertEqual(value('SELECT count(*) FROM codes'),0)
        self.assertEqual(self.mail[-1][1],'changed')
        for client in [c,second]:self.assertEqual(client.req(status=303),'/login')
        g.login('learner',pw)
    def test_personal_data_and_overlap(self):
        c=self.c
        api(c,'profile',display='<img src=x>',grade=11);api(c,'goals',day=15,week=90,books=2)
        self.assertIn('Lý thuyết lớp 11',c.req('/?p=theory'))
        self.assertIn('&lt;img src=x&gt;',c.req('/?p=profile'))
        c.req('/?p=theory&b=8')
        api(c,'tick',seconds=40,num=8,grade=10,percent=73,quote='vận tốc')
        api(c,'tick',seconds=40,num=8,grade=10,percent=100)
        self.assertLessEqual(value('SELECT sum(seconds) FROM study'),41)
        self.assertEqual(value('SELECT sum(finished) FROM study'),1)
        self.assertIn('100%',c.req('/'))
        doc=json.loads(c.req('/export'))
        self.assertEqual(doc['track'][0]['percent'],100)
        for field in ('digest','session','csrf','token','otp','salt','memo'):
            self.assertNotIn(field,json.dumps(doc))
        key=value('SELECT public FROM devices')
        d=Client();d.login('private',self.pw,True)
        api(d,'revoke',id=key);c.req()
        self.assertTrue(api(c,'revoke',id='all')['logout'])
        self.assertEqual(c.req(status=303),'/login')
        d.req()
    def test_notes_bookmarks_and_search(self):
        c=self.c;url='/?p=theory&b=8'
        start=read_notes(c.req(url))
        saved=json.loads(c.req('/notes',dict(csrf=c.csrf,op='save',grade=10,num=8,quote='Chuyển động',start=0,revision=start['revision'],color='pink',note='testprivate')))['items'][0]
        api(c,'free',note='quyển riêng')
        api(c,'folder',name='Ôn tập')
        api(c,'bulk',ids='1,2',action='move',folder=1)
        self.assertIn('quyển riêng',c.req('/?p=book&folder=1'))
        api(c,'bulk',ids='1,2',action='pin')
        api(c,'bulk',ids='1,2',action='trash')
        self.assertFalse(read_notes(c.req(url))['items'])
        api(c,'bulk',ids='1,2',action='restore')
        v=read_notes(c.req(url))['items'][0]['version']
        api(c,'edit',id=1,version=v,color='blue',note='testprivate')
        self.assertEqual(read_notes(c.req(url))['items'][0]['color'],'blue')
        api(c,'edit',409,id=1,version=v,note='stale')
        for key in ['map','formula/10/0/0','lesson/10/8/0','clip/10/8/0']:
            for expected in [True,False,True]:self.assertEqual(api(c,'star',source=key,quote='Chuyển động')['saved'],expected)
        self.assertIn('Sơ đồ tư duy',c.req('/?p=book&tab=saved'))
        self.assertIn('testprivate',c.req('/?p=book&chapter=10-1&color=blue&num=8&print=1'))
        self.assertIn('#note-1',c.req('/?p=find&s=testprivate'))
        d=Client();d.login('second',self.pw,True)
        self.assertNotIn('#note-1',d.req('/?p=find&s=testprivate'))
        self.assertEqual(json.loads(d.req('/export'))['margin'],[])
        self.assertIn('<mark>',c.req('/?p=find&s=VAN+TOC'))
        self.assertIn('kết quả',c.req('/?p=find&s=chuyen+dogn'))
        api(c,'clear',target='queries')
        self.assertFalse(json.loads(c.req('/export'))['queries'])
    def test_tutor_feedback_admin(self):
        c=self.c;doc=c.req('/?p=tutor')
        self.assertNotIn('Vật lí 10</span>',doc)
        self.assertNotIn('data-text=',doc)
        result=c.chat('Sai số là gì?')
        mid=re.search('data-mid="(.*?)"',result['html'])[1]
        api(c,'thread',action='rename',title='Số đo',id=result['thread'])
        api(c,'react',mid=mid,value=1)
        api(c,'react',mid=mid,value='star')
        api(c,'star',source='answer/'+mid)
        c.req('/',dict(csrf=c.csrf,p='new'),303);c.chat('Xin chào')
        api(c,'thread',action='switch',id=1)
        self.assertIn('Số đo',c.req('/?p=tutor&fav=1'))
        self.assertIn('Newton trả lời:',c.req('/?p=feedback&reply='+mid))
        msg=dict(kind='Khác',title='Bản thử',body='Kiểm tra',grade=10,b=8,**{'from':'theory','token':'sensitive'})
        code=api(c,'ticket',**msg)['goto'].split('#')[1]
        for i in range(3):api(c,'ticket',**msg)
        api(c,'ticket',429,**msg)
        admin=Client();admin.login('manager',self.pw,True)
        self.assertNotIn(code,admin.req('/?p=feedback'))
        api(admin,'react',404,mid=mid,value=-1)
        with closing(storage.accounts()) as db:storage.change_role(db,'manager','admin')
        admin.login('manager',self.pw)
        self.assertNotIn('sensitive',admin.req('/admin?tab=support'))
        admin.post('reply','support',code=code,answer='Đã xem',memo='kín',state=1)
        result=c.req('/?p=feedback')
        self.assertIn('Đã xem',result);self.assertNotIn('kín',result)
        self.assertNotIn('kín',c.req('/export'))
        self.assertIn('Hữu ích',admin.req('/admin?tab=analytics&download=1'))
        self.assertNotIn('Sai số là gì?',admin.req('/admin?tab=analytics'))
        api(c,'thread',action='remove',id=1)
        self.assertNotIn('Số đo',c.req('/?p=tutor'))
        c.req('/settings',dict(op='delete',csrf=c.csrf,current=self.pw,confirm='delete'),303)
        for table in ['people','study','tickets','codes','drafts']:
            self.assertEqual(value('SELECT count(*) FROM '+table+' WHERE uid=1'),0)
    def test_autosave_and_versions(self):
        c=self.c
        c.post('autosave','theory',403,**T)
        with closing(storage.accounts()) as db:storage.change_role(db,'learner','admin')
        c.login('learner',self.pw)
        t=dict(T,grade=10,edit=8,num=8,ch=1,title='Bài thử')
        c.post('autosave','theory',200,**t)
        path='/admin?tab=theory&grade=10&edit=8'
        self.assertIn('Bài thử',c.req(path+'&restore=0'))
        c.post('publish','theory',**t)
        self.assertIn('Chuyển động biến đổi',c.req(path+'&restore=1'))
        self.assertIn('Bài thử',c.req('/?p=theory&b=8'))
        c.post('faq','helpdesk',id=0,question='Kiểm tra',answer='Hoàn tất')
        self.assertIn('Hoàn tất',c.req('/?p=help'))
    def test_concurrent_and_offline(self):
        c=self.c
        d=Client();d.login('another',self.pw,True)
        api(c,'profile',display='do-not-cache',grade=10)
        html=c.req('/edition?grade=10&b=8')
        for secret in [c.csrf,'do-not-cache','margins','chat','<form']:self.assertNotIn(secret,html)
        for path in ('/bulb192.png','/bulb512.png','/app.webmanifest','/sw.js','/offline.html'):c.req(path,binary=True)
        def parallel(i):
            client=Client();client.csrf,client.cookies=(c.csrf,c.cookies.copy()) if i%2 else (d.csrf,d.cookies.copy())
            api(client,'free',note='note'+str(i))
            client.req('/?p=theory&b=8')
            api(client,'tick',seconds=30)
        with cf.ThreadPoolExecutor(max_workers=6) as pool:list(pool.map(parallel,range(18)))
        for client in (c,d):
            self.assertEqual(len(json.loads(client.req('/export'))['margin']),9)
        self.assertEqual(value('PRAGMA integrity_check'),'ok')
    def test_mail_transport_without_network(self):
        import base64,email
        from urllib.error import HTTPError
        sender='sender@example.org'
        cfg=dict(client_id='fixture',client_secret=secrets.token_hex(),refresh_token=secrets.token_hex(),sender=sender)
        mailer._cache.clear()
        token=dict(access_token=secrets.token_hex(),expires_in=3600)
        with patch('mailer.request',side_effect=[token,{},{}]) as call:
            for _ in range(2):self.assertEqual(mailer.deliver(cfg,sender,'test'),'OK')
            self.assertEqual(call.call_count,3)
            self.assertEqual(call.call_args_list[0].args[0],mailer.TOKEN)
            self.assertEqual(call.call_args.args[0],mailer.SEND)
            msg=email.message_from_bytes(base64.urlsafe_b64decode(call.call_args.args[1]['raw']))
            self.assertEqual([p.get_content_type() for p in msg.get_payload()],['text/plain','text/html'])
        error=lambda n:HTTPError(mailer.SEND,n,'fixture',{},None)
        with patch('mailer.request',side_effect=[error(401),token,{},error(429),TimeoutError()]):
            self.assertEqual(mailer.deliver(cfg,sender,'test'),'OK')
            self.assertEqual(mailer.deliver(cfg,sender,'test'),'Vượt hạn mức')
            self.assertIn('kết nối',mailer.deliver(cfg,sender,'test'))
        mailer._cache.clear()
    def test_remote_revoke_and_password_notice(self):
        c=self.c;d=Client();d.login('learner',self.pw)
        key=value('SELECT public FROM devices WHERE session=?',hash_token(d.cookies['ps_session']))
        api(c,'revoke',id=key)
        self.assertEqual(d.req(status=303),'/login')
        self.dummy();self.link(c,'person@example.org');self.verify(c,self.mail[-1][2])
        pw=secrets.token_urlsafe(15)
        c.req('/password',dict(csrf=c.csrf,old=self.pw,password=pw,again=pw),303)
        self.assertEqual(self.mail[-1][1],'changed')
        self.assertEqual(value('SELECT count(*) FROM sessions'),0)
        self.assertEqual(c.req(status=303),'/login')
    def test_constraints(self):
        c=self.c
        c.req('/api',dict(op='free',csrf='wrong',note='x'),403)
        c.req('/api',status=405)
        c.req('/admin?tab=analytics&download=1',status=403)
        c.req('/not-here',status=404)
        self.assertIn('Chưa bật',Client().req('/forgot'))
        self.assertIn('câu hỏi',Client().req('/?p=help'))
        api(c,'tour',grade=12);self.assertEqual(value('SELECT tour FROM people'),1)
        c.req('/settings',dict(op='theme',theme='auto',csrf=c.csrf),303)
        self.assertEqual(json.loads(c.req('/export'))['theme'],'auto')
        api(c,'colors',yellow='Cần nhớ',blue='Công thức',green='Hiểu',pink='Hỏi',violet='Đọc lại')
        self.assertIn('Cần nhớ',c.req('/settings'))
        with patch('webapp.run',side_effect=RuntimeError('private-secret')):
            self.assertNotIn('private-secret',c.req(status=500))
        with patch('webapp.run',side_effect=OSError('private-secret')):
            self.assertNotIn('private-secret',c.req(status=503))
