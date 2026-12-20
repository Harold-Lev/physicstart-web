"""Local index built once per published generation, with a conservative fallback."""
import re
from collections import defaultdict
from functools import lru_cache
from difflib import SequenceMatcher, get_close_matches
from variants import norm

STOP=set('em minh toi ban toi voi co cho xin la gi nhu the nao hay muon biet giai thich don gian hon tai sao vay day do nhe di ve dum giup o a mot nhung duoc vd vi du lay hay con chi tiet thu cho biet cho toi hoi cua thay oi hay giup voi lam sao de hieu cho xin cong thuc dau don vi dung khong co lien quan den'.split())

def normalized(s):
    s=norm(s)
    for src,dst in [('sai so ty doi','sai so ti doi'),('ly','li'),('ky','ki'),('ss','sai so'),
                    ('ct','cong thuc'),('pp','phuong phap'),('vd','vi du'),('gt','giai thich'),
                    ('ko','khong'),('k','khong'),('dc ko','duoc khong'),('saiso','sai so'),
                    ('sai soo','sai so'),('tb','trung binh')]:
        s=re.sub(r'\b'+src+r'\b',dst,s)
    return s

def intent(t):
    for name,expr in (
        ('similar','tuong tu|bai khac|cau khac|luyen tap|bai tap nua|bai moi'),
        ('check','kiem tra|dung khong|dung chua|dung ko|dung khong a|dung hay sai|em chon|minh chon'),
        ('full','loi giai|giai day du|giai het|giai luon|dap an|giai chi tiet|ket qua cuoi'),
        ('hint','goi y|lam tiep|tiep theo|buoc tiep|tiep tuc|lam sao nua|tiep di|^tiep$'),
        ('simple','de hieu|don gian|ngan gon|khong hieu|giai thich lai'),
        ('detail','chi tiet|tai sao|vi sao|ky hon|ki hon|ro hon|giai thich them'),
        ('example','vi du|minh hoa'),('unit','don vi'),('formula','cong thuc|cong thuc nao|cong thuc tinh'),
        ('mistake','loi sai|hay sai|loi thuong gap'),('solve','giai bai|tinh giup|huong dan tinh|lam the nao')):
        if re.search(r'\b(?:'+expr+r')\b',t):
            return name
    return 'definition'

class Index:
    def __init__(self,cat):
        self.cards={}
        self.tokens=defaultdict(set)
        self.alias={}
        self.body={}
        def add(key,d,aliases):
            self.cards[key]=d
            for value in [d['title'],*aliases]:
                val=normalized(value)
                if not val:continue
                self.alias[key,val]=set(val.split())-STOP
                for word in val.split():
                    self.tokens[word].add((key,val))
        for k,d in cat.knowledge.items():
            add(str(k),d,re.split(r'[|;,\n]',d['aliases']))
        for b,d in cat.lessons.items():
            if d['theory'] or d['focus'] or d['formula'] or d['example']:
                add('lesson'+str(b),dict(b=b,title=d['title'],definition=d['theory'] or d['focus'] or d['formula'] or d['example'],
                    simple=d['focus'],detail=d['theory'],formula=d['formula'],example=d['example']),[f'bài {b}'])
                for line in (d['focus']+'\n'+d['theory']).splitlines():
                    if len(line)>5:self.body[b,line]=set(normalized(line).split())-STOP
            for i,q in cat.bank[b].items():
                if q['note']:
                    add(f'note{b}:{i}',dict(title=q['tag'],definition=q['note'],b=b,
                        related=f'B{b:02d}-C{i+1:03d}'),[])
        self.words=tuple(self.tokens)
        self.by_topic=defaultdict(list)
        for b,qs in cat.bank.items():
            for i,q in qs.items():
                self.by_topic[b,q['tag']].append(i)

    def find(self,t,b):
        # A lone shared word in a long, unrelated request is not a match.
        words=t.split()
        important=set(words)-STOP
        if not important or len(words)>55:
            return None
        keys=set()
        for w in important:
            keys.update(self.tokens.get(w,()))
        cleaned=' '.join(w for w in words if w not in STOP)
        best,top=None,0
        for key,alias in sorted(keys):
            d=self.cards[key]
            terms=self.alias[key,alias]
            if not terms: continue
            if alias==t or alias==cleaned or (' '+alias+' ' in ' '+t+' ' and not (important-terms)):
                score=130+len(alias)/100
            elif ' '+alias+' ' in ' '+t+' ' and len(terms)/len(important)>=.6:
                score=88+len(terms)*3+len(alias)/50
            elif len(alias)>=5 and len(cleaned)<=90 and len(terms&important)>=max(1,len(terms)-1):
                ratio=SequenceMatcher(None,cleaned,alias).ratio()
                if ratio<.86:continue
                score=100*ratio+4
            else:
                continue
            if alias==normalized(d['title']):score+=1.2
            if d['b']==b:score+=.4
            if key.isdigit():score+=1.5
            if score>top:
                best,top=key,score
        if best is None and len(important)>=2:
            for (lesson,line),terms in self.body.items():
                if len(important&terms)>=max(2,.8*len(important)):
                    return 'lesson'+str(lesson)
        if best is None and 4<=len(cleaned)<=48 and len(important)<=5:
            # Word transpositions and isolated typos; never fuzzy-match short units.
            choices=get_close_matches(cleaned,self.words,n=1,cutoff=.87)
            if choices:
                for key,alias in sorted(self.tokens[choices[0]]):
                    if alias==choices[0]:return key
        return best

def index_for(cat):
    if cat.index is None:
        cat.index=Index(cat)
    return cat.index

# Do not send free-form private messages, numbers, names, URLs or user IDs to Admin.
# Retain only a short reconstituted sequence of reviewed science terms.
SAFE_TERMS=set(normalized('''sai số dụng cụ phép đo nhiệt lượng cơ điện ánh sáng lực công suất điện trở cầu chì từ trường
năng lượng động thế hấp dẫn sóng âm dao động con lắc phản xạ khúc xạ gương kính tia laser
vật lí hạt nhân proton electron quang phổ nguyên tử thiên văn tốc độ vận gia tốc chuyển động
đều thẳng tròn rơi tự do va chạm định luật newton trái đất mặt trăng khối lượng trọng ma sát
lò xo dòng điện vôn cường độ dòng chiều dòng xoay chiều pin hóa học áp suất chất khí lỏng
chất rắn co giãn đàn hồi biến dạng biến thiên mô hình thực nghiệm toán học công nghệ đơn vị
hệ thống ngẫu nhiên gián tiếp trực tiếp phần trăm tỉ đối tương tuyệt đối phân loại thước chia
nhỏ nhất trung bình hiệu số tích thương sai lệch độ dài quãng đường thời gian ghi kết quả
an toàn thí nghiệm trường hợp máy cơ học đòn bẩy chiều cao độ cao thấu kính tính công thức''').split())
def safe_unknown(s):
    s=re.sub(r'\S*(?:@|https?://|www\.|\d)\S*',' ',s)
    text=normalized(s)
    if re.search(r'\b(ten|dia chi|lop|truong hoc|so dien thoai|email|mat khau|tai khoan|lien he|zalo)\b',text):
        return 'Nội dung khác'
    keep=[w for w in text.split() if w in SAFE_TERMS][:10]
    return ' '.join(keep) if len(keep)>=2 else 'Nội dung khác'

def stem_key(text):
    # Keep operators, signs, numbers, and units. Only punctuation at the end is optional.
    from physics import plain
    text=re.sub(r'(?<=\d),(?=\d)','.',plain(text))
    return text.rstrip(' ?.\n!')

def build_problem_index(cat):
    index={}
    for b,qs in cat.bank.items():
        for i,q in qs.items():
            key=stem_key(q['stem'])
            prefix=key.partition('{')[0][:14]
            index.setdefault(prefix,[]).append((key,b,i))
    return index

def match_problem(cat,idx,raw):
    """Recover data, not the original permutation, from exact pasted stems."""
    from variants import expand
    key=stem_key(raw)
    if not key or len(key)>1200:
        return None
    if not hasattr(idx,'problems'):
        idx.problems=build_problem_index(cat)
    for length in range(min(14,len(key)),-1,-1):
        for stem,b,i in idx.problems.get(key[:length],()):
            if stem==key and '{' not in stem:
                return (b,i,None)
            if '{' not in stem or not key.startswith(stem.partition('{')[0]):
                continue
            q=cat.bank[b][i]
            result=None
            for seed,v in seed_space():
                if stem_key(expand(q['stem'],v))!=key:continue
                # Ambiguous administrator-defined templates must not invent a result.
                signature=tuple(expand(x,v) for x in [*q['answers'],q['why'],*q['distract'],q['hint']])
                if result and result[1]!=signature:
                    return None
                result=(seed,signature)
            if result:return b,i,result[0]
    return None

@lru_cache(maxsize=1)
def seed_space():
    from variants import values
    seeds={}
    for seed in range(2048):
        v,_=values(seed)
        seeds.setdefault((v['a'],v['gap']),(seed,v))
        if len(seeds)==95:break
    return tuple(seeds.values())
