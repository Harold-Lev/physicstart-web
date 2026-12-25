"""Per-account dialogue, memory, quota enforcement and message fragments."""
import json,secrets,re
from hub import count,when,one,pager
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

def pair(ask,answer,mid,star=0,vote=0,saved=False):
    actions=f"""<div class="actions5" data-mid="{mid}">
      <button type="button" data-star="answer/{mid}" class="bookmark5" aria-label="Lưu vào sổ tay" aria-pressed="{str(bool(saved)).lower()}"></button>
      <button type="button" data-react="star" aria-pressed="{str(bool(star)).lower()}">Yêu thích</button>
      <button type="button" data-react="1" aria-pressed="{str(vote==1).lower()}" title="Hữu ích">👍</button>
      <button type="button" data-react="-1" aria-pressed="{str(vote==-1).lower()}" title="Chưa hữu ích">👎</button>
      <a href="/?p=feedback&amp;reply={mid}">Báo cáo</a></div>"""
    return f"""<article class="dialog" id="msg-{mid}"><div class="ask"><b>Em</b><p>{h(ask)}</p></div>
      <div class="answer"><svg class="icon apple" viewBox="0 0 64 64" aria-hidden="true"><use href="#newton-avatar"/></svg>
      <div><b>Newton</b><p>{h(answer)}</p>
      <button type="button" class="copy">Sao chép</button>{actions}</div></div></article>"""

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
            db.execute('DELETE FROM threads')
        new=max(thread,one(db,'SELECT coalesce(max(id),0) FROM threads'))+1
        db.execute("UPDATE conversation SET thread=?,context='{}' WHERE id=1",(new,))
        return {'clear':True,'thread':new}
    b=int(f.get('b') or 0)
    if b and b not in cat.lessons:
        raise Problem('Bài đã ẩn hoặc không tồn tại.',404)
    if f.get('record'):
        if not cfg['practice']:
            raise Problem('Luyện tập đang tắt.',403)
        ref=record_ref(db,cat,f['record'])
    if ref:
        if op=='ask':
            thread=max(thread,one(db,'SELECT coalesce(max(id),0) FROM threads'))+1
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
    mid=secrets.token_hex(12)
    stamp=int(time.time())
    if db.execute('INSERT OR IGNORE INTO threads VALUES(?,?,?,?)',(thread,' '.join(ask.split())[:54],dumps(ctx),stamp)).rowcount:
        count(db,'Newton','Cuộc trò chuyện')
    db.execute('UPDATE threads SET context=?,stamp=? WHERE id=?',(dumps(ctx),stamp,thread))
    db.execute('INSERT INTO chat(q,a,thread,mid,stamp) VALUES(?,?,?,?,?)',(ask,answer,thread,mid,stamp))
    db.execute('UPDATE conversation SET thread=?,context=? WHERE id=1',(thread,dumps(ctx)))
    activity(db,uid,messages=1)
    return dict(html=pair(ask,answer,mid),choices=choices(db,cat,ctx,cfg),thread=thread,
                limit=cfg['history']//2)

def manage(db,f):
    if f['op']=='react':
        mid=f['mid']
        row=db.execute('SELECT star,vote FROM chat WHERE mid=?',(mid,)).fetchone()
        if not row:raise Problem('Không có câu trả lời.',404)
        star,vote=row
        if f['value']=='star':star=1-star
        else:
            v=int(f['value'])
            if v not in (-1,1):raise Problem('Lựa chọn không hợp lệ.')
            vote=0 if vote==v else v
            if vote:count(db,'Newton','Hữu ích' if vote==1 else 'Chưa hữu ích')
        db.execute('UPDATE chat SET star=?,vote=? WHERE mid=?',(star,vote,mid))
        return dict(star=star,vote=vote)
    k=int(f['id'])
    row=db.execute('SELECT * FROM threads WHERE id=?',(k,)).fetchone()
    if not row:raise Problem('Cuộc trò chuyện không còn tồn tại.',404)
    if f['action']=='switch':
        db.execute('UPDATE conversation SET thread=?,context=?',(k,row['context']))
    elif f['action']=='rename' and f.get('title','').strip():
        db.execute('UPDATE threads SET title=? WHERE id=?',(f['title'].strip()[:80],k))
    elif f['action']=='remove':
        db.execute('DELETE FROM chat WHERE thread=?',(k,))
        db.execute('DELETE FROM threads WHERE id=?',(k,))
        db.execute("UPDATE conversation SET thread=?,context='{}' WHERE thread=?",(max(k,one(db,'SELECT coalesce(max(id),0) FROM threads'))+1,k))
    else:raise Problem('Kiểm tra tên cuộc trò chuyện.')
    return dict(goto='/?p=tutor')

def view(db,cat,user,cfg,a,mini=False):
    current,ctx=state(db)
    thread=current
    mid=a.get('message','')
    limit=min(cfg['history']//2,15 if mini else 40)
    start=max(0,int(a.get('offset',0)))
    row=None
    if mid:
        row=db.execute('SELECT thread,rowid FROM chat WHERE mid=?',(mid,)).fetchone()
        if row:
            thread=row[0]
            start=one(db,'SELECT count(*) FROM chat WHERE thread=? AND rowid>?',thread,row[1])//limit*limit
    sql="""SELECT q,a,mid,star,vote,exists(SELECT 1 FROM margin WHERE source='answer/'||mid AND removed=0)
           FROM chat WHERE thread=? ORDER BY rowid DESC LIMIT ? OFFSET ?"""
    rows=list(db.execute(sql,(thread,limit+1,start)))
    active=''.join(pair(*r) for r in reversed(rows[:limit]))
    old=''
    if not mini:
        from variants import norm
        db.create_function('normal',1,norm)
        term=a.get('s','')[:80]
        query=""" FROM threads WHERE instr(normal(title),normal(?)) OR EXISTS
               (SELECT 1 FROM chat WHERE thread=threads.id AND instr(normal(q||a),normal(?)))"""
        params=[term,term]
        if a.get('fav'):
            query=' FROM threads WHERE EXISTS(SELECT 1 FROM chat WHERE thread=threads.id AND star=1)'
            params=[]
        links=''
        for k,title,stamp in db.execute('SELECT id,title,stamp'+query+' ORDER BY stamp DESC,id DESC LIMIT 15 OFFSET ?',(*params,max(0,int(a.get('pg',1))-1)*15)):
            links+=f"""<div class="line5" data-thread="{k}"><button class="btn small" data-act="switch">{h(title)}</button>
            <small>{when(stamp)}</small><button data-act="rename">Đổi tên</button><button class="plain" data-act="remove">Xóa</button></div>"""
        opened='open' if term or a.get('fav') or a.get('pg') else ''
        old=f"""<details class="past" {opened}><summary>Cuộc trò chuyện của tôi</summary><form class="line5">
        {hidden(p='tutor')}<input type="search" placeholder="Tìm cuộc trò chuyện" name="s" value="{h(term)}"><button class="btn small">Tìm</button>
        <a href="/?p=tutor&amp;fav=1">Có mục yêu thích</a> · <a href="/?p=tutor">Tất cả</a></form>
        {links or 'Chưa có cuộc trò chuyện phù hợp.'}{pager(a,one(db,'SELECT count(*)'+query,*params),15)}</details>"""
    more=''
    if mid and not row:more='<p class="fine">Hội thoại gốc đã xóa. Bản đã lưu vẫn còn trong sổ tay.</p>'
    elif thread!=current:
        more=f'<span data-thread="{thread}"><button class="btn" data-act="switch">Mở lại cuộc trò chuyện này</button></span>'
    elif len(rows)>limit:more=f'<a href="/?p=tutor&amp;offset={start+limit}">Tin cũ hơn</a>'
    if start:more+=' <a href="/?p=tutor">Tin mới nhất</a>'
    selected=int(a.get('b',0))
    options='<option value="0">Tự nhận diện bài</option>'+''.join(
        f'<option value="{b}" {"selected" if b==selected else ""}>{h(cat.title(b))}</option>' for b in cat.lessons)
    apple=icon('apple').replace('<svg ','<svg id="newton-avatar" ')
    intro=('<a class="btn small" href="/?p=tutor">Quản lý hội thoại</a>' if mini else heading('Gia sư Newton')+old)
    return intro+f"""
    <section class="paper classroom">
    <form class="chat-top" action="/" method="post">
        {hidden(csrf=user['csrf'],thread=thread)}
        <button class="btn small" name="p" value="new">+ Trò chuyện mới</button>
        <button class="plain" name="p" value="clear" data-confirm="Xóa toàn bộ lịch sử trò chuyện của tài khoản này?">Xóa lịch sử</button>
    </form>
    <div id="messages" tabindex="0" aria-label="Hội thoại">
        {more}
        <div class="intro-bot">{apple}<div><b>Chào em, mình là Newton!</b>
          <p>Hỏi về bài học hoặc nhập các lần đo. Ví dụ “10,1; 10,2; 10,3 cm. Sai số dụng cụ 0,05 cm”.</p>
          <small>Mình dùng kiến thức đã duyệt và các phép tính có sẵn. Em đừng gửi thông tin cá nhân nhé.</small></div></div>
        <div id="recent" role="log" aria-live="polite">{active}</div>
        <div class="suggest" id="versions">{choices(db,cat,ctx,cfg)}</div>
    </div>
    <form {"hidden" if thread!=current or start else ""} class="compose" method="post" action="/" id="compose">
        {hidden(csrf=user['csrf'],p='chat',thread=thread)}
        <select name="b" aria-label="Chọn bài">{options}</select>
        <div class="write"><textarea rows="2" name="ask" maxlength="{cfg['length']}" required
           aria-label="Tin nhắn" placeholder="Hỏi Newton…">{h(a.get("ask","")[:cfg["length"]])}</textarea>
           <button class="btn red" type="submit">Gửi {icon('send')}</button></div>
        <div class="chat-info"><small>Enter để gửi · Shift + Enter để xuống dòng</small>
           <small id="status" role="status"></small></div>
    </form></section>"""
