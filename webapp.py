"""WSGI entry point for the hosted PhysicStart app (Python 3.10+)."""
import json
import os
import traceback
from http import HTTPStatus
import hmac
import re
import secrets
import sqlite3
import time
from contextlib import closing
from html import escape
from http.cookies import SimpleCookie, CookieError
from urllib.parse import parse_qs
from pathlib import Path

from drawings import brand, document
import account, settings_page, recovery, mailer
import admin, hub, health
import chat
import catalog
import richtext, notebook
import newton
from lessons import render
from access import (limit_attempts,authenticate,hash_token,Download,Problem,quiz_token)
from storage import EXERCISES_PAUSED,accounts,attach,activity,settings,get
from variants import issue, grade

WEEK = 7 * 86400


def cookie(name, token, seconds):
    return ("Set-Cookie", f"{name}={token}; Path=/; Max-Age={seconds}; Secure; HttpOnly; SameSite=Lax")


# Only the explicitly named assets are publicly accessible.
ASSETS = {
    "/sw.js":"application/javascript; charset=utf-8", "/offline.js":"application/javascript; charset=utf-8",
    "/offline.html":"text/html; charset=utf-8", "/app.webmanifest":"application/manifest+json",
    "/bulb192.png":"image/png","/bulb512.png":"image/png",
    "/five.css":"text/css; charset=utf-8", "/five.js":"application/javascript; charset=utf-8",
    "/reading.js":"application/javascript; charset=utf-8",
    "/settings.js": "application/javascript; charset=utf-8",
    "/workspace.js": "application/javascript; charset=utf-8",
    "/site.js": "application/javascript; charset=utf-8",
    "/theme.css": "text/css; charset=utf-8",
    "/ink.woff": "font/woff",
    "/notation.woff": "font/woff",
}


ASSETS.update({'/'+k+'.js':'application/javascript; charset=utf-8' for k in
               ('kit','math52','calc','units','unitdata','graph','pad','flash','csv52')})
ASSETS.update({'/kit.css':'text/css; charset=utf-8','/tools-offline.html':'text/html; charset=utf-8'})

def form_page(path, csrf, message="", theme="light", notice=""):
    signup = path == "/register"
    title = "Đăng ký" if signup else "Đăng nhập"
    other = ('Đã có tài khoản? <a href="/login">Đăng nhập</a>' if signup else
             'Chưa có tài khoản? <a href="/register">Đăng ký tại đây</a>')
    password_mode = "new-password" if signup else "current-password"
    note = ('<p class="directions">Dùng 3–32 chữ cái không dấu, chữ số hoặc dấu gạch dưới '
            'cho tên đăng nhập. Mật khẩu cần ít nhất 10 ký tự.</p>' if signup else "")
    alert = f'<p class="error" role="alert">{escape(message)}</p>' if message else ""
    if notice:
        alert += f'<p class="flash" role="status">{escape(notice)}</p>'
    subtitle = "Tạo tài khoản học sinh" if signup else "Vật lí 10"
    email=(recovery.email_field if mailer.config() else recovery.email_field.replace(' required',' disabled')+'<small>Đăng ký chưa cần email. Có thể liên kết sau khi dịch vụ được bật.</small>') if signup else ''
    again='<label>Xác nhận mật khẩu<input name="again" type="password" required minlength="10" maxlength="128" autocomplete="new-password"></label>' if signup else '<a href="/forgot">Quên mật khẩu?</a>'
    minimum = ' minlength="10"' if signup else ''
    return document(title, f"""
    <main class="auth"><section class="paper signin">
        {brand()}
        <h1>PhysicStart</h1>
        <p class="subtitle">{subtitle}</p>
        {note}{alert}
        <form action="{path}" method="post">
            <input type="hidden" name="csrf" value="{escape(csrf, quote=True)}">
            <label>Tên đăng nhập<input name="name" required maxlength="32"
                autocapitalize="none" spellcheck="false" autocomplete="username"></label>
            {email}<label>Mật khẩu<input name="password" required type="password"
                maxlength="128"{minimum} autocomplete="{password_mode}"></label>{again}
            <button class="btn red">{title}</button>
        </form>
        <p class="switch">{other}</p>
    </section></main>""", "account", theme)


def error_page(message, theme="light",code=400):
    return document("Thông báo", f"""
        <main class="auth"><section class="paper signin">
        {brand()}<h1>PhysicStart · {code}</h1><p role="alert">{escape(message)}</p>
        <a class="btn" href="/">Về trang chính</a></section></main>""", "account", theme)


def reference(db,cat,user,f):
    b,i,seed,rev=[int(f[k]) for k in ('b','i','seed','rev')]
    if not (cat.has(b,i) and 0<=seed<2**52):
        raise Problem('Câu hỏi không còn mở.',404)
    sig=quiz_token(get(db,'secret'),user['id'],b,i,seed,rev)
    if not f['token'].isascii() or not hmac.compare_digest(sig,f['token']):
        raise Problem('Phiên bản đề không hợp lệ. Hãy mở lại câu hỏi.',403)
    return newton.ref_for(db,cat,b,i,seed,rev)

def submit(db,cat,user,fields):
    ref=reference(db,cat,user,fields)
    b,i,seed,rev=[ref[k] for k in ('b','i','seed','rev')]
    question=newton.exact(db,cat,ref)
    answer=fields['answer'].strip()
    if not answer or len(answer)>160:
        raise Problem('Hãy nhập câu trả lời tối đa 160 ký tự.')
    if question['options']:
        index=int(answer)
        if index not in range(len(question['options'])):
            raise Problem('Phương án không hợp lệ.')
        answer=question['options'][index]
    ok=int(grade(question,answer))
    c=db.execute('''INSERT OR IGNORE INTO log(b,i,seed,rev,token,ok,reply,stamp)
                  VALUES(?,?,?,?,?,?,?,?)''',(b,i,seed,rev,fields['token'],ok,answer,int(time.time())))
    if c.rowcount:
        from storage import add_score
        add_score(db,b,i,1,ok)
        activity(db,user['id'],attempts=1)
    result=db.execute('SELECT id FROM log WHERE token=?',(fields['token'],)).fetchone()[0]
    return f'/?p=result&id={result}'

def params(raw):
    values=parse_qs(raw,keep_blank_values=True,max_num_fields=48,errors='strict')
    if any(len(v)!=1 for v in values.values()):
        raise Problem('Trường bị trùng.')
    return {k:v[0] for k,v in values.items()}

def check_csrf(expected,submitted):
    if not expected or not submitted.isascii() or not hmac.compare_digest(expected,submitted):
        raise Problem('Phiên biểu mẫu đã hết hoặc không hợp lệ. Tải lại trang nhé.',403)

def guard(cfg,page):
    key={'q':'practice','grade':'practice','result':'practice','ask':'tutor',
         'chat':'tutor','new':'tutor','clear':'tutor'}.get(page,page)
    if not cfg.get(key,1) or (page=='ask' and not cfg['practice']):
        raise Problem('Tính năng này đang tạm đóng.',403)
    if page=='lesson' and not any(cfg[k] for k in ('practice','roadmap','find')):
        raise Problem('Bài học đang tạm đóng.',403)

def run(db,env,path,headers):
    method=env['REQUEST_METHOD']
    jar=SimpleCookie()
    jar.load(env.get('HTTP_COOKIE',''))
    def value(key):
        return jar[key].value if key in jar else ''
    token_hash=hash_token(value('ps_session'))
    # The cookie only colors signed-out pages. The account preference is authoritative.
    theme='dark' if value('ps_theme')=='dark' else 'light'
    env['physicstart.theme']=theme
    query=params(env.get('QUERY_STRING',''))
    posting=method=='POST'
    ip=env.get('REMOTE_ADDR','')
    auth=path in ('/register','/login','/forgot')
    f=None
    if posting:
        if env.get('HTTP_SEC_FETCH_SITE')=='cross-site':
            raise Problem('Yêu cầu khác nguồn.',403)
        size=int(env.get('CONTENT_LENGTH') or 0)
        maximum={'/admin':2100000, '/tools-data':3300000, '/api':80000, '/notes':48000, '/avatar':530000}.get(path,20000)
        if size<1 or size>maximum:
            raise Problem('Kích thước biểu mẫu không hợp lệ.',413)
        f=params(env['wsgi.input'].read(size).decode())
    # Page views can create a private file or update activity. Serialize those writes
    # with deletion before looking up the session, so stale requests cannot recreate it.
    if posting or (path in ('/', '/admin','/export') and value('ps_session')):
        db.execute('BEGIN IMMEDIATE')
    user=db.execute("""SELECT users.id,name,role,force_change,csrf,
                             coalesce(preferences.theme,'light') AS theme,
                             preferences.avatar IS NOT NULL AS has_avatar
                      FROM sessions JOIN users ON users.id=sessions.user_id
                      LEFT JOIN preferences ON preferences.uid=users.id
                      WHERE hash=? AND expires>? AND locked=0""",(token_hash,int(time.time()))).fetchone()
    if user:
        env['member']=user
        env['physicstart.theme']=user['theme']
        if not posting and path not in ('/avatar','/figure') and theme!=user['theme']:
            headers.append(cookie('ps_theme',user['theme'],365*86400))
    cfg=settings(db)
    env["ps.cfg"]=cfg
    if path=='/forgot' and user:return '/settings#email'
    if auth:
        if user:
            return '/'
        if path=='/register' and cfg['maintenance']:
            raise Problem('Đang bảo trì. Đăng ký tạm đóng.',503)
        pre=value('ps_form')
        if not re.fullmatch('[0-9a-f]{48}',pre):
            if posting:
                raise Problem('Mở lại biểu mẫu đăng nhập.',403)
            pre=secrets.token_hex(24)
            headers.append(cookie('ps_form',pre,3600))
        if path=='/forgot':
            if posting:check_csrf(pre,f.get('csrf',''))
            page=recovery.forgot(db,pre,f,ip,theme)
            if page=='/login':headers.extend([cookie('ps_form','',0),cookie('ps_notice','password',60)])
            return page
        if not posting:
            notice={'password':'Đã đổi mật khẩu. Hãy đăng nhập bằng mật khẩu mới.',
                    'deleted':'Tài khoản và dữ liệu cá nhân đã được xóa.'}.get(value('ps_notice'), '') if path=='/login' else ''
            if notice:
                headers.append(cookie('ps_notice','',0))
            return form_page(path,pre,theme=theme,notice=notice)
        check_csrf(pre,f.get('csrf',''))
        allowed=(limit_attempts(db,'ip:'+env.get('REMOTE_ADDR',''),100)
                 and limit_attempts(db,'name:'+f.get('name','').strip().lower()[:32],15))
        if not allowed:
            db.commit()
            raise Problem('Đã thử nhiều lần. Vui lòng đợi 5 phút.',429)
        try:
            if path=='/register':
                if f.get('again')!=f.get('password'):raise ValueError('Hai mật khẩu chưa trùng khớp.')
                if mailer.config() and not mailer.valid(f.get('email','').strip().lower()):raise ValueError('Hãy nhập email hợp lệ.')
            uid=authenticate(db,path,f)
        except ValueError as exc:
            db.commit()
            return (400,form_page(path,pre,str(exc),theme))
        role,force=db.execute('SELECT role,force_change FROM users WHERE id=?',(uid,)).fetchone()
        if cfg['maintenance'] and role!='admin':
            db.commit()
            raise Problem('Web đang bảo trì. Em quay lại sau nhé.',503)
        token=secrets.token_hex(32)
        now=int(time.time())
        db.execute('DELETE FROM sessions WHERE hash=?',(token_hash,))
        db.execute('DELETE FROM sessions WHERE hash IN (SELECT hash FROM sessions WHERE expires<=? LIMIT 64)',(now,))
        session_csrf=secrets.token_hex(24)
        db.execute("INSERT INTO sessions VALUES(?,?,?,?)",(hash_token(token),uid,session_csrf,now+WEEK))
        agent=env.get('HTTP_USER_AGENT','')
        device=' · '.join(next((x for x in names if x in agent),fallback) for names,fallback in
            [(['Android','iPhone','iPad','Windows','Macintosh','Linux'],'Thiết bị'),(['Edg','Firefox','Chrome','Safari'],'Trình duyệt')])
        db.execute('INSERT INTO devices VALUES(?,?,?,?)',(hash_token(token),secrets.token_hex(16),now,device))
        db.execute('DELETE FROM codes WHERE expires<=?',(now,))
        activity(db,uid)
        headers.extend([cookie('ps_session',token,WEEK),cookie('ps_form','',0)])
        if path=='/register' and mailer.config():
            ok=recovery.issue(db,uid,'link',f['email'].strip().lower(),session_csrf,ip)
            return '/settings?email='+('sent' if ok else 'failed')+'#email'
        return '/password' if force else '/'
    if not user:
        if not posting and path=='/' and query.get('p') in ('help','about','privacy','terms'):
            import support
            p=query['p']
            return document(hub.PAGES[p],'<main class="wrap"><a href="/login">Đăng nhập</a><h1>'+hub.PAGES[p]+'</h1>'+support.info(db,p)+'</main>',p+'-page',theme)
        if path in ('/api','/tools-data','/export','/admin','/chat','/figure','/notes','/avatar'):
            raise Problem('Đăng nhập để tiếp tục.',403)
        return '/login'
    if path=='/admin' and user['role']!='admin':
        raise Problem('Cần quyền quản trị.',403)
    if posting:
        check_csrf(user['csrf'],f.get('csrf',''))
    if path=='/logout':
        db.execute('DELETE FROM sessions WHERE hash=?',(token_hash,))
        headers.append(cookie('ps_session','',0))
        return '/forgot' if f.get('forgot') else '/login'
    if user['role']!='admin' and cfg['maintenance']:
        raise Problem('Web đang bảo trì. Em quay lại sau nhé.',503)
    if path=='/password':
        if not posting:
            return settings_page.temporary(user) if user['force_change'] else '/settings#password'
        try:
            account.change_password(db,user,f)
        except Problem as exc:
            page=(settings_page.temporary(user,str(exc)) if user['force_change'] else
                  settings_page.view(db,user,cfg,{},password_error=str(exc)))
            return exc.status,page
        mailer.send(db,recovery.address(db,user['id']),'changed')
        headers.extend([cookie('ps_session','',0), cookie('ps_notice','password',60)])
        return '/login'
    if user['force_change']:
        if path in ('/chat','/notes','/figure','/avatar'):raise Problem('Cần đổi mật khẩu tạm.',403)
        return '/password'
    if path=='/edition':
        import offline
        guard(cfg,'theory')
        return offline.edition(db,query,headers)
    if path in ('/api','/tools-data','/export'):
        attach(db,user['id'])
        if path=='/tools-data':
            import kit
            return kit.api(db,f,cfg)
        if path=='/export':
            db.commit()
            db.execute('BEGIN')
            return hub.export(db,user)
        return hub.api(db,user,cfg,f)
    if path=='/email':return recovery.link(db,user,f,ip)
    if path=='/avatar':
        return account.avatar(db,user['id'],f)
    if path=='/settings':
        if not posting:
            return settings_page.view(db,user,cfg,query)
        if f.get('op')=='theme':
            account.set_theme(db,user['id'],f.get('theme'))
            headers.append(cookie('ps_theme',f['theme'],365*86400))
            if env.get('HTTP_ACCEPT')=='application/json':
                return {'theme':f['theme']}
            return '/settings?saved=theme'
        if f.get('op')=='delete':
            try:
                email=recovery.address(db,user['id'])
                account.erase_account(db,user,f)
            except Problem as exc:
                return exc.status,settings_page.view(db,user,cfg,{},delete_error=str(exc))
            mailer.send(db,email,'deleted')
            headers.extend([cookie('ps_session','',0),cookie('ps_theme','',0),cookie('ps_notice','deleted',60)])
            return '/login'
        raise Problem('Thao tác cài đặt không hợp lệ.')
    if path=='/figure':
        return richtext.image(db,user,cfg,query.get('id',''))
    if path=='/notes':
        guard(cfg,'theory')
        attach(db,user['id'])
        data=notebook.change(db,f)
        if f.get('color') and not f.get('id') and f.get('op')=='save':
            hub.count(db,'Đánh dấu',f"Lớp {int(f['grade'])} · Bài {int(f['num'])}")
        return data
    if path=='/admin':
        if posting and f.get('op')=='illustration':
            return richtext.upload(db,user,f)
        if posting and f.get('op')=='backup' and not limit_attempts(db,'backup:'+str(user['id']),8):
            db.commit()
            raise Problem('Giới hạn tám yêu cầu sao lưu trong 5 phút.',429)
        activity(db,user['id'])
        try:
            return admin.handle(db,user,query,f)
        except ValueError as exc:
            if posting and f.get('op')=='backup' and f.get('tab')=='backup':
                db.commit()
            error=str(exc)
            if error and not error.startswith(('invalid literal','too many','not enough','Exceeds','Max number','could not')):
                raise Problem(error) from None
            raise
    page=f.get('p','') if posting else query.get('p','home')
    if EXERCISES_PAUSED and posting:
        if page in ('ask','grade') or f.get('record'):
            raise Problem('Nội dung đang cập nhật',409)
        cfg=dict(cfg,practice=0)
    guard(cfg,page)
    cat=None if not posting and page in hub.PAGES else catalog.current(db)
    attach(db,user['id'])
    if not posting:
        activity(db,user['id'])
        if page=='home':db.commit()
        return render(db,query,user,cat,cfg)
    if path=='/chat' and page!='chat':
        raise Problem('Tin nhắn không hợp lệ.')
    if page=='grade':
        return submit(db,cat,user,f)
    if page not in ('chat','clear','new','ask'):
        raise Problem('Thao tác không hợp lệ.')
    ref=None
    if page=='ask' and not f.get('record'):
        ref=reference(db,cat,user,f)
    result=chat.respond(db,cat,user,cfg,f,ref)
    if path=='/chat':
        return result
    return '/?p=tutor'

def application(environ,start_response):
    begin=time.perf_counter()
    path=environ.get('PATH_INFO','/')
    method=environ['REQUEST_METHOD']
    headers=[('Cache-Control','no-store'),('X-Content-Type-Options','nosniff'),
             ('X-Frame-Options','DENY'),('Referrer-Policy','same-origin'),
             ('Content-Security-Policy',"default-src 'self'; img-src 'self' blob:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'; form-action 'self'")]
    def send(status,data,mime='text/html; charset=utf-8'):
        if isinstance(data,dict):
            data=json.dumps(data,ensure_ascii=False)
            mime='application/json; charset=utf-8'
        if isinstance(data,str):data=data.encode()
        if isinstance(data,bytes):
            length=len(data)
            body=[data] if method!='HEAD' else []
        else:
            from wsgiref.util import FileWrapper
            length=os.fstat(data.fileno()).st_size
            body=FileWrapper(data,65536)
        health.observe(path,status,(time.perf_counter()-begin)*1000)
        start_response(f'{status} {HTTPStatus(status).phrase}',headers+[('Content-Type',mime),('Content-Length',str(length))])
        return body
    def fail(code,text):
        api=(path=='/admin' and environ.get('HTTP_ACCEPT')=='application/json') or path in ('/api','/tools-data','/chat','/notes','/avatar') or (path=='/settings' and environ.get('HTTP_ACCEPT')=='application/json')
        return send(code,dict(error=text) if api else error_page(text,environ.get('physicstart.theme'),code))
    if path=='/favicon.ico' and method in ('GET','HEAD'):
        path='/bulb192.png'
    if path in ASSETS and method in ('GET','HEAD'):
        try:
            content=Path(__file__).with_name(path[1:]).read_bytes()
        except FileNotFoundError:
            return fail(404,'Thiếu tệp giao diện.')
        headers[0]=('Cache-Control','public, no-cache' if path in ('/sw.js','/app.webmanifest','/offline.html') else 'public, max-age=86400')
        return send(200,content,ASSETS[path])
    if path not in ('/edition','/tools-data','/api','/export','/email','/forgot','/','/admin','/settings','/avatar','/password','/register','/login','/logout','/chat','/notes','/figure'):
        return fail(404,'Không tìm thấy trang.')
    if method not in ('GET','POST') or method!='POST' and path in ('/tools-data','/api','/email','/logout','/chat','/notes') or method=='POST' and path in ('/figure','/edition','/export'):
        return fail(405,'Phương thức không phù hợp.')
    try:
        with closing(accounts()) as db,db:
            response=run(db,environ,path,headers)
            member=environ.get('member')
            if member and not member['force_change']:
                if isinstance(response,tuple) and len(response)==2:response=(response[0],hub.decorate(db,member,response[1],environ["ps.cfg"]))
                else:response=hub.decorate(db,member,response,environ["ps.cfg"])
        if isinstance(response,Download):
            headers.append(('Content-Disposition',f'attachment; filename="{response.name}"'))
            return send(200,response.data,response.mime)
        if isinstance(response,tuple):
            return send(*response)
        if isinstance(response,str) and response.startswith('/'):
            headers.append(('Location',response))
            return send(303,'')
        return send(200,response)
    except Problem as e:
        return fail(e.status,str(e))
    except (ValueError,KeyError,OverflowError,CookieError,UnicodeError) as e:
        # Do not send raw parser exceptions or submitted secrets back to clients.
        return fail(400,'Dữ liệu chưa hợp lệ. Hãy quay lại kiểm tra các trường đã nhập.')
    except (sqlite3.Error,OSError):
        print('PhysicStart: storage unavailable',file=environ.get('wsgi.errors'))
        return fail(503,'Chưa thể truy cập dữ liệu. Kiểm tra dung lượng và thử lại sau.')
    except Exception as e:
        frame=traceback.extract_tb(e.__traceback__)[-1]
        print('PhysicStart:',type(e).__name__,Path(frame.filename).name,frame.lineno,file=environ.get('wsgi.errors'))
        return fail(500,'Có lỗi khi xử lý trang này. Vui lòng thử lại hoặc gửi góp ý.')
