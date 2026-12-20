"""Bounded numeric parsing and deterministic Grade 10 calculations. No expression parser."""
import math
import re
import unicodedata
from decimal import Decimal, ROUND_HALF_UP

NUMBER=r'(?<![a-z0-9])[-+]?\d+(?:[.,]\d+)?'
UNIT=r'(?:km/h|m/s|cm|mm|km|kg|ms|m|s|g|v|a|%)(?![a-z])'
QUANTITY=re.compile('('+NUMBER+r')\s*('+UNIT+r')?')
DEVICE=r'(?:sai so (?:cua )?(?:dung cu|dc)|ssdc|delta dc)'
DIV=r'(?:dcnn|do chia nho nhat)'
REL=r'(?:sai so (?:ti doi|tuong doi)|sai so %|phan tram sai so)'
HELP='Em gửi các lần đo cùng đơn vị, phân cách bằng dấu chấm phẩy, rồi ghi sai số dụng cụ. Ví dụ “10,1; 10,2; 10,3 cm. Sai số dụng cụ 0,05 cm”.'

def plain(s):
    text=unicodedata.normalize('NFD',s.lower().replace('đ','d').replace('−','-'))
    return re.sub(r'\s+',' ',''.join(ch for ch in text if not unicodedata.combining(ch))).replace('ty doi','ti doi').strip()

def num(s):
    v=float(s.replace(',','.'))
    if not math.isfinite(v) or abs(v)>1e12 or 0<abs(v)<1e-10:
        raise ValueError('Em dùng số có độ lớn từ 0,0000000001 đến 10¹² hoặc bằng 0 nhé.')
    return v

def fmt(x):
    return format(x,'.9g').replace('.',',')

def show(x,unit):
    return fmt(x)+'%' if unit=='%' else (fmt(x)+' '+unit).strip()

def written(mean,error,unit):
    if error==0:
        return f'({fmt(mean)} ± 0) {unit}'
    # Round uncertainty to two significant figures; match the measurement place.
    v=Decimal(str(float(f'{error:.12g}')))
    step=Decimal('1e'+str(v.adjusted()-1))
    e=v.quantize(step,rounding=ROUND_HALF_UP)
    step=Decimal('1e'+str(e.adjusted()-1))
    m=Decimal(format(mean,'.12g')).quantize(step,rounding=ROUND_HALF_UP)
    return f'({m:f} ± {e.quantize(step):f}) {unit}'.replace('.',',')

def task(steps,answer,unit,solver="errors",**data):
    return dict(steps=steps,answer=answer,unit=unit,solver=solver,**data)

def relative_problem(a,b,u):
    if not a or b<0:
        return 'Giá trị đo cần khác 0, sai số tuyệt đối không âm.'
    relative=100*b/abs(a)
    return task(['Nếu Ā = '+show(a,u)+' và ΔA = '+show(b,u)+', dùng δA = ΔA / |Ā| × 100%.',
                 f'δA = {fmt(b)} / {fmt(abs(a))} × 100% ≈ {fmt(relative)}%.'],relative,'%')

def measurement(xs,u,device=None,target='total'):
    n=len(xs)
    raw=[Decimal(str(x)) for x in xs]
    center=sum(raw)/n
    m=float(center)
    ds=[float(abs(v-center)) for v in raw]
    avg=math.fsum(ds)/n
    steps=[f'Giá trị trung bình Ā = ({" + ".join(map(fmt,xs))}) / {n} ≈ {show(m,u)}.',
           'Độ lệch từng lần |Aᵢ − Ā| lần lượt là ' + '; '.join(map(fmt,ds))+' '+u+'.',
           f'Độ lệch tuyệt đối trung bình ΔĀ = ({" + ".join(map(fmt,ds))}) / {n} ≈ {show(avg,u)}.']
    expected={'mean':(m,u),'avg':(avg,u)}
    if device is None:
        steps.append('Để tính sai số toàn phần, em cho biết sai số dụng cụ hoặc quy ước của đề nhé.')
    else:
        total=avg+device
        steps.append(f'Sai số tuyệt đối ΔA = ΔĀ + ΔA dụng cụ ≈ {fmt(avg)} + {fmt(device)} = {show(total,u)}.')
        expected['total']=(total,u)
        if m:
            rel=100*total/abs(m)
            steps.append(f'Sai số tỉ đối δA = ΔA / |Ā| × 100% ≈ {fmt(rel)}%.')
            expected['rel']=(rel,'%')
        else:
            steps.append('Trung bình bằng 0 nên không xác định được sai số tỉ đối.')
        steps.append('Kết quả đo theo quy ước giữ hai chữ số có nghĩa của sai số\nA = '+written(m,total,u)+'.')
    value,unit=expected.get(target,(None,u))
    return task(steps,value,unit,solver="measure",series=xs,base=u,device=device,target=target,mean=m,avg=avg)

def read_problem(message,previous=None):
    s=plain(message)
    s=re.sub(r'\b(?:lan (?:thu )?\d+|\d+ lan(?: do)?|\d+ (?:gia tri|so do|phep do)|bai \d+)\b',' ',s)
    s=s.replace('phan tram','%').replace('% sai so','sai so ti doi').replace('giay','s').replace('met','m')
    s=re.sub(r'(?<=\d)\)\s*(?='+UNIT+')',' ',s)
    s=re.sub(r'\b[a-z]\d{1,2}\s*=',' ',s)
    s=s.replace('sai so tuong doi','sai so ti doi')
    target=('rel' if re.search(REL,s) else 'avg' if re.search('(?:sai so|do lech)(?: tuyet doi)? trung binh',s)
            else 'mean' if 'trung binh' in s and not re.search('sai so|do lech|ket qua',s) else 'total')
    found=re.search(f'({DEVICE}|{DIV})'+r'[^0-9;]{0,24}?('+NUMBER+r')\s*('+UNIT+r')?',s)
    device=ud=None
    if found:
        device=num(found[2])
        ud=found[3]
        if device<0:
            return 'Sai số dụng cụ không âm. Em kiểm tra lại số liệu nhé.'
        if re.fullmatch(DIV,found[1]):
            if not re.search(r'nua|1/2|chia 2',s):
                return 'Đề có quy ước lấy nửa độ chia nhỏ nhất không? Hãy gửi giá trị sai số dụng cụ đã xác định theo đề.'
            device/=2
        s=s[:found.start()]+' '+s[found.end():]
    s=re.sub(r'lam tron den\s+\d+(?:[.,]\d+)?\s*(?:'+UNIT+r')?', ' ',s)
    matches=list(QUANTITY.finditer(s))
    if len(matches)>20:
        return 'Mình xử lý tối đa 20 số đo mỗi lần.'
    xs=[num(x[1]) for x in matches]
    units=[x[2] or '' for x in matches]
    if previous and previous.get('need') and len(xs)==1 and not found:
        if units[0] and units[0]!=previous['base']:
            return 'Em đổi về đơn vị '+previous['base']+' rồi gửi lại nhé.'
        known=previous['given']
        a,b=(known,xs[0]) if previous['need']=='error' else (xs[0],known)
        return relative_problem(a,b,previous['base'])
    if previous and 'series' in previous:
        if not xs and (found or re.search(REL,s) or 'trung binh' in s or 'ghi ket qua' in s):
            if ud and ud!=previous['base']:
                return 'Em đổi sai số dụng cụ sang '+previous['base']+' trước nhé.'
            return measurement(previous['series'],previous['base'],device if found else previous['device'],
                               target if target!='total' else previous['target'])
        if len(xs)==1 and previous.get('device') is None and not found and len(s)<35 and not re.search('dung|kiem tra',s):
            if units[0] and units[0]!=previous['base'] or xs[0]<0:
                return 'Sai số cần không âm và cùng đơn vị '+previous['base']+'.'
            return measurement(previous['series'],previous['base'],xs[0],previous['target'])
    if not xs:
        if device is not None:
            if found and re.fullmatch(DIV,found[1]):
                return task([f'Theo quy ước trong đề, chia độ chia nhỏ nhất cho 2, được {show(device,ud or "")}.'],device,ud or '')
            return HELP
        return None
    if len(xs)==2 and re.search(r'toc do|quang duong|di duoc|xe di|van toc|thoi gian',s) and 'sai so' not in s:
        pair=dict(zip(units,xs))
        if 'm' in pair and 's' in pair:
            if pair['s']<=0 or pair['m']<0:return 'Thời gian phải dương và quãng đường không âm.'
            result=pair['m']/pair['s']
            return task(['Tìm tốc độ trung bình. Gọi s là quãng đường, t là thời gian. Ta có v = s / t.',
                         f'v = {fmt(pair["m"])} / {fmt(pair["s"])} = {show(result,"m/s")}.'],result,'m/s',solver='motion')
        if 'm/s' in pair and 's' in pair and min(xs)>=0:
            distance=pair['m/s']*pair['s']
            return task(['Với tốc độ không đổi, s = v × t.',f's = {fmt(pair["m/s"])} × {fmt(pair["s"])} = {show(distance,"m")}.'],distance,'m',solver='motion')
        if 'm' in pair and 'm/s' in pair and min(xs)>0:
            duration=pair['m']/pair['m/s']
            return task(['Thời gian t = s / v.',f't = {fmt(pair["m"])} / {fmt(pair["m/s"])} ≈ {show(duration,"s")}.'],duration,'s',solver='motion')
    kinds=set(filter(None,units+[ud]))
    if len(xs)==2 and '%' in units and 'sai so' in s and units.count('%')==1:
        j=units.index('%')
        if units[1-j] and xs[j]>=0:
            total=abs(xs[1-j])*xs[j]/100
            return task(['Từ sai số tỉ đối theo phần trăm, ΔA = |Ā| × δA / 100.',
                         f'ΔA = {fmt(abs(xs[1-j]))} × {fmt(xs[j])} / 100 = {show(total,units[1-j])}.'],total,units[1-j])
    if len(kinds)>1:
        return 'Các đơn vị chưa thống nhất. Em đổi về cùng một đơn vị rồi gửi lại nhé.' if re.search('sai so|trung binh|lan do|do lech',s) else None
    u=next(iter(kinds),'')
    if not u and len(xs)>1 and re.search('sai so|trung binh|so do|do lech',s):
        return 'Em ghi thêm đơn vị ở cuối dãy số rồi gửi lại nhé.'
    if len(xs)==1 and device is not None and ('trung binh' in s or 'ngau nhien' in s) and ('sai so' in s or 'do lech' in s):
        if xs[0]<0:return 'Độ lệch trung bình không âm.'
        return task(['Cộng độ lệch tuyệt đối trung bình và sai số dụng cụ.',
                     f'ΔA = {fmt(xs[0])} + {fmt(device)} = {show(xs[0]+device,u)}.'],xs[0]+device,u)
    if len(xs)==1 and u and target=='rel' and device is None:
        if re.search(r'sai so tuyet doi|delta a',s) and 'trung binh' not in s:
            need='mean'
            prompt='Em cho mình giá trị trung bình khác 0, theo đơn vị '+u+' nhé.'
        else:
            need='error'
            prompt='Nếu '+show(xs[0],u)+' là giá trị đo, em cho thêm sai số tuyệt đối theo đơn vị '+u+' nhé.'
        return task([prompt],None,'%',need=need,given=xs[0],base=u)
    if len(xs)==2 and u:
        a,b=xs
        if 'khoang' in s and 'sai so' in s and 'tu ' in s and ' den ' in s:
            return task(['Sai số bằng nửa độ rộng khoảng đo.',
                         f'ΔA = |{fmt(b)} − {fmt(a)}| / 2 = {show(abs(b-a)/2,u)}.'],abs(b-a)/2,u)
        if ('±' in s or '+/-' in s) and 'ket qua' in s and not re.search(REL+'|can tren|can duoi|khoang',s) and b>=0:
            return task(['Ghi giá trị và sai số đến cùng hàng thập phân.',written(a,b,u)],b,u)
        if ('±' in s or '+/-' in s) and re.search('can tren|can duoi|khoang',s) and b>=0:
            return task(['Tính hai cận bằng Ā − ΔA và Ā + ΔA.',f'Khoảng từ {show(a-b,u)} đến {show(a+b,u)}.'],
                        a-b if 'duoi' in s else a+b,u)
        if 'sai so' in s and re.search(r'\b(tong|hieu|tich|thuong|dien tich|noi tiep|toc do)\b',s) and min(xs)>=0:
            if u=='%' and re.search(r'\b(dien tich|tich|thuong|toc do)\b',s) or u!='%' and re.search(r'\b(tong|hieu|noi tiep)\b',s):
                return task(['Tích và thương cộng gần đúng sai số tỉ đối. Tổng và hiệu cộng sai số tuyệt đối.',
                             f'{fmt(a)} + {fmt(b)} = {show(a+b,u)}.'],a+b,u)
        if re.search(REL,s) and not found:
            if not re.search(r'±|\+/-|tuyet doi|sai so (?:la |bang )?[0-9]|delta',s):
                return 'Em cho biết đâu là giá trị trung bình và đâu là sai số tuyệt đối nhé.'
            if re.search('sai so tuyet doi',s[:matches[0].start()]) and 'trung binh' in s[matches[0].end():]:
                a,b=b,a
            return relative_problem(a,b,u)
        if re.search('chenh lech|chenh nhau|do lech|dau trai|v[u]ot|sai so tuyet doi|gia tri chuan',s) and not found:
            diff=abs(a-b)
            return task(['Độ chênh là trị tuyệt đối của hiệu hai giá trị cùng đơn vị.',
                         f'|{fmt(a)} − {fmt(b)}| = {show(diff,u)}.'],diff,u)
    if len(xs)>=2 and u and 'do lech' in s and 'trung binh' in s and 'do lech tuyet doi la' in s:
        if min(xs)<0:return 'Độ lệch tuyệt đối phải không âm.'
        avg=sum(xs)/len(xs)
        return task(['Cộng tất cả các độ lệch rồi chia cho số lần đo.',
            f'ΔĀ = ({" + ".join(map(fmt,xs))}) / {len(xs)} ≈ {show(avg,u)}.'],avg,u)
    if len(xs)>=2 and u and (found or re.search('trung binh|so do|do lech|sai so|lan do|;|ket qua do|do chieu dai',s)):
        return measurement(xs,u,device,target)
    if re.search('sai so|trung binh|tinh toc do|gia tri do',s):
        return 'Mình cần thêm dữ kiện. '+HELP
    return None

def check(value,unit,reply):
    if value is None:return 'Còn thiếu dữ kiện để kiểm tra kết quả. '+HELP
    m=QUANTITY.search(plain(reply))
    if not m:return 'Em gửi kết quả bằng số kèm đơn vị để mình kiểm tra nhé.'
    if unit and not m[2]:return 'Em bổ sung đơn vị '+unit+' sau con số nhé.'
    if m[2] and m[2]!=unit.lower():return 'Chưa đúng đơn vị. Ở đây cần dùng '+unit+'.'
    v=num(m[1])
    if math.isclose(v,value,rel_tol=1e-6,abs_tol=1e-9):
        return 'Đúng rồi! Kết quả là '+show(value,unit)+'.'
    digits=len(re.split('[.,]',m[1])[-1]) if re.search('[.,]',m[1]) else 0
    if digits and abs(v-value)<=0.5000001*10**(-digits):
        return f'Đúng khi làm tròn đến {digits} chữ số thập phân. Giá trị tính được xấp xỉ {show(value,unit)}.'
    return 'Chưa khớp. Em kiểm tra lại '+('bước nhân 100 khi đổi sang phần trăm.' if unit=='%' else 'phép thay số và cách làm tròn ở bước cuối.')
