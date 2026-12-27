"""Optional confidential Web client. Fixed endpoints, no student token persistence."""
import os,base64,hashlib,json,re,secrets,hmac,sqlite3
from pathlib import Path
from urllib.request import Request,build_opener
from urllib.parse import urlencode
from html import escape as h
from functools import lru_cache
from access import Problem,hash_token,authenticate,limit_attempts
from storage import now
from drawings import document
from lessons import hidden
import account,mailer
from . import security
CALLBACK='/auth/google/callback'
AUTHORIZE='https://accounts.google.com/o/oauth2/v2/auth'
JWKS='https://www.googleapis.com/oauth2/v3/certs'
TOKEN='https://oauth2.googleapis.com/token'

def config():
    try:
        path=Path(os.getenv('PHYSICSTART_GOOGLE','~/.physicstart/google-web.json')).expanduser().resolve()
        if path.is_relative_to(Path(__file__).resolve().parents[1]) or not path.is_file():return
        c=json.loads(path.read_text())['web']
        urls=[x for x in c['redirect_uris'] if re.fullmatch(r'https://[a-z0-9.-]+'+CALLBACK,x)]
        if len(urls)!=1 or not c['client_secret'] or not c['client_id'].endswith('.apps.googleusercontent.com'):return
        import jwt,cryptography
        if not hasattr(jwt,'PyJWKClient'):return
        return dict(client_id=c['client_id'],client_secret=c['client_secret'],redirect_uri=urls[0])
    except (ImportError,ValueError,OSError,KeyError,AttributeError,TypeError):return

def button(csrf):
    if not config():return '<small>Đăng nhập bằng Google chưa được bật.</small>'
    return f'<form action="/auth/google" method="post">{hidden(csrf=csrf)}<button class="btn">Đăng nhập bằng Google</button></form>'
@lru_cache(maxsize=1)
def keys():
    import jwt
    return jwt.PyJWKClient(JWKS,timeout=6)
def validate(token,audience,nonce):
    import jwt
    key=keys().get_signing_key_from_jwt(token).key
    claims=jwt.decode(token,key,algorithms=['RS256'],audience=audience,
        issuer=['accounts.google.com','https://accounts.google.com'],
        options={'require':['sub','email','exp','iat','iss','aud','nonce'],'strict_aud':True})
    if (not hmac.compare_digest(claims['nonce'],nonce) or claims.get('azp',audience)!=audience
        or not 1<=len(claims['sub'])<=255 or claims.get('email_verified') is not True
        or not mailer.valid(claims['email'].lower())):raise ValueError('Identity')
    email=claims['email'].lower()
    return {'email':email,'sub':claims['sub'],'authoritative':email.endswith('@gmail.com') or bool(claims.get('hd'))}
def exchange(c,code,body):
    form=urlencode(dict(**c,grant_type='authorization_code',code=code,code_verifier=body['verifier'])).encode()
    with build_opener(mailer.NoRedirect()).open(Request(TOKEN,data=form),timeout=7) as response:
        token=json.loads(response.read(65536))['id_token']
    return validate(token,c['client_id'],body['nonce'])
def route(db,path,u,env,headers,value,f,q):
    c=config()
    if not c:raise Problem('Google Sign-In chưa bật. Hãy dùng tên đăng nhập và mật khẩu.',503)
    csrf=u['csrf'] if u else value('ps_form')
    if not csrf:raise Problem('Hãy mở lại trang đăng nhập.',403)
    uid=u['id'] if u else None
    db.execute('DELETE FROM challenge WHERE expires<=?',(now(),))
    if path=='/auth/google':
        if not limit_attempts(db,'oidc:'+env.get('REMOTE_ADDR',''),40):
            db.commit();raise Problem('Thử lại sau 5 phút.',429)
        if u:
            account.verify_password(db,u,f.get('old',''))
            security.gate(db,u,'google')
        state=secrets.token_urlsafe(32);nonce=secrets.token_urlsafe(32);verifier=secrets.token_urlsafe(48)
        proof=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('=')
        db.execute("INSERT INTO challenge VALUES(?,?,'oidc',?,?,?)",(hash_token(state),uid,hash_token(csrf),json.dumps(dict(nonce=nonce,verifier=verifier)),now()+600))
        url=AUTHORIZE+'?'+urlencode(dict(client_id=c['client_id'],redirect_uri=c['redirect_uri'],response_type='code',scope='openid email profile',state=state,nonce=nonce,code_challenge=proof,code_challenge_method='S256',prompt='select_account'))
        headers.append(('Location',url))
        return 303,''
    if path==CALLBACK:
        key=hash_token(q.get('state',''))
        row=db.execute("SELECT * FROM challenge WHERE id=? AND binding=? AND kind='oidc' AND uid IS ?",(key,hash_token(csrf),uid)).fetchone()
        if not row:raise Problem('Phiên Google không đúng hoặc đã hết hạn.',403)
        db.execute('DELETE FROM challenge WHERE id=?',(key,))
        db.commit()
        if not q.get('code') or 'error' in q:raise Problem('Đăng nhập Google đã hủy.')
        try:who=exchange(c,q['code'],json.loads(row['body']))
        except Exception:raise Problem('Không xác minh được Google. Kiểm tra cấu hình hoặc thử đăng nhập bằng mật khẩu.',403) from None
        db.execute('BEGIN IMMEDIATE')
        from storage import settings
        env['ps.cfg']=settings(db)
        old=db.execute('SELECT uid FROM identities WHERE subject=?',(who['sub'],)).fetchone()
        if u:
            if not db.execute('SELECT 1 FROM sessions WHERE user_id=? AND csrf=? AND expires>?',(uid,csrf,now())).fetchone():raise Problem('Phiên không hợp lệ.',403)
            if old or not db.execute('UPDATE identities SET subject=?,google_email=? WHERE uid=? AND subject IS NULL',(who['sub'],who['email'],uid)).rowcount:
                raise Problem('Liên kết đã tồn tại. Hãy kiểm tra lại.',409)
            security.event(db,uid,'Liên kết Google',alert=True)
            return '/settings?secure=saved#security57'
        if old:return security.begin(db,old[0],env,headers,value)
        if db.execute('SELECT 1 FROM people WHERE email=?',(who['email'],)).fetchone():
            raise Problem('Hãy đăng nhập bằng mật khẩu rồi liên kết từ Cài đặt. Không tự động ghép theo email.',409)
        db.execute("INSERT OR REPLACE INTO challenge VALUES(?,NULL,'join',?,?,?)",(hash_token('join'+csrf),hash_token(csrf),json.dumps(who),now()+600))
        return '/auth/google/join'
    row=db.execute("SELECT body FROM challenge WHERE id=? AND kind='join'",(hash_token('join'+csrf),)).fetchone()
    if u or not row:raise Problem('Mở lại Đăng nhập bằng Google.',403)
    who=json.loads(row[0])
    if env['ps.cfg']['maintenance']:raise Problem('Tạm ngừng đăng ký.',503)
    if not f:
        return document('Tạo tài khoản',f'''<main class="auth"><section class="paper signin"><h1>Hoàn tất đăng ký</h1>
        <p>Google đã xác minh {h(who['email'])}. Đặt mật khẩu để dùng được cả khi Google tạm ngừng.</p>
        <form method="post" action="/auth/google/join">{hidden(csrf=csrf)}
        <label>Tên hiển thị<input name="display" required maxlength="48"></label>
        <label>Tên đăng nhập<input name="name" required pattern="[A-Za-z0-9_]{{3,32}}"></label>
        <label>Lớp<select name="grade"><option>10</option><option>11</option><option>12</option></select></label>
        <label>Mật khẩu<input type="password" name="password" minlength="10" maxlength="128" required autocomplete="new-password"></label>
        <label>Nhập lại<input type="password" name="again" required autocomplete="new-password"></label>
        <button class="btn">Tạo tài khoản</button></form></section></main>''','account','light')
    if f['grade'] not in ('10','11','12') or not f['display'].strip() or f['password']!=f['again']:raise Problem('Kiểm tra thông tin đăng ký.')
    try:
        uid=authenticate(db,'/register',f)
        db.execute('UPDATE people SET grade=?,display=?,email=? WHERE uid=?',(int(f['grade']),f['display'].strip()[:48],who['email'] if who.get('authoritative') else None,uid))
        db.execute('UPDATE identities SET subject=?,google_email=? WHERE uid=?',(who['sub'],who['email'],uid))
    except (sqlite3.IntegrityError,ValueError):raise Problem('Tên, email hoặc liên kết không hợp lệ hoặc đã dùng.',409) from None
    db.execute('DELETE FROM challenge WHERE id=?',(hash_token('join'+csrf),))
    security.event(db,uid,'Đăng ký qua Google')
    return security.begin(db,uid,env,headers,value)
