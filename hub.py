"""Account-scoped pages, learning progress and shared UI."""
import datetime as dt
import json,re,time,base64
from html import escape as h
from urllib.parse import urlencode
from storage import today,TZ,now,activity
from access import Problem,Download,hash_token
from drawings import avatar,icon,document
from lessons import hidden,header,heading
import texts

COLORS={'yellow':'Kiến thức quan trọng','green':'Đã hiểu','blue':'Công thức','pink':'Chưa hiểu','violet':'Cần ôn lại'}
DEFAULT=dict(size=21,line=17,width=860,sepia=0,reduce=0,day=0,week=0,books=0,auto=0,mini=0,focus=0,**COLORS)
PAGES={'workspace':'Không gian học tập','notepad':'Ghi chú nhanh','tools':'Công cụ học tập','profile':'Hồ sơ cá nhân','history':'Lịch sử truy cập','book':'Sổ tay của tôi','find':'Tìm kiếm','feedback':'Góp ý và báo lỗi','about':'Giới thiệu PhysicStart','help':'Trung tâm trợ giúp','privacy':'Chính sách quyền riêng tư','terms':'Điều khoản sử dụng','downloads':'Bài đã tải'}
LINKS={'about':'Giới thiệu','help':'Trợ giúp','feedback':'Góp ý','privacy':'Quyền riêng tư','terms':'Điều khoản'}
def count(db,kind,label,n=1):
    db.execute("INSERT INTO counts VALUES(?,?,?,?) ON CONFLICT(day,kind,label) DO UPDATE SET n=n+excluded.n",(str(today()),kind,label,n))
def one(db,sql,*params):return db.execute(sql,params).fetchone()[0]
def person(db,uid):
    r=dict(db.execute('SELECT * FROM people WHERE uid=?',(uid,)).fetchone())
    r.update(DEFAULT);r.update(json.loads(r['options']))
    return r
def option(db,uid,**kw):
    d=json.loads(one(db,'SELECT options FROM people WHERE uid=?',uid));d.update(kw)
    db.execute('UPDATE people SET options=? WHERE uid=?',(json.dumps(d,ensure_ascii=False),uid))
def when(t):
    return dt.datetime.fromtimestamp(t,TZ).strftime('%d/%m/%Y · %H:%M') if t else 'Chưa ghi nhận trước v5.0'
def elapsed(s):
    m=int(s)//60
    return (f'{m//60} giờ ' if m>=60 else '')+ (f'{m%60} phút' if m else f'{int(s)} giây')
def ui_links():
    return ' · '.join(f'<a href="/?p={k}">{v}</a>' for k,v in LINKS.items())
def decorate(db,u,body,cfg):
    import kit
    if not isinstance(body,str) or '<body ' not in body:return body
    r=person(db,u['id'])
    from platform57.api import identity,docs
    extra=identity(db,u)
    extra['modules']={k:cfg.get(k,1) for k in ('book','theory','tutor','workspace','labs57','find','lab')}
    attached=any(x[1]=='pupil' for x in db.execute('PRAGMA database_list'))
    extra['notices']=cfg['notice']
    if attached:
        last=db.execute('SELECT grade,num FROM track ORDER BY stamp DESC LIMIT 1').fetchone()
        if last:extra['last']=list(last)
        extra['docs']=docs(db,all_layouts=cfg['workspace'] and '<body class="workspace-page"' in body,
                           resume=cfg['workspace'] and ('id="welcome5"' in body or '<body class="workspace-page"' in body))
    data=h(json.dumps(dict({k:r[k] for k in DEFAULT},**extra,grade=r['grade'],tour=r['tour'],csrf=u['csrf'],
            tools=kit.enabled(cfg),personal=hash_token(u['csrf'])[:18]),ensure_ascii=False))
    if cfg['notice'] and 'id="welcome5"' in body:
        body=body.replace('<div id="welcome5">',''.join('<p class="flash">'+h(x)+'</p>' for x in cfg['notice'].values())+'<div id="welcome5">')
    body=body.replace('<head>',f'<head><meta name="study" content="{data}">',1).replace('</body>',"""
      <nav class="mobile5" aria-label="Lối tắt"><a href="/">Trang chủ</a><a href="/?p=theory">Lý thuyết</a>
      <a href="/?p=find">Tìm kiếm</a><a href="/?p=book">Sổ tay</a><a href="/?p=tools">Công cụ</a><a href="/settings">Cài đặt</a></nav></body>""")
    if cfg['workspace']:body=body.replace('<a href="/?p=find">Tìm kiếm</a><a href="/?p=book">','<a href="/?p=workspace">Workspace</a><a href="/?p=book">')
    if not cfg['book']:body=body.replace('<a href="/?p=book">Sổ tay</a>','')
    return body
def select(name,choices,value=''):
    labels={'type':'Loại nội dung','grade':'Lớp','dest':'Thư mục đích','batch':'Thao tác','color':'Màu đánh dấu','kind':'Loại phản hồi','state':'Trạng thái','sort':'Sắp xếp'}
    return f'<select name="{name}" aria-label="{labels.get(name,name)}">'+''.join(f'<option value="{h(str(k))}" {"selected" if str(k)==str(value) else ""}>{h(str(v))}</option>' for k,v in choices.items())+'</select>'
def number(r,k,title,low=0,high=10080):
    return f'<label>{title}<input type="number" name="{k}" min="{low}" max="{high}" value="{r[k]}" required></label>'
def form(op,title,body,after=''):
    return f'<form class="line5" method="post" action="/api" data-op="{op}">{body}<button class="btn">{title}</button>{after}</form>'
def panel(body,id=''):
    return f'<section class="paper panel5" id="{id}">{body}</section>'
def identity(r):
    return form('profile','Lưu hồ sơ',f'<label>Tên hiển thị<input name="display" maxlength="48" value="{h(r["display"])}"></label><label>Lớp đang học{select("grade",{i:i for i in (10,11,12)},r["grade"])}</label>')
def reader(r):
    import notebook
    fields=number(r,'size','Cỡ chữ (px)',16,34)+number(r,'line','Giãn dòng (× 0,1)',12,26)+number(r,'width','Rộng tối đa (px)',520,1240)
    for k,label in [('sepia','Nền giấy dịu mắt'),('reduce','Giảm chuyển động')]:
        fields+=f'<label>{label}{select(k,{0:"Tắt",1:"Bật"},r[k])}</label>'
    colors=''.join(f'<label>{v}<input name="{k}" value="{h(r[k])}" required maxlength="50"></label>' for k,v in notebook.PALETTE.items())
    return form('reading','Áp dụng',fields)+'<details><summary>Ý nghĩa màu đánh dấu</summary>'+form('colors','Lưu màu',colors)+'</details>'
def sessions(db,u):
    rows=db.execute("""SELECT devices.public,stamp,agent,csrf,seen,label,
            EXISTS(SELECT 1 FROM trusted WHERE id=trust AND expires>strftime('%s','now')) FROM sessions JOIN devices ON session=hash
            LEFT JOIN presence USING(public)
        WHERE user_id=? AND expires>? ORDER BY stamp DESC""",(u['id'],now())).fetchall()
    out='<h2>Phiên đăng nhập</h2><p>Lần đăng nhập gần nhất · '+when(rows[0][1])+'</p>' if rows else ''
    for key,t,device,csrf,seen,label,trust in rows:
        out+=f'''<form class="line5" method="post" action="/security">{hidden(csrf=u['csrf'],op='rename',id=key)}
        <label>Tên thiết bị<input name="label" maxlength="46" value="{h(label or '')}"></label>
        <button class="btn small">Đổi tên</button></form><small>Hoạt động · {when(seen or t)} · {"Đáng tin cậy" if trust else "Chưa tin cậy"}</small>'''
        out+=f'<div class="line5">{h(device)} · {when(t)} {"· Đang dùng" if csrf==u["csrf"] else ""}<button data-revoke="{key}" class="btn small">Đăng xuất</button></div>'
    return panel(out+'<button class="plain" data-revoke="all">Đăng xuất tất cả thiết bị</button>'+
                 '<form method="post" action="/logout">'+hidden(csrf=u['csrf'],forgot=1)+
                 '<button class="copy" data-confirm="Đăng xuất khỏi thiết bị này để nhận mã đặt lại mật khẩu?">Khôi phục mật khẩu qua email</button></form>')
def controls():
    return panel("""<div class="line5"><a href="/export">Tải dữ liệu của tôi (JSON)</a><a href="/?p=book">Xuất ghi chú PDF</a>
    <a href="/?p=downloads">Quản lý bài ngoại tuyến</a></div><div class="line5"><button class="plain" data-clear="queries">Xóa lịch sử tìm kiếm</button>
    <button class="plain" data-clear="visits">Xóa lịch sử truy cập</button><button class="plain" data-clear="chat">Xóa lịch sử Newton</button></div>""")
def record(db,u,page,title,a):
    uid=u['id']
    url='/?p='+page
    if page=='theory':
        grade=int(a.get('grade',10))
        db.execute('UPDATE people SET grade=? WHERE uid=? AND grade!=?',(grade,uid,grade))
        url+='&grade='+str(grade)
        if a.get('ref')=='si':url+='&ref=si'
        elif a.get('b') and not a.get('ex') and int(a['b']) in texts.listing(db,grade):
            n=int(a['b']);url+='&b='+str(n)
            count(db,'Bài đọc',f'Lớp {grade} · Bài {n}')
            db.execute("""INSERT INTO track(grade,num,stamp,position) VALUES(?,?,?,'{}')
              ON CONFLICT DO UPDATE SET stamp=excluded.stamp WHERE track.stamp!=excluded.stamp""",(grade,n,now()))
    count(db,'Chức năng',{'theory':'Lý thuyết','tutor':'Gia sư Newton','lab':'Phòng thí nghiệm'}.get(page,page))
    db.execute('INSERT OR REPLACE INTO visits VALUES(?,?,?)',(url,title,now()))
def tick(db,uid,f):
    t=now()
    last=one(db,'SELECT last_tick FROM people WHERE uid=?',uid)
    sec=max(0,min(int(f.get('seconds',0)),90,t-last))
    done=0
    if f.get('num'):
        g,n=int(f['grade']),int(f['num'])
        row=db.execute('SELECT * FROM track WHERE grade=? AND num=?',(g,n)).fetchone()
        if row:
            pct=max(0,min(100,int(f['percent'])))
            pos=json.dumps(dict(quote=f.get('quote','')[:100],index=int(f.get('index',0)),section=f.get('section','')[:30],ratio=pct,offset=max(-3000,min(3000,int(f.get('offset',0))))))
            done=int(pct==100 and row['done'] is None)
            db.execute("""UPDATE track SET position=?,percent=max(percent,?),done=coalesce(done,?),stamp=? WHERE grade=? AND num=?""",
                       (pos,pct,t if done else None,t,g,n))
    if sec or done:
        activity(db,uid)
        db.execute('UPDATE people SET last_tick=? WHERE uid=?',(t,uid))
        db.execute("""INSERT INTO study VALUES(?,?,?,?) ON CONFLICT DO UPDATE SET
            seconds=seconds+excluded.seconds,finished=finished+excluded.finished""",(uid,str(today()),sec,done))
    return dict(seconds=sec)
def bar(title,value,total,label):
    if not total:return f'<div>{title} · {label} <a href="/?p=profile#goals">Đặt mục tiêu</a></div>'
    return f'<div>{title} · {label} / {total}<progress value="{min(total,value)}" max="{total}"></progress></div>'
def stats(db,r,full=False):
    uid=r['uid'];day=today();week=day-dt.timedelta(days=day.weekday())
    s,w,b,d=db.execute('''SELECT coalesce(sum(seconds),0),coalesce(sum(case when day>=? then seconds end),0),
         coalesce(sum(case when day>=? then finished end),0),coalesce(sum(case when day=? then seconds end),0)
         FROM study WHERE uid=?''',(str(week),str(week),str(day),uid)).fetchone()
    notes,saved,books=db.execute("""SELECT count(case when kind in ('note','free') then 1 end),
        count(source),count(case when kind='lesson' then 1 end) FROM margin WHERE removed=0""").fetchone()
    goals=bar('Phút trong tuần',w//60,r['week'],w//60)
    if not full:return panel(f'<h3>Tuần này · {elapsed(w)}</h3><p>{notes} ghi chú · {books} bài đã lưu</p>'+goals)
    n,finished=db.execute('SELECT count(*),count(done) FROM track').fetchone()
    days=one(db,'SELECT count(*) FROM daily WHERE uid=?',uid)
    info=[(elapsed(s),'Tổng thời gian'),(n,'Bài đã đọc'),(finished,'Bài đã đọc xong'),(notes,'Ghi chú & đánh dấu'),(saved,'Nội dung đã lưu'),(days,'Ngày hoạt động')]
    goalform=form('goals','Lưu mục tiêu',number(r,'day','Phút mỗi ngày',0,1440)+number(r,'week','Phút mỗi tuần')+number(r,'books','Bài mỗi tuần',0,999))
    return panel('<div class="tiles5">'+''.join(f'<div><h2>{v}</h2>{k}</div>' for v,k in info)+'</div><small>Thời gian và tiến độ đọc được ghi từ v5.0. Ngày hoạt động tính cả lượt truy cập đã ghi trước đây.</small>')+panel('<h2>Mục tiêu của tôi</h2>'+bar('Phút hôm nay',d//60,r['day'],d//60)+goals+bar('Bài hoàn thành tuần này',b,r['books'],b)+goalform+'<small>Đặt 0 để bỏ mục tiêu.</small>','goals')
def chart(data):
    top=max([1]+[v for _,v in data])
    return '<div class="chart5">'+''.join(f'<div title="{h(str(k))} · {v}"><span>{v}</span><i style="height:{round(95*v/top)}px"></i>{h(str(k))}</div>' for k,v in data)+'</div>'
def profile(db,u,r):
    d=today();uid=u['id']
    days=dict(db.execute("""SELECT d.day,coalesce(s.seconds,0) FROM daily d LEFT JOIN study s USING(day,uid)
          WHERE d.uid=? AND d.day>=?""",(uid,str(d-dt.timedelta(days=365)))))
    dates=[d-dt.timedelta(days=i) for i in reversed(range(365))]
    heat='<div class="heat5">'
    for day in dates:
        v=days.get(str(day),-1)
        title=f'{day} · '+(elapsed(v) if v>0 else 'Có truy cập' if v==0 else 'Chưa ghi nhận')
        heat+=f'<i aria-label="{title}" title="{title}" tabindex="0" data-level="{0 if v<0 else 1+(v>=600)+(v>=1800)+(v>=3600)}"></i>'
    charts=''
    for label,period in [('Tuần này',dates[-d.weekday()-1:]),('Tháng này',dates[-d.day:])]:
        charts+=f'<h3>{label} · phút học</h3>'+chart([(x.strftime('%d/%m'),round(days.get(str(x),0)/60,1)) for x in period])
    return panel(f'<div class="line5"><span class="portrait">{avatar(u)}</span><div><h2>{h(r["display"] or u["name"])}</h2>@{h(u["name"])} · Lớp {r["grade"]}<p>Tham gia · {when(r["joined"])}</p></div><a href="/settings">Cài đặt</a></div>'+identity(r))+stats(db,r,True)+panel(charts+'<h3>365 ngày gần nhất</h3>'+heat+'</div><small>Ô đậm hơn biểu thị thời gian học dài hơn. Chọn một ngày để xem chi tiết.</small><output id="heat5"></output>')
def pager(a,total,size=20):
    p=max(1,int(a.get('pg',1)))
    return '<div class="line5">'+''.join(f'<a href="/?{h(urlencode(dict(a,pg=k)))}">{v}</a>' for k,v in [(p-1,'← Trước'),(p+1,'Tiếp →')] if 1<=k<=(total+size-1)//size)+'</div>'
def history(db,a=None):
    size=20 if a else 3
    rows=db.execute('SELECT * FROM visits ORDER BY stamp DESC,rowid DESC LIMIT ? OFFSET ?',(size,(max(1,int((a or {}).get('pg',1)))-1)*size))
    body=''.join(f'<div class="visit5"><a href="{h(url)}">{h(title)}</a><small>{when(t)}</small><button class="plain" data-visit="{h(url)}" aria-label="Xóa mục">×</button></div>' for url,title,t in rows)
    foot=pager(a,one(db,'SELECT count(*) FROM visits'))+'<button class="plain" data-clear="visits">Xóa lịch sử truy cập</button>' if a else '<a href="/?p=history">Xem toàn bộ lịch sử →</a>'
    return panel('<h3>Truy cập gần đây</h3>'+(body or '<p>Chưa có lượt truy cập.</p>')+foot)
def welcome(db,u):
    r=person(db,u['id']);hour=dt.datetime.now(TZ).hour
    period='sáng' if hour<11 else 'trưa' if hour<14 else 'chiều' if hour<18 else 'tối'
    body=f'<div id="welcome5"><h1>Chào buổi {period}, {h(r["display"] or u["name"])}!</h1><p>Hôm nay bạn muốn học gì?</p></div>'
    recent='<h3>Chọn bài đầu tiên</h3><a href="/?p=theory">Mở lý thuyết →</a>'
    for g,n,t,p in db.execute('SELECT grade,num,stamp,percent FROM track ORDER BY stamp DESC,rowid DESC LIMIT 10'):
        entry=texts.listing(db,g).get(n)
        if entry:
            recent=f'<h3>Lớp {g} · Bài {n} · {h(entry[1])}</h3><small>{when(t)} · Đã đọc {p}%</small><progress max="100" value="{p}"></progress><a class="btn red" href="/?p=theory&amp;grade={g}&amp;b={n}&amp;resume=1">Tiếp tục học →</a>'
            break
    return body+'<div class="twins5">'+panel(recent)+stats(db,r)+'</div>'
def export(db,u):
    r=person(db,u['id'])
    data=dict(name=u['name'],display=r['display'],grade=r['grade'],email=r['email'],joined=r['joined'],options=json.loads(r['options']))
    from platform57.api import docs
    data['layouts']=docs(db)
    data['tools']=[dict(x,body=json.loads(x['body'])) for x in db.execute('SELECT * FROM pupil.toolbox')]
    data['theme']='auto' if r['auto'] else u['theme']
    if u['has_avatar']:data['avatar_png']=base64.b64encode(one(db,'SELECT avatar FROM preferences WHERE uid=?',u['id'])).decode()
    for table,fields in [('margin','id,grade,num,start,quote,color,note,stamp,created,kind,source,pinned,folder,removed'),('folders','id,name'),('chat','q,a,thread,star,vote,stamp'),('threads','id,title,stamp'),('log','b,i,ok,reply,stamp'),('visits','url,title,stamp'),('queries','term,stamp'),('track','grade,num,stamp,position,percent,done')]:
        data[table]=[dict(x) for x in db.execute(f'SELECT {fields} FROM pupil.{table}')]
    for table,fields in [('daily','day,attempts,messages'),('study','day,seconds,finished'),('tickets','code,kind,title,body,url,lesson,state,answer,created,stamp')]:
        data[table]=[dict(x) for x in db.execute(f'SELECT {fields} FROM {table} WHERE uid=?',(u['id'],))]
    return Download('PhysicStart.json','application/json',json.dumps(data,ensure_ascii=False,indent=2).encode())
def api(db,u,cfg,f):
    op=f['op'];uid=u['id']
    if op=="seen":
        db.execute("UPDATE people SET tour=1 WHERE uid=?",(uid,))
        return dict(saved=True)
    if op=='ticket':
        import support
        return support.file_ticket(db,u,f)
    if op=='newchat' and cfg['tutor']:
        import chat
        return chat.respond(db,None,u,cfg,dict(p='clear' if f.get('action')=='clear' else 'new',thread=f['thread']))
    if op in ('thread','react') and cfg['tutor']:
        import chat
        return chat.manage(db,f)
    if op in ('star','bulk','folder','free','edit'):
        import journal
        return journal.change(db,op,f,cfg)
    if op=='tick':return tick(db,uid,f)
    if op in ('profile','tour'):
        g=int(f['grade'])
        if g not in (10,11,12):raise Problem('Lớp chưa hợp lệ.')
        if op=='tour':db.execute('UPDATE people SET tour=1,grade=? WHERE uid=?',(g,uid))
        else:db.execute('UPDATE people SET grade=?,display=? WHERE uid=?',(g,f['display'].strip()[:48],uid))
    elif op in ('reading','goals','colors','mini','focus'):
        limits={'reading':dict(size=(16,34),line=(12,26),width=(520,1240),sepia=(0,1),reduce=(0,1)),
                'goals':dict(day=(0,1440),week=(0,10080),books=(0,999)),'mini':{'mini':(0,2)},'focus':{'focus':(0,1)}}
        if op=='colors':d={k:f[k].strip()[:50] or v for k,v in COLORS.items()}
        else:d={k:max(lo,min(hi,int(f[k]))) for k,(lo,hi) in limits[op].items()}
        option(db,uid,**d)
    elif op=='revoke':
        if f['id']=='all':db.execute('DELETE FROM sessions WHERE user_id=?',(uid,))
        else:db.execute('DELETE FROM sessions WHERE user_id=? AND hash IN (SELECT session FROM devices WHERE public=?)',(uid,f['id']))
        return dict(logout=not one(db,'SELECT count(*) FROM sessions WHERE user_id=? AND csrf=?',uid,u['csrf']))
    elif op=='visit':db.execute('DELETE FROM visits WHERE url=?',(f['url'],))
    elif op=='clear' and f['target'] in ('visits','queries','chat'):
        db.execute('DELETE FROM pupil.'+f['target'])
        if f['target']=='chat':
            db.execute('DELETE FROM threads')
            db.execute("UPDATE conversation SET context='{}',thread=thread+1")
    else:raise Problem('Thao tác chưa hợp lệ.')
    return dict(saved=True)
def page(db,a,u,cfg):
    p=a['p'];title=PAGES[p]
    if p in ('tools','find','book','downloads','help','workspace'):
        db.execute('INSERT OR REPLACE INTO visits VALUES(?,?,?)',('/?p='+p,title,now()))
    if p!='find':db.commit()
    import kit
    from platform57 import workspace
    if p=='workspace' and a.get('pair'):
        from lab62.pages import publications
        if not cfg['lab'] or not cfg['theory'] or not any(d['id']==a['pair'] and d['grade']==int(a['grade']) and int(a['b']) in d['available'] for d in publications(db,cfg)):
            raise Problem('Bài hoặc thí nghiệm này chưa mở.',404)
        body='<section id="pair62" class="ps62"></section><script type="module" src="/lab62/split.mjs"></script>'
    elif p=='workspace':body=workspace.render(cfg)
    elif p=='notepad':body=workspace.notes()
    elif p=='tools':body=kit.view(cfg)
    elif p=='downloads':body=panel('<h2>Bản trên thiết bị</h2><p>Ai dùng trình duyệt này cũng có thể đọc bài đã tải. Dữ liệu tài khoản và ghi chú không đi kèm.</p><div id="local5"></div><a href="/?p=help">Hướng dẫn cài đặt</a>')
    elif p=='profile':body=profile(db,u,person(db,u['id']))
    elif p=='book':
        import journal
        body=journal.book(db,u,a)
    elif p=='find':
        import lookup
        body=lookup.search(db,a,cfg)
    elif p=='feedback':
        import support
        body=support.feedback(db,u,a)
    elif p in ('help','privacy','terms','about'):
        import support
        body=support.info(db,p)+(kit.guide(cfg)+(workspace.helptext() if cfg['workspace'] else '') if p=='help' else '')
        if p=='help' and cfg['lab']:body='<section class="paper block"><h2>Phòng thí nghiệm</h2><p>Trong <a href="/?p=lab&mode=library">Theo bài học</a>, chọn Quan sát để dự đoán hoặc Thực hành để đo. Chạy lại giữ bảng. Khám phá tạo bản riêng trong bàn tự do. Mở Tệp và báo cáo để in PDF.</p></section>'+body
    elif p=='history':body=history(db,a)
    else:body=''
    return document(title,header(p,u,cfg)+'<main class="wrap">'+heading(title)+body+'</main>',p+'-page',u['theme'])
