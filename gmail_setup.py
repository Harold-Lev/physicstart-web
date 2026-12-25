"""Run authorize on the operator's desktop only. Requires Python 3.10+."""
import argparse,base64,hashlib,json,os,secrets,time,webbrowser
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
from urllib.parse import urlsplit,parse_qs,urlencode
import mailer

def authorize(client,sender):
    d=json.loads(Path(client).read_text('utf8'))['installed']
    path=mailer.FILE
    if not mailer.valid(sender) or path.exists():
        raise SystemExit('Kiểm tra địa chỉ. Nếu có gmail.json cũ, chuyển nó sang nơi an toàn trước.')
    state=secrets.token_urlsafe(32)
    verifier=secrets.token_urlsafe(48)
    challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('=')
    class Callback(BaseHTTPRequestHandler):
        def log_message(self,*a):pass
        def do_GET(self):
            q=parse_qs(urlsplit(self.path).query)
            if q.get('state')!=[state] or not q.get('code'):
                self.send_error(400);return
            self.server.code=q['code'][0]
            self.send_response(200);self.end_headers()
            self.wfile.write(b'PhysicStart: return to the terminal. You can close this tab.')
    with HTTPServer(('127.0.0.1',0),Callback) as server:
        redirect='http://127.0.0.1:%d/'%server.server_port
        params=dict(client_id=d['client_id'],redirect_uri=redirect,scope=mailer.SCOPE,
            state=state,response_type='code',access_type='offline',prompt='consent',login_hint=sender,
            code_challenge=challenge,code_challenge_method='S256')
        webbrowser.open('https://accounts.google.com/o/oauth2/v2/auth?'+urlencode(params))
        server.timeout=1
        end=time.monotonic()+240
        while not hasattr(server,'code') and time.monotonic()<end:server.handle_request()
    out=dict(client_id=d['client_id'],client_secret=d['client_secret'])
    token=mailer.request(mailer.TOKEN,dict(out,grant_type='authorization_code',code=server.code,
                                         code_verifier=verifier,redirect_uri=redirect))
    if mailer.SCOPE not in token['scope'].split():raise ValueError()
    out.update(sender=sender,refresh_token=token['refresh_token'],otp_key=secrets.token_hex(32))
    path.parent.mkdir(mode=0o700,exist_ok=True)
    with os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'w') as f:json.dump(out,f)
    print('Đã lưu tệp bí mật tại',path)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['authorize','check','test'])
    p.add_argument('client',nargs='?')
    p.add_argument('sender',nargs='?')
    a=p.parse_args()
    try:
        if a.mode=='authorize':authorize(a.client,a.sender.lower())
        else:
            cfg=mailer.config()
            if not cfg:raise SystemExit('Chưa cấu hình hoặc tệp chưa hợp lệ.')
            if a.mode=='check':print('Đủ trường cấu hình. Chưa thử kết nối.')
            else:print(mailer.deliver(cfg,cfg['sender'],'test'))
    except Exception:raise SystemExit('Chưa hoàn tất. Kiểm tra tệp Desktop, quyền Gmail, trình duyệt và kết nối.')
