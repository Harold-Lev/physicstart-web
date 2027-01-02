"""Optional, explicit snapshots only. No private text, measurement log or account in a snapshot."""
import json,re,secrets,time
from storage import get,put,audit
from . import clean,check,scene,dump
from platform57.policy import space

def process(db,user,f):
    op=f['op'][6:]
    uid=user['id']
    admin=user['role']=='admin'
    settings=json.loads(get(db,'lab62_limits','{"sync":false,"share":false,"user":0,"total":0}'))
    now=int(time.time())
    if op=='limits':
        check(admin,'Chỉ Admin.',403)
        u,t=int(f['user']),int(f['total'])
        sync,share=f['sync']=='1',f['share']=='1'
        check((not sync and not share and u==t==0) or 1<=u<=t<=131072,'Nhập hạn mức mỗi người và toàn hệ thống bằng KiB, tối đa 131072 KiB.')
        settings=dict(sync=sync,share=share,user=u,total=t)
        put(db,'lab62_limits',dump(settings))
        audit(db,user['name'],'Cấu hình lưu trữ thí nghiệm')
    db.execute('DELETE FROM lab62_private WHERE expiry>0 AND expiry<=?',(now,))
    size='length(cast(data as blob))'
    if op in ('limits','list'):
        rows=[dict(key=k,rev=r,bytes=b,expiry=e,token=h) for k,r,b,e,h in db.execute('SELECT key,rev,'+size+',expiry,token FROM lab62_private WHERE uid=?',(uid,))]
        return dict(settings=settings,rows=rows)
    if op=='view':
        check(settings['share'],'Đang tắt chia sẻ.',403)
        row=db.execute('SELECT data FROM lab62_private WHERE token=? AND expiry>?',(f['token'],now)).fetchone()
        check(row,'Liên kết đã hết hạn, bị thu hồi hoặc không tồn tại.',404)
        return dict(scene=json.loads(row[0]))
    k=f.get('key','')
    if op=='delete':
        db.execute('DELETE FROM lab62_private WHERE uid=? AND key=?',(uid,k))
        return dict(ok=True)
    check(op in ('get','save','share'))
    sharing=op=='share'
    check(settings['share' if sharing else 'sync'],'Chức năng đang tắt.',403)
    row=db.execute('SELECT rev,data FROM lab62_private WHERE uid=? AND key=? AND token IS NULL',(uid,k)).fetchone()
    if op=='get':
        check(row,'Không có bản cá nhân.',404)
        return dict(scene=json.loads(row[1]),rev=row[0])
    doc=json.loads(f['data'])
    clean(doc)
    s=scene(doc)
    check(s['o'],'Hãy thêm dụng cụ.')
    for obj in s['o']:
        obj['s']={};obj['d']={}
    s['t']=0
    data=dump(s)
    conflict=False
    if sharing:
        check(f.get('confirm')=='yes','Cần xác nhận chia sẻ.')
        k='link-'+secrets.token_hex(10)
        token=secrets.token_urlsafe(30)
        days=int(f['days'])
        check(1<=days<=30)
        expiry=now+days*86400
        rev=1
    else:
        token=None;expiry=0
        if k:
            check(re.fullmatch(r'board-[a-f0-9]{20}',k))
            conflict=not row or row[0]!=int(f['rev'])
        if not k or conflict:
            k='board-'+secrets.token_hex(10);row=None
        rev=(row[0] if row else 0)+1
    n=len(data.encode('utf8'))
    space(n)
    check(1<=n<=200000,'Bản quá lớn. Hãy xuất .physlab.',413)
    # WSGI acquired BEGIN IMMEDIATE before session lookup and these quota checks.
    all_bytes,user_bytes=db.execute('SELECT coalesce(sum('+size+'),0),coalesce(sum(CASE WHEN uid=? THEN '+size+' END),0) FROM lab62_private',(uid,)).fetchone()
    delta=n-(len(row[1].encode()) if row and not sharing else 0)
    check(delta<=0 or (user_bytes+delta<=1024*settings['user'] and all_bytes+delta<=1024*settings['total']),'Hết hạn mức. Bản cục bộ vẫn còn. Hãy xuất .physlab hoặc xóa bản máy chủ.',413)
    db.execute('INSERT OR REPLACE INTO lab62_private VALUES(?,?,?,?,?,?)',(uid,k,rev,data,token,expiry))
    return dict(key=k,rev=rev,token=token,expiry=expiry,bytes=n,conflict=conflict)

