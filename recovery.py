"""Email ownership and one-use password reset. Actions run under BEGIN IMMEDIATE."""
import hmac,re,secrets,time
from html import escape as h
import account,mailer
from storage import now
from access import Problem,hash_token,limit_attempts,reset
from drawings import brand,document
from lessons import hidden

def address(db,uid):
    return db.execute('SELECT email FROM people WHERE uid=?',(uid,)).fetchone()[0]

def mask(email):
    if not email:return 'Chưa liên kết email'
    a,b=email.split('@')
    return h(a[0]+'•••@'+b)

def sign(uid,kind,email,binding,code):
    return hmac.new(mailer.config()['otp_key'].encode(),f'{uid}|{kind}|{email}|{binding}|{code}'.encode(),'sha256').hexdigest()

def issue(db,uid,kind,email,csrf,ip):
    t=now()
    db.execute('DELETE FROM codes WHERE expires<=?',(t,))
    if not (mailer.config() and mailer.valid(email) and limit_attempts(db,'mail:ip:'+ip,24)
            and limit_attempts(db,'mail:email:'+email,5) and uid and limit_attempts(db,'mail:uid:'+str(uid),6)):
        return False
    if db.execute('SELECT 1 FROM codes WHERE (uid=? OR email=?) AND sent>?',(uid,email,t-60)).fetchone():return False
    if kind=='link' and db.execute('SELECT 1 FROM people WHERE email=?',(email,)).fetchone():return False
    binding=hash_token(csrf)
    code=f'{secrets.randbelow(1000000):06d}'
    db.execute('DELETE FROM codes WHERE (uid=? OR binding=?) AND purpose IN (?,?)',
               (uid,binding,kind,'grant' if kind=='reset' else kind))
    digest=sign(uid,kind,email,binding,code)
    db.execute('INSERT INTO codes VALUES(?,?,?,?,?,?,?,0)',(uid,kind,email,binding,digest,t,t+300))
    if mailer.send(db,email,kind,code):return True
    db.execute('UPDATE codes SET tries=5 WHERE digest=?',(digest,))
    return False

def take(db,kind,csrf,code,uid=None):
    row=db.execute('SELECT * FROM codes WHERE binding=? AND purpose=? AND expires>? AND tries<5',
                   (hash_token(csrf),kind,now())).fetchone()
    if not row or (uid and row['uid']!=uid) or not mailer.config():return
    key=row['uid']
    if kind!='grant' and (not re.fullmatch('[0-9]{6}',code) or not hmac.compare_digest(
            sign(key,kind,row['email'],row['binding'],code),row['digest'])):
        db.execute('UPDATE codes SET tries=tries+1 WHERE uid=? AND purpose=?',(key,kind))
        return
    db.execute('DELETE FROM codes WHERE uid=? AND purpose=?',(key,kind))
    if kind!='link':
        if not db.execute('SELECT 1 FROM users WHERE id=? AND locked=0',(key,)).fetchone() or address(db,key)!=row['email']:return
        if kind=='reset':
            db.execute("INSERT INTO codes VALUES(?,'grant',?,?,'',?,?,0)",(key,row['email'],row['binding'],row['sent'],now()+300))
    return row

unavailable='Chưa bật dịch vụ email. Bạn vẫn có thể nhờ Admin cấp mật khẩu tạm.'
bad='Mã chưa đúng, đã hết hạn hoặc đã dùng. Hãy kiểm tra lại hoặc yêu cầu mã mới.'
entry='<label>Mã xác thực<input name="code" required inputmode="numeric" pattern="[0-9]{6}" maxlength="6" autocomplete="one-time-code"></label>'
email_field='<label>Email<input name="email" required type="email" maxlength="254" autocomplete="email"></label>'
def forgot(db,csrf,f,ip,theme):
    step='request'
    message=''
    if not mailer.config():
        message=unavailable;step=''
    elif f:
        op=f.get('op')
        if op=='request':
            start=time.monotonic()
            email=f.get('email','').strip().lower()
            row=db.execute('SELECT uid FROM people JOIN users ON users.id=uid WHERE email=? AND locked=0',(email,)).fetchone()
            issue(db,row[0] if row else None,'reset',email,csrf,ip)
            db.commit()
            # Same response, same minimum wait window with or without a linked account.
            time.sleep(max(0,1.2+secrets.randbelow(300)/1000-(time.monotonic()-start)))
            message='Nếu email đã liên kết và đủ điều kiện, bạn sẽ nhận mã có hiệu lực 5 phút. Chờ 60 giây trước khi yêu cầu lại.'
            step='verify'
        elif op=='verify':
            if take(db,'reset',csrf,f.get('code','')):step='finish'
            else:step='verify';message=bad
        elif op=='finish':
            password=f.get('password','')
            if password!=f.get('again') or not 10<=len(password)<=128 or not password.strip():
                step='finish';message='Nhập hai mật khẩu giống nhau, từ 10 đến 128 ký tự.'
            else:
                row=take(db,'grant',csrf,'')
                if row:
                    reset(db,row['uid'],password,0)
                    mailer.send(db,row['email'],'changed')
                    return '/login'
                message=bad
    fields={'request':(email_field,'Gửi mã'), 'verify':(entry,'Xác thực'),
            'finish':(''.join(f'<label>{title}<input type="password" name="{k}" minlength="10" maxlength="128" autocomplete="new-password" required></label>' for k,title in [('password','Mật khẩu mới'),('again','Xác nhận mật khẩu mới')]),'Lưu mật khẩu')}
    form=''
    if step:
        body,button=fields[step]
        form=f'<form action="/forgot" method="post">{hidden(op=step,csrf=csrf)}{body}<button class="btn red">{button}</button></form>'
    return document('Quên mật khẩu',f"""<main class="auth"><section class="paper signin">{brand()}<h1>Quên mật khẩu</h1>
    <p role="status">{message}</p>{form}<p><a href="/forgot">Yêu cầu mã mới</a> · <a href="/login">Đăng nhập</a></p>
    <small>Chưa liên kết email? Liên hệ Admin để nhận mật khẩu tạm.</small></section></main>""",'account',theme)

def panel(db,u):
    email=address(db,u['id'])
    pending=db.execute("SELECT email FROM codes WHERE uid=? AND binding=? AND purpose='link' AND expires>? AND tries<5",
                       (u['id'],hash_token(u['csrf']),now())).fetchone()
    out='<h2>Email liên kết</h2><p>'+mask(email)+(' · Đã xác thực' if email else '')+'</p>'
    if not mailer.config():return out+'<p>'+unavailable+'</p>'
    if pending:
        out+=f'<form class="line5" method="post" action="/email">{hidden(op="verify",csrf=u["csrf"])}<b>{mask(pending[0])} · Chưa xác thực</b>{entry}<button class="btn">Xác thực email</button></form>'
    label='Thay đổi email' if email else 'Liên kết email'
    return out+f"""<form class="line5" method="post" action="/email">{hidden(op="link",csrf=u["csrf"])}{email_field}
    <label>Mật khẩu hiện tại<input name="old" type="password" required autocomplete="current-password"></label>
    <button class="btn">{label}</button></form><small>Để gửi lại mã, chờ 60 giây rồi nhập lại email và mật khẩu. Mã hết hạn sau 5 phút.</small>"""

def link(db,u,f,ip):
    uid=u['id']
    result='invalid'
    if f['op']=='link':
        account.verify_password(db,u,f.get('old',''))
        result='sent' if issue(db,uid,'link',f.get('email','').strip().lower(),u['csrf'],ip) else 'failed'
    elif f['op']=='verify':
        row=take(db,'link',u['csrf'],f.get('code',''),uid)
        if row and not db.execute('SELECT 1 FROM people WHERE email=?',(row['email'],)).fetchone():
            old=address(db,uid)
            db.execute('UPDATE people SET email=? WHERE uid=?',(row['email'],uid))
            db.execute('DELETE FROM codes WHERE uid=?',(uid,))
            result='linked'
            if old:mailer.send(db,old,'address')
    return '/settings?email='+result+'#email'
