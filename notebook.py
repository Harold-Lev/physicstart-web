"""Private per-pupil margins. Anchors count Unicode code points, not HTML bytes."""
import hashlib
from html import escape as h
import json
import time

from access import Problem
from texts import published,plain

PALETTE={'yellow':'Vàng','green':'Xanh lá','blue':'Xanh dương','pink':'Hồng','violet':'Tím'}
SCHEMA="""CREATE TABLE IF NOT EXISTS pupil.margin (
 id INTEGER PRIMARY KEY AUTOINCREMENT,grade INTEGER,num INTEGER,start INTEGER,
 quote TEXT,lead TEXT,tail TEXT,revision TEXT,color TEXT,note TEXT,version INTEGER,stamp INTEGER)"""


def ensure(db):
    if not db.execute("SELECT 1 FROM pupil.sqlite_master WHERE name='margin'").fetchone():
        db.execute(SCHEMA)
        db.execute('CREATE INDEX IF NOT EXISTS pupil.margin_book ON margin(grade,num,id)')


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()[:24]


def locate(row,text,revision):
    start=row['start']
    quote=row['quote']
    if row['revision']==revision:
        return start if text.startswith(quote,start) else -1
    # Never silently attach an old note to the wrong occurrence of a repeated phrase.
    p=text.find(quote)
    if p<0 or text.find(quote,p+1)<0:
        return p
    key=row['lead']+quote+row['tail']
    k=text.find(key)
    return k+len(row['lead']) if k>=0 and text.find(key,k+1)<0 else -1


def load(db,grade,n,text):
    ensure(db)
    revision=digest(text)
    rows=db.execute('SELECT * FROM pupil.margin WHERE removed=0 AND kind=\'note\' AND grade=? AND num=? ORDER BY id DESC',(grade,n))
    return dict(revision=revision,items=[dict(id=r['id'],version=r['version'],start=locate(r,text,revision),
        quote=r['quote'],color=r['color'],note=r['note']) for r in rows])


def change(db,f):
    grade,n=int(f['grade']),int(f['num'])
    text=plain(published(db,grade,n)['body'])
    ensure(db)
    rev=digest(text)
    if f.get('revision')!=rev:
        raise Problem('Bài vừa được cập nhật. Tải lại trang trước khi ghi chú.',409)
    op=f.get('op')
    key=int(f.get('id') or 0)
    if key:
        row=db.execute('SELECT * FROM pupil.margin WHERE removed=0 AND kind=\'note\' AND grade=? AND num=? AND id=?',(grade,n,key)).fetchone()
        if not row:
            raise Problem('Không có ghi chú này.',404)
        if int(f['version'])!=row['version']:
            raise Problem('Ghi chú đã đổi trên một thiết bị khác. Hãy tải lại trang.',409)
    if op=='delete' and key:
        db.execute('UPDATE pupil.margin SET removed=1,version=version+1 WHERE id=?',(key,))
    elif op=='save':
        color,note=f.get('color',''),f.get('note','').strip()
        if ((color and color not in PALETTE) or len(note)>1500 or '\0' in note or not (color or note)):
            raise Problem('Hãy chọn màu hoặc viết ghi chú tối đa 1.500 ký tự.')
        now=int(time.time())
        if key:
            db.execute('UPDATE pupil.margin SET color=?,note=?,version=version+1,stamp=? WHERE id=?',(color,note,now,key))
        else:
            start=int(f['start'])
            quote=f['quote']
            if not (0<=start<len(text) and 0<len(quote)<=1200 and quote.strip() and text.startswith(quote,start)):
                raise Problem('Chọn lại một đoạn trong bài, tối đa 1.200 ký tự.')
            if db.execute('SELECT count(*) FROM pupil.margin WHERE removed=0 AND kind=\'note\' AND grade=? AND num=?',(grade,n)).fetchone()[0]>=150:
                raise Problem('Đã đạt 150 ghi chú trong bài. Hãy gộp hoặc xóa bớt.')
            end=start+len(quote)
            db.execute('INSERT INTO pupil.margin(grade,num,start,quote,lead,tail,revision,color,note,version,stamp,created) VALUES(?,?,?,?,?,?,?,?,?,1,?,?)',
                       (grade,n,start,quote,text[max(0,start-32):start],text[end:end+32],rev,color,note,now,now))
    else:
        raise Problem('Thao tác không hợp lệ.')
    return load(db,grade,n,text)


def controls(db,user,grade,n,body):
    data=load(db,grade,n,plain(body))
    payload=h(json.dumps(data,ensure_ascii=False,separators=(',',':')))
    return f"""<section id="margins" class="paper margins" data-grade="{grade}" data-num="{n}"
      data-csrf="{h(user['csrf'])}" data-initial="{payload}">
      <details id="my-notes"><summary>Ghi chú của mình <span id="note-count"></span></summary>
      <div id="note-list"></div></details>
      <p class="fine">Bôi chọn chữ trong bài để tô màu hoặc ghi chú riêng. Bấm từ gạch chân nét đứt để xem nghĩa.</p>
      <div id="note-status" role="status"></div></section>"""
