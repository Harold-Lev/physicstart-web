"""Feature decisions shared by legacy routes, new APIs and navigation."""
import json, shutil
from html import escape as h
from storage import TOOLS, get, put, audit, data_dir, student_path, settings
from access import Problem

NAMES={'tutor':'Gia sư Newton',**TOOLS,'book':'Sổ tay','workspace':'Workspace','labs57':'Thử nghiệm (đọc to)'}
STATES=dict(on='Đang hoạt động',service='Đang bảo trì',update='Đang cập nhật',admin='Chỉ Admin',hide='Tạm ẩn')
def effective(db,user):
    cfg=settings(db)
    rules=json.loads(get(db,'modules57','{}'))
    cfg['notice']={}
    for k,name in NAMES.items():
        mode,note,eta=rules.get(k,('on','',''))
        cfg[k]=int(bool(cfg.get(k,1)) and (mode=='on' or mode=='admin' and user and user['role']=='admin'))
        if not cfg[k] and mode not in ('on','hide'):
            cfg['notice'][k]=' · '.join(x for x in (name,STATES[mode],note,'Dự kiến '+eta if eta else '') if x)
    cfg['quota']=int(get(db,'quota57','8192'))
    return cfg

def require(cfg,k):
    if not cfg.get(k,1):
        raise Problem(cfg['notice'].get(k,'Tính năng này đang tạm đóng.'),403)

def guard(cfg,page,f):
    if page in ('chat','tutor','new','clear','ask'):require(cfg,'tutor')
    if page in ('book','workspace'):require(cfg,page)
    if page=='tools' and f.get('tool') in TOOLS:require(cfg,f['tool'])
    if page=='api':
        op=f.get('op')
        if op in ('star','free','edit','folder','bulk'):require(cfg,'book')
        if op in ('thread','react','newchat') or f.get('source','').startswith('answer/'):require(cfg,'tutor')
        if op=='star' and not f.get('source','').startswith('answer/'):require(cfg,'theory')

def configure(db,u,f):
    k=f['module']
    if k not in NAMES or f['mode'] not in STATES:raise Problem('Kiểm tra tên và chế độ.')
    if k=='workspace' and f['mode']=='on' and not any(effective(db,None)[x] for x in ('book','tutor','theory',*TOOLS)):
        raise Problem('Hãy mở ít nhất một nguồn nội dung trước khi bật Workspace.')
    rules=json.loads(get(db,'modules57','{}'))
    rules[k]=[f['mode'],f.get('message','').strip()[:160],f.get('eta','')[:48]]
    put(db,'modules57',json.dumps(rules))
    if k in ('tutor',*TOOLS):
        cfg=settings(db);cfg[k]=1;put(db,'options',json.dumps(cfg))
    audit(db,u['name'],'Cấu hình '+NAMES[k],' · '.join(rules[k]))
    return '/admin?tab=settings&saved=1#modules57'

def admin_panel(db,u):
    from admin import form,options,panel
    rules=json.loads(get(db,'modules57','{}'))
    old=settings(db)
    body='<div id="modules57"><p>Chọn trạng thái rồi lưu từng mục. Các công tắc cũ ở trên vẫn có thể đóng tính năng. Mở lại ở đây để bật cả công tắc cũ. Workspace chỉ mở được các nguồn được phép.</p>'
    for k,name in NAMES.items():
        mode,msg,eta=rules.get(k,('on','',''))
        if not old.get(k,1):mode='hide'
        body+=form(u,'settings',module=k)+f'''<h3>{name}</h3>
        <label>Trạng thái<select name="mode">{options(STATES,mode)}</select></label>
        <label>Thông báo<input name="message" maxlength="160" value="{h(msg)}"></label>
        <label>Dự kiến mở lại (giờ Việt Nam)<input name="eta" value="{h(eta)}" maxlength="48"></label>
        <button class="btn" name="op" value="module">Lưu · {name}</button></form>'''
    paths={data_dir()/('student-'+str(x[0])+'.sqlite3') for x in db.execute('SELECT id FROM users')}
    extra=[h(p.name) for p in data_dir().glob('student-*.sqlite3') if p not in paths]
    body+='</div>'+form(u,'settings')+f'''<label>Hạn mức mỗi người (KiB, 256–65536)
    <input name="quota" type="number" min="256" max="65536" required value="{int(get(db,'quota57','8192'))}"></label>
    <button class="btn" name="op" value="quota">Lưu hạn mức</button></form>
    <p>Tệp học sinh chưa có chủ (chỉ kiểm tra, không xóa) · {', '.join(extra[:20]) or 'Không có'}</p>'''
    from hub import when
    body+='<h3>Nâng cấp hệ thống</h3>'+''.join(f'<p>{v} · {when(t)} · {h(s)} · {h(d)}</p>' for v,t,s,d in db.execute('SELECT * FROM schema_log ORDER BY rowid DESC LIMIT 10'))
    return panel('Trạng thái từng tính năng',body)

def usage(db,uid):
    def size(sql,*args):return db.execute(sql,args).fetchone()[0] or 0
    out={'Ảnh':size('SELECT max(length(avatar)) FROM preferences WHERE uid=?',uid),
         'Sổ tay':size("SELECT sum(length(CAST(coalesce(quote,'')||coalesce(note,'')||coalesce(lead,'')||coalesce(tail,'') AS BLOB))) FROM margin"),
         'Bố cục':size('SELECT sum(length(CAST(body AS BLOB))) FROM docs'),
         'Thư mục':size('SELECT sum(length(CAST(name AS BLOB))) FROM folders')}
    groups=dict(db.execute('SELECT tool,sum(bytes) FROM toolbox GROUP BY tool'))
    out.update({name:groups.get(k,0) for k,name in TOOLS.items()})
    return out

def check(db,u,cfg,before):
    after=sum(usage(db,u['id']).values())
    if after>before and after>cfg['quota']*1024:raise Problem('Vượt hạn mức lưu trữ. Xuất dữ liệu và dọn bớt trong Cài đặt.',413)

def space(size):
    if size>32000 and shutil.disk_usage(data_dir()).free<size*3+2**20:
        raise Problem('Máy chủ sắp hết chỗ. Vẫn có thể đọc và xuất dữ liệu.',507)

def meter(db,u,cfg):
    sizes=usage(db,u['id'])
    total=sum(sizes.values());cap=cfg['quota']*1024
    warning='<strong>Gần hết dung lượng. Hãy xuất dữ liệu trước khi dọn.</strong>' if total*100>=cfg['warning']*cap else ''
    return f'''<section class="paper panel5" id="sync57"><h2>Đồng bộ và lưu trữ</h2>
    <div id="syncBody"></div><h3>Dữ liệu trên máy chủ</h3><progress aria-label="Đã dùng" value="{min(total,cap)}" max="{cap}"></progress>
    <p>{total/1024:.1f} / {cap/1024:.0f} KiB nội dung cá nhân · tệp học tập trên đĩa {student_path(u['id']).stat().st_size/1024:.0f} KiB</p>{warning}
    <p>{' · '.join(f'{k} {v/1024:.1f} KiB' for k,v in sizes.items())}</p>
    <a href="/export">Xuất bản sao</a> · <a href="/?p=book">Sổ tay và thùng rác</a> · <a href="/?p=tools">Quản lý công cụ</a>
    <div id="purge57"></div></section>'''
