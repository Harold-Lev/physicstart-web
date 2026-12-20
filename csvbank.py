"""UTF-8 CSV. Import creates new records only, never renumbers existing ones."""
import csv
import io
import json
import hashlib
import re
from catalog import parse,raw_fields,save,question_code

COLUMNS='ma,bai,dang,chu_de,de_bai,dap_an,phuong_an_sai,loi_giai,goi_y,chu_thich,phan_hoi,huong_dan'.split(',')
KEYS='kind tag stem answer distract why hint note feedback working'.split()
MAX_ROWS=250

def protect(text):
    # Prevent spreadsheet apps from interpreting an exported cell as a formula.
    return "'"+text if text.lstrip().startswith(('=','+','-','@',"'")) else text

def unprotect(text):
    return text[1:] if text.startswith("'") and text[1:].lstrip().startswith(('=','+','-','@',"'")) else text

def export(rows):
    f=io.StringIO(newline='')
    writer=csv.writer(f)
    writer.writerow(COLUMNS)
    for r in rows:
        d=raw_fields('question',json.loads(r['live'] or r['draft']))
        writer.writerow([question_code(r['b'],r['i']),r['b']]+[protect(d.get(k,'')) for k in KEYS])
    return f.getvalue().encode('utf-8-sig')

def signature(b,stem):
    return (b,' '.join(stem.lower().split()))

def preview(db,source):
    if len(source.encode('utf-8'))>600000 or '\x00' in source:
        raise ValueError('CSV tối đa 600 KB, lưu ở UTF-8.')
    raw=source.lstrip('\ufeff').replace('\r\n','\n').strip()
    digest=hashlib.sha256(raw.encode()).hexdigest()
    if db.execute('SELECT 1 FROM imports WHERE digest=?',(digest,)).fetchone():
        raise ValueError('Tệp này đã được nhập.')
    seen={signature(b,json.loads(body)['stem']) for b,live,draft in
          db.execute("SELECT b,live,draft FROM items WHERE family='question' AND state!='deleted'") for body in (live,draft) if body}
    allowed={r[0] for r in db.execute("SELECT b FROM items WHERE family='lesson' AND state!='deleted'")}
    rows=[]
    errors=[]
    try:
        reader=csv.reader(io.StringIO(raw,newline=''),strict=True)
        if next(reader,None)!=COLUMNS:
            raise ValueError('Thiếu hoặc sai tên cột. Dùng dòng đầu của CSV mẫu và dấu phẩy.')
        for n,fields in enumerate(reader,1):
            if n>MAX_ROWS:
                raise ValueError(f'Mỗi lần tối đa {MAX_ROWS} dòng.')
            try:
                if len(fields)!=len(COLUMNS):
                    raise ValueError('Sai số cột. Bao nội dung có dấu phẩy trong dấu nháy kép.')
                if fields[0].strip():
                    raise ValueError('Để trống cột ma khi tạo mới. Sửa mã cũ trên trang Câu hỏi.')
                if not re.fullmatch('[0-9]{1,7}',fields[1].strip()) or int(fields[1]) not in allowed:
                    raise ValueError('Không tìm thấy bài học.')
                b=int(fields[1])
                q=parse('question',dict(zip(KEYS,map(unprotect,fields[2:]))))
                key=signature(b,q['stem'])
                if key in seen:
                    raise ValueError('Đề bài đã có trong bài học hoặc lặp trong CSV.')
                seen.add(key)
                rows.append((b,q))
            except ValueError as exc:
                errors.append(f'Dòng {reader.line_num} · {exc}')
    except csv.Error as exc:
        raise ValueError('CSV không đúng cú pháp.') from exc
    if errors:
        raise ValueError('\n'.join(errors[:12]))
    if not rows:
        raise ValueError('CSV chưa có câu hỏi.')
    return digest,rows

def import_rows(db,raw,digest):
    checked,rows=preview(db,raw)
    if checked!=digest:
        raise ValueError('CSV đã thay đổi. Hãy xem trước lại.')
    db.execute('INSERT INTO imports VALUES(?)',(digest,))
    for b,q in rows:
        save(db,'question',b,q,'publish')
    return len(rows)
