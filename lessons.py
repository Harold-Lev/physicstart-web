"""PhysicStart Web • Views and study tools rendered on the server."""
import math
import richtext as rt
import re
import secrets
from html import escape as h
from urllib.parse import urlencode

from catalog import KINDS,CODE,version,question_code
from access import quiz_token,Problem
from variants import norm,issue
from drawings import icon, brand, document, account_link
from storage import get,FEATURES,EXERCISES_PAUSED

NAV={'home':'Trang chủ',**FEATURES,'workspace':'Workspace','tools':'Công cụ học tập','book':'Sổ tay của tôi','feedback':'Góp ý'}

def url(p, **kw):
    return '/?' + h(urlencode(dict(p=p, **kw)))


def link(p, label, style='', arrow=False, **kw):
    return (f'<a class="btn {style}" href="{url(p, **kw)}">{h(label)}'
            f'{icon("arrow") if arrow else ""}</a>')


def hidden(**kw):
    return ''.join(f'<input type="hidden" name="{k}" value="{h(str(v),quote=True)}">'
                   for k, v in kw.items())


def summary(cat,b):
    terms={}
    for q in cat.bank[b].values():
        terms.setdefault(q['tag'],{})
        if q['note']:
            terms[q['tag']][q['note']]=None
    return {tag:' '.join(notes) for tag,notes in terms.items()}


def header(page,user,cfg):
    csrf=user['csrf']
    active = {'lesson': 'roadmap', 'q': 'practice', 'result': 'practice'}.get(page, page)
    menu = []
    for key, text in NAV.items():
        if not cfg.get(key,1):
            continue
        if key in ('practice','roadmap','lab'):
            continue
        current = ' aria-current="page"' if key == active else ''
        menu.append(f'<a href="{url(key)}"{current}>{text}</a>')
    if user['role']=='admin':
        menu.append('<a href="/admin" class="manage">Quản trị</a>')
    return f"""
    <header class="topbar">
        <a class="wordmark" href="/" aria-label="PhysicStart, trang chủ">{brand()}PhysicStart</a>
        <nav aria-label="Điều hướng chính">{''.join(menu)}</nav>
        <div class="profile">{account_link(user, page == 'settings')}
        <form method="post" action="/logout">{hidden(csrf=csrf)}
            <button class="btn small">Đăng xuất</button>
        </form></div>
    </header>"""


def badge(text, color=''):
    return f'<span class="badge {color}">{h(text)}</span>'


def bar(done, total):
    return f"""<div class="progress"><span>Đã làm <b>{done}/{total}</b> câu</span>
        <progress aria-label="Số câu đã làm" value="{done}" max="{max(1,total)}"></progress></div>"""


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


def home(latest,cat,cfg,db,user):
    import hub

    import kit
    out=hub.welcome(db,user)+kit.due(db,cfg)+heading('Góc học tập')
    for kind,label in [('notice','Thông báo'),('update','Lịch sử cập nhật')]:
        posts=[x for x in cat.posts if x['kind']==kind]
        if posts:
            entries=''.join(f'<h3>{h(x["title"])}</h3><p class="multiline">{h(x["body"])}</p>' for x in posts)
            opened=' open' if kind=='notice' else ''
            out+=f'<details class="paper notes"{opened}><summary>{label}</summary>{entries}</details>'
    if not any(cfg[k] for k in FEATURES):
        out+='<p class="paper empty">Các mục học đang tạm đóng.</p>'
    cards=[
        feature('lab', 'lab', 'Tự do', str(db.execute('SELECT count(*) FROM lab62_index WHERE live>0 AND hidden=0').fetchone()[0])+' mẫu', 'mint',
                'Làm theo hướng dẫn từng bài hoặc tự lắp bàn với 100 dụng cụ.',
                '<div class="fine"><a class="btn" href="/?p=lab&amp;mode=library">Theo bài học</a> · <a href="/?p=lab#measure60">Sai số · Bài 3</a></div>'),
        feature('tutor', 'apple', 'Hỏi Newton', 'Hỏi đáp', 'rose',
                'Đặt câu hỏi về phần kiến thức em chưa hiểu.',
                '<div class="fine">Gợi ý theo từng bài trong sách giáo khoa</div>'),
    ]
    cards.insert(0,feature('theory','bulb','Xem lý thuyết','Lớp 10–12','gold',
        'Theo từng chương, kèm công thức, sơ đồ tư duy và ghi chú riêng.',''))
    main=[cards[i] for i,k in [(0,'theory'),(2,'tutor'),(1,'lab')] if cfg[k]]
    if cfg.get('workspace',1):main.insert(0,feature('workspace','atom','Mở Workspace','Chia màn hình','gold','Đọc bài, hỏi Newton và làm nháp cùng lúc.',''))
    if cfg.get('book',1):main.insert(1,feature('book','book','Mở sổ tay','Cá nhân','blue','Tìm lại ghi chú, đoạn đánh dấu và nội dung đã lưu.',''))
    if kit.enabled(cfg):main.insert(1,feature('tools','atom','Mở công cụ','Tự học','mint','Máy tính, đổi đơn vị, vẽ đồ thị, giấy nháp và thẻ ghi nhớ.',''))
    paused=' · '.join(link(k,NAV[k]+' · Đang cập nhật','small') for k in ('roadmap','practice') if cfg[k])
    return out+'<div class="stack">'+''.join(main)+'</div><div class="line5">'+paused+'</div>'+hub.history(db)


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


def lesson_list(p, a, latest,cat,cfg):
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
        result += f'<div class="intro chapter"><span>Chương I · Mở đầu</span>{bar(len(latest), cat.total)}</div>'
    code_match = CODE.fullmatch(term.strip())
    if code_match:
        n, num = map(int, code_match.groups())
        if not cfg['practice'] or not cat.has(n,num-1):
            return result + '<p class="paper empty">Không tìm thấy mã câu này. Hãy kiểm tra số bài và số câu.</p>'
        entry = cat.bank[n][num-1]
        return result + f"""
        <article class="paper lesson-row">
            <div><div class="titleline">{badge(question_code(n,num-1),'blue')}{KINDS[entry['kind']]}</div>
            <h2>{h(cat.title(n))}</h2><div class="fine">Câu {num} · {h(entry['tag'])}</div></div>
            {link('q', 'Mở câu hỏi', arrow=True, b=n, i=num-1)}
        </article>"""

    cards = []
    for b, bank in cat.bank.items():
        hay = norm(cat.title(b)+' '+' '.join(summary(cat,b))).split()
        if not all(any(word in w for w in hay) for word in norm(term).split()):
            continue
        ids = [j for j, q in bank.items() if not selected or q['kind'] == selected]
        if practicing and not ids:
            continue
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
            if cat.lessons[b]['pages']:
                labels += '<small>SGK · Trang '+h(cat.lessons[b]['pages'])+'</small>' 
            button = link('lesson', 'Mở bài học', arrow=True, b=b)
        cards.append(f"""
        <article class="paper lesson-row">
            <div><div class="titleline">{labels}</div>
            <h2><a href="{url('lesson',b=b)}">{h(cat.lessons[b]["title"])}</a></h2>{bar(done,len(ids))}</div>
            <div class="action">{button}{more}</div>
        </article>""")
    if not cards:
        return result + '<p class="paper empty">Không tìm thấy bài phù hợp. Thử một từ khóa ngắn hơn.</p>'
    return result + '<div class="stack">' + ''.join(cards) + '</div>'


def lesson(b, latest,cat,cfg):
    done = sum(n == b for n, _ in latest)
    correct = sum(ok for (n, _), ok in latest.items() if n == b)
    data=cat.lessons[b]
    notes=''.join(f'<h3>{k}</h3><div class="multiline rich-view">{rt.formatted(data,field)}</div>' for field,k in
                [('theory','Lý thuyết'),('focus','Trọng tâm'),('formula','Công thức'),('example','Ví dụ')] if data[field])
    notes+=''.join(f'<h3>{h(k)}</h3><p>{h(note)}</p>' for k,note in summary(cat,b).items() if note)
    pages=badge('SGK · Trang '+data['pages'],'blue') if data['pages'] else ''
    back='roadmap' if cfg['roadmap'] else 'home'
    result = f"""
        <a class="back" href="{url(back)}">{icon('back')} {NAV[back]}</a>
        <div class="lesson-head">
            {pages}<h1>{h(cat.title(b))}</h1>
            <div class="chapter">{bar(done,len(cat.bank[b]))}<span>Đúng ở lần gần nhất · {correct} câu</span></div>
        </div>
        <details class="paper notes"><summary>Kiến thức cần nhớ</summary>{notes}</details>
        """
    if not cfg['practice']:
        return result
    result+='<div class="filters" id="questions">'+''.join(f'<a href="#{k}">{v}</a>' for k,v in KINDS.items()
                                                if any(q['kind']==k for q in cat.bank[b].values()))+'</div>' 
    states = {None: ('blank', 'Chưa làm'), 0: ('wrong', 'Chưa đúng'), 1: ('check', 'Đúng')}
    for kind, label in KINDS.items():
        cells = []
        for i, q in cat.bank[b].items():
            if q['kind'] != kind:
                continue
            art, state = states[latest.get((b, i))]
            code = question_code(b, i)
            cells.append(f'<a class="cell {art}" aria-label="{code} · {state}" '
                         f'href="{url("q", b=b, i=i)}">{icon(art)}{code}</a>')
        if not cells:
            continue
        result += f"""<section id="{kind}" class="paper questions">
            <div class="titleline"><h2>{label}</h2>{badge(f'{len(cells)} câu', 'gold')}</div>
            <div class="cells">{''.join(cells)}</div></section>"""
    return result


def question_frame(cat,b,i,q,body):
    kind = q['kind']
    return f"""
    <div class="exercise">
        <a class="back" href="{url('lesson',b=b)}#{kind}">{icon('back')} {h(cat.title(b))}</a>
        <section class="paper quiz">
            <div class="question-meta">
                <div class="titleline">{badge(question_code(b,i), 'blue')}{badge(KINDS[kind], 'gold')}</div>
                <span>Câu {list(cat.bank[b]).index(i)+1}/{len(cat.bank[b])}</span>
            </div>
            <div class="rich-view q-stem">{rt.formatted(q,'stem')}</div>
            {body}
        </section>
        <a class="sub-link" href="{url('lesson', b=b)}#{kind}">Về danh sách câu</a>
    </div>"""


def ask_button(cfg,csrf,**ref):
    if not cfg['tutor']:
        return ''
    return f'''<form action="/" method="post" class="newton-ask" target="_blank" rel="noopener">
        {hidden(csrf=csrf,p='ask',**ref)}
        <button class="btn">{icon("apple")} Hỏi Newton</button></form>'''


def question(db,b,i,user,cat,cfg):
    csrf=user['csrf']
    seed = secrets.randbits(52)
    q=cat.issue(b,i,seed)
    rev=cat.bank[b][i]['rev']
    ref=dict(b=b,i=i,seed=seed,rev=rev,token=quiz_token(get(db,'secret'),user['id'],b,i,seed,rev))
    fields=hidden(csrf=csrf,p='grade',**ref)
    if q['options']:
        options = ''.join(f"""
            <label class="option">
                <input type="radio" required name="answer" value="{j}">
                <span class="rich-view">{rt.option(q,opt)}</span>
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
                <div class="rich-view">{rt.formatted(q,'hint',q['hint'] or 'Đọc lại dữ kiện và xác định đại lượng cần tìm.')}</div>
            </details>"""
    return question_frame(cat,b, i, q, f"""
        <form method="post" action="/">{fields}{controls}
            <div class="buttons"><button class="btn red">Kiểm tra đáp án</button></div>
        </form>{ask_button(cfg,csrf,**ref)}""")


def result(db,record_id,user,cat,cfg):
    row = db.execute('select b,i,seed,reply,ok,rev from log where id=?', (record_id,)).fetchone()
    if row is None:
        raise ValueError()
    b,i,seed,reply,ok,rev=row
    if not cat.has(b,i):
        raise Problem('Câu đã ẩn. Kết quả vẫn được lưu.',404)
    q=issue(b,i,seed,version(db,b,i,rev))
    note = q['errors'].get(reply, '')
    mistakes=0
    for j,rev0,n in db.execute('select i,rev,count(*) from log where b=? and ok=0 and id<=? group by i,rev',(b,record_id)):
        if version(db,b,j,rev0)['tag']==q['tag']:
            mistakes+=n
        if mistakes>=3:
            break
    correction = f'<p>{h(note)}</p>' if note else ''
    remember = ''
    if mistakes >= 3 and q['note']:
        remember = f'<aside class="remember"><h3>Ghi nhớ · {h(q["tag"])}</h3><p>{h(q["note"])}</p></aside>'
    nxt=next((j for j in cat.bank[b] if j>i),None)
    if nxt is not None:
        same=q['kind']==cat.bank[b][nxt]['kind']
        label = 'Câu tiếp theo' if same else 'Sang phần ' + KINDS[cat.bank[b][nxt]['kind']]
        next_button = link('q', label, 'red', True, b=b, i=nxt)
    else:
        next_button = link('lesson', 'Xem tiến độ bài', 'red', True, b=b)
    return question_frame(cat,b, i, q, f"""
        <div class="feedback {'mint' if ok else 'rose'}">
            <h2>{icon('check' if ok else 'wrong')}{'Chính xác!' if ok else 'Cùng xem lại'}</h2>
            <p>Em trả lời <b>{h(reply)}</b></p>{correction}
        </div>
        <div class="explain"><h3>Đáp án</h3><div class="rich-view">{rt.option(q,q['answers'][0])}</div><div class="rich-view">{rt.formatted(q,'why')}</div></div>
        {remember}<div class="buttons">{next_button}{link('q','Làm lại',b=b,i=i)}</div>{ask_button(cfg,user['csrf'],record=record_id)}""")


def lab(a,cat,cfg):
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
            {link('theory', 'Ôn lý thuyết Bài 3', b=3) if cfg['theory'] else ''}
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


def render(db,a,user,cat,cfg):
    page=a.get('p','home')
    import hub
    if page in hub.PAGES:
        hub.count(db,'Chức năng',hub.PAGES[page])
        return hub.page(db,a,user,cfg)
    if page=='theory':
        if not any(k in a for k in ('grade','b','ref','s')):
            a=dict(a,grade=str(hub.person(db,user['id'])['grade']))
        from theory import view
        name,content=view(a,cfg,db,user)
        import lab62.pages
        content=lab62.pages.related(db,a,cfg,content)
        hub.record(db,user,page,name,a)
        import json
        if 'id="margins"' in content:
            from reader import tools
            content+=tools(db,user,a,cat,cfg)
        keys=[k for k, in db.execute("SELECT source FROM margin WHERE source IS NOT NULL AND removed=0 AND kind!='answer'")]
        content+=f'<div id="keys5" data-keys="{h(json.dumps(keys))}" hidden></div>'
        return document(name,header(page,user,cfg)+f'<main class="wrap">{content}</main>',page,user['theme'])
    if EXERCISES_PAUSED and page in ('roadmap','practice','lesson','q','result','find'):
        key={'lesson':'roadmap','q':'practice','result':'practice'}.get(page,page)
        content=heading(NAV[key])+f"""<section class="paper notes">
            <h2>Nội dung đang cập nhật</h2>
            {link('home','Về trang chủ')}</section>"""
        return document(NAV[key],header(key,user,cfg)+f'<main class="wrap">{content}</main>',key,user['theme'])
    b=int(a.get('b',1))
    if page in ('home','find','practice','roadmap','lesson'):
        rows=[] if page=='home' else db.execute('SELECT b,i,ok FROM log WHERE id IN (SELECT max(id) FROM log GROUP BY b,i)')
        latest={(n,i):ok for n,i,ok in rows if cat.has(n,i)}
        if page=='home':
            import lab62.pages
            content=lab62.pages.home(db,cfg,home(latest,cat,cfg,db,user))
        elif page=='lesson':
            content=lesson(b,latest,cat,cfg)
        else:
            content=lesson_list(page,a,latest,cat,cfg)
    elif page=='q':
        content=question(db,b,int(a['i']),user,cat,cfg)
    elif page=='result':
        content=result(db,int(a['id']),user,cat,cfg)
    elif page=='lab':
        import lab60
        import lab62
        mode=a.get('mode','free')
        if a.get('id') and not lab62.visible(db,a['id']):raise Problem('Thí nghiệm đã ẩn hoặc chưa phát hành.',404)
        if 'preview' in a and user['role']!='admin':raise Problem('Cần quyền Admin.',403)
        content=lab62.nav(user)
        if mode=='free':
            content+=lab60.page(lab(a,cat,cfg),'v0' in a)
        else:
            content+=lab62.panel('library' if mode in ('library','mine','shared') else 'guide')
    elif page=='tutor':
        import chat
        content=chat.view(db,cat,user,dict(cfg,practice=0) if EXERCISES_PAUSED else cfg,a)
    else:
        raise Problem('Không tìm thấy trang.',404)
    if page in ('lab','tutor'):hub.record(db,user,page,NAV[page],a)
    name=cat.title(b) if page=='lesson' else {'q':'Luyện tập','result':'Lời giải'}.get(page,NAV.get(page))
    return document(name,header(page,user,cfg)+f'<main class="wrap">{content}</main>',page,user['theme'])
