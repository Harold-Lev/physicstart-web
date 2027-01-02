"""Only link a published KNTT lesson whose title still matches the intended unit."""
from html import escape as h
import texts, re
from variants import norm
from . import listing
expected={10:{6:'đo tốc độ',10:'rơi tự do',11:'gia tốc rơi',12:'chuyển động ném',28:'động lượng',29:'bảo toàn động lượng',33:'biến dạng|hooke'},
11:{1:'dao động',2:'dao động',12:'giao thoa',13:'sóng dừng',23:'điện trở|ohm|ôm'},
12:{9:'boyle|bôi lơ|đẳng nhiệt',10:'charles|sác lơ|đẳng áp',14:'từ trường',16:'cảm ứng điện từ|từ thông',23:'phóng xạ'}}
def publications(db,cfg):
    books={g:texts.listing(db,g) for g in expected} if cfg['theory'] else {}
    ds=listing(db)
    for d in ds:
        g=d['grade']
        d['available']=[]
        for n in d['lessons']:
            entry=books.get(g,{}).get(n)
            if not entry or d['book']!='KNTT':continue
            text=norm(entry[1])
            desired=expected[g].get(n) if d['id'][:2] in ('10','11','12') else None
            if desired and not any(norm(x) in text for x in desired.split('|')):continue
            if d.get('titles',{}).get(str(n)) and norm(d['titles'][str(n)])!=text:continue
            d['available'].append(n)
    return ds
def card(d,number=None,split=False):
    i=d['id']
    url='/?p=lab&amp;id='+i+'&amp;mode='
    extra=f'<a href="/?p=workspace&amp;pair={i}&amp;grade={d["grade"]}&amp;b={number}">Vừa đọc vừa thử</a>' if split else ''
    return f'''<article class="ps62 box62 related62"><small>LỚP {d['grade']}　·　BÀI {', '.join(map(str,d['lessons']))}　·　{d['minutes']} phút</small>
    <div class="intro62"><img alt="" loading="lazy" src="/lab-api?op=cover&amp;id={i}&amp;v={d['version']}" width="170" height="99">
    <div><h2>{h(d['title'])}</h2><p>{h(d['goal'])}</p></div></div>
    <div class="row62"><a class="primary62" href="{url}observe">Quan sát</a><a href="{url}practice">Thực hành</a><a href="{url}explore">Khám phá tự do</a>{extra}</div></article>'''
def related(db,a,cfg,content):
    if not cfg['lab'] or a.get('ref'):return content
    g=int(a.get('grade',10))
    ids={}
    for d in publications(db,cfg):
        if d['grade']==g:
            for n in d['available']:ids.setdefault(n,[]).append(d)
    if 'id="lesson-text"' in content:
        n=int(a['b'])
        if n in ids:
            end='<section id="labs62"><h2>Thí nghiệm theo bài học</h2>'+''.join(card(d,n,cfg['workspace'] and a.get('pane')!='1') for d in ids[n])+'</section>'
            content=content.replace('<section class="paper suggest-box">',end+'<section class="paper suggest-box">')
        if n==3 and g==10:content+='<a class="btn" href="/?p=lab#measure60">Công cụ sai số</a>'
    else:
        for n,ds in ids.items():
            content=re.sub('(<a [^>]*id="bai-'+str(n)+'"[^>]*>.*?)(</a>)',r'\1<small class="badge mint">'+str(len(ds))+r' thí nghiệm</small>\2',content,flags=re.S)
    return content
def home(db,cfg,content):
    quick=''.join(f'<a href="{url}">{label}</a>' for on,url,label in [
        (cfg['lab'],'/?p=lab&mode=library','Theo bài học'),(cfg['lab'],'/?p=lab','Mở bàn tự do'),(cfg['lab'],'/?p=lab&mode=mine','Thí nghiệm của tôi'),(cfg['lab'],'/?p=lab#measure60','Tính sai số'),(cfg['theory'],'/?p=theory&ref=si','Công thức SI'),(cfg['book'],'/?p=notepad','Ghi nhanh')] if on)
    if cfg['lab']:
        items=publications(db,cfg)
        row=db.execute('SELECT grade,num FROM track ORDER BY stamp DESC LIMIT 1').fetchone()
        if row:items.sort(key=lambda d:not (row[0]==d['grade'] and row[1] in d['available']))
        if items:
            target='<div class="twins5">'
            content=content.replace(target,'<div id="resume62"></div>'+target,1)
            content=content.replace('<div class="stack">','<div class="stack">'+card(items[0]),1)
    return '<div class="frame62"><aside class="ps62 box62 quick62"><h3>Truy cập nhanh</h3>'+quick+'</aside><div class="center62">'+content+'</div><aside id="progress62"></aside></div>'

