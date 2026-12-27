import os,secrets,tempfile,unittest,json,zipfile
from contextlib import closing
from unittest.mock import patch
from urllib.parse import parse_qs,urlsplit
from test_web import Client,storage,Forms,manage,scalar
from platform57 import google,security
from storage import now

class Auth(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        env=patch.dict(os.environ,PHYSICSTART_DATA=tmp.name,PHYSICSTART_GOOGLE=tmp.name+'/none');env.start();self.addCleanup(env.stop)
        self.a=Client();self.b=Client();self.pw=secrets.token_hex(12);self.out=[]
        self.a.login('first',self.pw,True)
        with closing(storage.accounts()) as db,db:db.execute("UPDATE people SET email='test@example.org'")
        for p in (patch('mailer.config',return_value={'otp_key':secrets.token_hex(32)}),patch('mailer.deliver',side_effect=lambda cfg,to,k,code:self.out.append((k,code)) or 'OK')):
            p.start();self.addCleanup(p.stop)
    def secure(self,op,**kw):
        return self.a.req('/security',dict(op=op,csrf=self.a.csrf,**kw),303)
    def login(self):
        b=self.b
        csrf=Forms(b.req('/login')).forms[0]['csrf']
        return b.req('/login',dict(name='first',password=self.pw,csrf=csrf),303)
    def test_mfa(self):
        self.secure('policy',old=self.pw,login='new',sensitive='on')
        b=self.b
        self.assertEqual(self.login(),'/verify')
        b.req('/api/v1/profile',status=401)
        kind,code=self.out[-1];self.assertEqual(kind,'otp-login')
        csrf=b.cookies['ps_form']
        b.req('/verify',dict(csrf=csrf,code='bad'))
        self.assertEqual(scalar('SELECT tries FROM codes'),1)
        self.assertEqual(b.req('/verify',dict(csrf=csrf,code=code,trust='yes'),303),'/')
        self.assertEqual(scalar("SELECT count(*) FROM codes WHERE purpose='otp-login'"),0)
        b.req('/logout',dict(csrf=Forms(b.req()).forms[0]['csrf']),303)
        self.assertEqual(self.login(),'/')
        self.secure('forget',id='all')
        self.a.req('/export',status=403)
        self.secure('send',action='export')
        self.assertIn('invalid',self.secure('check',action='password',code=self.out[-1][1]))
        self.assertIn('ready',self.secure('check',action='export',code=self.out[-1][1]))
        self.a.req('/export');self.a.req('/export',status=403)
        self.secure('others')
        b.req('/api/v1/profile',status=401)
        with patch('mailer.config',return_value=None):
            self.assertIn('failed',self.login())
            b.req('/api/v1/profile',status=401)
    def test_google(self):
        c=self.b
        self.assertIn('Google chưa được bật',c.req('/login'))
        cfg=dict(client_id='fake',client_secret='private',redirect_uri='https://example.org'+google.CALLBACK)
        def start(client,**extra):
            csrf=client.csrf if extra else client.cookies['ps_form']
            url=client.req('/auth/google',dict(csrf=csrf,**extra),303)
            self.assertNotIn('private',url)
            q=parse_qs(urlsplit(url).query);self.assertEqual(q['scope'],['openid email profile'])
            return google.CALLBACK+'?code=fake&state='+q['state'][0]
        who=dict(sub='one',email='test@example.org')
        with patch.object(google,'config',return_value=cfg),patch.object(google,'exchange',return_value=who):
            c.req(google.CALLBACK+'?state=bad',status=403)
            uri=start(c);c.req(uri,status=409);c.req(uri,status=403)
            self.a.req(start(self.a,old=self.pw),status=303)
            self.assertEqual(c.req(start(c),status=303),'/')
            self.secure('unlink',old=self.pw)
            d=Client();d.req('/login')
            who.update(sub='two',email='new@example.org')
            join=d.req(start(d),status=303);self.assertIn('join',join)
            d.req(join,dict(csrf=d.cookies['ps_form'],display='Bạn',name='newone',grade='11',password=self.pw,again=self.pw),303)
            self.assertIn('Bạn',d.req())
            self.a.req(start(self.a,old=self.pw),status=409)
    def test_integrity(self):
        backup=storage.data_dir()/'test.zip'
        secret=scalar("SELECT v FROM config WHERE k='secret'")
        manage.backup(backup)
        with zipfile.ZipFile(backup) as z:
            data=z.read('accounts.sqlite3')
            self.assertNotIn(secret.encode(),data);self.assertNotIn(self.a.csrf.encode(),data)
        self.assertEqual(manage.verify(backup)['format'],57)
        with zipfile.ZipFile(backup,'a') as z:
            meta=json.loads(z.comment);meta['digest']='bad';z.comment=json.dumps(meta).encode()
        with self.assertRaises(ValueError):manage.verify(backup)
        self.assertEqual(scalar("SELECT v FROM config WHERE k='secret'"),secret)
    def test_oidc_claims(self):
        try:
            import jwt
            from cryptography.hazmat.primitives.asymmetric import rsa
        except ImportError:self.skipTest('Không có thư viện tùy chọn của Google')
        from types import SimpleNamespace
        private=rsa.generate_private_key(public_exponent=65537,key_size=2048)
        provider=SimpleNamespace(get_signing_key_from_jwt=lambda token:SimpleNamespace(key=private.public_key()))
        base=dict(sub='id',aud='webclient',nonce='once',iss='https://accounts.google.com',iat=now(),exp=now()+300,email='valid@example.org',email_verified=True)
        def check(**updates):
            t=jwt.encode({**base,**updates},private,algorithm='RS256')
            return google.validate(t,'webclient','once')
        with patch.object(google,'keys',return_value=provider):
            self.assertEqual(check()['sub'],'id')
            for updates in [dict(nonce='bad'),dict(iss='bad'),dict(aud='bad'),dict(exp=now()-2),dict(email_verified=False),dict(azp='bad')]:
                with self.assertRaises((ValueError,jwt.InvalidTokenError)):check(**updates)

    def test_new_device_expiry(self):
        self.secure('policy',old=self.pw,login='always')
        self.assertEqual(self.login(),'/verify')
        pre=self.b.cookies['ps_form']
        payload=dict(csrf=pre,code=self.out[-1][1])
        self.assertIn('failed',self.b.req('/verify',dict(csrf=pre,op='resend'),303))
        with closing(storage.accounts()) as db,db:db.execute('UPDATE codes SET expires=1')
        self.assertIn('hết hạn',self.b.req('/verify',payload))
        self.b.req('/api/v1/profile',status=401)
