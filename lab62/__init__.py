"""Versioned school laboratory. All write requests use the host session and CSRF gate."""
import base64,json,math,re,secrets,time
from functools import lru_cache
from pathlib import Path
from access import Problem
from storage import audit
ROOT=Path(__file__).parent
def assets():
    js='common guide model paint admin library shell personal report split online'
    files={'/lab62/'+n+'.mjs':'application/javascript; charset=utf-8' for n in js.split() if (ROOT/(n+'.mjs')).exists()}
    files['/lab62/style.css']='text/css; charset=utf-8'
    if (ROOT/'manifest.json').exists():
        for p in read('manifest')['items']:
            for k in ['light','dark']:
                if re.fullmatch('ui62/[a-z-]+.svg',p[k]):files['/lab62/'+p[k]]='image/svg+xml'
    return files

@lru_cache(None)
def read(name):
    return json.loads((ROOT/(name+'.json')).read_text('utf8'))

def dump(x):
    return json.dumps(x,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def check(ok,message='Dữ liệu không hợp lệ.',code=400):
    if not ok:raise Problem(message,code)
def num(x,lo=-1e9,hi=1e9):
    return type(x) in (int,float) and math.isfinite(x) and lo<=x<=hi
def clean(x,depth=0):
    check(depth<13)
    if isinstance(x,dict):
        check(len(x)<500)
        for k,y in x.items():
            check(k not in ('__proto__','constructor','prototype') and len(k)<90)
            clean(y,depth+1)
    elif isinstance(x,list):
        check(len(x)<=250)
        for y in x:clean(y,depth+1)
    elif isinstance(x,str):check(len(x)<=6000 and '\0' not in x)
    else:check(x is None or type(x)==bool or num(x,-1e16,1e16))
def scene(s):
    """Admit instrument state only. Drop personal fields and measurement history."""
    rules=read('rules')
    check(type(s)==dict and type(s['o'])==list and len(s['o'])<=80 and len(s['links'])<=180,'Bước 1 · Kích thước bàn.')
    check(set(s['e'])==set(rules['limits']) and all(num(s['e'][k],*r) for k,r in rules['limits'].items()) and type(s['e']['world'])==int,'Bước 1 · Môi trường.')
    check(type(s['next'])==int and 0<s['next']<10**9 and type(s['seed'])==int and num(s['t'],0,1e9))
    ids={}
    for o in s['o']:
        i,k=o['i'],o['k']
        error='Bước 1 · Vật '+str(i)[:15]+' không hợp lệ.'
        check(type(i)==type(k)==int and 0<i<s['next'] and i not in ids and 1<=k<=120,error)
        ids[i]=k
        c=rules['catalog'][k]
        check(type(o['fixed'])==type(o['locked'])==bool and set(o['p'])==set(c['values']),error)
        for key,val in o['p'].items():
            spec=rules['spec'][key]
            check(num(val,spec['min'],spec['max']) and (key not in ('N','amount','mode','on') or int(val)==val),error+' '+key)
        for box in ('s','d','ui'):
            check(type(o.get(box,{}))==dict and len(o.get(box,{}))<=64 and all(re.fullmatch(r'\w{1,20}',a) and (num(b,-1e16,1e16) or type(b)==bool) for a,b in o.get(box,{}).items()),error)
        for key,val in o.get('ui',{}).items():
            check(key in rules['ui'] and num(val,*rules['ui'][key]) and (key not in ('material','color','discs','hole','channel','parent','periods','weld') or int(val)==val),error)
        check(set(o.get('s',{}))<=set('fired v z W u i E T Q V pressure flux n expected count prev enter width hit period cross t blown roll cycles turn travel'.split()),error)
        for key in list(o):
            if key not in ('i','k','fixed','locked','ui','p','s','d'):del o[key]
        o['d']={}
    for i,k in ids.items():
        obj=next(o for o in s['o'] if o['i']==i)
        for key in ('parent','weld'):
            if key in obj.get('ui',{}):check(obj['ui'][key] in ids and obj['ui'][key]!=i,'Bước 1 · Thiếu neo của vật '+str(i))
    seen=set()
    for link in s['links']:
        i,a,j,b=link
        check(all(type(v)==int for v in link) and i!=j and i in ids and j in ids and ids[j] in rules['pairs'][ids[i]] and 0<=a<rules['catalog'][ids[i]]['ports'] and 0<=b<rules['catalog'][ids[j]]['ports'] and tuple(link) not in seen,'Bước 1 · Kiểm tra cổng '+str(link)[:80])
        seen.update([(i,a,j,b),(j,b,i,a)])
    if 'routes' in s:
        check(all(k in {'.'.join(map(str,l)) for l in s['links']} and len(p)==2 and all(num(x,-1e5,1e5) for x in p) for k,p in s['routes'].items()))
    return {k:s[k] for k in ('o','e','t','links','seed','next','routes') if k in s}
def verify(d,publish=True):
    clean(d)
    check(len(dump(d).encode())<155000)
    for k in list(d):
        if k not in 'id model book grade lessons title goal ask steps solution description tip cols unit tolerance params duration graph choices topic chapter difficulty minutes scene view hidden kind minimum relative quantity refs value rule customView'.split():del d[k]
    d['scene']=scene(d['scene'])
    check(type(d.get('quantity',''))==str and len(d.get('quantity',''))<=125)
    check(all(set(r)=={'text','target'} and isinstance(r['text'],str) for r in d['steps']))
    check(len(d['view'])==3 and all(num(x) for x in d['view']) and 5<=d['view'][2]<=600)
    for k in ('title','goal','description','topic','chapter','difficulty','ask','solution','tip','unit','model','kind','book'):
        check(type(d[k])==str and len(d[k])<= (1200 if k in ('description','solution','goal','tip','ask') else 125),'Bước 2 · Nội dung quá dài.')
    check(d['book']=='KNTT' and type(d['grade'])==int and d['grade'] in (10,11,12) and len(d['lessons'])<=30 and all(type(x)==int and 1<=x<=100 for x in d['lessons']),'Bước 2 · Lớp hoặc bài.')
    check(len(d['steps'])<=15 and len(d['params'])<=20 and len(d['cols'])<=12)
    if not publish:return
    items={o['i']:o for o in d['scene']['o']}
    check(items,'Bước 1 · Bàn trống.')
    check(all(d[k].strip() for k in ('title','goal','description','topic','chapter','difficulty')) and d['lessons'] and num(d['minutes'],1,240),'Bước 2 · Điền thông tin, số bài và thời lượng.')
    check(d['ask'].strip() and d['solution'].strip() and 3<=len(d['steps'])<=5,'Bước 3 · Cần dự đoán, giải thích và 3–5 bước.')
    for j,r in enumerate(d['steps']):
        check(r['text'].strip() and r['target'] in items,'Bước 3 · Kiểm tra hướng dẫn và vật ở dòng '+str(j+1))
    check(num(d['duration'],.1,3600) and type(d['minimum'])==int and 1<=d['minimum']<=100 and num(d['tolerance'],0) and num(d['relative'],0,100),'Bước 4 · Dung sai, thời gian hoặc số lần đo.')
    check(d['kind'] in ('choice','number','comment') and (d['kind']!='number' or d['unit'].strip()),'Bước 4 · Thiếu đơn vị.')
    check(len(d['graph'])==2 and all(type(i)==int and 0<=i<len(d['cols']) for i in d['graph']),'Bước 4 · Trục đồ thị.')
    check(all(type(a)==str and 0<len(a)<=95 for a in d['cols']+d['choices']+d['hidden']))
    if d['model']!='custom':
        original=read('seeds')[d['model']]
        for key in ('scene','params','cols','hidden','choices','unit','kind','duration'):
            check(d[key]==original[key],'Bước 4 · Cấu hình mẫu chuẩn đã đổi. Soạn dưới dạng bàn mới.')
        return
    def ref(code):
        i,k=code.split('.')
        o=items.get(int(i))
        check(o and k in o['p'],'Bước 4 · Không có đại lượng '+code)
        return o,k
    for key in d['hidden']:ref(key)
    for p in d['params']:
        check(set(p)=={'label','key','min','max','step'} and isinstance(p['label'],str) and len(p['label'])<=160,'Bước 4 · Tên thông số.')
        o,k=ref(p['key'])
        rule=read('rules')['spec'][k]
        check(p['key'] not in d['hidden'] and num(p['min'],rule['min'],rule['max']) and num(p['max'],p['min'],rule['max']) and num(p['step'],1e-10,p['max']-p['min']) and p['min']<=o['p'][k]<=p['max'],'Bước 4 · Giới hạn '+p['key'])
    check(len(d['refs'])==len(d['cols']) and 0<len(d['refs'])<=10,'Bước 4 · Chọn kênh đo.')
    for r in d['refs']:
        if r=='time':continue
        if r.startswith('read.'):
            i=int(r[5:])
            check(i in items and not d['hidden'] and items[i]['k'] in (1,6,7,8,9,10,11,12,13,14,55,56,80,92,93,94,97,105,109,114,115,120),'Bước 4 · Kênh đo không hợp lệ hoặc bị ẩn.')
        else:
            ref(r)
            check(r not in d['hidden'],'Bước 4 · Trùng kênh ẩn.')
    check(d['rule'] in ('fixed','first','ratio','product','sum','difference') and num(d['value']),'Bước 4 · Quy tắc tính.')
    if d['kind']=='choice':check(2<=len(d['choices'])<=8 and d['value'] in range(len(d['choices'])),'Bước 4 · Đáp án lựa chọn.')
    if d['kind']!='comment':
        if d['kind']=='choice' or d['rule']=='fixed':
            check(not d['params'],'Bước 4 · Đáp án cố định cần khóa các biến.')
        elif d['rule']!='first':check(len(d['refs'])>=2,'Bước 4 · Cần hai kênh đo.')
def brief(d):
    keys='id book title goal description grade lessons chapter topic difficulty minutes'.split()
    return {k:d[k] for k in keys}|{'titles':d.get('titles',{})}|{'tools':sorted(set(o['k'] for o in d['scene']['o']))}
def ensure(db):
    if db.execute("SELECT 1 FROM sqlite_master WHERE name='lab62_index'").fetchone():return
    with db:
        db.execute('BEGIN IMMEDIATE')
        db.execute('CREATE TABLE IF NOT EXISTS lab62_index(id TEXT PRIMARY KEY, rev INTEGER, live INTEGER, hidden INTEGER, draft TEXT, cover BLOB, summary TEXT)')
        db.execute('CREATE TABLE IF NOT EXISTS lab62_history(id TEXT, v INTEGER, doc TEXT, cover BLOB, PRIMARY KEY(id,v))')
        db.execute('CREATE TABLE IF NOT EXISTS lab62_private(uid INTEGER, key TEXT, rev INTEGER, data TEXT, token TEXT UNIQUE, expiry INTEGER, PRIMARY KEY(uid,key))')
        db.execute('CREATE TRIGGER IF NOT EXISTS lab62_delete AFTER DELETE ON users BEGIN DELETE FROM lab62_private WHERE uid=old.id; END')
        for i,d in read('seeds').items():
            png=ROOT/'covers'/(i+'.png')
            cover=png.read_bytes() if png.exists() else None
            if db.execute('INSERT OR IGNORE INTO lab62_index VALUES(?,1,1,0,NULL,NULL,?)',(i,dump(brief(d)))).rowcount:
                db.execute('INSERT INTO lab62_history VALUES(?,1,?,?)',(i,dump(d),cover))
def listing(db):
    return [dict(json.loads(t),version=v) for t,v in db.execute('SELECT summary,live FROM lab62_index WHERE hidden=0 AND live>0 ORDER BY id')]
def visible(db,i):
    return db.execute('SELECT live FROM lab62_index WHERE id=? AND hidden=0 AND live>0',(i,)).fetchone()
def api(db,u,f,cfg):
    op=f['op'];i=f.get('id','')
    if op=='list':
        import texts
        from .pages import publications
        return dict(list=publications(db,cfg),books={str(g):{str(n):t[1] for n,t in texts.listing(db,g).items()} for g in (10,11,12)} if cfg['theory'] else {})
    if op in ('get','cover'):
        v=visible(db,i)
        check(v,'Thí nghiệm đã ẩn hoặc chưa phát hành.',404)
        d,c=db.execute('SELECT doc,cover FROM lab62_history WHERE id=? AND v=?',(i,v[0])).fetchone()
        if op=='cover':return 200,c or b'','image/png'
        return dict(doc=json.loads(d),version=v[0])
    if op.startswith('cloud.'):
        from .cloud import process
        return process(db,u,f)
    check(u['role']=='admin','Chỉ dành cho Admin.',403)
    if op=='admin':
        return dict(items=[dict(id=i,rev=r,version=v,hidden=h,draft=bool(d),title=json.loads(d or t)['title']) for i,r,v,h,d,_,t in db.execute('SELECT * FROM lab62_index ORDER BY id')])
    row=db.execute('SELECT * FROM lab62_index WHERE id=?',(i,)).fetchone()
    if op=='create':
        i='tn-'+secrets.token_hex(6)
        db.execute("INSERT INTO lab62_index VALUES(?,0,0,0,NULL,NULL,NULL)",(i,))
        row=db.execute('SELECT * FROM lab62_index WHERE id=?',(i,)).fetchone()
        op='draft'
    check(row,'Mã không tồn tại.',404)
    _,rev,v,hidden,draft,cover,summary=row
    def old(n):
        r=db.execute('SELECT doc,cover FROM lab62_history WHERE id=? AND v=?',(i,n)).fetchone()
        check(r,'Không tìm thấy phiên bản.')
        return r
    if op=='edit':
        return dict(doc=json.loads(draft or old(v)[0]),published=json.loads(old(v)[0]) if v else None,rev=rev,version=v)
    check(int(f['rev'])==rev,'Mẫu đã được sửa ở tab khác. Xuất bản riêng hoặc tải lại trước khi sửa.',409)
    if op=='hide':
        db.execute('UPDATE lab62_index SET hidden=1,rev=rev+1 WHERE id=?',(i,))
    elif op in ('draft','publish','restore'):
        if op=='restore':
            raw,cover=old(int(f['version']))
            d=json.loads(raw)
        else:
            d=json.loads(f['doc'])
            d['id']=i
            verify(d,op=='publish')
            if op=='publish' and d['model']=='custom':
                import texts
                book=texts.listing(db,d['grade'])
                d['titles']={str(n):book[n][1] for n in d['lessons'] if n in book}
            raw=dump(d)
            cover=base64.b64decode(f.get('png',''),validate=True)
            check(len(cover)<100000 and (not cover or cover.startswith(b'\x89PNG\r\n\x1a\n')),'Ảnh thu nhỏ không hợp lệ.')
        if op=='draft':
            db.execute('UPDATE lab62_index SET draft=?,cover=?,rev=rev+1 WHERE id=?',(raw,cover,i))
        else:
            check(cover,'Bước 2 · Thiếu ảnh cảnh.')
            v+=1
            db.execute('INSERT INTO lab62_history VALUES(?,?,?,?)',(i,v,raw,cover))
            db.execute('UPDATE lab62_index SET live=?,summary=?,hidden=0,rev=rev+1,draft=NULL,cover=NULL WHERE id=?',(v,dump(brief(d)),i))
    else:raise Problem('Lệnh không hợp lệ.')
    audit(db,u['name'],'Lab · '+op,i)
    return dict(id=i,rev=rev+1,version=v)

def panel(page):
    return '<link rel="stylesheet" href="/lab62/style.css?v=62"><section id="studio62" class="ps62" aria-live="polite">Đang mở…</section><script type="module" src="/lab62/'+page+'.mjs"></script>'
def nav(user):
    admin='<a href="/admin?tab=lab62">Biên soạn</a>' if user['role']=='admin' else ''
    return '<link rel="stylesheet" href="/lab62/style.css?v=62"><nav id="nav62" class="ps62 row62"><a href="/?p=lab&mode=library">Theo bài học</a><a href="/?p=lab">Tự do</a><a href="/?p=lab&mode=mine">Thí nghiệm của tôi</a>'+admin+'</nav>'
