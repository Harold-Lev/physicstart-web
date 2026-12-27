"""Registry and account-scoped optimistic writes. Never execute user formulas here."""
import json, re, sqlite3
from html import escape as h
from contextlib import closing
from access import Problem
from storage import now, student_path, TOOLS
from hub import panel
DETAILS={
 'calc':('Tính biểu thức, dùng lại kết quả và tra hằng số.','Gõ biểu thức, chọn DEG hoặc RAD rồi nhấn Enter. Dùng dấu chấm phẩy giữa các đối số.','M8 4h32v40H8z M14 10h20v8H14z M14 28h7m-3.5-3.5v7M27 28h7M14 36l6 5m0-5-6 5M27 36h7m-7 4h7'),
 'units':('Đổi về SI và xem từng bước tính.','Tìm đơn vị, chọn đại lượng rồi nhập số. Chọn chênh lệch khi đổi khoảng nhiệt độ.','M4 15h38l-8-8m8 8-8 8M44 33H6l8 8m-8-8 8-8'),
 'graph':('Khảo sát hàm số hoặc vẽ từ bảng đo.','Gõ hàm theo x hoặc t. Kéo để di chuyển và chạm hai điểm để tính độ dốc.','M9 4v36h35M4 10l5-6 5 6M38 34l6 6-6 5M5 28Q19 41 27 21T44 8'),
 'pad':('Phác hình, ghi phép tính và vẽ vectơ.','Chọn bút rồi kéo trên giấy. Dùng Chọn để sửa một đối tượng. Lưu theo tên để mở trên thiết bị khác.','M6 34L34 6q4-4 9 4L15 39 4 44zM29 11l8 8M6 34l9 5M21 42h22'),
 'flash':('Tạo thẻ ghi nhớ và ôn theo lịch cá nhân.','Tạo bộ thẻ, nhập hai mặt rồi nhấn Ôn tập. Nhấn cách để lật, phím 1–4 để đánh giá.','M6 14L37 4l6 21M4 16h34v25H4zM10 24h21M10 31h14')}
def enabled(cfg):
    return {k:v for k,v in TOOLS.items() if cfg[k]}

def view(cfg):
    out='<div class="kgrid" id="shelf52">'
    for k,name in enabled(cfg).items():
        desc,helptext,path=DETAILS[k]
        out+=f'''<section class="paper panel5"><svg viewBox="0 0 48 48" aria-hidden="true"><path d="{path}"/></svg>
        <h2>{name}</h2><p>{desc}</p><details><summary>Cách dùng</summary>{helptext}</details>
        <small class="available52">Ngoại tuyến sau khi tải</small><button class="btn" data-tool="{k}">Mở {name.lower()} →</button></section>'''
    return '<div id="recent52"></div><div id="stage52"></div>'+out+'</div>' if enabled(cfg) else panel('Các công cụ đang tạm đóng.')

def guide(cfg):
    return panel('<h2><a href="/?p=tools">Công cụ học tập</a></h2><p>Chọn nút Công cụ khi đang đọc bài để mở bên cạnh. Lưu trước khi đăng xuất. Các tệp mẫu nằm trong bản phát hành.</p>'+''.join('<h3>'+v+'</h3><p>'+DETAILS[k][1]+'</p>' for k,v in enabled(cfg).items()))

def usage(uid,cfg):
    p=student_path(uid)
    total=0
    if p.is_file() and not p.is_symlink():
        with closing(sqlite3.connect(p.as_uri()+'?mode=ro',uri=True)) as db:
            if db.execute("SELECT 1 FROM sqlite_master WHERE name='toolbox'").fetchone():
                total=db.execute("SELECT coalesce(sum(bytes),0) FROM toolbox").fetchone()[0]
    return panel(f'<h2>Dữ liệu công cụ</h2><progress max="{cfg["tool_kb"]*1024}" value="{total}"></progress><p>{total/1024:.1f} / {cfg["tool_kb"]} KiB nội dung đã lưu trên tài khoản</p><a href="/?p=tools">Quản lý công cụ</a>')

def due(db,cfg):
    if not cfg['flash']:return ''
    n=db.execute("SELECT count(*) FROM toolbox WHERE kind='card' AND due<=?",(now(),)).fetchone()[0]
    if not n:return ''
    return panel(f'<h3>Hôm nay bạn có {n} thẻ cần ôn lại.</h3><a class="btn" href="/?p=tools&amp;tool=flash&amp;due=1">Ôn tập ngay</a>')

def require(condition):
    if not condition:raise Problem('Kiểm tra nội dung, độ dài và định dạng dữ liệu công cụ.')

def valid_id(s):
    return isinstance(s,str) and bool(re.fullmatch('[a-f0-9]{24}',s))

def encode(obj):
    return json.dumps(obj,ensure_ascii=False,allow_nan=False,separators=(',',':'))

def validate(k,obj):
    require(isinstance(obj,dict))
    if k=='card':
        require(valid_id(obj.get('deck')))
        for field in ['front','back','hint','formula','comment','keys','grade','chapter','lesson']:
            v=obj.get(field,'')
            require(isinstance(v,str) and len(v)<=4000 and (field not in ('front','back') or v.strip()))
        for key in ('due','last','gap','count','miss','state'):
            require(type(obj.get(key,0))==int and 0<=obj.get(key,0)<=253402300799)
        require(obj.get('state',0)<=4 and isinstance(obj.get('days',{}),dict))
        require(all(day.isdigit() and type(n)==int and 0<=n<1000000 for day,n in obj.get('days',{}).items()))
        require(type(obj.get('trash',False))==bool)
    elif k=='deck':
        require(all(isinstance(obj.get(key,''),str) and len(obj.get(key,''))<=800 for key in ('folder','color','description')))
    elif k=='graph':
        require(isinstance(obj.get('curves'),list) and len(obj['curves'])<=6 and isinstance(obj.get('rows'),list) and len(obj['rows'])<=1000)
        for row in obj['curves']:require(isinstance(row,dict) and isinstance(row.get('expr'),str) and len(row['expr'])<=200)
        for pair in obj['rows']:require(isinstance(pair,list) and len(pair)==2)
    elif k=='pad':
        require(isinstance(obj.get('pages'),list) and 1<=len(obj['pages'])<=20)
        for p in obj['pages']:
            require(isinstance(p,dict) and isinstance(p.get('items'),list) and len(p['items'])<=1500)
            for item in p['items']:
                require(isinstance(item,dict) and isinstance(item.get('points'),list) and len(item['points'])<=4000)
    elif k=='pref':
        require(all(isinstance(v,(str,int,float,bool)) for v in obj.values()) and len(encode(obj))<=2048)
        require(set(obj)<=set('mode digits g a b angle grid width color snap shuffle reverse'.split()))

def api(db,f,cfg):
    tool=f.get('tool','')
    if tool not in enabled(cfg):raise Problem('Công cụ này đang tạm đóng.',403)
    kinds=['deck','card'] if tool=='flash' else [tool] if tool in ('graph','pad') else []
    op=f['op']
    if op in ('list','get'):db.commit()
    if op=='list':
        result=[dict(r) for r in db.execute('SELECT id,kind,title,version,stamp,bytes FROM toolbox WHERE tool=? ORDER BY stamp DESC,id',(tool,))]
        return dict(items=result)
    if op=='get':
        ids=f['ids'].split(',')
        require(1<=len(ids)<=100 and all(valid_id(x) or x=='pref-'+tool for x in ids))
        q=','.join('?' for _ in ids)
        rows=db.execute(f'SELECT id,kind,title,version,stamp,body FROM toolbox WHERE tool=? AND id IN ({q})',(tool,*ids))
        return dict(items=[dict(r,body=json.loads(r['body'])) for r in rows])
    require(op=='write')
    try:changes=json.loads(f['changes'])
    except RecursionError:raise Problem('Dữ liệu quá phức tạp.') from None
    require(isinstance(changes,list) and 1<=len(changes)<=250)
    seen=set()
    conflicts=[]
    for item in changes:
        require(isinstance(item,dict) and isinstance(item.get('kind'),str))
        key,k,v=item['id'],item['kind'],item['version']
        require((k in kinds and valid_id(key) or k=='pref' and key=='pref-'+tool) and key not in seen and type(v)==int)
        seen.add(key)
        old=db.execute('SELECT version,kind,tool FROM toolbox WHERE id=?',(key,)).fetchone()
        if old and (old[1:]!=(k,tool) or v!=old[0]) or not old and v!=0:conflicts.append(key)
    if conflicts:return dict(conflict=conflicts)
    for item in changes:
        key,k,v=item['id'],item['kind'],item['version']
        if item.get('erase'):
            require(v and k in ('graph','pad'))
            db.execute('DELETE FROM toolbox WHERE id=?',(key,))
            db.execute('DELETE FROM margin WHERE source=?',('tool/'+key,))
            continue
        title,obj=item['title'],item['body']
        require(isinstance(title,str) and 1<=len(title.strip())<=90)
        validate(k,obj)
        try:raw=encode(obj)
        except RecursionError:raise Problem('Nội dung quá phức tạp.') from None
        n=len((title+raw).encode())
        if n>(700000 if k=='pad' else 150000 if k=='graph' else 30000):raise Problem('Mục quá lớn. Chia nhỏ rồi lưu lại.',413)
        t=now()
        due=(obj.get('due') or None) if k=='card' and not obj.get('trash') else None
        db.execute("""INSERT INTO toolbox VALUES(?,?,?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET
         title=excluded.title,body=excluded.body,bytes=excluded.bytes,stamp=excluded.stamp,version=excluded.version,due=excluded.due""",
         (key,tool,k,title,raw,n,t,v+1,due))
        if k in ('graph','pad'):
            source='tool/'+key
            if item.get('book'):
                db.execute("""INSERT OR IGNORE INTO margin(grade,num,start,quote,note,color,version,stamp,created,kind,source)
                    VALUES(0,0,0,?,'','',1,?,?,?,?)""",(title,t,t,k,source))
            db.execute('UPDATE margin SET quote=?,stamp=?,removed=CASE WHEN ? THEN 0 ELSE removed END WHERE source=?',(title,t,bool(item.get('book')),source))
    total,quantity=db.execute('SELECT sum(bytes),count(*) FROM toolbox').fetchone()
    if (total or 0)>cfg['tool_kb']*1024 or quantity>4000:
        if not all(x.get('erase') for x in changes):raise Problem('Đã vượt hạn mức công cụ. Xem Cài đặt và dọn bớt dữ liệu.',413)
    return dict(saved=True)
