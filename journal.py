"""A single margin table drives the reader, private library and saved objects."""
import datetime as dt
import re,sqlite3,hashlib
from html import escape as h
from access import Problem
from hub import one,select,form,pager,panel,when,person
from notebook import PALETTE
from storage import now,TZ
from lessons import hidden
from variants import norm
import texts,theory
KINDS={'pad':'Giấy nháp','graph':'Đồ thị','note':'Đánh dấu','free':'Ghi chú tự do','lesson':'Bài học','map':'Sơ đồ tư duy','formula':'Công thức','answer':'Newton','clip':'Trích đoạn','exercise':'Bài tập'}
TABS={'all':'Tất cả ghi chú','paint':'Đã đánh dấu','saved':'Nội dung đã lưu','free':'Ghi chú tự do','pin':'Đã ghim','trash':'Thùng rác'}
def source(r):
    k=r['kind'];g=r['grade'];n=r['num']
    dest=f'/?p=theory&grade={g}&b={n}'
    if k in ('pad','graph'):return '/?p=tools&tool='+k+'&open='+r['source'].split('/')[-1]
    if k=='note':return dest+'#note-'+str(r['id'])
    if k=='lesson':return dest
    if k=='clip':return dest+'#clip-'+str(r['start'])
    if k=='map':return '/?p=theory&grade=10#so-do'
    if k=='formula':return (dest if n else '/?p=theory&ref=si')+'#formula-'+str(r['start'])
    if k=='answer':return '/?p=tutor&message='+r['source'].split('/')[-1]+'#msg-'+r['source'].split('/')[-1]
    return '/?p=book&item='+str(r['id'])
def formulas(body):
    # Same document order as .law, .equation or rows of the SI appendix.
    return [texts.plain(re.sub(r'</(?:th|td)>(?=<(?:th|td))',' · ',m[2])).strip() for m in re.finditer(r'<(strong class="law"|p class="equation"|tr)>(.*?)</(?:strong|p|tr)>',body,re.S)]
def star(db,f,cfg):
    key=f['source']
    parts=key.split('/')
    if parts[0]=='clip' and len(parts)==4:
        key+='/'+hashlib.sha256(f.get('quote','').encode()).hexdigest()[:16]
    found=db.execute('SELECT id,removed FROM margin WHERE source=?',(key,)).fetchone()
    if found:
        if f.get('keep') and not found[1]:return dict(saved=True)
        db.execute('UPDATE margin SET removed=1-removed,version=version+1,stamp=? WHERE id=?',(now(),found[0]))
        return dict(saved=bool(found[1]))
    k=key.split('/')[0]
    g=n=index=0
    if k=='answer' and cfg['tutor']:
        mid=key[7:]
        if not re.fullmatch('[a-f0-9]{24}',mid):raise Problem('Mã không đúng.')
        row=db.execute('SELECT a FROM chat WHERE mid=?',(mid,)).fetchone()
        if not row:raise Problem('Câu trả lời không còn trong lịch sử.')
        quote=row[0]
    elif k=='map' and key=='map' and cfg['theory']:g,quote=10,'Sơ đồ tư duy Vật lí 10'
    elif k in ('formula','lesson','clip') and cfg['theory']:
        _,grade,num,i=parts
        g,n,index=int(grade),int(num),int(i)
        if f['source']!=f'{k}/{g}/{n}/{index}' or index<0:raise Problem('Vị trí chưa hợp lệ.')
        if not n and k=='formula' and g==10:body=theory.appendix().split('<tbody>')[1]
        else:
            doc=texts.published(db,g,n)
            body=doc['body']
        if k=='formula':
            values=formulas(body)
            if index>=len(values):raise Problem('Công thức đã thay đổi.')
            quote=values[index]
        elif k=='clip':
            quote=f['quote']
            if not 0<len(quote)<=1200 or not texts.plain(body).startswith(quote,index):raise Problem('Vui lòng bôi chọn lại đoạn văn.')
        elif index==0:quote=doc['title']
        else:raise Problem('Mã bài chưa đúng.')
    else:raise Problem('Nội dung chưa hỗ trợ.')
    db.execute("""INSERT INTO margin(grade,num,start,quote,note,color,version,stamp,created,kind,source)
       VALUES(?,?,?,?,'','',1,?,?,?,?)""",(g,n,index,quote,now(),now(),k,key))
    return dict(saved=True)
def change(db,op,f,cfg):
    if op=='star':return star(db,f,cfg)
    if op=='folder':
        folder=int(f.get('folder',0))
        name=f.get('name','').strip()[:60]
        if f.get('remove')=='1' and folder:
            db.execute('UPDATE margin SET folder=0 WHERE folder=?',(folder,))
            db.execute('DELETE FROM folders WHERE id=?',(folder,))
        elif name:
            try:
                if folder:db.execute('UPDATE folders SET name=? WHERE id=?',(name,folder))
                else:db.execute('INSERT INTO folders(name) VALUES(?)',(name,))
            except sqlite3.IntegrityError:raise Problem('Tên thư mục đã được dùng.')
        else:raise Problem('Nhập tên thư mục.')
    if op in ('free','edit'):
        text=f.get('note','').strip()
        color=f.get('color','')
        if len(text)>1500 or color and color not in PALETTE:raise Problem('Kiểm tra màu và độ dài ghi chú.')
        if op=='free':
            if not text:raise Problem('Hãy viết nội dung ghi chú.')
            db.execute("""INSERT INTO margin(grade,num,start,quote,note,color,version,stamp,created,kind)
                         VALUES(0,0,0,'',?,'',1,?,?,'free')""",(text,now(),now()))
        else:
            r=db.execute('SELECT * FROM margin WHERE id=? AND removed=0',(int(f['id']),)).fetchone()
            if not r or r['version']!=int(f['version']):raise Problem('Ghi chú đã thay đổi. Vui lòng tải lại trang.',409)
            if not r['source'] and not text and (r['kind']=='free' or not color):raise Problem('Cần giữ nội dung hoặc màu.')
            db.execute('UPDATE margin SET note=?,color=?,stamp=?,version=version+1 WHERE id=?',(text,color,now(),r['id']))
    if op=='bulk':
        ids=list(set(int(x) for x in f['ids'].split(',') if x))
        if not 1<=len(ids)<=100:raise Problem('Chọn ít nhất một mục.')
        action={'pin':'pinned=1','unpin':'pinned=0','restore':'removed=0','trash':'removed=1','move':'folder=?'}.get(f['action'])
        if not action:raise Problem('Chọn thao tác.')
        args=[]
        if action=='folder=?':
            folder=int(f['folder'])
            if folder and not one(db,'SELECT count(*) FROM folders WHERE id=?',folder):raise Problem('Không có thư mục.')
            args.append(folder)
        db.executemany('UPDATE margin SET '+action+',stamp=?,version=version+1 WHERE id=?',[(*args,now(),i) for i in ids])
    return dict(saved=True)

def book(db,u,a):
    folders=dict(db.execute('SELECT id,name FROM folders ORDER BY name'))
    r=person(db,u['id'])
    colors={k:v+' · '+r[k] for k,v in PALETTE.items()}
    tab=a.get('tab','all')
    where=[{'trash':'removed=1','all':"removed=0 AND kind in ('note','free')",'paint':"removed=0 AND kind='note' AND color!=''",'saved':'removed=0 AND source IS NOT NULL','pin':'removed=0 AND pinned=1','free':"removed=0 AND kind='free'"}.get(tab,'removed=0')]
    params=[]
    if a.get('item'):
        where=['removed=0','id=?'];params=[int(a['item'])]
    chapters={}
    books={}
    for g in (10,11,12):
        for i,title in enumerate(texts.chapters(g)):chapters[f'{g}-{i}']=f'{g} · {title}'
        for n,(ch,name,_) in texts.listing(db,g).items():books[g,n]=(f'{g}-{ch}',name)
    for k in ('grade','num','folder','color'):
        if a.get(k):where.append(k+'=?');params.append(a[k])
    if a.get('chapter'):
        chapter=a['chapter']
        keys=[(g,n) for (g,n),(c,name) in books.items() if c==chapter]
        where.append('0' if not keys else '(grade,num) IN (VALUES '+','.join('(?,?)' for _ in keys)+')')
        params.extend(v for row in keys for v in row)
    for key,sign in [('since','>='),('until','<')]:
        if a.get(key):
            date=dt.datetime.fromisoformat(a[key]).replace(tzinfo=TZ)
            where.append('stamp'+sign+'?');params.append(int(date.timestamp())+86400*(key=='until'))
    if a.get('s'):
        db.create_function('normal',1,norm)
        where.append("instr(normal(note||' '||quote),?)>0");params.append(norm(a['s']))
    order={'lesson':'grade,num,start','created':'coalesce(created,stamp) DESC'}.get(a.get('sort'),'stamp DESC')
    sql=' FROM margin WHERE '+' AND '.join(where)
    count=one(db,'SELECT count(*)'+sql,*params)
    printing=a.get('print')=='1'
    sql+=' ORDER BY pinned DESC,'+order+',id DESC'
    if not printing:
        sql+=' LIMIT 20 OFFSET ?';params.append(20*(max(1,int(a.get('pg',1)))-1))
    links=' '.join(f'<a class="btn small {"red" if tab==k else ""}" href="/?p=book&amp;tab={k}">{v}</a>' for k,v in TABS.items())
    def choose(k,title,d):return f'<label>{title}'+select(k,{'':'Tất cả',**d},a.get(k))+'</label>'
    filters=choose('grade','Lớp',{g:g for g in (10,11,12)})+choose('chapter','Chương',chapters)+choose('color','Màu',colors)+choose('folder','Thư mục',{0:'Chưa phân loại',**folders})
    for k,title,typ in [('num','Số bài','number'),('since','Từ ngày','date'),('until','Đến ngày','date')]:
        filters+=f'<label>{title}<input type="{typ}" name="{k}" value="{h(a.get(k,""))}"></label>'
    filters+=select('sort',{'stamp':'Ngày sửa','created':'Ngày tạo','lesson':'Thứ tự bài'},a.get('sort'))
    folderui=form('folder','Tạo thư mục','<input name="name" required maxlength="60" placeholder="Tên thư mục">')
    for i,name in folders.items():
        folderui+=form('folder','Đổi tên',hidden(folder=i)+f'<input name="name" value="{h(name)}" required maxlength="60">',f'<button class="plain" type="button" data-remove-folder="{i}">Xóa thư mục</button>')
    out=panel(f"""<div class="line5">{links}</div>
      <form class="line5">{hidden(p='book',tab=tab)}<input type="search" name="s" placeholder="Tìm ghi chú, đoạn trích…" value="{h(a.get('s',''))}">
      <button class="btn">Tìm</button><details><summary>Lọc và sắp xếp</summary><div class="line5">{filters}<button class="btn">Áp dụng</button></div></details></form>
      <details><summary>+ Ghi chú tự do</summary>{form('free','Tạo ghi chú','<textarea name="note" maxlength="1500" required></textarea>')}</details>
      <details><summary>Thư mục cá nhân</summary>{folderui}</details>""")
    actions={'restore':'Khôi phục'} if tab=='trash' else {'move':'Chuyển đến','pin':'Ghim','unpin':'Bỏ ghim','trash':'Bỏ vào thùng rác'}
    from urllib.parse import urlencode
    out+=f"""<div class="line5 no5"><label><input type="checkbox" id="all5"> Chọn trang ({count} kết quả)</label>
      {select('batch',actions)}{select('dest',{0:'Chưa phân loại',**folders})}
      <button class="btn small" id="bulk5">Áp dụng</button>
      <button class="btn small" id="print5">In mục đã chọn</button>
      <a href="/?{h(urlencode(dict(a,print=1)))}">In kết quả</a><a href="/?p=book&amp;tab=full&amp;print=1">Xuất toàn bộ PDF</a></div>"""
    if printing:out+='<button class="btn" id="pdf5">In / Lưu PDF</button>'
    for row in db.execute('SELECT *'+sql,params):
        i=row['id'];k=row['kind'];g=row['grade'];n=row['num']
        name=KINDS[k]+(f' · Lớp {g} · Bài {n} · '+books.get((g,n),('','Bài đã ẩn'))[1] if n else '')
        goto=f'<a href="{h(source(row))}">Tới nội dung gốc →</a>' if k!='free' else ''
        labels=' · '.join(filter(None,['Đã ghim' if row['pinned'] else '',folders.get(row['folder']),colors.get(row['color'])]))
        out+=f"""<article class="paper panel5 entry5" id="entry-{i}" data-version="{row['version']}"><h3><input type="checkbox" class="pick5" value="{i}" aria-label="Chọn mục"> {h(name)}</h3>
          <small>{h(labels)} · {when(row['created'] or row['stamp'])}</small><blockquote class="q5 {row['color']}">{h(row['quote'])}</blockquote>
          <p class="multiline">{h(row['note'])}</p>{goto}"""
        if k in ('graph','pad') and tab!='trash':
            out+=f'<div data-attach="{k}" data-key="{h(row["source"].split("/")[-1])}"></div>'
        if tab!='trash' and not printing:
            fields=hidden(id=i,version=row['version'])+f'<textarea name="note" maxlength="1500">{h(row["note"])}</textarea>'
            if k=='note':fields+=select('color',{'':'Bỏ màu',**colors},row['color'])
            out+='<details><summary>Sửa ghi chú</summary>'+form('edit','Lưu',fields)+'</details>'
        out+='</article>'
    if not count:out+=panel('Chưa có mục nào ở đây. Hãy chọn một đoạn trong bài hoặc viết ghi chú tự do.')
    return out+('' if printing else pager(a,count))
