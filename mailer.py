"""Outgoing Gmail only. Do not include addresses, message text or Google bodies in diagnostics."""
import base64,json,os,re,secrets,time
from email.message import EmailMessage
from email.policy import SMTP
from pathlib import Path
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.parse import urlencode
from urllib.error import HTTPError
from storage import now

TOKEN='https://oauth2.googleapis.com/token'
SCOPE='https://www.googleapis.com/auth/gmail.send'
SEND='https://gmail.googleapis.com/gmail/v1/users/me/messages/send'
FILE=Path.home()/'.physicstart/gmail.json'
_cache={}
TITLES={'link':'Xác thực email','reset':'Đặt lại mật khẩu','changed':'Mật khẩu đã thay đổi',
        'address':'Email liên kết đã thay đổi','deleted':'Đã xóa tài khoản','test':'Kiểm tra dịch vụ Gmail'}

def valid(email):
    return bool(len(email)<=254 and re.fullmatch(r"[a-z0-9_+%-](?:[a-z0-9._+%-]{0,62}[a-z0-9_+%-])?@(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}",email) and '..' not in email)

def config():
    try:
        p=Path(os.environ.get('PHYSICSTART_MAIL',FILE)).expanduser().resolve()
        if p.is_relative_to(Path(__file__).resolve().parent):return
        d=json.loads(p.read_text('utf8'))
        if (all(isinstance(d[k],str) and d[k] for k in ('sender','client_id','client_secret','refresh_token','otp_key'))
            and valid(d['sender']) and len(d['otp_key'])>=32):return d
    except (ValueError,OSError,KeyError,TypeError):pass

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args):return None

def request(url,data,token=None):
    if token:
        req=Request(url,json.dumps(data).encode(),{'Authorization':'Bearer '+token,'Content-Type':'application/json'})
    else:req=Request(url,urlencode(data).encode())
    with build_opener(NoRedirect).open(req,timeout=5) as r:
        return json.loads(r.read(65536))

def message(sender,to,kind,code):
    msg=EmailMessage(policy=SMTP)
    msg['From']='PhysicStart <'+sender+'>'
    msg['To']=to
    title=msg['Subject']='PhysicStart · '+TITLES[kind]
    note={'changed':'Mật khẩu vừa được cập nhật. Các phiên đăng nhập cũ đã kết thúc.',
          'address':'Địa chỉ mới đã được xác thực. Email này không còn liên kết với tài khoản.',
          'deleted':'Tài khoản và dữ liệu cá nhân trên website đã được xóa.',
          'test':'Thư thử từ dự án PhysicStart.'}.get(kind,'Nhập mã này trong vòng 5 phút tại cửa sổ vừa yêu cầu. Chỉ dùng một lần. Không chia sẻ mã cho bất cứ ai.')
    helptext='Nếu không yêu cầu mã, hãy bỏ qua thư này.' if code else 'Nếu bạn không thực hiện thao tác này, hãy liên hệ quản trị viên.'
    msg.set_content('\n\n'.join([title,code,note,helptext]))
    msg.add_alternative(f"""<div lang="vi" style="background:#fbfaf6;color:#212938;padding:24px;font:17px/1.6 Arial">
    <div style="max-width:480px;margin:auto;border:2px solid #212938;border-radius:16px;background:white;padding:24px">
    <b style="color:#b53535">PhysicStart</b><h2>{TITLES[kind]}</h2>
    <strong style="letter-spacing:6px;font-size:30px;color:#124976">{code}</strong>
    <p>{note}</p><hr><small>{helptext}</small></div></div>""",subtype='html')
    return base64.urlsafe_b64encode(msg.as_bytes()).decode()

def deliver(cfg,to,kind,code=''):
    payload={'raw':message(cfg['sender'],to,kind,code)}
    for attempt in range(2):
        try:
            if _cache.get('key')!=cfg['refresh_token'] or _cache.get('until',0)<=time.monotonic():
                result=request(TOKEN,dict(client_id=cfg['client_id'],client_secret=cfg['client_secret'],
                    refresh_token=cfg['refresh_token'],grant_type='refresh_token'))
                _cache.update(key=cfg['refresh_token'],token=result['access_token'],
                              until=time.monotonic()+int(result['expires_in'])-120)
            request(SEND,payload,_cache['token'])
            return 'OK'
        except HTTPError as exc:
            if exc.code==401 and not attempt:
                _cache.clear()
                continue
            return {400:'OAuth hoặc yêu cầu sai',401:'Cần cấp quyền lại',403:'Quyền, proxy hoặc hạn mức',429:'Vượt hạn mức'}.get(exc.code,'Lỗi dịch vụ')
        except Exception:
            return 'Lỗi kết nối hoặc cấu hình'

def send(db,to,kind,code=''):
    cfg=config()
    if not to or not cfg:return False
    db.commit()  # Never hold the writer lock across network calls.
    status=deliver(cfg,to,kind,code)
    db.execute('INSERT INTO mail_log(stamp,kind,result) VALUES(?,?,?)',(now(),kind,status))
    db.execute('DELETE FROM mail_log WHERE id<=(SELECT max(id)-1000 FROM mail_log)')
    db.execute("""INSERT INTO counts VALUES(date('now','+7 hours'),'Email',?,1)
                  ON CONFLICT DO UPDATE SET n=n+1""",('Thành công' if status=='OK' else 'Thất bại',))
    return status=='OK'
