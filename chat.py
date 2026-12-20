"""Per-account dialogue, memory, quota enforcement and message fragments."""
import json
import time
from html import escape as h

import newton
from access import Problem
from catalog import question_code,dumps
from drawings import icon
from lessons import hidden,heading,badge
from retrieval import safe_unknown
from storage import activity,trim

def state(db):
    thread,data=db.execute('SELECT thread,context FROM conversation WHERE id=1').fetchone()
    return thread,json.loads(data)

def throttle(db,uid,cfg):
    now=time.time()
    db.execute('DELETE FROM chat_rate WHERE rowid IN (SELECT rowid FROM chat_rate WHERE stamp<=? LIMIT 120)',(now-60,))
    if db.execute('SELECT count(*) FROM chat_rate WHERE uid=? AND stamp>?',(uid,now-60)).fetchone()[0]>=cfg['rpm']:
        raise Problem(f"Em đã gửi {cfg['rpm']} tin trong một phút. Đợi một lát rồi gửi lại nhé.",429)
    db.execute('INSERT INTO chat_rate VALUES(?,?)',(uid,now))

def pair(ask,answer):
    return f"""<article class="dialog"><div class="ask"><b>Em</b><p>{h(ask)}</p></div>
      <div class="answer"><svg class="icon apple" viewBox="0 0 64 64" aria-hidden="true"><use href="#newton-avatar"/></svg>
      <div><b>Newton</b><p>{h(answer)}</p>
      <button type="button" class="copy">Sao chép</button></div></div></article>"""

def choices(db,cat,ctx,cfg):
    if not ctx.get('pending') or not cfg['practice']:
        return ''
    b,i=ctx['pending']
    if not cat.has(b,i):
        return ''
    html='<button type="button" data-text="Tạo ví dụ mới">Tạo ví dụ mới</button>'
    for rec,reply in db.execute('SELECT id,reply FROM log WHERE b=? AND i=? ORDER BY id DESC LIMIT 5',(b,i)):
        html+=f'<button type="button" data-record="{rec}">Lượt #{rec} · {h(reply[:40])}</button>'
    return html

def record_ref(db,cat,rec):
    row=db.execute('SELECT b,i,seed,rev,reply FROM log WHERE id=?',(int(rec),)).fetchone()
    if row is None:
        raise Problem('Lượt làm không tồn tại trong tài khoản.',404)
    return newton.ref_for(db,cat,*row)

def respond(db,cat,user,cfg,f,ref=None):
    uid=user['id']
    thread,ctx=state(db)
    op=f['p']
    if 'thread' in f and int(f['thread'])!=thread:
        raise Problem('Cuộc trò chuyện đã thay đổi ở thẻ khác. Tải lại trang trước khi gửi.',409)
    if op in ('clear','new'):
        if op=='clear':
            db.execute('DELETE FROM chat')
        db.execute("UPDATE conversation SET thread=thread+1,context='{}' WHERE id=1")
        return {'clear':True,'thread':thread+1}
    b=int(f.get('b') or 0)
    if b and b not in cat.lessons:
        raise Problem('Bài đã ẩn hoặc không tồn tại.',404)
    if f.get('record'):
        if not cfg['practice']:
            raise Problem('Luyện tập đang tắt.',403)
        ref=record_ref(db,cat,f['record'])
    if ref:
        if op=='ask':
            thread+=1
        ask='Giúp mình câu '+question_code(ref['b'],ref['i'])
        if f.get('record'):
            ask+=' · Lượt #'+str(int(f['record']))
    else:
        ask=f.get('ask','').strip()
    if not ask or len(ask)>cfg['length'] or '\x00' in ask:
        raise Problem(f"Tin nhắn cần từ 1 đến {cfg['length']} ký tự.")
    throttle(db,uid,cfg)
    if ctx.get('calc') and not cfg.get(ctx['calc'].get('solver'),1):
        ctx.pop('calc')
    answer,topic=newton.turn(db,cat,ctx,ask,b,bool(cfg['practice']),ref)
    if ctx.get('calc') and not cfg[ctx['calc']['solver']]:
        ctx.pop('calc')
        if topic=='Tính toán':
            answer='Nhóm phép tính này đang tạm tắt. Em có thể hỏi về công thức hoặc cách làm.'
            topic='Phép tính đang tắt'
    ctx['filter']=b
    if not topic:
        db.execute('''INSERT INTO unknowns(phrase) VALUES(?) ON CONFLICT(phrase)
                      DO UPDATE SET n=n+1''',(safe_unknown(ask),))
        trim(db,'unknowns',cfg['unknown'])
        topic='Chưa nhận diện'
    db.execute('INSERT INTO topics VALUES(?,1) ON CONFLICT(topic) DO UPDATE SET n=n+1',(topic[:180],))
    db.execute('INSERT INTO chat(q,a,thread) VALUES(?,?,?)',(ask,answer,thread))
    db.execute('UPDATE conversation SET thread=?,context=? WHERE id=1',(thread,dumps(ctx)))
    trim(db,'chat',cfg['history']//2)
    activity(db,uid,messages=1)
    return dict(html=pair(ask,answer),choices=choices(db,cat,ctx,cfg),thread=thread,
                limit=cfg['history']//2)

def view(db,cat,user,cfg,a):
    thread,ctx=state(db)
    history=db.execute('SELECT q,a,thread FROM chat ORDER BY rowid DESC LIMIT ?',(cfg['history']//2,)).fetchall()
    active=''.join(pair(q,ans) for q,ans,k in reversed(history) if k==thread)
    previous=''.join(pair(q,ans) for q,ans,k in reversed(history) if k!=thread)
    old=f'<details class="past"><summary>Trao đổi trước đây</summary>{previous}</details>' if previous else ''
    selected=int(a.get('b',0))
    options='<option value="0">Tự nhận diện bài</option>'+''.join(
        f'<option value="{b}" {"selected" if b==selected else ""}>{h(cat.title(b))}</option>' for b in cat.lessons)
    shortcuts=''.join(f'<button type="button" data-text="{label}">{label}</button>' for label in newton.QUICK if cfg['practice'] or label!='Cho bài tương tự')
    apple=icon('apple').replace('<svg ','<svg id="newton-avatar" ')
    return heading('Gia sư Newton',badge('Vật lí 10','rose'))+f"""
    <section class="paper classroom">
    <form class="chat-top" action="/" method="post">
        {hidden(csrf=user['csrf'],thread=thread)}
        <button class="btn small" name="p" value="new">+ Trò chuyện mới</button>
        <button class="plain" name="p" value="clear" data-confirm="Xóa toàn bộ lịch sử trò chuyện của tài khoản này?">Xóa lịch sử</button>
    </form>
    <div id="messages" tabindex="0" aria-label="Hội thoại">
        {old}
        <div class="intro-bot">{apple}<div><b>Chào em, mình là Newton!</b>
          <p>Hỏi về bài học hoặc nhập các lần đo. Ví dụ “10,1; 10,2; 10,3 cm. Sai số dụng cụ 0,05 cm”.</p>
          <small>Mình dùng kiến thức đã duyệt và các phép tính có sẵn. Em đừng gửi thông tin cá nhân nhé.</small></div></div>
        <div id="recent" role="log" aria-live="polite">{active}</div>
        <div class="suggest" id="versions">{choices(db,cat,ctx,cfg)}</div>
    </div>
    <form class="compose" method="post" action="/" id="compose">
        {hidden(csrf=user['csrf'],p='chat',thread=thread)}
        <div class="suggest">{shortcuts}</div>
        <select name="b" aria-label="Chọn bài">{options}</select>
        <div class="write"><textarea rows="2" name="ask" maxlength="{cfg['length']}" required
           aria-label="Tin nhắn" placeholder="Hỏi Newton…"></textarea>
           <button class="btn red" type="submit">Gửi {icon('send')}</button></div>
        <div class="chat-info"><small>Enter để gửi · Shift + Enter để xuống dòng</small>
           <small id="status" role="status"></small></div>
    </form></section>"""
