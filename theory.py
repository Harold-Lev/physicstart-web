"""Read-only textbook units. Only local files in the reviewed index are loaded."""
from functools import lru_cache
from html import escape as h
from pathlib import Path
import re
import json
from access import Problem
from drawings import icon
from storage import EXERCISES_PAUSED
from variants import norm

CHAPTERS = (
    'Chương I · Mở đầu',
    'Chương II · Động học',
    'Chương III · Động lực học',
    'Chương IV · Năng lượng, công, công suất',
    'Chương V · Động lượng',
    'Chương VI · Chuyển động tròn',
    'Chương VII · Biến dạng của vật rắn. Áp suất chất lỏng',
)
BOOK = {
    1: (0, 'Làm quen với Vật lí', 'atom'),
    2: (0, 'Các quy tắc an toàn trong phòng thực hành Vật lí', 'lab'),
    3: (0, 'Thực hành tính sai số trong phép đo. Ghi kết quả đo', 'book'),
    4: (1, 'Độ dịch chuyển và quãng đường đi được', 'planet'),
    5: (1, 'Tốc độ và vận tốc', 'practice'),
    6: (1, 'Thực hành: Đo tốc độ của vật chuyển động', 'lab'),
    7: (1, 'Đồ thị độ dịch chuyển – thời gian (d – t)', 'practice'),
    8: (1, 'Chuyển động biến đổi. Gia tốc', 'planet'),
    9: (1, 'Chuyển động thẳng biến đổi đều', 'atom'),
    10: (1, 'Sự rơi tự do', 'planet'),
    11: (1, 'Thực hành: Đo gia tốc rơi tự do', 'lab'),
    12: (1, 'Chuyển động ném', 'practice'),
    13: (2, 'Tổng hợp và phân tích lực. Cân bằng lực', 'magnet'),
    14: (2, 'Định luật 1 Newton', 'apple'),
    15: (2, 'Định luật 2 Newton', 'apple'),
    16: (2, 'Định luật 3 Newton', 'apple'),
    17: (2, 'Trọng lực và lực căng', 'planet'),
    18: (2, 'Lực ma sát', 'practice'),
    19: (2, 'Lực cản và lực nâng', 'bulb'),
    20: (2, 'Phương pháp giải bài toán Động lực học', 'book'),
    21: (2, 'Moment lực. Cân bằng của vật rắn', 'practice'),
    22: (2, 'Thực hành: Tổng hợp lực', 'lab'),
    23: (3, 'Năng lượng. Công cơ học', 'bulb'),
    24: (3, 'Công suất', 'bulb'),
    25: (3, 'Động năng, thế năng', 'atom'),
    26: (3, 'Cơ năng và định luật bảo toàn cơ năng', 'planet'),
    27: (3, 'Hiệu suất', 'lab'),
    28: (4, 'Động lượng', 'practice'),
    29: (4, 'Định luật bảo toàn động lượng', 'atom'),
    30: (4, 'Thực hành: Xác định động lượng của vật trước và sau va chạm', 'lab'),
    31: (5, 'Động học của chuyển động tròn đều', 'planet'),
    32: (5, 'Lực hướng tâm và gia tốc hướng tâm', 'planet'),
    33: (6, 'Biến dạng của vật rắn', 'magnet'),
    34: (6, 'Khối lượng riêng. Áp suất chất lỏng', 'lab'),
}


def inline(s):
    """A small, escaped subset of Markdown with typeset physical quantities."""
    def bold(match):
        value = match[1]
        attr = ' class="law"' if any(x in value for x in ('=', '≈', '≤', '≥', '⇒', '&gt;', '&lt;')) else ''
        return f'<strong{attr}>{value}</strong>'
    s = re.sub(r'\*\*([^*]+)\*\*', bold, h(s))
    s = re.sub(r'\*([^*]+)\*', r'<em>\1</em>', s)
    # Do not rely on combining vector glyphs or mathematical script fonts on phones.
    s = s.replace("𝒫", '<span class="power">P</span>')
    s = re.sub(r'([A-Za-z0-9])⃗',r'<span class="vec">\1</span>',s)
    indices=str.maketrans("₀₁₂₃₄₅₆₇₈₉ₓₙₜᵢ","0123456789xnti")
    s = re.sub(r'[₀-₉ₓₙₜᵢ]+',lambda m:'<sub>'+m[0].translate(indices)+'</sub>',s)
    s = re.sub(r'_(ngoại lực|lực không thế|cùng chiều|ngược chiều|\w+)',r'<sub>\1</sub>',s)
    return s.replace('</sub><sub>','')


@lru_cache(maxsize=1)
def appendix():
    rows = json.loads(Path(__file__).with_name('congthuc.json').read_text(encoding='utf-8'))
    head = ''.join(f'<th scope="col">{inline(x)}</th>' for x in rows[0])
    body = []
    for topic, *fields in rows[1:]:
        cells = ''.join(f'<td data-label="{h(label)}">{inline(val)}</td>'
                        for label,val in zip(rows[0][1:], fields))
        body.append(f'<tr><th scope="row">{inline(topic)}</th>{cells}</tr>')
    return ('<div class="paper reading reference"><table><thead><tr>'+head+
            '</tr></thead><tbody>'+''.join(body)+'</tbody></table></div>')


def bullets(group):
    items = []
    for line in group:
        if line.startswith('  - ') and items:
            items[-1][1].append(inline(line[4:]))
        else:
            items.append((inline(line.strip()[2:]),[]))
    out = []
    for label, nested in items:
        sub = '<ul>'+''.join('<li>'+t+'</li>' for t in nested)+'</ul>' if nested else ''
        out.append('<li>'+label+sub+'</li>')
    return '<ul>'+''.join(out)+'</ul>'


@lru_cache(maxsize=64)
def read(n):
    if n not in BOOK:
        raise Problem('Chưa có bài lý thuyết này.', 404)
    lines = Path(__file__).with_name(f'bai{n}.md').read_text(encoding='utf-8-sig').splitlines()
    rows = [s.rstrip() for s in lines if s.strip()]
    titles, blocks = [], []
    i = 0
    while i < len(rows):
        s = rows[i]
        i += 1
        if s.startswith('## '):
            titles.append(s[3:])
            blocks.append(f'<h2 id="muc-{len(titles)}">{inline(s[3:])}</h2>')
        elif s.startswith('### '):
            blocks.append('<h3>'+inline(s[4:])+'</h3>')
        elif s.startswith('= '):
            blocks.append('<p class="equation">'+inline(s[2:])+'</p>')
        elif s.lstrip().startswith('- '):
            start = i-1
            while i < len(rows) and rows[i].lstrip().startswith('- '):
                i += 1
            blocks.append(bullets(rows[start:i]))
        else:
            blocks.append('<p>'+inline(s)+'</p>')
    from terms import link_terms
    return titles, link_terms(''.join(blocks))


# Keep grade 10 URLs unchanged. Later grades have chapter anchors only.
PREVIEW_CHAPTERS = {
    '11': (
        ('Dao động', 'planet'),
        ('Sóng', 'atom'),
        ('Điện trường', 'magnet'),
        ('Dòng điện. Mạch điện', 'bulb'),
    ),
    '12': (
        ('Vật lí nhiệt', 'bulb'),
        ('Khí lí tưởng', 'lab'),
        ('Từ trường', 'magnet'),
        ('Vật lí hạt nhân', 'atom'),
    ),
}


def grade_links(active):
    from lessons import url
    links = []
    for grade in ('10', *PREVIEW_CHAPTERS):
        target = url('theory') if grade == '10' else url('theory', grade=grade)
        current = ' aria-current="page"' if grade == active else ''
        links.append(f'<a class="btn" href="{target}"{current}>Lớp {grade}</a>')
    return '<div class="grades" role="navigation" aria-label="Chọn lớp">' + ''.join(links) + '</div>'


def preview_grade(grade,book):
    from lessons import heading
    chapters = PREVIEW_CHAPTERS[grade]
    out = heading('Lý thuyết') + grade_links(grade)
    out += f'<div class="shelf">Vật lí {grade} · Kết nối tri thức · {len(chapters)} chương</div>'
    jumps, sections = [], []
    for i, (name, art) in enumerate(chapters, 1):
        label = 'Chương ' + ('I','II','III','IV')[i-1]
        jumps.append(f'<a href="#chuong-{i}" aria-label="{label} · {h(name)}">{label}</a>')
        entries=[(n,title) for n,(ch,title,_) in book.items() if ch==i-1]
        if entries:
            cards=''.join(f'<a class="paper unit" id="bai-{n}" href="/?p=theory&amp;grade={grade}&amp;b={n}">'
                          f'{icon(art)}<div>Bài {n}<h3>{h(title)}</h3></div>{icon("arrow")}</a>' for n,title in entries)
            sections.append(f'<h2 class="chapter-title" id="chuong-{i}">{label} · {h(name)}</h2><div class="chap-units">{cards}</div>')
            continue
        sections.append(f"""
            <section class="paper future-chapter" tabindex="-1" id="chuong-{i}" aria-labelledby="ten-{i}">
                {icon(art)}
                <div><h2 id="ten-{i}">{label} · {h(name)}</h2>
                <p>Nội dung đang cập nhật</p></div>
            </section>""")
    out += '<div class="jump-chapters" id="danh-sach-chuong">' + ''.join(jumps) + '</div>'
    return out + ''.join(sections) + '<a class="back" href="#danh-sach-chuong">↑ Về danh sách chương</a>'


def contents(args,book):
    from lessons import heading, badge, url, hidden
    term = args.get('s','').strip()[:100]
    q = norm(term)
    by_number = re.fullmatch(r'(?:bai\s*)?(\d+)',q)
    search = f"""<form class="search" role="search" action="/">
        {hidden(p='theory')}
        <input name="s" type="search" value="{h(term)}" maxlength="100"
               aria-label="Số hoặc tên bài lý thuyết" placeholder="Tìm theo số hoặc tên bài…">
        <button aria-label="Tìm">{icon('search')}</button></form>"""
    out = heading('Lý thuyết',search) + grade_links('10')
    out += f"""<div class="shelf">
        <span>Vật lí 10 · Kết nối tri thức · {len(book)} bài</span>
        <a class="btn small" href="{url('theory',ref='si')}">{icon('book')} Công thức và đơn vị SI</a></div>"""
    jumps, groups = [], []
    for ch, chapter in enumerate(CHAPTERS):
        label, name = chapter.split(' · ',1)
        units = []
        for n,(chapter_id,title,art) in book.items():
            if chapter_id != ch:
                continue
            if by_number:
                if n != int(by_number[1]):
                    continue
            elif q and q not in norm(f'Bài {n} {title}') and q not in norm(chapter):
                continue
            units.append(f"""<a class="paper unit" id="bai-{n}" href="{url('theory',b=n)}">
                {icon(art)}<div>{badge(f'Bài {n}', ('gold','mint','blue','rose')[ch%4])}
                <h3>{h(title)}</h3></div>{icon('arrow')}</a>""")
        if units:
            jumps.append(f'<a href="#chuong-{ch+1}">{h(label)}</a>')
            groups.append(f'<h2 class="chapter-title" id="chuong-{ch+1}">{h(chapter)}</h2>'
                          '<div class="chap-units">'+''.join(units)+'</div>')
    if term:
        out += f'<p class="intro">Kết quả cho “{h(term)}” · <a href="{url("theory")}">Xem tất cả</a></p>'
    else:
        jumps.append('<a class="map-jump" href="#so-do">Sơ đồ tư duy</a>')
    if len(jumps)>1:
        out += '<div class="jump-chapters">'+''.join(jumps)+'</div>'
    if not groups:
        out += '<p class="paper empty">Không tìm thấy bài. Thử số bài hoặc một phần tên bài nhé.</p>'
    from mindmap import render_map
    return out+''.join(groups)+('' if term else render_map())


def view(args,cfg,db=None,user=None):
    import texts
    import notebook
    from lessons import heading,link,badge,url
    grade=args.get('grade','10')
    if grade!='10' and grade not in PREVIEW_CHAPTERS:
        raise Problem('Chưa có lớp này.',404)
    g=int(grade)
    extra={} if g==10 else {'grade':grade}
    back_url=url('theory',**extra)
    if args.get('ref')=='si' and g==10:
        title='Công thức và đơn vị SI'
        back=f'<a class="back" href="{back_url}">{icon("back")} Tất cả bài lý thuyết</a>'
        return title,back+heading(title,badge('Phụ lục','mint'))+appendix()+back
    book=texts.listing(db,g)
    if not args.get('b') or (g!=10 and not book):
        if g==10:
            return 'Lý thuyết',contents(args,book)
        return 'Lý thuyết lớp '+grade,preview_grade(grade,book)
    n=int(args['b'])
    if n not in book:
        raise Problem('Chưa có bài lý thuyết này.',404)
    chapter,name,art=book[n]
    title=f'Bài {n} · {name}'
    if args.get('ex')=='1':
        return 'Gợi ý bài tập', (heading(f'Bài tập · Bài {n}')+
            '<section class="paper suggest-box"><h2>Nội dung đang cập nhật</h2>'+
            link('theory',f'Quay lại lý thuyết Bài {n}',b=n,**extra)+'</section>')
    doc=texts.published(db,g,n)
    if texts.bundled(g,n) and doc==texts.original(n):
        titles,body=read(n)
        names=list(map(inline,titles))
    else:
        titles,body=texts.headings(doc['body'])
        names=list(map(h,titles))
    toc=''.join(f'<a href="#muc-{i}">{t}</a>' for i,t in enumerate(names,1))
    if g==10:
        toc+=f'<a class="ref-link" href="{url("theory",ref="si")}">{icon("book")} Tra công thức và đơn vị SI</a>'
    contents_box=(f'<div class="paper contents" id="muc-luc"><h3>{icon("book")} Mục lục</h3>{toc}</div>'
                  if toc else '<div id="muc-luc"></div>')
    target=url('theory',b=n,ex=1,**extra)
    if g==10 and n in BOOK and not EXERCISES_PAUSED and cfg['practice']:
        target=url('lesson',b=n)
    keys=list(book)
    k=keys.index(n)
    prev=link('theory',f'← Bài {keys[k-1]}',b=keys[k-1],**extra) if k else ''
    nxt=link('theory',f'Bài {keys[k+1]} →',b=keys[k+1],**extra) if k+1<len(keys) else ''
    if g==10 and (n==34 or not nxt):
        nxt+='<a class="btn" href="/?p=theory#so-do">Sơ đồ tư duy →</a>'
    margin=notebook.controls(db,user,g,n,body) if user is not None else ''
    edit=(f'<a class="btn small" href="/admin?tab=theory&amp;grade={grade}&amp;edit={n}">Sửa lý thuyết</a>'
          if user and user['role']=='admin' else '')
    return title,f"""
    <a class="back" href="{back_url}#bai-{n}">{icon('back')} Tất cả bài lý thuyết</a>
    <div class="reader">{badge('Lớp '+grade+' · '+texts.chapters(g)[chapter],'blue')} {edit}<h1>{h(title)}</h1>
    {contents_box}{margin}
    <article class="paper reading rich-view" id="lesson-text">{body}</article>
    <section class="paper suggest-box"><h2>Gợi ý bài tập</h2>
    <a class="btn red" href="{target}">Bài tập Bài {n} {icon('arrow')}</a></section>
    <div class="buttons reader-nav">{prev}<a href="#muc-luc">Về đầu bài</a>{nxt}</div></div>"""
