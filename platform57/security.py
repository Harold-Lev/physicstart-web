"""Verification before issuing a session, or a short-lived single-purpose grant."""
import secrets
from html import escape as h
import recovery,mailer,account
from storage import now,activity
from access import Problem,hash_token,limit_attempts
from lessons import hidden
from drawings import document,brand

ACTIONS={'password':'Đổi mật khẩu','email':'Thay email','delete':'Xóa tài khoản','policy':'Đổi bảo mật','google':'Liên kết hoặc gỡ Google','export':'Xuất dữ liệu','backup':'Sao lưu quản trị'}
mailer.TITLES.update({'otp-'+k:'Xác nhận · '+v for k,v in ACTIONS.items()})
mailer.TITLES.update({'otp-login':'Xác nhận đăng nhập','alert57':'Cài đặt bảo mật vừa thay đổi'})
WEEK=7*86400
def cookie(name,token,seconds):
    return ('Set-Cookie',f'{name}={token}; Path=/; Max-Age={seconds}; Secure; HttpOnly; SameSite=Lax')
def agent(env):
    ua=env.get('HTTP_USER_AGENT','')
    return ' · '.join(next((x for x in names if x in ua),fallback) for names,fallback in
      [(['iPad','Mobile','Tablet'],'Máy tính/khác'),(['Android','iPhone','iPad','Windows','Macintosh','Linux'],'HĐH khác'),(['Edg','Firefox','Chrome','Safari'],'Trình duyệt')])
def event(db,uid,action,env=None,alert=False):
    if not uid:return
    if not db.execute("SELECT 1 FROM identities WHERE uid=?",(uid,)).fetchone():return
    db.execute('INSERT INTO events(uid,stamp,action,agent) VALUES(?,?,?,?)',(uid,now(),action,agent(env) if env else ''))
    db.execute('DELETE FROM events WHERE uid=? AND (stamp<? OR id IN (SELECT id FROM events WHERE uid=? ORDER BY id DESC LIMIT -1 OFFSET 80))',(uid,now()-90*86400,uid))
    if alert and db.execute('SELECT alerts FROM identities WHERE uid=?',(uid,)).fetchone()[0]:
        mailer.send(db,recovery.address(db,uid),'alert57')
def seen(db,token):
    r=db.execute('SELECT public,seen FROM devices LEFT JOIN presence USING(public) WHERE session=?',(token,)).fetchone()
    if r and (not r[1] or r[1]<now()-300):
        db.execute('INSERT INTO presence(public,seen) VALUES(?,?) ON CONFLICT(public) DO UPDATE SET seen=excluded.seen',(r[0],now()))
def policy(db,uid):
    return set(db.execute('SELECT otp FROM identities WHERE uid=?',(uid,)).fetchone()[0].split())
def require(db,uid,action):
    modes=policy(db,uid)
    return bool(modes and (action=='policy' or action in modes or 'sensitive' in modes))
def gate(db,u,action):
    if not require(db,u['id'],action):return
    key=hash_token(u['csrf']+'-'+action)
    if not db.execute("DELETE FROM challenge WHERE id=? AND uid=? AND kind='grant' AND expires>?",(key,u['id'],now())).rowcount:
        raise Problem('Cần xác minh trước. Vào Cài đặt → Bảo mật → Xác nhận thao tác, chọn “'+ACTIONS[action]+'”, nhập OTP rồi thử lại.',403)
def issue_session(db,uid,env,headers,value,trust=None,signup=None):
    info=db.execute('SELECT role,force_change FROM users WHERE id=? AND locked=0',(uid,)).fetchone()
    if not info:raise Problem('Tài khoản không khả dụng.',403)
    if env['ps.cfg']['maintenance'] and info[0]!='admin':raise Problem('Web đang bảo trì. Em quay lại sau nhé.',503)
    token=secrets.token_hex(32);sid=hash_token(token);csrf=secrets.token_hex(24);t=now()
    db.execute('DELETE FROM sessions WHERE hash=?',(hash_token(value('ps_session')),))
    db.execute('DELETE FROM sessions WHERE hash IN (SELECT hash FROM sessions WHERE expires<=? LIMIT 64)',(t,))
    db.execute('INSERT INTO sessions VALUES(?,?,?,?)',(sid,uid,csrf,t+WEEK))
    key=secrets.token_hex(16)
    db.execute('INSERT INTO devices VALUES(?,?,?,?)',(sid,key,t,agent(env)))
    db.execute('INSERT INTO presence(public,seen,trust) VALUES(?,?,?)',(key,t,trust))
    db.execute('DELETE FROM codes WHERE expires<=?',(t,))
    activity(db,uid);event(db,uid,'Đăng nhập thành công',env)
    headers.extend([cookie('ps_session',token,WEEK),cookie('ps_form','',0),cookie('ps_pending','',0)])
    if signup and mailer.config():
        ok=recovery.issue(db,uid,'link',signup.strip().lower(),csrf,env.get('REMOTE_ADDR',''))
        return '/settings?email='+('sent' if ok else 'failed')+'#email'
    return '/password' if info[1] else '/'
def send_otp(db,uid,kind,binding,ip):
    # A consumed one-use code must not erase the resend interval.
    cooldown=hash_token('resend:'+str(uid)+':'+kind)
    db.execute('DELETE FROM challenge WHERE expires<=?',(now(),))
    if db.execute('SELECT 1 FROM challenge WHERE id=?',(cooldown,)).fetchone():return False
    db.execute("INSERT INTO challenge VALUES(?,?,'cooldown','','',?)",(cooldown,uid,now()+60))
    return recovery.issue(db,uid,kind,recovery.address(db,uid),binding,ip)

def begin(db,uid,env,headers,value,signup=None):
    db.execute('DELETE FROM challenge WHERE expires<=?',(now(),))
    db.execute('DELETE FROM trusted WHERE expires<=?',(now(),))
    modes=policy(db,uid)
    trusted=db.execute('SELECT id FROM trusted WHERE uid=? AND digest=? AND expires>?',(uid,hash_token(value('ps_trust')),now())).fetchone()
    if 'always' in modes or 'new' in modes and not trusted:
        key=secrets.token_hex(28);pre=secrets.token_hex(24)
        db.execute("INSERT INTO challenge VALUES(?,?,'login',?,'',?)",(hash_token(key),uid,hash_token(pre),now()+600))
        headers.extend([cookie('ps_pending',key,600),cookie('ps_form',pre,600)])
        ok=send_otp(db,uid,'otp-login',key,env.get('REMOTE_ADDR',''))
        return '/verify' if ok else '/verify?failed=1'
    return issue_session(db,uid,env,headers,value,trusted[0] if trusted else None,signup)

def verify(db,f,query,env,headers,value):
    key=value('ps_pending');pre=value('ps_form')
    row=db.execute("SELECT uid FROM challenge WHERE id=? AND binding=? AND kind='login' AND expires>?",(hash_token(key),hash_token(pre),now())).fetchone()
    if not row:return '/login'
    uid=row[0];message='Chưa gửi được. Chờ 60 giây để gửi lại hoặc liên hệ quản trị.' if query.get('failed') else ''
    if f:
        if f.get('op')=='resend':
            ok=send_otp(db,uid,'otp-login',key,env.get('REMOTE_ADDR',''))
            return '/verify' if ok else '/verify?failed=1'
        if recovery.take(db,'otp-login',key,f.get('code',''),uid):
            db.execute('DELETE FROM challenge WHERE id=?',(hash_token(key),))
            trust=None
            if 'new' in policy(db,uid) and f.get('trust')=='yes':
                trust=secrets.token_hex(12);token=secrets.token_hex(32)
                db.execute('INSERT INTO trusted VALUES(?,?,?,?,?)',(trust,uid,hash_token(token),agent(env),now()+30*86400))
                headers.append(cookie('ps_trust',token,30*86400))
            return issue_session(db,uid,env,headers,value,trust)
        event(db,uid,'Xác minh đăng nhập thất bại',env)
        message=recovery.bad
    trust='<label><input type="checkbox" name="trust" value="yes"> Tin cậy máy riêng 30 ngày</label>' if 'new' in policy(db,uid) else ''
    return document('Xác minh',f'''<main class="auth"><section class="paper signin">{brand()}<h1>Xác minh đăng nhập</h1>
    <p role="status">{message}</p><p>Mã gửi qua email có hiệu lực 5 phút, tối đa 5 lần thử.</p>
    <form action="/verify" method="post">{hidden(csrf=pre)}{recovery.entry}{trust}<button class="btn red">Xác nhận</button></form>
    <form action="/verify" method="post">{hidden(csrf=pre,op='resend')}<button>Gửi lại sau 60 giây</button></form>
    <a href="/login">Quay lại</a></section></main>''','account','light')
def change(db,u,f,ip):
    uid=u['id'];op=f['op'];to='/settings?secure='
    if op in ('send','check'):
        action=f['action']
        if action not in ACTIONS or not require(db,uid,action):raise Problem('Thao tác không cần xác nhận.')
        kind='otp-'+action;binding=u['csrf']
        if op=='send':
            ok=send_otp(db,uid,kind,binding,ip)
            return to+('sent' if ok else 'failed')+'&action='+action+'#security57'
        if not recovery.take(db,kind,binding,f.get('code',''),uid):
            return to+'invalid&action='+action+'#security57'
        db.execute("INSERT OR REPLACE INTO challenge VALUES(?,?,'grant',?,'',?)",(hash_token(binding+'-'+action),uid,action,now()+300))
        return to+'ready&action='+action+'#security57'
    if op=='policy':
        account.verify_password(db,u,f.get('old',''))
        gate(db,u,'policy')
        login=f.get('login','')
        if login not in ('','new','always'):raise Problem('Chế độ không hợp lệ.')
        modes=' '.join(filter(None,[login,*[k for k in ('sensitive','email','delete') if f.get(k)]]))
        alerts=int(bool(f.get('alerts')))
        if (modes or alerts) and not (recovery.address(db,uid) and mailer.config()):
            raise Problem('Cần liên kết email đã xác minh và dịch vụ gửi thư.')
        db.execute('UPDATE identities SET otp=?,alerts=? WHERE uid=?',(modes,alerts,uid))
        for t in ('challenge','trusted','codes'):db.execute('DELETE FROM '+t+' WHERE uid=?',(uid,))
        event(db,uid,'Xác thực bổ sung · '+('bật hoặc cập nhật' if modes else 'tắt'),alert=True)
    elif op=='rename':
        db.execute("""INSERT INTO presence(public,seen,label) SELECT public,stamp,? FROM devices JOIN sessions ON hash=session
         WHERE public=? AND user_id=? ON CONFLICT(public) DO UPDATE SET label=excluded.label""",(f['label'].strip()[:46],f['id'],uid))
    elif op=='forget':
        db.execute('DELETE FROM trusted WHERE uid=? AND (id=? OR ?=?)',(uid,f['id'],f['id'],'all'))
        event(db,uid,'Thu hồi tin cậy')
    elif op=='others':
        db.execute('DELETE FROM sessions WHERE user_id=? AND csrf!=?',(uid,u['csrf']))
        event(db,uid,'Thu hồi các phiên khác')
    elif op=='unlink':
        account.verify_password(db,u,f.get('old',''))
        gate(db,u,'google')
        db.execute('UPDATE identities SET subject=NULL,google_email=NULL WHERE uid=?',(uid,))
        db.execute("DELETE FROM challenge WHERE uid=? AND kind IN ('oidc','login')",(uid,))
        event(db,uid,'Hủy liên kết Google',alert=True)
    else:raise Problem('Thao tác không hợp lệ.')
    return to+'saved#security57'

def panel(db,u,q):
    from hub import panel as box,when
    from . import google
    uid=u['id'];modes=policy(db,uid)
    ident=db.execute('SELECT subject,google_email,alerts FROM identities WHERE uid=?',(uid,)).fetchone()
    def form(op,body,label,action='/security'):
        return f'<form class="line5" method="post" action="{action}">'+hidden(csrf=u['csrf'],op=op)+body+f'<button class="btn small">{label}</button></form>'
    def checked(x):return ' checked' if x else ''
    msg=dict(saved='Đã lưu.',sent='Đã gửi mã. Mã có hiệu lực 5 phút.',failed='Chưa gửi được. Đợi 60 giây hoặc liên hệ quản trị.',invalid=recovery.bad,ready='Đã xác nhận. Thực hiện thao tác trong 5 phút, một lần.').get(q.get('secure'),'')
    out='<h2>Bảo mật</h2><p role="status">'+msg+'</p>'
    if modes:
        out+='<h3>Xác nhận thao tác</h3><p>Chọn việc cần làm, nhận mã và xác minh tại đây trước khi thao tác.</p>'
        choices={k:v for k,v in ACTIONS.items() if require(db,uid,k) and (k!='backup' or u['role']=='admin')}
        selection=q.get('action','')
        out+=form('send','<label>Thao tác<select name="action">'+''.join(f'<option value="{k}" {"selected" if k==selection else ""}>{v}</option>' for k,v in choices.items())+'</select></label>','Gửi OTP')
        if selection in choices and q.get('secure') in ('sent','invalid'):
            out+=form('check',hidden(action=selection)+recovery.entry,'Xác nhận · '+choices[selection])
    out+='<details><summary>Xác thực hai bước qua email</summary><p>Chỉ bật sau khi xác minh email. Chế độ nhạy cảm áp dụng cho mật khẩu, email, Google, xuất dữ liệu, sao lưu và xóa. Khi đã bật, cần OTP để đổi bảo mật. Bảo vệ cả hộp thư của bạn.</p>'
    pw='<label>Mật khẩu hiện tại<input type="password" name="old" autocomplete="current-password" required maxlength="128"></label>'
    login='<label>Khi đăng nhập<select name="login"><option value="">Không yêu cầu</option>'+''.join(f'<option value="{k}" {"selected" if k in modes else ""}>{v}</option>' for k,v in [('new','Thiết bị mới'),('always','Mỗi lần')])+'</select></label>'
    extra=''.join(f'<label><input type="checkbox" name="{k}"{checked(k in modes)}> {v}</label>' for k,v in [('sensitive','Thao tác nhạy cảm'),('email','Thay email'),('delete','Xóa tài khoản')])
    out+=form('policy',login+extra+f'<label><input type="checkbox" name="alerts"{checked(ident[2])}> Cảnh báo email khi đổi bảo mật hoặc Google</label>'+pw,'Lưu bảo mật')+'</details>'
    out+='<h3>Tài khoản Google liên kết</h3>'
    if ident[0]:out+=recovery.mask(ident[1])+form('unlink',pw,'Hủy liên kết')
    elif google.config():out+=form('connect',pw,'Liên kết Google','/auth/google')
    else:out+='<p>Chưa bật đăng nhập Google. Bạn vẫn dùng được mật khẩu.</p>'
    out+='<h3>Thiết bị đáng tin cậy</h3>'
    for key,label,expiry in db.execute('SELECT id,name,expires FROM trusted WHERE uid=? AND expires>?',(uid,now())):
        out+=form('forget',hidden(id=key)+h(label)+' · đến '+when(expiry),'Thu hồi')
    out+=form('forget',hidden(id='all'),'Bỏ tin cậy tất cả')+form('others','','Đăng xuất các phiên khác')
    out+='<details><summary>Hoạt động bảo mật · giờ Việt Nam</summary>'
    for t,a,d in db.execute('SELECT stamp,action,agent FROM events WHERE uid=? AND stamp>? ORDER BY id DESC LIMIT 80',(uid,now()-90*86400)):
        out+='<p>'+when(t)+' · '+h(a)+' '+h(d)+'</p>'
    return box(out+'</details>','security57')
