"""Server-side management views. No permission decision relies on navigation visibility."""
import datetime as dt
import os
import json
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path
from html import escape as h
from urllib.parse import urlencode
import csvbank
import richtext as rt
import texts
import manage
from access import Download,Problem,reset,authenticate
from catalog import (KINDS,FAMILIES,FIELDS,STATES,save,parse,raw_fields,invalidate,
                     dumps,current,question_code)
from drawings import brand,document,icon,account_link
from storage import (settings,put,get,student_path,FEATURES,SOLVERS,TOOLS,LIMITS,
                     TZ,today,audit,trim)
from variants import norm,issue,parameters

TABS={'overview':'Tổng quan','theory':'Lý thuyết','lesson':'Bài học luyện tập','question':'Câu hỏi','csv':'Nhập và xuất CSV',
      'users':'Tài khoản','knowledge':'Gia sư Newton','unknown':'Câu cần bổ sung',
      'formulas':'Công thức','post':'Bảng tin','settings':'Cấu hình','audit':'Nhật ký','backup':'Sao lưu'}
TABS.update(lab62='Thí nghiệm',health='Tình trạng hệ thống',analytics='Thống kê',support='Góp ý và báo lỗi',mail='Dịch vụ email',helpdesk='Giới thiệu và FAQ')
PAGE=15
TEXT={'draft':'Lưu nháp','publish':'Xuất bản','hide':'Ẩn','restore':'Khôi phục',
      'delete':'Xóa mềm','lock':'Khóa','unlock':'Mở khóa','reset':'Đặt lại mật khẩu',
      'settings':'Lưu cấu hình','import':'Nhập CSV','backup':'Sao lưu','discard':'Bỏ qua'}
NOTICES={'notice':'Thông báo','update':'Lịch sử cập nhật'}

def hidden(**kwargs):
    return ''.join(f'<input type="hidden" name="{k}" value="{h(str(v))}">' for k,v in kwargs.items())

def href(tab,**p):
    return '/admin?'+h(urlencode(dict(tab=tab,**p)))

def link(tab,text,**p):
    return f'<a href="{href(tab,**p)}">{h(text)}</a>'

def button(op,label='',confirm=False,style=''):
    attr=' data-confirm="Xác nhận thao tác này?"' if confirm else ''
    return f'<button class="btn {style}" name="op" value="{op}"{attr}>{h(label or TEXT[op])}</button>'

def form(user,tab,**data):
    return '<form method="post" action="/admin">'+hidden(csrf=user['csrf'],tab=tab,**data)

def options(items,selected):
    return ''.join(f'<option value="{h(str(k))}" {"selected" if str(k)==str(selected) else ""}>{h(str(v))}</option>'
                   for k,v in items.items())

def table(titles,rows):
    head=''.join('<th>'+h(x)+'</th>' for x in titles)
    body=''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in row)+'</tr>' for row in rows)
    if not body:
        body=f'<tr><td colspan="{len(titles)}">Chưa có dữ liệu phù hợp.</td></tr>'
    return f'<div class="scrolltable"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'

def paginate(a,count):
    total=max(1,(count+PAGE-1)//PAGE)
    page=min(total,max(1,int(a.get('page',1))))
    start=(page-1)*PAGE
    params={k:v for k,v in a.items() if k in ('s','b','kind','state','grade')}
    prev=link(a['tab'],'← Trước',page=page-1,**params) if page>1 else ''
    after=link(a['tab'],'Sau →',page=page+1,**params) if page<total else ''
    return start,f'<div class="pager">{prev} Trang {page}/{total} · {count} mục {after}</div>'

def search(a,more=''):
    return f"""<form class="tools" action="/admin">{hidden(tab=a['tab'])}
    <input aria-label="Tìm kiếm" name="s" placeholder="Tìm kiếm…" maxlength="150" value="{h(a.get('s',''))}">
    {more}<button class="btn">Tìm</button></form>"""

def panel(name,body):
    return f'<section class="paper block"><h2>{h(name)}</h2>{body}</section>'

def display(db,user,a,body):
    tab=a['tab']
    nav=''.join(f'<a href="{href(k)}" {"aria-current=page" if k==tab else ""}>{v}</a>'
                for k,v in TABS.items())
    msg='<p class="flash" role="status">Đã lưu thay đổi.</p>' if a.get('saved')=='1' else ''
    return document(TABS[tab],f"""
    <header class="topbar"><a href="/" class="wordmark">{brand()}PhysicStart</a>
    <a href="/">Về trang học</a><div class="profile">{account_link(user)}
    <form method="post" action="/logout">{hidden(csrf=user['csrf'])}<button class="btn small">Đăng xuất</button></form></div></header>
    <div class="desk"><aside class="side"><strong>Quản trị</strong>{nav}</aside>
    <main class="admin-main"><h1>{TABS[tab]}</h1>{msg}{body}</main></div>""",'admin',user['theme'])

def report(db):
    cat=current(db)
    scalar=lambda sql,*args: db.execute(sql,args).fetchone()[0]
    date=today()
    periods=[(n,scalar('SELECT count(DISTINCT uid) FROM daily WHERE day BETWEEN ? AND ?',
                      (date-dt.timedelta(days=n-1)).isoformat(),date.isoformat())) for n in (1,7,30)]
    total,correct=db.execute('SELECT coalesce(sum(n),0),coalesce(sum(correct),0) FROM scores').fetchone()
    msgs=int(get(db,'previous_chats',0))+scalar('SELECT coalesce(sum(messages),0) FROM daily')
    used=manage.usage()/1048576
    cards=[('Tài khoản',scalar('SELECT count(*) FROM users')),('Hoạt động hôm nay',periods[0][1]),
           ('Trong 7 ngày',periods[1][1]),('Trong 30 ngày',periods[2][1]),('Lượt làm bài',total),
           ('Tỉ lệ đúng',f'{100*correct/total:.1f}%' if total else '—'),('Lượt hỏi Newton',msgs),
           ('Bài đang mở',len(cat.lessons)),('Câu đang mở',cat.total),
           ('Tổng bài / câu',str(scalar("SELECT count(*) FROM items WHERE family='lesson' AND state!='deleted'"))
            +' / '+str(scalar("SELECT count(*) FROM items WHERE family='question' AND state!='deleted'"))),
           ('Dữ liệu SQLite',f'{used:.2f} MiB')]
    out='<div class="metrics">'+''.join(f'<div class="paper"><small>{k}</small><strong>{v}</strong></div>' for k,v in cards)+'</div>'
    if used>=max(1,int(os.environ.get('PHYSICSTART_QUOTA_MB',512)))*settings(db)['warning']/100:
        out+='<p class="error">Dung lượng dữ liệu cao. Hãy sao lưu và kiểm tra hạn mức tài khoản.</p>'
    days=[(date-dt.timedelta(days=i)).isoformat() for i in reversed(range(14))]
    data={d:(n,q,m) for d,n,q,m in db.execute('''SELECT day,count(*),sum(attempts),sum(messages)
           FROM daily WHERE day>=? GROUP BY day''',(days[0],))}
    mx=max([1]+[v[0] for v in data.values()])
    chart=''
    for day in days:
        n,q,m=data.get(day,(0,0,0))
        chart+=f'<div title="{day} · {q} lượt làm · {m} tin"><b>{n}</b><i style="height:{2+100*n//mx}px"></i><small>{day[8:]}/{day[5:7]}</small></div>'
    out+=panel('Người hoạt động · 14 ngày',f'<div class="bars">{chart}</div><p class="fine">Theo ngày Việt Nam, gồm người đã đăng nhập và sử dụng web. Lượt v3 chưa có ngày chỉ tính vào tổng. Dung lượng chỉ gồm SQLite, hạn mức máy chủ còn tính cả mã và tệp khác.</p>')
    from storage import EXERCISES_PAUSED
    if EXERCISES_PAUSED:
        return out+panel('Lộ trình học và luyện tập','Nội dung đang cập nhật. Tổng lượt làm vẫn bao gồm lịch sử cũ.')+topics(db)
    top=db.execute('SELECT b,i,n,n-correct FROM scores WHERE n>0 ORDER BY (n-correct)*1.0/n DESC,n DESC LIMIT 10')
    out+=panel('Câu có tỉ lệ sai cao',table(['Mã','Sai / lượt','Tỉ lệ sai'],[
        (link('question',question_code(b,i),s=question_code(b,i)),f'{w}/{n}',f'{100*w/n:.1f}%') for b,i,n,w in top if w]))
    rows=db.execute('SELECT b,sum(n) FROM scores GROUP BY b ORDER BY 2 DESC LIMIT 10')
    out+=panel('Bài luyện nhiều nhất',table(['Bài','Lượt'],[(h(cat.title(b) if b in cat.lessons else f'Bài {b} (đã ẩn)'),n) for b,n in rows]))
    return out+topics(db)

def topics(db):
    return panel('Chủ đề được hỏi nhiều',table(['Chủ đề','Lượt hỏi'],[
        (h(t),n) for t,n in db.execute('SELECT topic,n FROM topics ORDER BY n DESC LIMIT 10')]))

def lesson_names(db):
    names={}
    for b,src in db.execute("SELECT b,coalesce(live,draft) FROM items WHERE family='lesson' ORDER BY b"):
        names[b]=f"Bài {b} · "+json.loads(src)['title'][:60]
    return names

def subset(db,a):
    family=a['tab']
    term=norm(a.get('s','')[:150])
    where='family=?'
    args=[family]
    if family=='question' and not a.get('state'):
        where+=" AND state!='deleted'"
    for k in ('b','state'):
        if a.get(k):
            where+=' AND '+k+'=?'
            args.append(a[k])
    order="b,i" if family=='question' else 'id DESC'
    for r in db.execute('SELECT * FROM items WHERE '+where+' ORDER BY '+order,args):
        d=json.loads(r['live'] or r['draft'])
        code=question_code(r['b'],r['i']) if family=='question' else f"Bài {r['b']}"
        if a.get('kind') and a['kind']!=d.get('kind'):
            continue
        if term and term.replace(' ','') not in norm(code).replace(' ','') and term not in norm((r['live'] or '')+' '+(r['draft'] or '')):
            continue
        yield r

def filters(db,a):
    more='<select aria-label="Trạng thái" name="state">'+options({'':'Mọi trạng thái',**STATES},a.get('state'))+'</select>'
    if a['tab'] in ('question','knowledge'):
        more+='<select aria-label="Bài học" name="b">'+options({'':'Mọi bài',**lesson_names(db)},a.get('b'))+'</select>'
    if a['tab']=='question':
        more+='<select aria-label="Dạng câu" name="kind">'+options({'':'Mọi dạng',**KINDS},a.get('kind'))+'</select>'
    return search(a,more)

def inventory(db,user,a):
    family=a['tab']
    out=f'<div class="tools"><a class="btn red" href="{href(family,edit=0)}">+ Thêm mới</a>'
    if family=='question':
        args={k:a[k] for k in ('s','state','kind','b') if k in a}
        out+=link('question','Xuất CSV theo bộ lọc',export=1,**args)+' '+link('csv','Nhập CSV')
    if family=='knowledge':
        out+=link('unknown','Câu cần bổ sung')+' '+link('settings','Giới hạn sử dụng')
    out+='</div>'+filters(db,a)
    rows=list(subset(db,a))
    start,pg=paginate(a,len(rows))
    body=[]
    for r in rows[start:start+PAGE]:
        obj=json.loads(r['live'] or r['draft'])
        code=question_code(r['b'],r['i']) if family=='question' else (f"Bài {r['b']}" if r['b'] else 'Chung')
        extra=KINDS.get(obj.get('kind'),NOTICES.get(obj.get('kind'),''))
        if family=='lesson':
            extra='Vị trí '+obj['order']
        label=h(obj.get('title',obj.get('stem',''))[:125]) or '(Chưa đặt tên)'
        flag=STATES[r['state']]+(' · Có nháp' if r['draft'] and r['live'] else '')
        actions=form(user,family,key=r['id'],modified=r['modified'])+link(family,'Sửa',edit=r['id'])
        if r['state']=='published':
            actions+=button('hide',confirm=True,style='small')
        if r['state']!='deleted':
            actions+=button('delete',confirm=True,style='small')
        else:
            actions+=button('restore',confirm=True,style='small')
        body.append((code+'<br><small>'+h(extra)+'</small>',label,flag,actions+'</form>'))
    out+=table(['Mục','Nội dung','Trạng thái','Thao tác'],body)+pg
    return out+(topics(db) if family=='knowledge' else '')

def edit_form(db,user,a,row=None,fields=None):
    family=a['tab']
    key=row['id'] if row else 0
    if fields is None:
        fields=raw_fields(family,json.loads(row['draft'] or row['live'])) if row else {}
    out=form(user,family,key=key,modified=row['modified'] if row else 0)
    if family in ('question','knowledge'):
        if row:
            out+=f'<p>Bài {row["b"]}</p>' if row['b'] else '<p>Dùng chung các bài</p>'
        else:
            lessons=lesson_names(db)
            if family=='knowledge':
                lessons={0:'Chung cho mọi bài',**lessons}
            out+='<label>Bài học<select name="b">'+options(lessons,fields.get('b'))+'</select></label>'
    if family=='knowledge' and a.get('unknown_id'):
        uid=int(a['unknown_id'])
        hit=db.execute('SELECT phrase FROM unknowns WHERE id=?',(uid,)).fetchone()
        if hit:
            fields=dict(fields)
            fields.setdefault('title',hit[0])
            fields.setdefault('aliases',hit[0])
            out+=hidden(unknown_id=uid)
    if family=='question':
        out+='<p class="fine">Có thể chèn ảnh trong đề, đáp án, phương án sai, lời giải và gợi ý. Mỗi phương án cần có chữ hoặc số riêng để chấm bài.</p>'
        out+='<p class="fine">Mỗi đáp án hoặc phương án cách nhau bằng ~. Đúng sai dùng Đúng hoặc Sai. Với trắc nghiệm, nhập đáp án đúng riêng. Nếu dùng phản hồi, đặt theo thứ tự phương án sai.</p>'
        out+=f'<details><summary>Biến ngẫu nhiên cho phép</summary><p>Ví dụ khi a = 12 và khoảng cách = 3</p><p>{h(", ".join("{"+k+"} = "+str(v) for k,v in parameters(12,3).items()))}</p></details>'
    if family=='knowledge':
        out+='<p class="fine">Ngăn từ đồng nghĩa bằng |, mỗi mẫu trả lời một dòng. Công thức là văn bản để giải thích. Chỉ các phép tính đã lập trình mới tự thay số.</p>'
    for k,(label,size) in FIELDS[family].items():
        val=str(fields.get(k,''))
        if k in rt.RICH.get(family,()):
            out+=rt.editor(k,label,val,fields.get('rich',{}).get(k,''))
            continue
        if k=='kind':
            ctrl=f'<select name="{k}">'+options(KINDS if family=='question' else NOTICES,val)+'</select>'
        elif size>190:
            ctrl=f'<textarea name="{k}" rows="{5 if size>3000 else 2}" maxlength="{size}">{h(val)}</textarea>'
        else:
            ctrl=f'<input name="{k}" maxlength="{size}" value="{h(val)}">'
        out+=f'<label>{label}{ctrl}</label>'
    out+='<div class="buttons">'+button('preview','Xem trước')+button('draft')+button('publish',confirm=True,style='red')+link(family,'Hủy')+'</div></form>'
    heading='Sửa' if row else 'Thêm mới'
    if row and family=='question':
        heading+=' · '+question_code(row['b'],row['i'])
    return panel(heading,out)

def preview(family,doc):
    if family=='question':
        q=issue(0,0,412,doc)
        out='<div class="rich-view q-stem">'+rt.formatted(q,'stem')+'</div>'
        out+=''.join('<div class="rich-view">○ '+rt.option(q,x)+'</div>' for x in q['options'])
        out+='<h3>Đáp án</h3><div class="rich-view">'+' / '.join(rt.option(q,x) for x in q['answers'])+'</div>'
        out+=''.join('<div class="rich-view">'+rt.formatted(q,k)+'</div>' for k in ('hint','working','why','note') if q.get(k))
    else:
        out=''.join(f'<h3>{label}</h3><div class="multiline rich-view">{rt.formatted(doc,k)}</div>'
                    for k,(label,_) in FIELDS[family].items() if doc[k])
    return panel('Xem trước · Chưa lưu',out)

def csv_form(user):
    examples=' · '.join(f'<a href="/admin?tab=csv&amp;sample={k}">{name}</a>' for k,name in KINDS.items())
    return panel('Nhập câu hỏi mới',f"""<p>Tải mẫu CSV · {examples}</p>
        <p>Chọn tệp UTF-8 có dấu phẩy phân cột hoặc dán nội dung. Tối đa 250 câu và 600 KB mỗi lần.
        CSV lưu văn bản thuần. Dùng trình soạn câu hỏi để chèn ảnh và định dạng sau khi nhập. Cột ma để trống. Xuất dữ liệu theo bộ lọc tại {link('question','Câu hỏi')}.</p>
        {form(user,'csv')}<label>Chọn tệp<input type="file" accept=".csv,text/csv" id="csvfile"></label>
        <label>Nội dung CSV<textarea name="raw" required rows="7"></textarea></label>
        {button('review','Kiểm tra và xem trước')}</form>""")

def csv_preview(db,user,f):
    digest,rows=csvbank.preview(db,f['raw'])
    listing=table(['Bài','Dạng','Đề bài','Đáp án','Lời giải'],[(b,KINDS[q['kind']],h(q['stem']),
              h(' / '.join(q['answers'])),h(q['why'])) for b,q in rows])
    return panel(f'Đã kiểm tra {len(rows)} câu',listing+form(user,'csv')+hidden(digest=digest)
                 +'<textarea hidden name="raw">'+h(f['raw'])+'</textarea>'
                 +button('import','Nhập và xuất bản',True,'red')+'</form>')

def users(db,user,a):
    if 'uid' in a:
        uid=int(a['uid'])
        row=db.execute('SELECT name,role FROM users WHERE id=?',(uid,)).fetchone()
        if not row:
            raise ValueError('Không tìm thấy tài khoản.')
        rows=[]
        if student_path(uid).exists():
            uri=student_path(uid).as_uri()+'?mode=ro'
            with closing(sqlite3.connect(uri,uri=True)) as pupil:
                rows=list(pupil.execute('''SELECT b,count(DISTINCT i),count(*),sum(ok) FROM log GROUP BY b'''))
        out=table(['Bài','Số câu đã làm','Lượt làm','Lượt đúng'],rows)
        size=student_path(uid).stat().st_size if student_path(uid).exists() else 0
        photo=db.execute('SELECT coalesce(max(length(avatar)),0) FROM preferences WHERE uid=?',(uid,)).fetchone()[0]
        out+=f'<p>Tệp cá nhân · {size/1024:.1f} KiB. Ảnh · {photo/1024:.1f} KiB.</p>'
        if row['role']=='student':
            out+=form(user,'users',uid=uid)+"""<label>Mật khẩu tạm thời
            <input type="password" name="password" autocomplete="new-password" minlength="10" maxlength="128" required></label>
            <p>Học sinh phải đổi mật khẩu khi đăng nhập. Các phiên cũ sẽ hết hiệu lực.</p>"""+button('reset',confirm=True)+'</form>'
        return panel(row['name'],out+'<p>'+link('users','Danh sách tài khoản')+'</p>')
    needle=a.get('s','')[:100].lower()
    query=' FROM users WHERE instr(name,?)>0'
    count=db.execute('SELECT count(*)'+query,(needle,)).fetchone()[0]
    start,pg=paginate(a,count)
    rows=[]
    for uid,name,role,locked in db.execute('SELECT id,name,role,locked'+query+' ORDER BY id DESC LIMIT ? OFFSET ?',(needle,PAGE,start)):
        controls=link('users',name,uid=uid)
        act=form(user,'users',uid=uid)+button('unlock' if locked else 'lock',confirm=True,style='small')+'</form>'
        rows.append((controls,'Quản trị' if role=='admin' else 'Học sinh','Đã khóa' if locked else 'Đang mở',act))
    return search(a)+'<p class="fine">Bấm tên để xem tiến độ và đặt lại mật khẩu học sinh.</p>'+table(['Tên','Vai trò','Trạng thái','Thao tác'],rows)+pg

def configuration(db,user):
    cfg=settings(db)
    out=form(user,'settings')
    for k,label in {**FEATURES,'maintenance':'Bảo trì · Chỉ quản trị viên vào được'}.items():
        out+=f'<label><input type="checkbox" name="{k}" value="1" {"checked" if cfg[k] else ""}> {label}</label>'
    out+='<h3>Phép tính tự động của Newton</h3><p>Công tắc áp dụng cho đề tự nhập. Lời giải có sẵn của câu đã xuất bản vẫn được giữ.</p>'
    for k,label in SOLVERS.items():
        out+=f'<label><input type="checkbox" name="{k}" value="1" {"checked" if cfg[k] else ""}> {label}</label>'
    out+='<h3>Công cụ học tập</h3>'
    for k,label in TOOLS.items():
        out+=f'<label><input type="checkbox" name="{k}" value="1" {"checked" if cfg[k] else ""}> {label}</label>'
    out+='<h3>Giới hạn</h3>'
    for k,(label,default,low,high) in LIMITS.items():
        out+=f'<label>{label} ({low}–{high})<input type="number" name="{k}" required min="{low}" max="{high}" value="{cfg[k]}"></label>'
    return panel('Tính năng và giới hạn',out+button('settings',confirm=True,style='red')+'</form>')

def logs(db,user,a):
    unknown=a['tab']=='unknown'
    query=' FROM unknowns WHERE instr(phrase,?)' if unknown else " FROM audit WHERE instr(lower(actor||' '||event||' '||object),?)"
    args=(a.get('s','').lower()[:100],)
    count=db.execute('SELECT count(*)'+query,args).fetchone()[0]
    start,pg=paginate(a,count)
    rows=db.execute('SELECT *'+query+' ORDER BY id DESC LIMIT ? OFFSET ?',(*args,PAGE,start))
    if unknown:
        body=table(['Cụm từ đã lọc','Lượt','Xử lý'],[(h(t),n,link('knowledge','Soạn câu trả lời',edit=0,unknown_id=k)+
              form(user,'unknown',unknown_id=k)+button('discard',confirm=True,style='small')+'</form>') for k,t,n in rows])
        return '<p>Chỉ giữ từ khóa học tập trong danh sách cho phép. Hãy kiểm chứng trước khi xuất bản.</p>'+search(a)+body+pg
    return search(a)+table(['Giờ Việt Nam','Tài khoản','Thao tác','Đối tượng'],[
        (dt.datetime.fromtimestamp(t,TZ).strftime('%d/%m/%Y %H:%M'),h(w),h(e),h(o)) for _,t,w,e,o in rows])+pg

def editrow(db,family,key):
    if key==0:
        return None
    row=db.execute('SELECT * FROM items WHERE id=? AND family=?',(key,family)).fetchone()
    if not row:
        raise Problem('Không tìm thấy mục.',404)
    return row

def change(db,user,fields):
    f=fields
    op,tab=f['op'],f['tab']
    obj=TABS[tab]
    actor=user['name']
    if tab=='theory':
        return texts.change(db,user,f)
    if tab in FAMILIES:
        row=editrow(db,tab,int(f.get('key',0)))
        if row and int(f['modified'])!=row['modified']:
            raise Problem('Nội dung đã thay đổi ở phiên khác. Mở lại mục để kiểm tra.',409)
        if op in ('draft','publish','preview'):
            fields,rich,images=rt.prepare(db,tab,f)
            doc=parse(tab,fields,op!='draft')
            if rich:
                doc['rich']=rich
            if op=='preview':
                return display(db,user,f,preview(tab,doc)+edit_form(db,user,f,row,dict(fields,rich=rich)))
            key=save(db,tab,int(f.get('b',0)),doc,op,row)
            if tab in rt.RICH:
                rev=(row['rev']+1 if row else 1) if tab=='question' else 0
                rt.bind(db,'item:'+str(key),'practice',op,images,rev)
            if tab=='knowledge' and op=='publish' and f.get('unknown_id'):
                db.execute('DELETE FROM unknowns WHERE id=?',(int(f['unknown_id']),))
        elif op in ('hide','delete','restore') and row:
            key=row['id']
            state='deleted' if op=='delete' else ('hidden' if row['live'] else 'draft')
            db.execute('UPDATE items SET state=?,modified=modified+1 WHERE id=?',(state,key))
            if tab in rt.RICH:
                rt.bind(db,'item:'+str(key),'practice',op)
            invalidate(db)
        else:
            raise ValueError()
        obj+=f' · #{key}'
    elif tab=='users' and op in ('lock','unlock','reset'):
        uid=int(f['uid'])
        target=db.execute('SELECT name,role FROM users WHERE id=?',(uid,)).fetchone()
        if not target:
            raise ValueError('Không có tài khoản này.')
        obj=target['name']
        if op=='reset':
            if target['role']!='student':
                raise Problem('Chỉ đặt lại mật khẩu học sinh ở đây.',403)
            reset(db,uid,f['password'])
            import mailer,recovery
            mailer.send(db,recovery.address(db,uid),'changed')
        else:
            try:
                db.execute('UPDATE users SET locked=? WHERE id=?',(int(op=='lock'),uid))
            except sqlite3.IntegrityError:
                raise Problem('Cần giữ ít nhất một quản trị viên đang hoạt động.',409) from None
            db.execute('DELETE FROM sessions WHERE user_id=?',(uid,))
    elif tab=='settings' and op=='settings':
        cfg={k:int(f.get(k)=='1') for k in [*FEATURES,*SOLVERS,*TOOLS,'maintenance']}
        for k,(label,_,lo,hi) in LIMITS.items():
            cfg[k]=int(f[k])
            if not lo<=cfg[k]<=hi or (k=='history' and cfg[k]%2):
                raise ValueError('Kiểm tra giới hạn '+label.lower()+'.')
        put(db,'options',dumps(cfg))
        trim(db,'unknowns',cfg['unknown'])
    elif tab=='unknown' and op=='discard':
        db.execute('DELETE FROM unknowns WHERE id=?',(int(f['unknown_id']),))
    elif tab=='csv' and op=='review':
        return display(db,user,f,csv_preview(db,user,f))
    elif tab=='csv' and op=='import':
        obj=str(csvbank.import_rows(db,f['raw'],f['digest']))+' câu hỏi'
        tab='question'
    else:
        raise ValueError()
    audit(db,actor,TEXT[op],obj)
    return '/admin?tab='+tab+'&saved=1'

def handle(db,user,a,fields):
    if user['role']!='admin':
        raise Problem('Cần quyền quản trị.',403)
    a=fields if fields is not None else a
    tab=a.setdefault('tab','overview')
    if tab not in TABS:
        raise Problem('Không có mục này.',404)
    if tab=='lab62':
        import lab62
        return display(db,user,a,lab62.panel('admin'))
    import dashboard,support,editions
    if tab=='settings':
        from platform57 import policy
        if a.get('op')=='module' and fields:return policy.configure(db,user,a)
        if a.get('op')=='quota' and fields:
            q=int(a['quota'])
            if not 256<=q<=65536:raise Problem('Kiểm tra hạn mức.')
            put(db,'quota57',q)
            audit(db,user['name'],'Hạn mức KiB',q)
            return '/admin?tab=settings&saved=1#modules57'
    if tab=='health':
        import health
        if fields is not None:return health.test_mail(db,a)
        return display(db,user,a,health.page(db,user,a))
    if fields is not None:
        if tab in ('support','helpdesk'):return support.handle(db,user,a)
        if tab=='theory' or tab in FAMILIES:
            if a['op']=='autosave':return editions.autosave(db,user,a)
            if a['op'] in ('publish','draft','hide','delete'):editions.before(db,user,a)
        if tab=='backup' and a.get('op')=='backup':
            authenticate(db,'/login',dict(name=user['name'],password=a['password']))
            audit(db,user['name'],'Yêu cầu sao lưu')
            db.commit()
            file=tempfile.TemporaryFile()
            try:
                manage.backup(file)
                file.seek(0)
                return Download(f'PhysicStart-{today()}.zip','application/zip',file)
            except Exception:
                file.close()
                raise
        return change(db,user,a)
    if tab=='analytics':
        body=dashboard.report(db,a)
        if isinstance(body,Download):return body
    elif tab=='mail':body=dashboard.mail(db)
    elif tab=='support':body=support.feedback(db,user,a,True)
    elif tab=='helpdesk':body=support.editor(db,user)
    elif tab=='overview':
        body=report(db)
    elif tab=='theory':
        body=editions.editor(db,user,a) if 'edit' in a else texts.inventory(db,user,a)
    elif tab in FAMILIES:
        if 'edit' in a:
            body=editions.editor(db,user,a)
        elif tab=='question' and a.get('export'):
            data=csvbank.export(subset(db,a))
            audit(db,user['name'],'Xuất CSV','Câu hỏi')
            return Download('cau-hoi.csv','text/csv; charset=utf-8',data)
        else:
            body=inventory(db,user,a)
    elif tab=='formulas':
        cfg=settings(db)
        body=panel('Tự động thay số',table(['Nhóm','Trạng thái'],[(v,'Bật' if cfg[k] else 'Tắt') for k,v in SOLVERS.items()])+link('settings','Bật hoặc tắt nhóm phép tính'))
        term=norm(a.get('s',''))
        entries=[(key,x) for key,x in current(db).knowledge.items() if x.get('formula') and term in norm(x['title']+' '+x['formula'])]
        start,pg=paginate(a,len(entries))
        body+=search(a)+link('knowledge','Thêm công thức vào kho kiến thức',edit=0)
        body+=table(['Chủ đề','Công thức đã công bố','Đơn vị','Thao tác'],[(h(x['title']),h(x['formula']),h(x['unit']),link('knowledge','Chỉnh sửa',edit=key)) for key,x in entries[start:start+PAGE]])+pg
    elif tab=='users':
        body=users(db,user,a)
    elif tab=='settings':
        body=configuration(db,user)+policy.admin_panel(db,user)
    elif tab=='csv':
        if a.get('sample') in KINDS:
            name=a['sample']+'.csv'
            return Download(name,'text/csv; charset=utf-8',(Path(__file__).parent/'samples'/name).read_bytes())
        body=csv_form(user)
    elif tab=='backup':
        body=panel('Sao lưu riêng tư',f"""<p>Dữ liệu SQLite hiện dùng {manage.usage()/1048576:.2f} MiB.
         Gói ZIP chứa tài khoản, tiến độ, lịch sử trao đổi, bài soạn, ảnh và ghi chú riêng. Giữ kín và lưu ngoài thư mục công khai.
         Với dữ liệu lớn, dùng lệnh sao lưu trong Bash khi web tạm ngừng ghi.</p>
         {form(user,tab)}<label>Nhập lại mật khẩu quản trị
         <input type="password" autocomplete="current-password" name="password" required></label>
         {button('backup','Tạo và tải bản sao',True,'red')}</form>""")
    else:
        body=logs(db,user,a)
    return display(db,user,a,body)
