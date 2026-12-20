"""Read-only textbook units. Only local files in the reviewed index are loaded."""
from functools import lru_cache
from html import escape as h
from pathlib import Path
import re
from access import Problem
from drawings import icon
from storage import EXERCISES_PAUSED

CHAPTERS = ('Chương I · Mở đầu', 'Chương II · Động học')
BOOK = {
    1: (0, 'Làm quen với Vật lí', 'atom'),
    2: (0, 'Các quy tắc an toàn trong phòng thực hành Vật lí', 'bulb'),
    3: (0, 'Thực hành tính sai số trong phép đo. Ghi kết quả đo', 'lab'),
    4: (1, 'Độ dịch chuyển và quãng đường đi được', 'planet'),
}


def inline(s):
    s = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', h(s))
    return re.sub(r'\*([^*]+)\*', r'<em>\1</em>', s).replace('_dc', '<sub>dc</sub>')


def grid(rows):
    def row(text, tag):
        cells = text.strip('|').split('|')
        return '<tr>' + ''.join(f'<{tag}>{inline(v.strip())}</{tag}>' for v in cells) + '</tr>'
    return ('<div class="scrolltable" tabindex="0" role="region" aria-label="Bảng so sánh">'
            '<table><thead>' + row(rows[0], 'th') + '</thead><tbody>' +
            ''.join(row(r, 'td') for r in rows[2:]) + '</tbody></table></div>')


@lru_cache(maxsize=32)
def read(n):
    if n not in BOOK:
        raise Problem('Chưa có bài lý thuyết này.', 404)
    lines = Path(__file__).with_name(f'bai{n}.md').read_text(encoding='utf-8-sig').splitlines()
    rows = [s.strip() for s in lines if s.strip()]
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
        elif s.startswith(('|','- ')):
            token = '|' if s[0]=='|' else '- '
            start = i-1
            while i < len(rows) and rows[i].startswith(token):
                i += 1
            group = rows[start:i]
            if token=='|':
                blocks.append(grid(group))
            else:
                blocks.append('<ul>'+''.join('<li>'+inline(r[2:])+'</li>' for r in group)+'</ul>')
        else:
            blocks.append('<p>'+inline(s)+'</p>')
    return titles, ''.join(blocks)


def view(args, cfg):
    from lessons import heading, link, badge, url
    if not args.get('b'):
        out = heading('Lý thuyết', badge('Vật lí 10','blue'))
        for chapter, title in enumerate(CHAPTERS):
            out += f'<h2 class="chapter-title">{h(title)}</h2>'
            for n, (ch, name, art) in BOOK.items():
                if ch != chapter:
                    continue
                out += f"""<a class="paper unit" href="{url('theory',b=n)}">
                    {icon(art)}<div>{badge(f'Bài {n}', 'gold' if not chapter else 'mint')}
                    <h3>{h(name)}</h3></div>{icon('arrow')}</a>"""
        return 'Lý thuyết', out
    n = int(args['b'])
    if n not in BOOK:
        raise Problem('Chưa có bài lý thuyết này.',404)
    chapter, name, art = BOOK[n]
    title = f'Bài {n} · {name}'
    if args.get('ex')=='1':
        return 'Gợi ý bài tập', (heading(f'Bài tập · Bài {n}') +
            '<section class="paper suggest-box"><h2>Nội dung đang cập nhật</h2>' +
            link('theory', f'Quay lại lý thuyết Bài {n}',b=n) + '</section>')
    titles, body = read(n)
    toc = ''.join(f'<a href="#muc-{i}">{inline(t)}</a>' for i,t in enumerate(titles,1))
    if EXERCISES_PAUSED or not cfg['practice']:
        target = url('theory', b=n, ex=1)
    else:
        target = url('lesson', b=n)
    keys = list(BOOK)
    k = keys.index(n)
    prev = link('theory', f'← Bài {keys[k-1]}', b=keys[k-1]) if k else ''
    nxt = link('theory', f'Bài {keys[k+1]} →', b=keys[k+1]) if k+1<len(keys) else ''
    return title, f"""
    <a class="back" href="{url('theory')}">{icon('back')} Tất cả bài lý thuyết</a>
    <div class="reader">{badge(CHAPTERS[chapter],'blue')}<h1>{h(title)}</h1>
    <div class="paper contents" id="muc-luc"><h3>{icon('book')} Mục lục</h3>{toc}</div>
    <article class="paper reading">{body}</article>
    <section class="paper suggest-box"><h2>Gợi ý bài tập</h2>
    <a class="btn red" href="{target}">Bài tập Bài {n} {icon('arrow')}</a></section>
    <div class="buttons reader-nav">{prev}<a href="#muc-luc">Về mục lục</a>{nxt}</div></div>"""
