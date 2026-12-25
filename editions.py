"""Snapshots of previous editions; recover into the editor, never publish automatically."""
import json,zlib
from html import escape as h
from urllib.parse import urlencode
from access import Problem
from storage import now
from hub import when
import catalog,richtext,texts

def item(f):
    if f['tab']=='theory':return 'theory:%d:%d'%(int(f.get('grade',10)),int(f.get('edit',f.get('num',0))))
    return f['tab']+':'+str(int(f.get('key',f.get('edit',0))))
def pack(obj):
    return zlib.compress(json.dumps(obj,ensure_ascii=False).encode())
def bind(db,name,doc):
    tokens=richtext.SRC.findall(json.dumps(doc,ensure_ascii=False))
    richtext.bind(db,name,'archive','draft',tokens)
def before(db,user,f):
    k=item(f)
    if f['tab']=='theory':
        g,n=int(f.get('grade',10)),int(f['num'])
        row=texts.getrow(db,g,n)
        original=texts.original(n) if texts.bundled(g,n) else None
    else:
        row=db.execute('SELECT * FROM items WHERE id=? AND family=?',(int(f.get('key',0)),f['tab'])).fetchone()
        original=None
    docs=[json.loads(row[t]) for t in ('live','draft') if row and row[t]]
    if original and (not row or not row['live']):docs.insert(0,original)
    for doc in docs:
        binary=pack(doc)
        if db.execute('SELECT 1 FROM revisions WHERE item=? AND body=? LIMIT 1',(k,binary)).fetchone():continue
        i=db.execute('INSERT INTO revisions(item,stamp,body) VALUES(?,?,?)',(k,now(),binary)).lastrowid
        bind(db,'revision:'+str(i),doc)
    db.execute('DELETE FROM drafts WHERE uid=? AND item=?',(user['id'],k))
    bind(db,'autosave:%s:%s'%(user['id'],k),{})
def autosave(db,u,f):
    k=item(f)
    if f['tab']=='theory':
        g,n=int(f.get('grade',10)),int(f['edit'])
        row=texts.getrow(db,g,n)
        parser=richtext.Clean(db,theory=True)
        doc=dict(title=f['title'][:180],ch=int(f['ch']),body=parser.finish(f['html_body'])[0][0],num=int(f['num']))
    else:
        row=db.execute('SELECT * FROM items WHERE family=? AND id=?',(f['tab'],int(f['key']))).fetchone()
        fields,rich,images=richtext.prepare(db,f['tab'],f)
        doc={name:fields.get(name,'')[:n] for name,(_,n) in catalog.FIELDS[f['tab']].items()}
        doc.update(rich=rich,b=int(f.get('b') or 0))
    if int(f['modified'])!=(row['modified'] if row else 0):raise Problem('Có bản mới hơn. Hãy sao chép nội dung trước khi tải lại.',409)
    db.execute('INSERT OR REPLACE INTO drafts VALUES(?,?,?,?)',(u['id'],k,now(),pack(doc)))
    bind(db,'autosave:%s:%s'%(u['id'],k),doc)
    return dict(saved=True)
def editor(db,u,a):
    import admin
    k=item(a);uid=u['id'];tab=a['tab']
    data=None;links=''
    for i,t in db.execute('SELECT id,stamp FROM revisions WHERE item=? ORDER BY id DESC LIMIT 30',(k,)):
        links+=f'<a href="/admin?{h(urlencode(dict(a,restore=i)))}">#{i} · {when(t)}</a> '
    draft=db.execute('SELECT stamp,body FROM drafts WHERE uid=? AND item=?',(uid,k)).fetchone()
    if draft:links=f'<a href="/admin?{h(urlencode(dict(a,restore=0)))}">Tự lưu · {when(draft[0])}</a> '+links
    if 'restore' in a:
        i=int(a['restore'])
        row=db.execute('SELECT body FROM revisions WHERE id=? AND item=?',(i,k)).fetchone() if i else draft
        if not row:raise Problem('Không tìm thấy bản lưu.',404)
        data=json.loads(zlib.decompress(row[-1]))
        if tab!='theory' and i:data=catalog.raw_fields(tab,data)
        if tab=='theory' and not i:a=dict(a,num=data['num'])
    notice='<p class="flash">Đã mở trong trình soạn thảo. Kiểm tra rồi bấm Lưu nháp hoặc Xuất bản.</p>' if data else ''
    panel='<details><summary>Lịch sử chỉnh sửa và bản tự lưu</summary><div class="line5">'+(links or 'Chưa có phiên bản trước.')+'</div></details>'+notice
    return panel+(texts.edit(db,u,a,data) if tab=='theory' else admin.edit_form(db,u,a,admin.editrow(db,tab,int(a['edit'])),data))
