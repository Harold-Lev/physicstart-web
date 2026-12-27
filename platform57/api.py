"""v1 form transport. No client-supplied owner, database or SQL identifiers."""
import json,re,sqlite3
from access import Problem,hash_token
from storage import now
import hub,kit,notebook
from . import policy

TOOLS=dict(flashcards='flash',drawings='pad',graphs='graph',calculator='calc',units='units')
OPS={'profile':('profile','goals'),'settings':('reading','colors','focus','mini','theme'),
    'notes':('free','edit','bulk','folder','save','delete','purge'),'bookmarks':('star',),
    'sync':('tick',),'workspace':('patch','erase')}
def identity(db,u):
    return dict(db.execute('SELECT scope,revision,stamp FROM identities WHERE uid=?',(u['id'],)).fetchone())

def docs(db,all_layouts=True,resume=True):
    where='' if all_layouts else " WHERE id IN ('home','style','keys'"+(",'resume')" if resume else ")")
    return {r[0]:dict(body=json.loads(r[1]),version=r[2],stamp=r[3]) for r in db.execute('SELECT * FROM docs'+where)}

def listing(db,u,cfg,k,f):
    offset=max(0,int(f.get('offset',0)));limit=max(1,min(100,int(f.get('limit',30))))
    if k=='sync':
        since=max(0,int(f.get('since',0)))
        rows=db.execute('SELECT * FROM changes WHERE seq>? ORDER BY seq LIMIT ?',(since,limit+1)).fetchall()
        items=[dict(x) for x in rows[:limit] if cfg.get(x['kind'],1) and (x['kind'] not in ('margin','folders') or cfg['book']) and (x['kind']!='docs' or cfg['workspace'])]
        return dict(items=items,cursor=rows[min(len(rows),limit)-1][0] if rows else since,more=len(rows)>limit,**identity(db,u))
    if k in ('settings','profile'):
        p=hub.person(db,u['id'])
        return dict(display=p['display'],grade=p['grade'],theme=u['theme'],options={k:p[k] for k in hub.DEFAULT},**identity(db,u))
    if k=='analytics':
        sql='SELECT day,seconds,finished FROM study WHERE uid=? ORDER BY day DESC'
        args=[u['id']]
    elif k=='workspace':
        policy.require(cfg,'workspace')
        return dict(items=docs(db))
    elif k in TOOLS:
        tool=TOOLS[k];policy.require(cfg,tool)
        if f.get('ids'):return kit.api(db,dict(op='get',tool=tool,ids=f['ids']),cfg)
        sql='SELECT id,kind,title,version,stamp,bytes FROM toolbox WHERE tool=? ORDER BY stamp DESC,id'
        args=[tool]
    elif k in ('notes','bookmarks','folders'):
        policy.require(cfg,'book')
        args=[]
        if k=='folders':sql='SELECT * FROM folders ORDER BY id'
        else:
            sql='SELECT id,grade,num,quote,note,folder,color,version,stamp,pinned,source,removed,kind FROM margin WHERE '
            sql+=('id=?' if f.get('id') else 'removed=0'+(' AND source IS NOT NULL' if k=='bookmarks' else ''))
            if f.get('id'):args=[int(f['id'])]
            sql+=' ORDER BY stamp DESC,id'
    elif k=='storage':return dict(sizes=policy.usage(db,u['id']),quota=cfg['quota']*1024)
    else:raise Problem('Đường dẫn API chưa có.',404)
    rows=db.execute(sql+' LIMIT ? OFFSET ?',(*args,limit+1,offset)).fetchall()
    return dict(items=[dict(x) for x in rows[:limit]],next=offset+limit if len(rows)>limit else None)

def patch_doc(db,f,cfg):
    key=f['id']
    if not re.fullmatch(r'(home|style|keys|resume|layout-[a-f0-9]{24})',key):raise Problem('Mã bố cục sai.')
    if key.startswith('layout-') or key=='resume':policy.require(cfg,'workspace')
    row=db.execute('SELECT * FROM docs WHERE id=?',(key,)).fetchone()
    v=row['version'] if row else 0
    old=json.loads(row['body']) if row else {}
    erase=f['op']=='erase'
    diff={} if erase else json.loads(f['body'])
    if not isinstance(diff,dict):raise Problem('Cần đối tượng JSON.')
    if v!=int(f['version']):
        base=json.loads(f.get('base','null'))
        if erase or not v or not isinstance(base,dict) or any(old.get(k)!=base.get(k) and old.get(k)!=x for k,x in diff.items()):
            raise Problem('Bố cục đã thay đổi.',409)
    if erase:
        db.execute('DELETE FROM docs WHERE id=?',(key,))
        return dict(saved=True,version=0)
    old.update(diff)
    if any(k in old for k in ('__proto__','prototype','constructor')):raise Problem('Tên trường sai.')
    raw=json.dumps(old,ensure_ascii=False,allow_nan=False)
    if len(raw.encode())>18000 or not v and hub.one(db,'SELECT count(*) FROM docs')>=44:
        raise Problem('Tối đa 40 bố cục và 18 KB mỗi mục.',413)
    db.execute('INSERT OR REPLACE INTO docs VALUES(?,?,?,?)',(key,raw,v+1,now()))
    return dict(saved=True,version=v+1,body=old)

def change(db,u,cfg,k,f):
    op=f['op']
    if k in TOOLS:
        if op!='write':raise Problem('Thao tác công cụ không hợp lệ.')
        if not cfg['book'] and any(x.get('book') for x in json.loads(f['changes']) if isinstance(x,dict)):policy.require(cfg,'book')
        result=kit.api(db,dict(f,tool=TOOLS[k]),cfg)
        if 'conflict' in result:raise Problem('Tài liệu đã thay đổi.',409)
        return result
    if op not in OPS.get(k,()):raise Problem('Thao tác không phù hợp.',400)
    policy.guard(cfg,'api',f)
    if k=='workspace':return patch_doc(db,f,cfg)
    if op=='purge':
        policy.require(cfg,'book')
        if f.get('confirm')!='purge':raise Problem('Cần xác nhận.')
        return dict(count=db.execute('DELETE FROM margin WHERE removed=1 AND stamp<=?',(int(f['before']),)).rowcount)
    if op in ('save','delete'):
        policy.require(cfg,'theory')
        if f.get('id') not in (None,'','0') and not db.execute('SELECT 1 FROM margin WHERE id=? AND removed=0',(int(f['id']),)).fetchone():
            raise Problem('Ghi chú đã bị xóa ở thiết bị khác.',409)
        return notebook.change(db,f)
    if k in ('profile','settings'):
        p=hub.person(db,u['id'])
        defaults={x:p[x] for x in (*hub.DEFAULT,'grade','display')}
        f={**defaults,**f}
        if op=='theme':
            import account
            account.set_theme(db,u['id'],f['theme'])
            return dict(saved=True)
    if op=='star' and f.get('desired') in ('0','1'):
        row=db.execute('SELECT removed FROM margin WHERE source=?',(f['source'],)).fetchone()
        if bool(row and not row[0])==(f['desired']=='1'):return dict(saved=f['desired']=='1')
    if op=='bulk' and f.get('versions'):
        expected=json.loads(f['versions'])
        for key in f['ids'].split(',')[:100]:
            row=db.execute('SELECT version FROM margin WHERE id=?',(int(key),)).fetchone()
            if not row or row[0]!=int(expected[key]):raise Problem('Một ghi chú đã đổi. Kiểm tra lại danh sách.',409)
    if op=='edit' and f.get('id'):
        r=db.execute('SELECT * FROM margin WHERE id=?',(int(f['id']),)).fetchone()
        if r:
            if f.get('version')!=str(r['version']) and not r['removed'] and 'baseNote' in f and 'baseColor' in f:
                if all(f[b]==r[k] or f.get(k)==f[b] for k,b in [('note','baseNote'),('color','baseColor')]):
                    if f['baseNote']==f.get('note'):f['note']=r['note']
                    if f['baseColor']==f.get('color'):f['color']=r['color']
                    f['version']=str(r['version'])
            if 'note' not in f:f['note']=r['note']
            if 'color' not in f:f['color']=r['color']
    return hub.api(db,u,cfg,f)

def once(db,u,cfg,k,f):
    rid=f.get('rid','')
    if not re.fullmatch('[a-f0-9]{24,64}',rid):raise Problem('Thiếu mã thao tác.')
    digest=hash_token(k+json.dumps(f,sort_keys=True))
    row=db.execute('SELECT digest,result FROM receipts WHERE id=?',(rid,)).fetchone()
    if row:
        if digest!=row[0]:raise Problem('Mã yêu cầu đã dùng.',409)
        result=json.loads(row[1])
        if result.get('reload'):return notebook.load(db,int(f['grade']),int(f['num']),notebook.plain(notebook.published(db,int(f['grade']),int(f['num']))['body']))
        return result
    measured=k in (*TOOLS,'workspace','notes','bookmarks')
    if measured:before=sum(policy.usage(db,u['id']).values())
    result=change(db,u,cfg,k,f)
    if measured:policy.check(db,u,cfg,before)
    compact={'reload':True} if f['op'] in ('save','delete') else {x:v for x,v in result.items() if x!='body'}
    db.execute('INSERT INTO receipts VALUES(?,?,?,?)',(rid,digest,json.dumps(compact,ensure_ascii=False),now()))
    if hub.one(db,'SELECT count(*) FROM receipts')>1500:
        db.execute('DELETE FROM receipts WHERE rowid IN (SELECT rowid FROM receipts ORDER BY stamp LIMIT 100)')
    return result

def dispatch(db,u,cfg,k,f,post):
    if not post and f.get('op','list') not in ('list','get','pull'):raise Problem('Dùng POST để thay đổi dữ liệu.',405)
    if not post or f.get('op') in ('list','get','pull'):
        db.commit()
        return listing(db,u,cfg,k,f)
    if f.get('scope') and f['scope']!=identity(db,u)['scope']:raise Problem('Tài khoản đã đổi.',403)
    if k=='sync' and f['op']=='batch':
        batch=json.loads(f['items'])
        if not isinstance(batch,list) or not 1<=len(batch)<=20:raise Problem('Lô cần 1–20 mục.')
        out=[]
        for item in batch:
            if not isinstance(item,dict) or not isinstance(item.get('fields'),dict) or not all(isinstance(x,str) for x in item['fields'].values()):raise Problem('Sai định dạng lô.')
            db.execute('SAVEPOINT item')
            try:out.append(dict(ok=True,data=once(db,u,cfg,item['path'],item['fields'])))
            except Problem as e:
                db.execute('ROLLBACK TO item')
                out.append(dict(ok=False,status=e.status,error=str(e)))
            db.execute('RELEASE item')
        return dict(results=out)
    return once(db,u,cfg,k,{a:b for a,b in f.items() if a not in ('csrf','scope')})
