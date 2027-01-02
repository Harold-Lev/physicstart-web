"""Process-local inverted index for published lessons. Private rows never enter shared caches."""
import re,difflib,threading
from html import escape as h,unescape
from urllib.parse import urlencode
from storage import get,now
from variants import norm
from hub import panel,select,pager,count
import journal,texts,theory,mindmap,terms
TYPES={'experiment':'Thí nghiệm theo bài học','instrument':'Dụng cụ','private':'Bàn riêng trên máy','tool':'Công cụ học tập','lesson':'Bài học và chương','text':'Lý thuyết','formula':'Công thức','term':'Thuật ngữ','map':'Sơ đồ tư duy','note':'Ghi chú','saved':'Đã lưu'}
cache={}
lock=threading.Lock()
def words(s):
    return norm(s).split()+re.findall(r'[α-ωΔΩ≈≤≥=]',s.lower())
def build(db):
    rows=[];idx={};suggest=set(terms.WORDS)
    def add(g,k,title,content,url):
        i=len(rows)
        rows.append(((g,k,title,content,url),norm(content)))
        for token in set(words(content)):idx.setdefault(token,set()).add(i)
    for g in (10,11,12):
        for i,ch in enumerate(texts.chapters(g),1):
            add(g,'lesson',f'Lớp {g} · '+ch,ch,f'/?p=theory&grade={g}#chuong-{i}')
        for n,(ch,name,_) in texts.listing(db,g).items():
            base=f'/?p=theory&grade={g}&b={n}'
            title=f'Lớp {g} · Bài {n} · {name}'
            suggest.add(name)
            add(g,'lesson',title,title+' · '+texts.chapters(g)[ch],base)
            html=texts.published(db,g,n)['body']
            for j,block in enumerate(re.split('(?=<h2[ >])',html)):
                dest=base+(f'#muc-{j}' if j else '')
                data=' '.join(texts.plain(re.sub(r'</(p|h[23]|li|td|div)>',r'</\1> ',block)).split())
                if data:add(g,'text',title,data,dest)
                for meaning,term in re.findall(r'data-meaning="([^"]*)"[^>]*>(.*?)</',block,re.S):
                    add(g,'term',title,texts.plain(term)+' · '+unescape(meaning),dest)
            for j,item in enumerate(journal.formulas(html)):add(g,'formula',title,item,base+'#formula-'+str(j))
    for j,item in enumerate(journal.formulas(theory.appendix().split('<tbody>')[1])):
        add(10,'formula','Công thức và đơn vị SI',item,'/?p=theory&ref=si#formula-'+str(j))
    for n,text in mindmap.RECAP.items():
        ch,name,_=theory.BOOK[n]
        add(10,'map','Sơ đồ tư duy · '+name,'Sơ đồ tư duy · '+name+' · '+texts.plain(theory.inline(text)),f'/?p=theory&grade=10#on-{ch+1}')
    return rows,idx,sorted(suggest)
def index(db):
    key=get(db,'instance'),db.execute('SELECT count(*),sum(modified) FROM texts').fetchone()[:]
    with lock:
        if key not in cache:
            cache.clear();cache[key]=build(db)
        return cache[key]
def snippet(text,tokens):
    bits=re.split(r'(\w+|[≈=≤≥])',text)
    found=[i for i,x in enumerate(bits) if (norm(x) in tokens or x.lower() in tokens) and x]
    j=max(0,(found[0] if found else 0)-15)
    return ('…' if j else '')+''.join('<mark>'+h(x)+'</mark>' if i in found else h(x) for i,x in enumerate(bits[j:j+80],j))+('…' if len(bits)>j+80 else '')
def search(db,a,cfg):
    q=' '.join(a.get('s','').split())[:100];g=int(a.get('grade') or 0);k=a.get('type')
    if q:db.execute('INSERT OR REPLACE INTO queries VALUES(?,?)',(q,now()))
    db.commit()
    rows,idx,suggestions=index(db) if cfg['theory'] else ([],{},[])
    recent=list(db.execute('SELECT term FROM queries ORDER BY stamp DESC,rowid DESC LIMIT 8'))
    hints=''.join('<option value="'+h(x)+'">' for x in suggestions)
    out=panel(f"""<form class="line5"><input type="hidden" name="p" value="find"><label>Từ khóa<input name="s" list="ideas5" autocomplete="off" required type="search" maxlength="100" placeholder="Ví dụ, vận tốc" value="{h(q)}"></label>
     <datalist id="ideas5">{hints}</datalist>{select('grade',{'':'Mọi lớp',10:'Lớp 10',11:'Lớp 11',12:'Lớp 12'},g)}
     {select('type',{'':'Mọi nội dung',**TYPES},k)}<button class="btn red">Tìm kiếm</button></form>
     <div class="line5">"""+' '.join(f'<a href="/?p=find&amp;{urlencode(dict(s=t))}">{h(t)}</a>' for t, in recent)+('<button class="plain" data-clear="queries">Xóa lịch sử tìm kiếm</button>' if recent else '')+'</div>')
    if cfg['lab'] and not k or cfg['lab'] and k=='private':
        out+='<section class="ps62" id="privateFind62"></section>'
    if not q:return out
    phrase=norm(q)
    tokens=words(q)[:15];results=[];matches=set();possible=None
    if cfg['tutor']:out+=f'<a class="btn" href="/?p=tutor&amp;{urlencode(dict(ask=q))}">Hỏi Newton về “{h(q)}”</a>'
    for word in tokens:
        candidates=[word] if word in idx else difflib.get_close_matches(word,idx,3,cutoff=.68) if len(word)>=3 else []
        part=set()
        for w in candidates:part.update(idx[w]);matches.add(w)
        possible=part if possible is None else possible & part
    def include(row,plain=None):
        grade,kind,title,content,url=row
        if (g and grade!=g) or (k and k!=kind):return
        results.append((list(TYPES).index(kind),phrase not in (plain if plain is not None else norm(content)),len(content),row))
    if cfg['lab']:
        from lab62 import listing,read
        names=read('rules')['catalog']
        for d in listing(db):
            text=d['title']+' '+d['topic']+' '+d['goal']+' lớp '+str(d['grade'])+' chương '+d['chapter']+' '+d['id']+' '+' '.join('bài '+str(x) for x in d['lessons'])+' '+' '.join(names[x]['name']+' '+str(x).zfill(3) for x in d['tools'])
            if tokens and all(w in norm(text) for w in tokens):
                include((d['grade'],'experiment','Lớp '+str(d['grade'])+' · '+d['title'],text,'/?p=lab&mode=observe&id='+d['id']))
        for i,obj in enumerate(names[1:],1):
            name=str(i).zfill(3)+' · '+obj['name']
            if tokens and all(w in norm(name) for w in tokens):include((g,'instrument',name,obj['tip'],'/?p=lab&tool62='+str(i)))
        if cfg['theory'] and phrase in ('lo xo','hooke','dinh luat hooke','031') and 33 in texts.listing(db,10):
            include((10,'lesson','Lớp 10 · Bài 33 · '+texts.listing(db,10)[33][1],'Lò xo · Định luật Hooke','/?p=theory&grade=10&b=33'))
    import kit
    for key,name in kit.enabled(cfg).items():
        text='Công cụ học tập '+name+' '+kit.DETAILS[key][0]+' '+dict(calc='calculator',flash='thẻ ghi nhớ flashcard',pad='vẽ hình',units='SI',graph='hàm số đồ thị')[key]
        if tokens and all(x in norm(text) for x in tokens):include((g,'tool',name,text,'/?p=tools&tool='+key))
    for i in sorted(possible or []):include(*rows[i])
    if cfg.get('book',1) and k in ('note','saved','',None):
        for row in db.execute('SELECT * FROM margin WHERE removed=0'):
            text=row['quote']+' '+row['note']
            source_tokens=norm(text).split()
            if tokens and all(x in source_tokens or len(x)>3 and difflib.get_close_matches(x,source_tokens,1,.78) for x in tokens):
                include((row['grade'],'saved' if row['source'] else 'note',journal.KINDS[row['kind']],text,journal.source(row)))
    if 'pg' not in a:
        # Only exact matches to a curated, shipped physics vocabulary can reach analytics.
        safe={norm(x):x for x in [*terms.WORDS,*(v[1] for v in theory.BOOK.values()),'công thức','điện trường','sóng','quang học','gia tốc','lực','vận tốc','sơ đồ tư duy']}
        if phrase in safe:
            count(db,'Tìm kiếm' if possible else 'Không tìm thấy',safe[phrase]);db.commit()
    if not results:return out+'<div id="emptyFind62">'+panel('Chưa có kết quả. Thử rút ngắn từ khóa hoặc bỏ bộ lọc.')+'</div>'
    start=20*(max(1,int(a.get('pg',1)))-1);group=None
    out+=f'<p>{len(results)} kết quả</p>'
    for _,_,_,(grade,kind,title,content,url) in sorted(results)[start:start+20]:
        if group!=kind:group=kind;out+='<h2>'+TYPES[kind]+'</h2>'
        out+=panel(f'<a href="{h(url)}">{h(title)}</a><p>{snippet(content,matches|set(tokens))}</p>')
    return out+pager(a,len(results))
