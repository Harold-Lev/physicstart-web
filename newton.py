"""Tutor engine boundary. A future provider may implement the same turn interface."""
import random
import re
import secrets
from catalog import CODE,version,question_code
from variants import issue,grade,unit_for,norm
from retrieval import normalized,intent,index_for,match_problem
from physics import read_problem,plain,check,measurement,HELP,QUANTITY

UNKNOWN='Mình chưa xác định được chủ đề. Em cho biết bài đang học và đại lượng cần tìm nhé.'
QUICK=('Giải thích dễ hiểu hơn','Cho mình ví dụ','Gợi ý bước tiếp theo','Kiểm tra đáp án','Cho bài tương tự','Xem lời giải đầy đủ')

def ref_for(db,cat,b,i,seed=None,rev=None,reply=None):
    if not cat.has(b,i):
        raise ValueError('Câu hỏi chưa xuất bản.')
    return dict(b=b,i=i,seed=secrets.randbits(52) if seed is None else seed,
                rev=rev or cat.bank[b][i]['rev'],reply=reply)

def exact(db,cat,ref):
    b,i=ref['b'],ref['i']
    if not cat.has(b,i):
        raise ValueError('Câu hỏi đã được ẩn.')
    return issue(b,i,ref['seed'],version(db,b,i,ref['rev']))

def question_text(q,ref):
    options=''.join(f'\n{chr(65+j)}. {x}' for j,x in enumerate(q['options']))
    reply='\nEm đã trả lời “'+ref['reply']+'”.' if ref.get('reply') else ''
    return question_code(ref['b'],ref['i'])+' · '+q['stem']+options+reply

def hint(q):
    return q['hint'] or 'Em thử dùng kiến thức về '+q['tag'].lower()+' để loại phương án chưa phù hợp. '+q['note']

def explain(q,ref):
    key=q['answers'][0]
    unit=unit_for(q['stem']) if re.fullmatch(r'-?\d+(?:[.,]\d+)?',key) else ''
    prefix=(chr(65+q['options'].index(key))+'. ') if q['options'] else ''
    note=q['errors'].get(ref.get('reply'),'')
    work=q.get('working','')
    return ('Cách làm\n'+(work+'\n' if work else '')+q['why']+'\nĐáp án · '+prefix+key+(' '+unit if unit else '')+
            ('\nLưu ý · '+note if note else ''))

def select_answer(q,raw):
    text=re.sub(r'^(em |minh |toi )?(chon |dap an |tra loi |ket qua )(la )?', '',plain(raw))
    text=re.sub(r'\s*(dung (khong|ko|chua)|dung k)\s*[?.!]*$','',text).strip(' ?.!')
    if q['options']:
        if len(text)==1 and 'a'<=text<chr(97+len(q['options'])):
            return q['options'][ord(text)-97]
        for choice in q['options']:
            if norm(text)==norm(choice):return choice
        return None
    return text

def on_question(q,ref,t,raw,action,ctx):
    if action=='check' or (ctx.pop('checking',False) and action=='definition') or re.fullmatch(r'[a-f]|dung|sai|[0-9]+( [0-9]+)?( cm| m| s| mm)?',t):
        response=(ctx.get('last') or ref.get('reply')) if t=='kiem tra dap an' else select_answer(q,raw)
        if not response:
            ctx['checking']=True
            return 'Em chọn phương án nào? Với câu trả lời ngắn, gửi cả kết quả và đơn vị nếu có.'
        ctx.pop('checking',None)
        ctx['last']=response[:160]
        if grade(q,response):
            return 'Đúng rồi! '+q['why']
        if q['kind']=='short' and re.fullmatch(r'-?\d+(?:[.,]\d+)?',q['answers'][0]):
            match=QUANTITY.fullmatch(response)
            unit=unit_for(q['stem'])
            if unit and match and match[2] and match[2].lower()!=unit.lower():
                return 'Chưa đúng đơn vị. Đề yêu cầu '+unit+'. '+hint(q)
        return 'Chưa đúng. '+(q['errors'].get(response) or hint(q))
    if action in ('full','detail'):
        return explain(q,ref)
    if action=='formula' and q.get('working'):
        return q['working'].splitlines()[0]
    if action=='unit':
        return unit_for(q['stem']) or 'Em xem yêu cầu về đơn vị trong đề. Câu này không có đơn vị số được xác định riêng.'
    if action=='simple':
        return q['note']+'\n'+hint(q)
    if action=='hint':
        ctx['step']=ctx.get('step',0)+1
        if q.get('working') and ctx['step']<=2:
            return q['working'].splitlines()[0] if ctx['step']==1 else q['working']
        if ctx['step']>=2:
            return q['why']+'\nEm thử đối chiếu với đáp án của mình nhé.'
    return hint(q)

def show_steps(calc,ctx,full=False):
    lines=calc['steps']
    if full:
        ctx['step']=len(lines)
        return '\n'.join(f'{n}. {s}' for n,s in enumerate(lines,1))
    j=min(ctx.get('step',0),len(lines)-1)
    ctx['step']=j+1
    return f'Bước {j+1} · {lines[j]}'+('\nChọn “Gợi ý bước tiếp theo” để tiếp tục.' if j+1<len(lines) else '')

def set_question(db,cat,ctx,ref,example=False):
    ctx.clear()
    ctx.update(b=ref['b'],ref=ref,step=0)
    q=exact(db,cat,ref)
    start='Ví dụ mới, số liệu có thể khác lượt cũ.\n' if example else ''
    return start+question_text(q,ref)+'\n\nGợi ý · '+hint(q),q['tag']

def read_card(card,action,ctx):
    if action=='example':
        text=card.get('example') or ''
        if text:
            try:
                ex=read_problem(text)
            except ValueError:
                ex=None
            if isinstance(ex,dict) and ex.get('answer') is not None:
                ctx.update(calc=ex,step=0)
            return 'Ví dụ · '+text
    if action=='unit':
        return card.get('unit') or 'Mục này chưa có đơn vị riêng. Em muốn hỏi đơn vị của đại lượng nào?'
    if action=='formula':
        return card.get('formula') or 'Mục này chưa có công thức riêng. '+card['definition']
    if action=='definition':
        variants=[card['definition']]+[x for x in card.get('patterns','').splitlines() if x.strip()]
        return random.choice(variants)
    if action in ('full','solve','detail'):
        return card.get('detail') or card['definition']
    if action=='hint':
        return card.get('formula') or card.get('simple') or card['definition']
    return card.get(action) or card['definition']

def turn(db,cat,ctx,raw,lesson=0,practice=True,ref=None):
    """Mutate only this conversation's context. Return (text, published topic or None)."""
    if ref:
        return set_question(db,cat,ctx,ref)
    t=normalized(raw)
    action=intent(t)
    idx=index_for(cat)
    if lesson and lesson!=ctx.get('filter',lesson):
        ctx.clear()
        ctx['b']=lesson
    if ctx.get('ref') and (not practice or not cat.has(ctx['ref']['b'],ctx['ref']['i'])):
        ctx.clear()
    if ctx.get('generation') and ctx['generation']!=cat.key[1] and not ctx.get('ref'):
        ctx.clear()
    ctx['generation']=cat.key[1]
    if t in ('chao','hi','chao newton','xin chao','hello'):
        return 'Chào em! Em có thể hỏi về ba bài mở đầu Vật lí 10, hoặc nhập các lần đo để tính sai số.', 'Chào hỏi'
    if t in ('cam on','cam on ban','ok','cam on thay'):
        return 'Rất vui được học cùng em. Em muốn tìm hiểu thêm điều gì?', 'Trao đổi'
    code=CODE.search(raw)
    if not practice and (code or action=='similar' or t=='tao vi du moi'):
        ctx.clear()
        return 'Nội dung đang cập nhật','Luyện tập'
    if code:
        b,i=int(code[1]),int(code[2])-1
        if not practice or not cat.has(b,i):
            return 'Mình không tìm thấy mã câu đang mở này. Em kiểm tra lại nhé.',None
        existing=ctx.get('ref',{})
        if existing.get('b')==b and existing.get('i')==i:
            return on_question(exact(db,cat,existing),existing,t,raw,action,ctx),question_code(b,i)
        ctx.clear()
        ctx.update(b=b,pending=[b,i])
        return 'Mã '+question_code(b,i)+' không xác định được bộ số liệu. Chọn lượt đã làm bên dưới hoặc bấm “Tạo ví dụ mới”.',question_code(b,i)
    if ctx.get('pending') and t in ('tao vi du moi','vi du moi','cho minh vi du','cho vi du','tao moi'):
        b,i=ctx['pending']
        if practice and cat.has(b,i):
            return set_question(db,cat,ctx,ref_for(db,cat,b,i),True)
        return 'Câu này hiện không khả dụng.',None
    if practice:
        matched=match_problem(cat,idx,raw)
        if matched:
            b,i,seed=matched
            ref=ref_for(db,cat,b,i,seed)
            msg,topic=set_question(db,cat,ctx,ref)
            subtitle=(' Với câu có lựa chọn, thứ tự dưới đây được tạo lại.' if cat.bank[b][i]['kind']!='short' else '')
            return 'Đề đã khớp với ngân hàng câu hỏi.'+subtitle+'\n'+msg,topic
    selected=idx.find(t,lesson or ctx.get('b',0))
    card=idx.cards.get(selected or ctx.get('topic'))
    active=ctx.get('ref')
    if action=='similar' or (action=='example' and active and not selected):
        if not practice:
            return 'Luyện tập đang tạm đóng.', 'Luyện tập'
        if active:
            b,i=active['b'],active['i']
            q=exact(db,cat,active)
            choices=idx.by_topic[b,q['tag']]
            alternatives=[j for j in choices if j!=i and cat.bank[b][j]['kind']==q['kind']]
            if '{' not in cat.bank[b][i]['stem'] and alternatives:
                i=random.choice(alternatives)
        elif card and CODE.fullmatch(card.get('related','')):
            match=CODE.fullmatch(card['related'])
            b,i=int(match[1]),int(match[2])-1
        elif 'calc' in ctx and 'series' in ctx['calc']:
            b,i=3,44
        else:
            return 'Em muốn luyện về chủ đề nào? Gửi mã câu hoặc tên khái niệm nhé.',None
        if cat.has(b,i):
            return set_question(db,cat,ctx,ref_for(db,cat,b,i),True)
        return 'Chưa có câu luyện tập đang mở cho mục này.',None
    if active and not selected and (action!='definition' or len(t.split())<=6 or ctx.get('checking')):
        if action=='definition' and (QUANTITY.fullmatch(plain(raw)) or re.fullmatch('[a-f]|dung|sai',t)):
            action='check'
        if not re.search(r'\d.*\d.*\d',t) or action=='check':
            q=exact(db,cat,active)
            if action=='formula' and not q.get('working'):
                tag=idx.find(normalized(q['tag']),active['b'])
                if tag and idx.cards[tag].get('formula'):
                    return idx.cards[tag]['formula']+'\n'+hint(q),q['tag']
            if action!='definition' or ctx.get('checking') or re.fullmatch(r'[a-f]|dung|sai|\d+( \w+)?',t):
                return on_question(q,active,t,raw,action,ctx),q['tag']
    calc=ctx.get('calc')
    if calc and 'series' in calc and not re.search(r'\d',raw) and action=='definition':
        if re.search(r'sai so (tuong doi|ti doi)|sai so tuyet doi|gia tri trung binh|ghi ket qua',t):
            relative=bool(re.search(r'tuong doi|ti doi',t))
            target='rel' if relative else ('mean' if 'gia tri trung binh' in t else 'total')
            recalculated=measurement(calc['series'],calc['base'],calc['device'],target)
            ctx.update(calc=recalculated,step=0)
            if target=='mean':return recalculated['steps'][0],'Tính toán'
            if calc['device'] is None:return recalculated['steps'][-1],'Cần dữ kiện'
            at=4 if relative else (-1 if 'ghi ket qua' in t else 3)
            return recalculated['steps'][at],'Tính toán'
    if calc and not selected and (action=='check' or (ctx.get('checking') and action=='definition') or
                re.fullmatch(r'[-+]?\d+(?:[.,]\d+)?\s*[a-zA-Z/%]*[?.!]*',raw.strip()) and calc.get('answer') is not None):
        if not re.search(r'\d',t):
            ctx['checking']=True
            return 'Em gửi kết quả bằng số kèm đơn vị nhé.', 'Kiểm tra kết quả'
        ctx['last']=raw[:160]
        ctx.pop('checking',None)
        return check(calc['answer'],calc['unit'],raw),'Kiểm tra kết quả'
    if re.search(r'\d',raw) and not re.fullmatch(r'bai \d+',t):
        if card and card['title']=='Sai số tỉ đối' and ('±' in raw or '+/-' in raw) and not selected:
            raw='Tính sai số tỉ đối của '+raw
        result=read_problem(raw,calc)
        if isinstance(result,str):return result,'Cần dữ kiện'
        if result:
            ctx.clear()
            ctx.update(b=lesson or 3,calc=result,step=0)
            if action=='check':
                return show_steps(result,ctx,True),'Tính toán'
            if result.get('series') and result.get('device') is None and result.get('target') in ('mean','avg'):
                n=1 if result['target']=='mean' else 3
                return '\n'.join(result['steps'][:n]),'Tính toán'
            return show_steps(result,ctx,action!='hint'),'Tính toán'
        if not selected:
            return 'Mình chưa nhận diện đủ dữ kiện hoặc dạng bài. '+HELP,None
    if selected:
        ctx.clear()
        ctx.update(topic=selected,b=card.get('b') or lesson,step=0,generation=cat.key[1])
    elif calc and action in ('full','hint','detail','simple','formula','unit'):
        if action=='unit':return 'Đơn vị cần dùng là '+calc['unit']+'.','Tính toán'
        if action=='formula' and 'series' in calc:
            return 'Ā = tổng các số đo / n\nΔAᵢ = |Aᵢ − Ā|\nΔĀ = tổng ΔAᵢ / n\nΔA = ΔĀ + ΔA dụng cụ\nδA = ΔA / |Ā| × 100% (Ā khác 0).','Tính toán'
        if action=='formula' and not card:
            return calc['steps'][0],'Tính toán'
        if action in ('simple','formula') and card:
            return read_card(card,action,ctx),card['title']
        if action=='simple':
            return calc['steps'][0]+'\nEm thử làm lại riêng bước đầu này nhé.','Tính toán'
        if action=='hint' and ctx.get('step',0)>=len(calc['steps']):
            ctx['step']=0
        return show_steps(calc,ctx,action in ('full','detail')),'Tính toán'
    if card and (selected or action!='definition' or t in ('noi tiep','giai thich','nhac lai')):
        if not re.search(r'\d',t) and re.search(r'\btinh\b',t) and action not in ('formula','example','unit'):
            if card['title']=='Sai số tỉ đối':
                return 'Em gửi giá trị đo và sai số tuyệt đối cùng đơn vị, chẳng hạn (50 ± 1) s nhé.',card['title']
            if 'sai so' in t or 'trung binh' in t:
                return HELP,card['title']
        if action=='check':
            return 'Em gửi đề và kết quả cần kiểm tra nhé.',card['title']
        if action=='example' and not card.get('example') and practice and card.get('related'):
            m=CODE.fullmatch(card['related'])
            if m and cat.has(int(m[1]),int(m[2])-1):
                return set_question(db,cat,ctx,ref_for(db,cat,int(m[1]),int(m[2])-1),True)
        if action=='hint' and not ctx.get('calc'):
            ctx['step']=ctx.get('step',0)+1
            if card.get('example') and (ctx['step']>=2 or card.get('formula')):
                return read_card(card,'example',ctx),card['title']
        return read_card(card,action,ctx),card['title']
    if action=='solve':
        return 'Em gửi đề cụ thể, đại lượng cần tìm và các số đo kèm đơn vị nhé.',None
    return UNKNOWN,None
