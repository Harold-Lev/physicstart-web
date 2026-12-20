"""Versioned publication. Drafts never enter the public catalogue or Newton's index."""
import json
import re
from threading import Lock
from content import BANK,TITLES,PAGES,HINTS,question_code
from glossary import NOTES
from storage import get
from variants import norm,issue,expand,values,parameters

KINDS={'mc':'Trắc nghiệm','tf':'Đúng / Sai','short':'Trả lời ngắn'}
FAMILIES={'lesson':'Bài học','question':'Câu hỏi','knowledge':'Kiến thức Newton','post':'Bảng tin'}
STATES={'published':'Đã xuất bản','draft':'Bản nháp','hidden':'Đã ẩn','deleted':'Thùng rác'}
# Field label, maximum number of characters. Larger fields use a textarea.
FIELDS={
 'lesson':{'title':('Tên bài',180),'pages':('Trang sách',30),'order':('Thứ tự hiển thị',6),
           'theory':('Lý thuyết',12000),'focus':('Kiến thức trọng tâm',5000),
           'formula':('Công thức',2000),'example':('Ví dụ',3000)},
 'question':{'kind':('Dạng câu',8),'tag':('Chủ đề',100),'stem':('Đề bài',1200),
             'answer':('Đáp án đúng',600),'distract':('Các phương án sai',1000),
             'why':('Lời giải',1800),'hint':('Gợi ý',1000),'note':('Chú thích thuật ngữ',1600),
             'feedback':('Giải thích riêng từng phương án sai',3200),
             'working':('Newton · Dòng đầu là công thức, dòng sau là bước thay số',1200)},
 'knowledge':{'title':('Tên khái niệm hoặc câu hỏi',180),'aliases':('Từ khóa và từ đồng nghĩa',500),
              'definition':('Định nghĩa hoặc câu trả lời',1800),'simple':('Giải thích dễ hiểu',1200),
              'detail':('Giải thích chi tiết',2000),'formula':('Công thức',900),'unit':('Đơn vị',150),
              'example':('Ví dụ',1200),'mistake':('Lỗi thường gặp',900),'related':('Mã câu luyện tập',30),
              'patterns':('Mẫu trả lời bổ sung',1500)},
 'post':{'kind':('Loại tin',16),'title':('Tiêu đề',180),'body':('Nội dung',4000)}
}
REQUIRED={'lesson':('title',),'question':('stem','tag','answer','why'),
          'knowledge':('title','definition'),'post':('title','body')}
CODE=re.compile(r'\bb(\d{1,7})\s*[-–]?\s*c(\d{1,7})\b',re.I)

def dumps(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':'))

def bootstrap(db):
    from knowledge import articles,WORKINGS
    def add(f,b,i,obj):
        data=dumps(obj)
        db.execute("INSERT INTO items(family,b,i,state,live,rev) VALUES(?,?,?,'published',?,1)",(f,b,i,data))
        if f=='question':
            db.execute('INSERT INTO versions VALUES(?,?,1,?)',(b,i,data))
    for b,items in BANK.items():
        add('lesson',b,0,dict(title=TITLES[b-1],pages=PAGES[b-1],order=str(b),
                              theory='',focus='',formula='',example=''))
        for i,q in enumerate(items):
            add('question',b,i,dict(q,working=WORKINGS.get((b,i+1),''),hint=HINTS.get(question_code(b,i),''),note=NOTES[q['tag']]))
    for i,(b,article) in enumerate(articles(),1):
        add('knowledge',b,i,article)

def raw_fields(family,obj):
    if family!='question':
        return obj
    distract=obj.get('distract',[])
    return dict(obj,answer='~'.join(obj.get('answers',[])),distract='~'.join(distract),
                feedback='~'.join(obj.get('errors',{}).get(x,'') for x in distract).rstrip('~'))

def parse(family,form,required=True):
    doc={}
    for key,(label,limit) in FIELDS[family].items():
        val=form.get(key,'').strip().replace('\r\n','\n')
        if len(val)>limit or '\0' in val:
            raise ValueError(f'{label} không hợp lệ hoặc vượt {limit} ký tự.')
        if required and key in REQUIRED[family] and not val:
            raise ValueError(f'Cần nhập {label.lower()}.')
        doc[key]=val
    if family=='lesson':
        if not re.fullmatch('[0-9]{1,6}',doc['order'] or '0'):
            raise ValueError('Thứ tự phải là số nguyên không âm.')
        doc['order']=doc['order'] or '0'
    if family=='post' and doc['kind'] not in ('notice','update'):
        raise ValueError('Loại bản tin không hợp lệ.')
    if required and family=='knowledge' and not norm(doc['title']):
        raise ValueError('Tên khái niệm cần có chữ hoặc số.')
    if family=='knowledge' and doc['related'] and not CODE.fullmatch(doc['related']):
        raise ValueError('Hãy điền một mã câu như B03-C041.')
    if family!='question':
        return doc
    kind=doc['kind']
    if kind not in KINDS:
        raise ValueError('Dạng câu phải là mc, tf hoặc short.')
    for key in ('stem','why','hint','answer','distract','feedback','working'):
        expand(doc[key],values(2)[0])
    if any(x in doc['tag'] for x in '{}'):
        raise ValueError('Chủ đề không dùng biến.')
    answers=[x.strip() for x in doc.pop('answer').split('~')]
    distract=[x.strip() for x in doc.pop('distract').split('~')] if doc['distract'] else []
    notes=[x.strip() for x in doc.pop('feedback').split('~')] if doc['feedback'] else []
    if required:
        if not all(answers) or not all(distract) or len(answers)>20:
            raise ValueError('Kiểm tra các đáp án trống hoặc quá nhiều đáp án.')
        if kind=='mc':
            if not 1<=len(distract)<=5 or len(answers)!=1 or len(notes)>len(distract):
                raise ValueError('Trắc nghiệm cần 1 đáp án đúng và 1–5 phương án sai, cách nhau bằng ~.')
        elif distract or notes:
            raise ValueError('Chỉ trắc nghiệm dùng phương án sai và giải thích riêng.')
        if kind=='tf':
            if len(answers)!=1 or norm(answers[0]) not in ('dung','sai'):
                raise ValueError('Câu đúng sai phải có đáp án Đúng hoặc Sai.')
            answers=['Đúng' if norm(answers[0])=='dung' else 'Sai']
        if kind=='short' and any(len(x)>150 for x in answers):
            raise ValueError('Mỗi đáp án ngắn tối đa 150 ký tự.')
    doc.update(answers=answers,distract=distract,errors={x:y for x,y in zip(distract,notes) if y})
    if required and kind=='mc':
        check_options(answers+distract)
    return doc

def check_options(opts):
    # Check every possible a/g combination, not just the preview seed.
    for a in range(8,27):
        for g in range(1,6):
            sample=parameters(a,g)
            values_seen={expand(t,sample).strip().casefold() for t in opts}
            if len(values_seen)!=len(opts):
                raise ValueError('Phương án trùng nhau ở một bộ số liệu.')
            if not any('{' in t for t in opts):
                return

def save(db,family,b,doc,action,row=None):
    if action not in ('draft','publish'):
        raise ValueError()
    if row is None:
        if family=='lesson':
            b=db.execute("SELECT coalesce(max(b),0)+1 FROM items WHERE family='lesson'").fetchone()[0]
            i=0
        else:
            if family=='post':
                b=0
            elif b and not db.execute("SELECT 1 FROM items WHERE family='lesson' AND b=?",(b,)).fetchone():
                raise ValueError('Không tìm thấy bài học.')
            if family=='question' and b<1:
                raise ValueError('Hãy chọn một bài học.')
            i=db.execute('SELECT coalesce(max(i),-1)+1 FROM items WHERE family=? AND b=?',(family,b)).fetchone()[0]
        key=db.execute("INSERT INTO items(family,b,i,state) VALUES(?,?,?,'draft')",(family,b,i)).lastrowid
        row=db.execute('SELECT * FROM items WHERE id=?',(key,)).fetchone()
    key=row['id']
    data=dumps(doc)
    if action=='draft':
        db.execute('UPDATE items SET draft=?,modified=modified+1 WHERE id=?',(data,key))
    else:
        rev=row['rev']+1
        if family=='question':
            db.execute('INSERT INTO versions VALUES(?,?,?,?)',(row['b'],row['i'],rev,data))
        db.execute("""UPDATE items SET state='published',live=?,draft=NULL,rev=?,modified=modified+1
                      WHERE id=?""",(data,rev,key))
        invalidate(db)
    return key

def invalidate(db):
    db.execute("UPDATE config SET v=CAST(v AS INTEGER)+1 WHERE k='generation'")

def version(db,b,i,rev):
    row=db.execute('SELECT body FROM versions WHERE b=? AND i=? AND rev=?',(b,i,rev)).fetchone()
    if not row:
        raise ValueError('Không tìm thấy phiên bản câu hỏi.')
    return json.loads(row[0])

class Catalog:
    def __init__(self,db,key):
        self.key=key
        self.lessons={}
        self.bank={}
        self.knowledge={}
        self.posts=[]
        rows=db.execute("SELECT id,family,b,i,rev,live FROM items WHERE state='published' ORDER BY b,i").fetchall()
        for k,f,b,i,rev,body in rows:
            if f=='lesson':
                self.lessons[b]=json.loads(body)
        self.lessons=dict(sorted(self.lessons.items(), key=lambda x:(int(x[1]['order']),x[0])))
        self.bank={b:{} for b in self.lessons}
        for k,f,b,i,rev,body in rows:
            if b and b not in self.lessons:
                continue
            if f=='question':
                self.bank[b][i]=dict(json.loads(body),rev=rev)
            elif f=='knowledge':
                self.knowledge[k]=dict(json.loads(body),b=b)
            elif f=='post':
                self.posts.append(json.loads(body))
        self.posts.reverse()
        self.total=sum(map(len,self.bank.values()))
        self.index=None

    def title(self,b):
        return f"Bài {b} · {self.lessons[b]['title']}"

    def has(self,b,i):
        return i in self.bank.get(b,{})

    def issue(self,b,i,seed):
        return issue(b,i,seed,self.bank[b][i])

_cache=None
_lock=Lock()

def current(db):
    global _cache
    key=(get(db,'instance'),get(db,'generation'))
    with _lock:
        if _cache is None or _cache.key!=key:
            _cache=Catalog(db,key)
        return _cache
