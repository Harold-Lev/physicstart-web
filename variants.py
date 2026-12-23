"""Sinh đề và chấm bài. Nội dung biên soạn nằm trong content.py."""
import math, random, re, unicodedata
from content import BANK

def norm(s):
    s = unicodedata.normalize("NFD", s.casefold().replace("đ","d"))
    return " ".join(re.findall(r"[a-z0-9]+","".join(c for c in s if not unicodedata.combining(c))))

def values(seed):
    rng=random.Random(seed)
    a=rng.randint(8,26)
    g=rng.randint(1,5)
    return parameters(a,g),rng

def parameters(a,g):
    v=dict(a=a,hi=a+g,pred=a+g,lo=a-g,gap=g,double=2*a,triple=3*a,
           mad=round(2*g/3,2),plus=g+1,plus2=g+2,g2=2*g,tenth=g/10,
           start=50+a,small=g,loss=2*g,wind=50+a-2*g,still=50+a-g,
           **{'d'+str(n):a*n for n in range(1,5)})
    return v


def expand(s,v):
    # Only replace known, literal tokens. No str.format, attribute lookup or expressions.
    def replace(match):
        if match[1] not in v:
            raise ValueError('Biến không hỗ trợ: '+match[0])
        return str(v[match[1]])
    text=re.sub(r'\{([a-z0-9]+)\}',replace,s)
    if '{' in text or '}' in text:
        raise ValueError('Ngoặc nhọn chỉ dùng cho biến có sẵn, ví dụ {a}.')
    return text


def issue(b, i, seed, template=None):
    v,rng=values(seed)
    q=template if template is not None else BANK[b][i]
    def fmt(s):return expand(s,v)
    item={k:fmt(q[k]) for k in ['stem','why','kind','tag']}
    item['answers']=[fmt(x) for x in q['answers']]
    item['options']=[item['answers'][0]]+[fmt(x) for x in q['distract']]
    if item['kind']=='tf':item['options']=['Đúng','Sai']
    elif item['kind']=='mc':rng.shuffle(item['options'])
    else:item['options']=[]
    item['errors']={fmt(k):fmt(w) for k,w in q.get('errors',{}).items()}
    item['hint']=fmt(q.get('hint',''))
    item['note']=q.get('note','')
    item['working']=fmt(q.get('working',''))
    if q.get('rich'):
        item['rich']={}
        item['styled_options']={}
        for field,markup in q['rich'].items():
            if field in ('answer','distract'):
                for label,html in zip(q['answers' if field=='answer' else field],markup):
                    item['styled_options'][fmt(label)]=fmt(html)
            else:
                item['rich'][field]=fmt(markup)
    return item

def unit_for(stem):
    stem=stem.casefold()
    m=re.search(r'(?:bao nhiêu|bằng|tính bằng|được)\s+(phần trăm|vôn|gam|m/s|mm|cm|s|m|a|n|kg|v|mét)\b',stem)
    unit=m[1] if m else ''
    if 'làm tròn đến 0,01 mm' in stem:return 'mm'
    if 'nhập số' in stem:return ''
    return {'phần trăm':'%','vôn':'V','gam':'g','mét':'m','a':'A','n':'N','v':'V'}.get(unit,unit)


def grade(item, answer):
    if item['kind']!='short':return answer == item['answers'][0]
    key=item['answers'][0].replace(',','.')
    if re.fullmatch(r'[+-]?\d+(?:\.\d+)?',key):
        unit=unit_for(item['stem']).lower()
        val=re.fullmatch(r'([+-]?(?:\d+(?:[.,]\d*)?|[.,]\d+))\s*([a-z%/]+)?',answer.strip().casefold())
        if val:
            return (not val[2] or val[2]==unit) and abs(float(val[1].replace(',','.'))-float(key)) < 1e-8
        return any(norm(answer)==norm(k) for k in item['answers'][1:])
    return any((norm(answer)==norm(x) if norm(x) else answer.strip()==x) for x in item['answers'])
