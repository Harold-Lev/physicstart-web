"""PhysicStart Web • Views and study tools rendered on the server."""
import json
import math
import os
import re
import secrets
from html import escape as h
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from content import BANK, TITLES, PAGES, HINTS, question_code
from variants import norm, issue
from glossary import NOTES
from drawings import icon, brand, document

KINDS = {'mc': 'Trắc nghiệm', 'tf': 'Đúng / Sai', 'short': 'Trả lời ngắn'}
NAV = {'home': 'Trang chủ', 'find': 'Tìm bài', 'roadmap': 'Lộ trình học',
       'practice': 'Luyện tập', 'lab': 'Phòng thí nghiệm', 'tutor': 'Gia sư Newton'}
TOTAL = sum(map(len, BANK.values()))


def url(p, **kw):
    return '/?' + h(urlencode(dict(p=p, **kw)))


def link(p, label, style='', arrow=False, **kw):
    return (f'<a class="btn {style}" href="{url(p, **kw)}">{h(label)}'
            f'{icon("arrow") if arrow else ""}</a>')


def hidden(**kw):
    return ''.join(f'<input type="hidden" name="{k}" value="{h(str(v),quote=True)}">'
                   for k, v in kw.items())


def title(b):
    return f'Bài {b} · {TITLES[b-1]}'


def summary(b):
    return dict.fromkeys(q['tag'] for q in BANK[b])


def lesson_id(a):
    b = int(a.get('b', 1))
    if b not in BANK:
        raise ValueError()
    return b


def check_i(a, b):
    i = int(a['i'])
    if i not in range(len(BANK[b])):
        raise ValueError()
    return i


def respond(b, ask):
    tags=summary(b)
    key=max(tags,key=lambda k:len(set(norm(ask).split())&set(norm(k+' '+NOTES[k]).split())))
    hint=NOTES[key]
    if os.getenv('PHYSICSTART_MODEL') and os.getenv('OLLAMA_URL'):
        req=Request(os.environ['OLLAMA_URL'],data=json.dumps(dict(model=os.environ['PHYSICSTART_MODEL'],stream=False,prompt=f'Gợi mở ngắn bằng tiếng Việt. {title(b)}. Kiến thức: {hint}. Câu hỏi: {ask}')).encode(),headers={'Content-Type':'application/json'})
        try:
            with urlopen(req,timeout=25) as r:return str(json.load(r)['response'])
        except (OSError,KeyError,ValueError):pass
    return hint


def header(page, username, csrf):
    active = {'lesson': 'roadmap', 'q': 'practice', 'result': 'practice'}.get(page, page)
    menu = []
    for key, text in NAV.items():
        if page == 'home' and key not in ('home', 'find'):
            continue
        current = ' aria-current="page"' if key == active else ''
        menu.append(f'<a href="{url(key)}"{current}>{text}</a>')
    return f"""
    <header class="topbar">
        <a class="wordmark" href="/" aria-label="PhysicStart, trang chủ">{brand()}PhysicStart</a>
        <nav aria-label="Điều hướng chính">{''.join(menu)}</nav>
        <div class="profile"><div class="who"><b>{h(username)}</b><small>Vật lí 10</small></div>
        {icon('planet')}
        <form method="post" action="/logout">{hidden(csrf=csrf)}
            <button class="btn small">Đăng xuất</button>
        </form></div>
    </header>"""


def badge(text, color=''):
    return f'<span class="badge {color}">{h(text)}</span>'


def bar(done, total):
    return f"""<div class="progress"><span>Đã làm <b>{done}/{total}</b> câu</span>
        <progress aria-label="Số câu đã làm" value="{done}" max="{total}"></progress></div>"""


def search(term=''):
    return f"""<form class="search" role="search" action="/">
        {hidden(p='find')}
        <input type="search" name="s" maxlength="150" aria-label="Tên bài, từ khóa hoặc mã câu hỏi"
               value="{h(term)}" placeholder="Tên bài, từ khóa hoặc mã câu">
        <button aria-label="Tìm bài">{icon('search')}</button></form>"""


def heading(text, extra=''):
    return f'<div class="heading"><h1>{h(text)}</h1>{extra}</div>'


def feature(p, art, label, chip, color, description, note):
    return f"""
    <article class="paper feature">
        <div>
            <div class="titleline"><h2><a href="{url(p)}">{NAV[p]}</a></h2>{badge(chip,color)}</div>
            <p>{description}</p>{note}
        </div>
        <div class="action">{icon(art, True)}{link(p, label, arrow=True)}</div>
    </article>"""


def home(latest):
    formats = ''.join(f'<a href="{url("practice",kind=k)}">{v}</a>' for k, v in KINDS.items())
    return heading('Góc học tập', search()) + '<div class="stack">' + ''.join([
        feature('roadmap', 'book', 'Xem lộ trình', f'{len(BANK)} bài học', 'blue',
                'Chương I · Mở đầu · Vật lí 10, Kết nối tri thức với cuộc sống.',
                bar(len(latest), TOTAL)),
        feature('practice', 'practice', 'Vào luyện tập', f'{TOTAL} câu hỏi', 'gold',
                'Chọn dạng câu hỏi và xem lời giải sau mỗi lần trả lời.',
                f'<div class="inline-links">{formats}</div>'),
        feature('lab', 'lab', 'Vào thí nghiệm', 'Bài 3', 'mint',
                'Đo chiều dài một vật và ước lượng sai số của phép đo.',
                '<div class="fine">3 lần đo · Sai số dụng cụ 0,05 cm</div>'),
        feature('tutor', 'apple', 'Hỏi Newton', 'Hỏi đáp', 'rose',
                'Đặt câu hỏi về phần kiến thức em chưa hiểu.',
                '<div class="fine">Gợi ý theo từng bài trong sách giáo khoa</div>'),
    ]) + '</div>'


def kind_links(b, *, selected='', practice=False):
    links = []
    for kind, text in KINDS.items():
        href = url('lesson', b=b) + '#' + kind
        current = ''
        if practice:
            href = url('practice', kind=kind)
            current = ' aria-current="true"' if selected == kind else ''
        links.append(f'<a href="{href}"{current}>{text}</a>')
    return ''.join(links)


def lesson_list(p, a, latest):
    practicing = p == 'practice'
    term = a.get('s', '')[:150] if p == 'find' else ''
    selected = a.get('kind', '') if practicing else ''
    if selected and selected not in KINDS:
        raise ValueError()
    result = heading(NAV[p], search(term) if p == 'find' else '')
    if p == 'find':
        result += '<p class="intro">Có thể tìm theo số bài, tên bài hoặc mã câu như <a href="/?p=find&amp;s=B03-C041">B03-C041</a>.</p>'
    elif practicing:
        all_on = ' aria-current="true"' if not selected else ''
        result += (f'<div class="filters"><a href="{url(p)}"{all_on}>Tất cả</a>'
                   + kind_links(None, selected=selected, practice=True) + '</div>')
    else:
        result += f'<div class="intro chapter"><span>Chương I · Mở đầu</span>{bar(len(latest), TOTAL)}</div>'
    code_match = re.fullmatch(r'b0*(\d+)\s*[-–]?\s*c0*(\d+)', term.strip(), re.I)
    if code_match:
        n, num = map(int, code_match.groups())
        if n not in BANK or not 1 <= num <= len(BANK[n]):
            return result + '<p class="paper empty">Không tìm thấy mã câu này. Hãy kiểm tra số bài và số câu.</p>'
        entry = BANK[n][num - 1]
        return result + f"""
        <article class="paper lesson-row">
            <div><div class="titleline">{badge(question_code(n,num-1),'blue')}{KINDS[entry['kind']]}</div>
            <h2>{h(title(n))}</h2><div class="fine">Câu {num} · {h(entry['tag'])}</div></div>
            {link('q', 'Mở câu hỏi', arrow=True, b=n, i=num-1)}
        </article>"""

    cards = []
    for b, bank in BANK.items():
        hay = norm(title(b) + ' ' + ' '.join(summary(b))).split()
        if not all(any(word in w for w in hay) for word in norm(term).split()):
            continue
        ids = [j for j, q in enumerate(bank) if not selected or q['kind'] == selected]
        done = sum((b, j) in latest for j in ids)
        labels = badge(f'Bài {b}', 'blue')
        more = ''
        if practicing:
            start = next((j for j in ids if (b, j) not in latest), ids[0])
            label = 'Luyện lại' if done == len(ids) else ('Tiếp tục' if done else 'Bắt đầu')
            button = link('q', label, arrow=True, b=b, i=start)
            labels += badge(KINDS.get(selected, 'Tất cả dạng câu'), 'gold')
            more = f'<a href="{url("lesson",b=b)}#{selected or "questions"}">Chọn câu cụ thể</a>'
        else:
            labels += f'<small>SGK · Trang {PAGES[b-1]}</small>'
            button = link('lesson', 'Mở bài học', arrow=True, b=b)
        cards.append(f"""
        <article class="paper lesson-row">
            <div><div class="titleline">{labels}</div>
            <h2><a href="{url('lesson',b=b)}">{h(TITLES[b-1])}</a></h2>{bar(done,len(ids))}</div>
            <div class="action">{button}{more}</div>
        </article>""")
    if not cards:
        return result + '<p class="paper empty">Không tìm thấy bài phù hợp. Thử một từ khóa ngắn hơn.</p>'
    return result + '<div class="stack">' + ''.join(cards) + '</div>'


def lesson(b, latest):
    done = sum(n == b for n, _ in latest)
    correct = sum(ok for (n, _), ok in latest.items() if n == b)
    notes = ''.join(f'<h3>{h(k)}</h3><p>{h(NOTES[k])}</p>' for k in summary(b))
    result = f"""
        <a class="back" href="{url('roadmap')}">{icon('back')} Lộ trình học</a>
        <div class="lesson-head">
            {badge(f'SGK · Trang {PAGES[b-1]}', 'blue')}<h1>{h(title(b))}</h1>
            <div class="chapter">{bar(done,len(BANK[b]))}<span>Đúng ở lần gần nhất · {correct} câu</span></div>
        </div>
        <details class="paper notes"><summary>Kiến thức cần nhớ</summary>{notes}</details>
        <div class="filters" id="questions">{kind_links(b)}</div>"""
    states = {None: ('blank', 'Chưa làm'), 0: ('wrong', 'Chưa đúng'), 1: ('check', 'Đúng')}
    for kind, label in KINDS.items():
        cells = []
        for i, q in enumerate(BANK[b]):
            if q['kind'] != kind:
                continue
            art, state = states[latest.get((b, i))]
            code = question_code(b, i)
            cells.append(f'<a class="cell {art}" aria-label="{code} · {state}" '
                         f'href="{url("q", b=b, i=i)}">{icon(art)}{code}</a>')
        result += f"""<section id="{kind}" class="paper questions">
            <div class="titleline"><h2>{label}</h2>{badge(f'{len(cells)} câu', 'gold')}</div>
            <div class="cells">{''.join(cells)}</div></section>"""
    return result


def question_frame(b, i, q, body):
    kind = q['kind']
    return f"""
    <div class="exercise">
        <a class="back" href="{url('lesson',b=b)}#{kind}">{icon('back')} {h(title(b))}</a>
        <section class="paper quiz">
            <div class="question-meta">
                <div class="titleline">{badge(question_code(b,i), 'blue')}{badge(KINDS[kind], 'gold')}</div>
                <span>Câu {i+1}/{len(BANK[b])}</span>
            </div>
            <h1>{h(q['stem'])}</h1>
            {body}
        </section>
        <a class="sub-link" href="{url('lesson', b=b)}#{kind}">Về danh sách câu</a>
    </div>"""


def question(b, i, csrf):
    seed = secrets.randbits(52)
    q = issue(b, i, seed)
    fields = hidden(csrf=csrf, b=b, i=i, seed=seed, p='grade', token=secrets.token_hex(16))
    if q['options']:
        options = ''.join(f"""
            <label class="option">
                <input type="radio" required name="answer" value="{j}">
                <span>{h(opt)}</span>
            </label>""" for j, opt in enumerate(q['options']))
        controls = f'<div class="options {q["kind"]}">{options}</div>'
    else:
        controls = f"""
            <label class="short">Câu trả lời của em
                <input required maxlength="160" name="answer" autocomplete="off" placeholder="Nhập đáp án">
            </label>
            <small>Với câu tính, nhập số theo đơn vị trong đề.</small>
            <details class="hint">
                <summary>{icon('bulb')} Gợi ý</summary>
                <p>{h(HINTS[question_code(b,i)])}</p>
            </details>"""
    return question_frame(b, i, q, f"""
        <form method="post" action="/">{fields}{controls}
            <div class="buttons"><button class="btn red">Kiểm tra đáp án</button></div>
        </form>""")


def result(db, record_id):
    row = db.execute('select b,i,seed,reply,ok from log where id=?', (record_id,)).fetchone()
    if row is None:
        raise ValueError()
    b, i, seed, reply, ok = row
    q = issue(b, i, seed)
    note = q['errors'].get(reply, '')
    mistakes = sum(1 for j, in db.execute('select i from log where b=? and ok=0 and id<=?',
                   (b, record_id)) if BANK[b][j]['tag'] == q['tag'])
    correction = f'<p>{h(note)}</p>' if note else ''
    remember = ''
    if mistakes >= 3:
        remember = f'<aside class="remember"><h3>Ghi nhớ · {h(q["tag"])}</h3><p>{h(NOTES[q["tag"]])}</p></aside>'
    if i + 1 < len(BANK[b]):
        same = q['kind'] == BANK[b][i+1]['kind']
        label = 'Câu tiếp theo' if same else 'Sang phần ' + KINDS[BANK[b][i+1]['kind']]
        next_button = link('q', label, 'red', True, b=b, i=i+1)
    else:
        next_button = link('lesson', 'Xem tiến độ bài', 'red', True, b=b)
    return question_frame(b, i, q, f"""
        <div class="feedback {'mint' if ok else 'rose'}">
            <h2>{icon('check' if ok else 'wrong')}{'Chính xác!' if ok else 'Cùng xem lại'}</h2>
            <p>Em trả lời <b>{h(reply)}</b></p>{correction}
        </div>
        <div class="explain"><h3>Đáp án · {h(q['answers'][0])}</h3><p>{h(q['why'])}</p></div>
        {remember}<div class="buttons">{next_button}{link('q','Làm lại',b=b,i=i)}</div>""")


def lab(a):
    raw = [a.get(f'v{i}', d)[:32] for i, d in enumerate(('10,2', '10,3', '10,1'))]
    controls = ''.join(f"""<label>Lần {i+1} (cm)
            <input required inputmode="decimal" maxlength="32" name="v{i}" value="{h(val)}">
        </label>""" for i, val in enumerate(raw))
    try:
        vals = [float(v.replace(',', '.')) for v in raw]
        if not all(math.isfinite(v) and 0 < v <= 100000 for v in vals):
            raise ValueError()
    except ValueError:
        output = '<p class="error" role="alert">Mỗi lần đo cần một số lớn hơn 0 và không quá 100 000 cm. Ví dụ 10,2.</p>'
    else:
        mean = sum(vals) / 3
        dev = sum(abs(x - mean) for x in vals) / 3
        rows = [('Giá trị trung bình', mean), ('Độ lệch tuyệt đối trung bình', dev),
                ('Sai số dụng cụ', 0.05), ('Sai số tuyệt đối ước lượng', dev + 0.05)]
        stats = ''.join(f'<div><dt>{name}</dt><dd>{v:.3f} cm</dd></div>'.replace('.', ',') for name,v in rows)
        output = f"""<section class="paper block">
            <h2>Phân tích kết quả</h2>
            <dl class="stats">{stats}</dl>
            <p class="fine">Cộng độ lệch tuyệt đối trung bình với sai số dụng cụ để ước lượng sai số tuyệt đối.</p>
            <p class="remember">Khi ghi kết quả cuối, làm tròn giá trị trung bình và sai số đến cùng một hàng thập phân.</p>
            {link('lesson', 'Ôn Bài 3', b=3)}
        </section>"""
    return heading(NAV['lab'], badge('Bài 3 · Phép đo', 'mint')) + f"""
        <section class="paper block">
            <div class="lab-title">
                <div><h2>Ước lượng sai số của một phép đo</h2>
                <p>Đo chiều dài cùng một vật ba lần. Nhập các số đo theo đơn vị cm.</p></div>
                {icon('lab', True)}
            </div>
            <form class="lab-input" action="/">{hidden(p='lab')}
                {controls}<button class="btn red">Tính lại</button>
            </form>
        </section>{output}"""


def tutor(db, b, csrf):
    history = list(db.execute('select q,a from chat order by rowid desc limit 5'))
    items = ''.join(f"""
        <article class="dialog">
            <div class="ask"><b>Em</b><p>{h(ask)}</p></div>
            <div class="answer">{icon('apple')}<div><b>Newton</b><p>{h(ans)}</p></div></div>
        </article>""" for ask, ans in history)
    options = ''.join(f'<option value="{n}" {"selected" if n == b else ""}>{h(title(n))}</option>'
                      for n in BANK)
    return heading(NAV['tutor'], badge('Vật lí 10', 'rose')) + f"""
        <section class="paper block">
            <div class="tutor-title">{icon('apple', True)}
                <div><h2>Em muốn hỏi về phần nào?</h2>
                <p>Chọn bài đang học để Newton gợi ý theo sách giáo khoa.</p></div>
            </div>
            <form action="/" class="tutor-form" method="post">{hidden(csrf=csrf,p='chat')}
                <label>Chọn bài<select name="b">{options}</select></label>
                <label>Câu hỏi của em<textarea name="ask" required maxlength="600" rows="3"
                      placeholder="Nhập câu hỏi ở đây…"></textarea></label>
                <div class="buttons"><button class="btn red">Gửi câu hỏi {icon('send')}</button></div>
            </form>
        </section>""" + ('<section class="paper block"><h2>Trao đổi gần đây</h2>' + items + '</section>' if items else '')


def render(db, a, username, csrf):
    page = a.get('p', 'home')
    b = lesson_id(a)
    if page in ('home', 'find', 'practice', 'roadmap', 'lesson'):
        rows = db.execute('select b,i,ok from log order by id')
        latest = {(n, i):ok for n, i, ok in rows}
        if page == 'home':
            content = home(latest)
        elif page == 'lesson':
            content = lesson(b, latest)
        else:
            content = lesson_list(page, a, latest)
    elif page == 'q':
        content = question(b, check_i(a, b), csrf)
    elif page == 'result':
        content = result(db, int(a['id']))
    elif page == 'lab':
        content = lab(a)
    elif page == 'tutor':
        content = tutor(db, b, csrf)
    else:
        raise ValueError()
    name = {'lesson':title(b), 'q':'Luyện tập', 'result':'Lời giải'}.get(page, NAV.get(page))
    return document(name, header(page, username, csrf) + f'<main class="wrap">{content}</main>', page)
