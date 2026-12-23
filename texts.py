"""Admin-managed textbook editions. Never overwrite the shipped Markdown files."""
from html import escape as h
from html.parser import HTMLParser
import json
import re
from access import Problem
import richtext
import theory
from storage import audit
from variants import norm


def chapters(grade):
    if grade==10:
        return theory.CHAPTERS
    if str(grade) not in theory.PREVIEW_CHAPTERS:
        raise Problem('Không có lớp này.',404)
    return tuple(f'Chương {i} · {name}' for i,(name,_) in zip(('I','II','III','IV'),theory.PREVIEW_CHAPTERS[str(grade)]))


def bundled(grade,n):
    return grade==10 and n in theory.BOOK


def original(n):
    ch,title,_=theory.BOOK[n]
    return dict(ch=ch,title=title,body=theory.read(n)[1])


def listing(db,grade):
    index=dict(theory.BOOK) if grade==10 else {}
    if db is not None:
        for n,ch,title in db.execute('SELECT num,chapter,title FROM texts WHERE grade=? AND shown=1',(grade,)):
            index[n]=(ch,title,index.get(n,(0,'','book'))[2])
    return dict(sorted(index.items(),key=lambda pair:(pair[1][0],pair[0])))


def getrow(db,grade,n):
    return db.execute('SELECT * FROM texts WHERE grade=? AND num=?',(grade,n)).fetchone()


def published(db,grade,n):
    chapters(grade)
    row=getrow(db,grade,n) if db is not None else None
    if row and row['shown']:
        return json.loads(row['live'])
    if bundled(grade,n):
        return original(n)
    raise Problem('Bài lý thuyết chưa được xuất bản.',404)


class BodyText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts=[]

    def handle_data(self,s):
        self.parts.append(s)


def plain(html):
    reader=BodyText()
    reader.feed(html)
    reader.close()
    return ''.join(reader.parts)


def headings(html):
    titles=[]
    def link(m):
        titles.append(plain(m[2]).strip() or 'Mục '+str(len(titles)+1))
        return f'<h2 id="muc-{len(titles)}"{m[1]}>{m[2]}</h2>'
    return titles,re.sub(r'<h2([^>]*)>(.*?)</h2>',link,html,flags=re.S)


def inventory(db,user,a):
    import admin as ui
    grade=int(a.get('grade',10))
    names=chapters(grade)
    rows={r['num']:r for r in db.execute('SELECT * FROM texts WHERE grade=?',(grade,))}
    current=set(rows)
    if grade==10:
        current.update(theory.BOOK)
    search=norm(a.get('s','')[:150])
    head=('<div class="tools">'+''.join(f'<a class="btn small" href="{ui.href("theory",grade=g)}"'+
         (' aria-current="page"' if g==grade else '')+f'>Lớp {g}</a>' for g in (10,11,12)))
    head+=f'<a class="btn red" href="{ui.href("theory",grade=grade,edit=0)}">+ Thêm lý thuyết</a></div>'
    head+=ui.search(a,ui.hidden(grade=grade))
    data=[]
    for n in sorted(current):
        r=rows.get(n)
        doc=json.loads(r['draft'] or r['live']) if r else original(n)
        if search and search not in norm(f'Bài {n} '+doc['title']+' '+names[doc['ch']]):
            continue
        status='Bản gốc' if bundled(grade,n) else 'Chưa xuất bản'
        actions=ui.link('theory','Sửa',grade=grade,edit=n)
        if r:
            if r['shown']:
                status='Đã xuất bản'
            elif r['live']:
                status='Bản gốc đang mở' if bundled(grade,n) else 'Đã ẩn'
            if r['draft']:
                status+=' · Có nháp'
            if r['shown']:
                actions+=ui.form(user,'theory',grade=grade,num=n,modified=r['modified'])
                actions+=ui.button('hide','Dùng bản gốc' if bundled(grade,n) else 'Ẩn',True,'small')+'</form>'
        if bundled(grade,n) or (r and r['shown']):
            actions+=f' · <a href="/?p=theory&amp;grade={grade}&amp;b={n}">Đọc</a>'
        data.append((f'Bài {n}',h(doc['title'])+'<br><small>'+h(names[doc['ch']])+'</small>',status,actions))
    start,pg=ui.paginate(dict(a,grade=grade),len(data))
    return head+ui.table(['Số bài','Tên bài','Trạng thái','Thao tác'],data[start:start+ui.PAGE])+pg


def edit(db,user,a,doc=None):
    import admin as ui
    grade,n=int(a.get('grade',10)),int(a.get('edit',0))
    names=chapters(grade)
    row=getrow(db,grade,n)
    if n and not row and not bundled(grade,n):
        raise Problem('Không tìm thấy bài.',404)
    if doc is None:
        doc=json.loads(row['draft'] or row['live']) if row else (original(n) if n else dict(ch=0,title='',body=''))
    out=ui.form(user,'theory',grade=grade,edit=n,modified=row['modified'] if row else 0)
    if n:
        out+=f'<p>Lớp {grade} · Bài {n}</p>'+ui.hidden(num=n)
    else:
        next_number=max(34 if grade==10 else 0, db.execute(
            'SELECT coalesce(max(num),0) FROM texts WHERE grade=?',(grade,)).fetchone()[0])+1
        out+=f'<label>Số bài lớp {grade}<input name="num" type="number" min="1" max="9999" value="{int(a.get("num",next_number))}" required></label>'
    out+='<label>Chương<select name="ch">'+ui.options(dict(enumerate(names)),doc['ch'])+'</select></label>'
    out+=f'<label>Tên bài<input name="title" maxlength="180" value="{h(doc["title"])}" required></label>'
    out+='<p class="fine">Dùng Tiêu đề mục để tạo mục lục. Chọn một từ, gạch chân rồi nhấn chuột phải lên từ đó để giải nghĩa. Trên điện thoại, dùng nút Giải nghĩa.</p>'
    out+=richtext.editor('body','Nội dung lý thuyết',plain(doc['body']),doc['body'],True)
    out+='<div class="buttons">'+ui.button('preview','Xem trước')+ui.button('draft')+ui.button('publish',confirm=True,style='red')+ui.link('theory','Hủy',grade=grade)+'</div></form>'
    return ui.panel(('Chỉnh sửa' if n else 'Thêm lý thuyết')+f' · Lớp {grade}',out)


def change(db,user,f):
    import admin as ui
    grade,n=int(f['grade']),int(f['num'])
    names=chapters(grade)
    op=f['op']
    if op not in ('draft','publish','preview','hide') or not 1<=n<=9999:
        raise Problem('Cần chọn số bài từ 1 đến 9999.')
    row=getrow(db,grade,n)
    target=int(f.get('edit',n if op=='hide' else 0))
    if not target and (row or bundled(grade,n)):
        raise Problem('Số bài đã có trong lớp này. Chọn số khác hoặc sửa bài đang có.',409)
    if target and (n!=target or (not row and not bundled(grade,n))):
        raise Problem('Không thể đổi số bài khi chỉnh sửa.',409)
    if int(f.get('modified',0))!=(row['modified'] if row else 0):
        raise Problem('Một phiên khác vừa sửa bài. Mở lại bài trước khi lưu.',409)
    owner=f'text:{grade}:{n}'
    if op=='hide':
        if not row:
            raise Problem('Chưa có bản đã đăng.',404)
        db.execute('UPDATE texts SET shown=0,modified=modified+1 WHERE grade=? AND num=?',(grade,n))
        richtext.bind(db,owner,'theory','hide')
    else:
        title=f.get('title','').strip()
        ch=int(f['ch'])
        if not 1<=len(title)<=180 or ch not in range(len(names)) or '\0' in title:
            raise Problem('Kiểm tra lại tên bài và chương.')
        cleaner=richtext.Clean(db,theory=True)
        if 'html_body' not in f:
            raise Problem('Cần bật JavaScript để lưu nội dung có định dạng.')
        markup,lines=cleaner.finish(f['html_body'])
        if op!='draft' and not (lines[0] or cleaner.images):
            raise Problem('Hãy thêm nội dung cho bài.')
        doc=dict(ch=ch,title=title,body=markup[0])
        if op=='preview':
            return ui.display(db,user,f,ui.panel('Xem trước · '+title,'<article class="reading">'+markup[0]+'</article>')+edit(db,user,f,doc))
        db.execute('INSERT OR IGNORE INTO texts(grade,num,modified) VALUES(?,?,0)',(grade,n))
        if op=='draft':
            db.execute('UPDATE texts SET draft=?, modified=modified+1 WHERE grade=? AND num=?',(json.dumps(doc,ensure_ascii=False),grade,n))
        else:
            db.execute('''UPDATE texts SET live=?,draft=NULL,shown=1,chapter=?,title=?,modified=modified+1
                        WHERE grade=? AND num=?''',(json.dumps(doc,ensure_ascii=False),ch,title,grade,n))
        richtext.bind(db,owner,'theory',op,cleaner.images)
    audit(db,user['name'],ui.TEXT[op],f'Lý thuyết {grade} · Bài {n}')
    return '/admin?tab=theory&grade='+str(grade)+'&saved=1&s=B%C3%A0i+'+str(n)
