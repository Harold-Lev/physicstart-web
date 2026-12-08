CSS="\n*{box-sizing:border-box}body{margin:0;background:#f3f6f3;color:#193a37;font:17px/1.55 'Segoe UI',sans-serif}header{background:#103d39;color:white;padding:17px max(5%,calc((100% - 1040px)/2));display:flex;align-items:center;justify-content:space-between}header strong{font-size:25px}main,nav{max-width:1040px;margin:auto;padding:20px}nav{display:flex;gap:8px;flex-wrap:wrap}nav a{color:#26544d;padding:6px 12px;text-decoration:none;border-radius:20px}nav a.on{background:#d7eadc}main{padding-top:0}section,article{background:white;border:1px solid #cddcd3;border-radius:20px;padding:clamp(18px,4vw,36px);margin:12px 0}.hero{background:#164b45;color:white;border:none}.hero small{color:#b5e1c7}h1{font-size:clamp(30px,5vw,53px);letter-spacing:-.04em;line-height:1.12;margin:12px 0}h2{font-size:23px;margin:8px 0}p{max-width:75ch}button,.btn{display:inline-block;background:#156653;color:white;text-decoration:none;border:none;border-radius:10px;padding:10px 18px;font:inherit;cursor:pointer;margin:4px 4px 4px 0}.hero .btn{background:#e2f59a;color:#173e34}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px}.grid article{padding:20px}input,select{font:inherit;padding:8px;max-width:100%;border:1px solid #97afa2;border-radius:8px}label{display:block;margin:12px 0}input[type=number]{width:90px}.track{height:95px;background:repeating-linear-gradient(90deg,#deebe4 0 1px,transparent 1px 10%),#f4f8ed;border-bottom:4px solid #537466;position:relative;margin:18px 0}.cart{font-size:34px;position:absolute;bottom:0;left:var(--end);animation:roll var(--time) cubic-bezier(.333,0,.667,.333) both}@keyframes roll{from{left:0}to{left:var(--end)}}progress{accent-color:#15805b;width:100%}small{color:#45665e}a{color:#166952}svg{max-width:100%}aside{background:#edf5eb;padding:14px 20px;margin:18px 0;border-left:4px solid #30865f;border-radius:8px}aside dd{margin:2px 0 10px}"
from urllib.parse import parse_qs, urlsplit, urlencode
from urllib.request import Request, urlopen
from html import escape as h
from contextlib import closing
import json, os, re, secrets, math
from content import BANK, TITLES, PAGES, HINTS, question_code
from variants import norm, issue, grade
from glossary import NOTES


KINDS={'mc':'Trắc nghiệm','tf':'Đúng / Sai','short':'Trả lời ngắn'}
NAV={'home':'Lộ trình','find':'Tìm bài','practice':'Luyện tập','lab':'Phòng thí nghiệm','book':'Sổ lỗi sai','tutor':'Gia sư Newton'}
def link(p,label,**kw):
    return '<a class="btn" href="/?'+h(urlencode(dict(p=p,**kw)))+'">'+h(label)+'</a>'
def hidden(**kw):
    return ''.join(f'<input type="hidden" name="{k}" value="{h(str(v),quote=True)}">' for k,v in kw.items())
def title(b):return f'Bài {b} · {TITLES[b-1]}'
def summary(b):
    return dict.fromkeys(q['tag'] for q in BANK[b])
def lesson_id(a):
    b=int(a.get('b',1))
    if b not in BANK:raise ValueError()
    return b
def check_i(a,b):
    i=int(a['i'])
    if i not in range(len(BANK[b])):raise ValueError()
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
def render(db,a,username,csrf):
    p=a.get('p','home'); b=lesson_id(a)
    rows=list(db.execute('select b,i,ok from log order by id'))
    latest={(n,j):ok for n,j,ok in rows}
    menu=''.join(link(k,v) for k,v in NAV.items())
    if p in ('home','find','practice'):
        heading={'home':'Chương I · Mở đầu','find':'Tìm bài','practice':'Chọn bài để luyện tập'}[p]
        c=f'<section class="hero"><small>VẬT LÍ 10 · KẾT NỐI TRI THỨC VỚI CUỘC SỐNG</small><h1>{heading}</h1><p>3 bài học · 180 câu hỏi</p></section>'
        term=a.get('s','')[:150] if p=='find' else ''
        if p=='find':c+='<form><input type="hidden" name="p" value="find"><label>Số bài, tên bài, từ khóa hoặc mã câu <input name="s" value="'+h(term,quote=True)+'" placeholder="Ví dụ: B03-C041, bai 2, an toan"></label><button>Tìm kiếm</button></form>'
        code_match = re.fullmatch(r'b0*(\d+)\s*[-–]?\s*c0*(\d+)',term.strip(),re.I)
        if code_match:
            n,num = map(int,code_match.groups())
            if n in BANK and 1<=num<=len(BANK[n]):
                entry=BANK[n][num-1]
                c+=f'<article><small>{question_code(n,num-1)} · {KINDS[entry["kind"]]}</small><h2>{title(n)} · Câu {num}</h2><p>{h(entry["tag"])}</p>'+link('q','Mở câu hỏi',b=n,i=num-1)+'</article>'
            else:
                c+='<p>Không tìm thấy mã câu này. Kiểm tra lại số bài và số câu.</p>'
        else:
            c+='<div class="grid">'; count=0
            for n in BANK:
                hay=norm(title(n)+' '+' '.join(summary(n))).split()
                if not all(any(word in w for w in hay) for word in norm(term).split()):continue
                count+=1; done=sum(x==n for x,j in latest)
                c+=f'<article><small>SGK · TRANG {PAGES[n-1]}</small><h2>{title(n)}</h2><p>Đã làm {done}/60 câu</p><progress value="{done}" max="60"></progress><p>'+link('lesson','Mở bài',b=n)+'</p></article>'
            c+='</div>' if count else '</div><p>Không tìm thấy bài phù hợp. Thử số bài hoặc từ khóa ngắn hơn.</p>'
    elif p=='lesson':
        c=f'<section class="hero"><small>SGK · TRANG {PAGES[b-1]}</small><h1>{title(b)}</h1><p>Đã làm {sum(n==b for n,j in latest)}/60 câu · Đúng ở lần gần nhất: {sum(ok for (n,j),ok in latest.items() if n==b)}</p></section>'
        c+='<section><details><summary><b>Kiến thức cần nhớ</b></summary>'+''.join(f'<h3>{k}</h3><p>{NOTES[k]}</p>' for k in summary(b))+'</details></section>'
        for kind,label in KINDS.items():
            ids=[j for j,q in enumerate(BANK[b]) if q['kind']==kind]
            c+='<section><h2>'+label+'</h2>'
            for j in ids:
                mark={None:'○',0:'×',1:'✓'}[latest.get((b,j))]
                c+=link('q',f'{mark} {question_code(b,j)}',b=b,i=j)
            c+='</section>'
    elif p=='q':
        i=check_i(a,b); seed=secrets.randbits(52); q=issue(b,i,seed)
        c=f'<section><small>{question_code(b,i)} · {title(b)} · Câu {i+1}/60 · {KINDS[q["kind"]]}</small><h2>{h(q["stem"])}</h2><form method="post">'+hidden(csrf=csrf,b=b,i=i,seed=seed,p='grade',token=secrets.token_hex(16))
        for idx,opt in enumerate(q['options']):
            c+=f'<label><input type="radio" required name="answer" value="{idx}"> {h(opt)}</label>'
        if not q['options']:c+='<label>Đáp án ngắn (với câu tính, nhập số theo đơn vị trong đề)<br><input required maxlength="160" name="answer" autocomplete="off"></label>'
        if q['kind']=='short':
            c+='<details class="hint"><summary>Gợi ý</summary><p>'+h(HINTS[question_code(b,i)])+'</p></details>'
        c+='<button>Kiểm tra đáp án</button></form>'+link('lesson','Về danh sách câu',b=b)+'</section>'
    elif p=='result':
        b,i,seed,reply,ok=db.execute('select b,i,seed,reply,ok from log where id=?',(int(a['id']),)).fetchone() or (_ for _ in ()).throw(ValueError())
        q=issue(b,i,seed); note=q['errors'].get(reply,'')
        c=f'<section><small>{question_code(b,i)} · {title(b)} · Câu {i+1}/60</small><h2>{h(q["stem"])}</h2><h3>{"Chính xác!" if ok else "Cùng xem lại"}</h3><p>Em trả lời: {h(reply)}</p>'
        c+=f'<p>{h(note)}</p>' if note else ''
        c+=f'<p><b>Đáp án: {h(q["answers"][0])}</b></p><p>{h(q["why"])}</p>'
        mistakes=sum(1 for j, in db.execute('select i from log where b=? and ok=0 and id<=?',(b,int(a['id']))) if BANK[b][j]['tag']==q['tag'])
        if mistakes>=3:c+=f'<aside><b>Ghi nhớ · {q["tag"]}</b><p>{NOTES[q["tag"]]}</p></aside>'
        if i<59:c+=link('q','Câu tiếp theo →',b=b,i=i+1)
        c+=link('q','Làm lại',b=b,i=i)+link('lesson','Xem tiến độ bài',b=b)+'</section>'
    elif p=='book':
        c='<section><h1>Sổ lỗi sai</h1><p>Những câu em từng trả lời sai, kể cả câu đã sửa đúng.</p></section>'
        errors=list(db.execute('select b,i,max(id) from log where ok=0 group by b,i order by max(id) desc'))
        if not errors:c+='<p>Chưa có câu sai.</p>'
        for n,j,ident in errors:
            seed,reply,token=db.execute('select seed,reply,token from log where id=?',(ident,)).fetchone()
            q=issue(n,j,seed)
            c+=f'<article><small>{question_code(n,j)} · {title(n)} · Câu {j+1} · {"Đã sửa đúng" if latest[n,j] else "Cần ôn"}</small><h3>{h(q["tag"] if token.startswith("old") else q["stem"])}</h3><p>{h(reply)}</p>'+link('q','Luyện lại',b=n,i=j)+'</article>'
    elif p=='lab':
        c='<section><small>BÀI 3 · THỰC HÀNH SỐ</small><h1>Ước lượng sai số của một phép đo</h1><p>Nhập 3 lần đo chiều dài của cùng một vật (cm). Ở đây lấy sai số dụng cụ bằng 0,05 cm.</p><form>'+hidden(p='lab')
        vals=[float(a.get('v'+str(i),d).replace(',','.')) for i,d in enumerate(['10.2','10.3','10.1'])]
        if not all(math.isfinite(v) and 0<v<=100000 for v in vals):raise ValueError()
        for i,v in enumerate(vals):c+=f'<label>Lần {i+1} (cm) <input required name="v{i}" value="{v:g}"></label>'
        mean=sum(vals)/3; dev=sum(abs(x-mean) for x in vals)/3
        c+=f'<button>Tính lại</button></form><h2>Phân tích kết quả</h2><p>Trung bình: {mean:.3f} cm<br>Độ lệch tuyệt đối trung bình: {dev:.3f} cm<br>Sai số tuyệt đối ước lượng: {dev:.3f} + 0,050 ≈ {dev+.05:.3f} cm.</p><p>Đây là số trung gian. Khi ghi kết quả cuối, làm tròn giá trị trung bình và sai số tới cùng hàng thập phân.</p>'+link('lesson','Ôn Bài 3',b=3)+'</section>'
    elif p=='tutor':
        c='<section><h1>Gia sư Newton</h1><p>Đặt câu hỏi để xem gợi ý theo chủ đề trong SGK.</p>'
        for ask,ans in reversed(list(db.execute('select q,a from chat order by rowid desc limit 5'))):
            c+=f'<article><b>{h(ask)}</b><p>{h(ans)}</p></article>'
        c+='<form method="post">'+hidden(csrf=csrf,p='chat')+'<label>Chọn bài <select name="b">'+''.join(f'<option value="{n}" {"selected" if n==b else ""}>{title(n)}</option>' for n in BANK)+'</select></label><label>Câu hỏi <input required name="ask" maxlength="600"></label><button>Gửi</button></form></section>'
    else:raise ValueError()
    xp=10*len({(n,j) for n,j,ok in rows if ok})
    return f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>PhysicStart · Vật lí 10</title><style>{CSS} .hint{{margin:1em 0}} .hint summary{{cursor:pointer;width:fit-content;color:#174b37;background:#e4f1dc;padding:.5em .85em;border-radius:.5em;font-weight:600}} .hint p{{border-left:3px solid #5d8564;padding-left:.8em}} nav .btn{{background:transparent;color:#245747}} nav{{flex-wrap:wrap}} input:not([type=radio]){{padding:.6em;max-width:100%}}</style></head><body><header><strong>PhysicStart</strong><span>{h(username)} · {xp} XP</span><form method="post" action="/logout">{hidden(csrf=csrf)}<button>Đăng xuất</button></form></header><nav>{menu}</nav><main>{c}</main></body></html>'
