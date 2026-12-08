"""Sinh đề và chấm bài. Nội dung biên soạn nằm trong content.py."""
import math, random, re, unicodedata
from content import BANK

def norm(s):
    s = unicodedata.normalize("NFD", s.casefold().replace("đ","d"))
    return " ".join(re.findall(r"[a-z0-9]+","".join(c for c in s if not unicodedata.combining(c))))

def issue(b, i, seed):
    rng=random.Random(seed)
    a=rng.randint(8,26)
    g=rng.randint(1,5)
    v=dict(a=a,hi=a+g,pred=a+g,lo=a-g,gap=g,double=2*a,triple=3*a,
           mad=round(2*g/3,2),plus=g+1,plus2=g+2,g2=2*g,tenth=g/10,
           start=50+a,small=g,loss=2*g,wind=50+a-2*g,still=50+a-g,
           **{'d'+str(n):a*n for n in range(1,5)})
    q=BANK[b][i]
    def fmt(s):return s.format(**v)
    item={k:fmt(q[k]) for k in ['stem','why','kind','tag']}
    item['answers']=[fmt(x) for x in q['answers']]
    item['options']=[item['answers'][0]]+[fmt(x) for x in q['distract']]
    if item['kind']=='tf':item['options']=['Đúng','Sai']
    elif item['kind']=='mc':rng.shuffle(item['options'])
    else:item['options']=[]
    item['errors']={fmt(k):fmt(w) for k,w in q.get('errors',{}).items()}
    return item

def grade(item, answer):
    if item['kind']!='short':return answer == item['answers'][0]
    key=item['answers'][0]
    if re.fullmatch(r'[+-]?\d+(?:\.\d+)?',key):
        # The prompt specifies the expected unit. Only that unit may be appended.
        stem=item['stem'].casefold()
        m=re.search(r'(?:bao nhiêu|bằng|tính bằng|được)\s+(phần trăm|vôn|gam|m/s|mm|cm|s|m|a)\b',stem)
        unit=(m.group(1) if m else '')
        unit={'phần trăm':'%','vôn':'v','gam':'g'}.get(unit,unit)
        if 'làm tròn đến 0,01 mm' in stem:unit='mm'
        if 'bao nhiêu mét' in stem:unit='m'
        if 'nhập số' in stem:unit=''
        val=re.fullmatch(r'([+-]?(?:\d+(?:[.,]\d*)?|[.,]\d+))\s*([a-z%/]+)?',answer.strip().casefold())
        if val:
            return (not val[2] or val[2]==unit) and abs(float(val[1].replace(',','.'))-float(key)) < 1e-8
        return any(norm(answer)==norm(k) for k in item['answers'][1:])
    return norm(answer) in [norm(k) for k in item['answers']]
