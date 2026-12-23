"""Restricted rich text and private image storage. No browser HTML is trusted."""
import base64
import binascii
import re
import secrets
import struct
import time
import zlib
from html import escape as h
from html.parser import HTMLParser
from access import Problem

SCHEMA = """
CREATE TABLE IF NOT EXISTS texts(
 grade INTEGER NOT NULL,num INTEGER NOT NULL,live TEXT,draft TEXT,shown INTEGER DEFAULT 0,
 chapter INTEGER,title TEXT,
 modified INTEGER NOT NULL,PRIMARY KEY(grade,num));
CREATE TABLE IF NOT EXISTS figures(
 token TEXT PRIMARY KEY,created INTEGER NOT NULL,png BLOB NOT NULL);
CREATE INDEX IF NOT EXISTS pending_figures ON figures(created);
CREATE TABLE IF NOT EXISTS figlinks(
 owner TEXT,slot TEXT,token TEXT,scope TEXT,active INTEGER,PRIMARY KEY(owner,slot,token));
CREATE INDEX IF NOT EXISTS used_figures ON figlinks(token,active);
"""


def ensure_schema(db):
    # v4.5 may already have PRAGMA user_version=4. Leave it compatible with rollback.
    if not db.execute("SELECT 1 FROM config WHERE k='reader46'").fetchone():
        with db:
            db.executescript('BEGIN IMMEDIATE;'+SCHEMA)
            db.execute("INSERT OR IGNORE INTO config VALUES('reader46','1')")


PNG = b'\x89PNG\r\n\x1a\n'
SRC = re.compile(r'/figure\?id=([0-9a-f]{32})')
MAX_FILE = 480 * 1024


def chunk(name,raw):
    return struct.pack('>I',len(raw))+name+raw+struct.pack('>I',zlib.crc32(name+raw))


def clean_png(data):
    """Accept a single noninterlaced 8 bit canvas frame. Strip metadata and bound inflation."""
    if not data.startswith(PNG) or len(data)>MAX_FILE:
        raise ValueError()
    off=8
    packed=bytearray()
    head=None
    while off+12<=len(data):
        n,tag=struct.unpack_from('>I4s',data,off)
        payload=data[off+8:off+8+n]
        off+=12+n
        if off>len(data) or struct.unpack_from('>I',data,off-4)[0]!=zlib.crc32(tag+payload):
            raise ValueError()
        if head is None:
            if tag!=b'IHDR' or n!=13:
                raise ValueError()
            w,height,bits,kind,compression,filters,interlace=struct.unpack('>IIBBBBB',payload)
            if not (0<w<=1440 and 0<height<=1440 and bits==8 and kind in (2,6)
                    and compression==filters==interlace==0):
                raise ValueError()
            head=payload
        elif tag==b'IDAT':
            packed.extend(payload)
        elif tag==b'IEND':
            if n or off!=len(data):
                raise ValueError()
            break
        elif tag not in (b'sRGB',b'gAMA',b'cHRM',b'pHYs',b'iCCP',b'tEXt',b'eXIf'):
            raise ValueError()
    else:
        raise ValueError()
    stride=1+w*(4 if kind==6 else 3)
    decoder=zlib.decompressobj()
    raw=decoder.decompress(packed,height*stride+1)
    if (not decoder.eof or decoder.unused_data or len(raw)!=height*stride
            or any(b>4 for b in raw[::stride])):
        raise ValueError()
    return PNG+chunk(b'IHDR',head)+chunk(b'IDAT',bytes(packed))+chunk(b'IEND',b'')


def upload(db,user,fields):
    from storage import audit
    from access import limit_attempts
    if user['role']!='admin':
        raise Problem('Cần quyền quản trị.',403)
    if not limit_attempts(db,'image:'+str(user['id']),60):
        raise Problem('Hãy chờ vài phút rồi chèn ảnh tiếp.',429)
    try:
        png=clean_png(base64.b64decode(fields.get('png',''),validate=True))
    except (ValueError,binascii.Error,struct.error,zlib.error):
        raise Problem('Ảnh không hợp lệ hoặc quá lớn. Hãy chọn lại ảnh.',400) from None
    now=int(time.time())
    # Remove only abandoned, unreferenced uploads. Drafts and past question versions are retained.
    db.execute("""DELETE FROM figures WHERE token IN (SELECT f.token FROM figures f
        WHERE f.created<? AND NOT EXISTS (SELECT 1 FROM figlinks l WHERE l.token=f.token) LIMIT 12)""",(now-86400,))
    if db.execute('SELECT coalesce(sum(length(png)),0) FROM figures').fetchone()[0]+len(png)>128*1024*1024:
        raise Problem('Kho ảnh đã đạt 128 MiB. Hãy kiểm tra dung lượng trước khi thêm ảnh.',413)
    token=secrets.token_hex(16)
    db.execute('INSERT INTO figures VALUES(?,?,?)',(token,now,png))
    audit(db,user['name'],'Chèn hình minh họa',str(len(png))+' byte')
    return {'src':'/figure?id='+token}


def image(db,user,cfg,token):
    from storage import EXERCISES_PAUSED
    missing=Problem('Không có hình minh họa này.',404)
    if not re.fullmatch('[0-9a-f]{32}',token):
        raise missing
    if user['role']!='admin':
        scopes={r[0] for r in db.execute('SELECT scope FROM figlinks WHERE token=? AND active=1',(token,))}
        if not (('theory' in scopes and cfg['theory']) or
                ('practice' in scopes and cfg['practice'] and not EXERCISES_PAUSED)):
            raise missing
    row=db.execute('SELECT png FROM figures WHERE token=?',(token,)).fetchone()
    if not row:
        raise missing
    return 200,row[0],'image/png'


def bind(db,owner,scope,action,tokens=(),revision=0):
    if action in ('hide','delete','restore'):
        db.execute('UPDATE figlinks SET active=0 WHERE owner=?',(owner,))
        return
    slot='draft' if action=='draft' else ('v'+str(revision) if revision else 'live')
    db.execute("DELETE FROM figlinks WHERE owner=? AND slot IN ('draft',?)",(owner,slot))
    if action=='publish' and revision:
        db.execute('UPDATE figlinks SET active=1 WHERE owner=?',(owner,))
    for token in set(tokens):
        db.execute('INSERT INTO figlinks VALUES (?,?,?,?,?)',(owner,slot,token,scope,int(action=='publish')))


def color(value):
    value=value.strip().lower()
    if re.fullmatch('#[0-9a-f]{3}(?:[0-9a-f]{3})?',value):
        return value
    rgb=re.fullmatch(r'rgb\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)',value)
    if rgb and max(map(int,rgb.groups()))<=255:
        return '#%02x%02x%02x'%tuple(map(int,rgb.groups()))
    return ''


def styles(attrs):
    allowed={'font-weight':('bold','700','600'),'font-style':('italic',),
             'text-decoration':('underline','line-through','underline line-through'),
             'text-decoration-line':('underline','line-through','underline line-through')}
    out={}
    if color(attrs.get('color','')):
        out['color']=color(attrs['color'])
    for rule in attrs.get('style','').split(';'):
        key,_,value=rule.partition(':')
        key,value=key.strip().lower(),value.strip().lower()
        if key in ('color','background-color') and color(value):
            out[key]=color(value)
        elif key in allowed and value in allowed[key]:
            out[key]=value
    return ';'.join(k+':'+v for k,v in out.items())


TAGS={'p','div','h2','h3','b','strong','em','i','u','s','del','strike','span','font','mark',
      'ul','ol','li','sub','sup','br','img'}
BLOCK={'p','div','h2','h3','li','ul','ol'}
RICH={'question':('stem','answer','distract','why','hint'),'lesson':('theory',)}
MULTI={'answer','distract'}


class Clean(HTMLParser):
    """Rebuild a small HTML subset. Also produce plain text and separate formatted options."""
    def __init__(self,db,theory=False,split=False):
        super().__init__(convert_charrefs=True)
        self.db,self.theory,self.split=db,theory,split
        self.stack=[]
        self.parts=[[]]
        self.text=[[]]
        self.images=set()
        self.nodes=0

    def handle_starttag(self,tag,pairs):
        self.nodes+=1
        if tag not in TAGS or len(self.stack)>30 or self.nodes>3000:
            raise ValueError('Định dạng chưa hỗ trợ. Hãy dán văn bản thuần rồi định dạng lại.')
        a={k:v or '' for k,v in pairs}
        if tag=='img':
            match=SRC.fullmatch(a.get('src',''))
            if not match or not self.db.execute('SELECT 1 FROM figures WHERE token=?',(match[1],)).fetchone():
                raise ValueError('Ảnh chưa được tải lên. Hãy chèn lại bằng nút Ảnh.')
            self.images.add(match[1])
            if len(self.images)>24:
                raise ValueError('Mỗi phần hỗ trợ tối đa 24 ảnh khác nhau.')
            self.parts[-1].append(f'<img src="{match[0]}" alt="{h(a.get("alt","")[:180])}" loading="lazy">')
            return
        if tag=='br':
            self.parts[-1].append('<br>')
            self.text[-1].append('\n')
            return
        name={'font':'span','strike':'s','del':'s'}.get(tag,tag)
        attrs=''
        if tag in BLOCK:
            self.text[-1].append('\n')
        if a.get('class') in ('law','equation','vec','power'):
            attrs+=f' class="{a["class"]}"'
        if self.theory and tag in ('u','span') and a.get('data-meaning','').strip():
            meaning=a['data-meaning'].strip()
            if len(meaning)>1200:
                raise ValueError('Mỗi lời giải nghĩa tối đa 1.200 ký tự.')
            attrs=' class="term" tabindex="0" role="button" data-meaning="'+h(meaning)+'"'
            name='u'
        style=styles(a)
        if style:
            attrs+=f' style="{style}"'
        opening=f'<{name}{attrs}>'
        self.stack.append((tag,opening,f'</{name}>'))
        self.parts[-1].append(opening)

    def handle_endtag(self,tag):
        if tag in ('img','br'):
            return
        if not self.stack or self.stack[-1][0]!=tag:
            raise ValueError('Định dạng lồng nhau không hợp lệ. Hãy làm sạch định dạng.')
        self.parts[-1].append(self.stack.pop()[2])
        if tag in BLOCK:
            self.text[-1].append('\n')

    def handle_data(self,s):
        for j,part in enumerate(s.split('~') if self.split else [s]):
            if j:
                if len(self.parts)>=20:
                    raise ValueError('Quá nhiều lựa chọn.')
                self.parts[-1].extend(x[2] for x in reversed(self.stack))
                self.parts.append([x[1] for x in self.stack])
                self.text.append([])
            self.parts[-1].append(h(part))
            self.text[-1].append(part.replace('\xa0',' '))

    def finish(self,source):
        if len(source)>150000 or '\0' in source:
            raise ValueError('Phần soạn thảo quá dài.')
        self.feed(source.replace('\r\n','\n').replace('\r','\n'))
        self.close()
        if self.stack:
            raise ValueError('Nội dung chưa hoàn chỉnh.')
        html=[''.join(row) for row in self.parts]
        plain=[''.join(row).strip() for row in self.text]
        return html,plain


def editor(key,label,plain='',markup='',theory=False):
    if isinstance(markup,list):
        markup=' ~ '.join(markup)
    initial=markup or h(plain).replace('\n','<br>')
    kind='textbook' if theory else 'normal'
    # The textarea also acts as a plain fallback when JavaScript is unavailable.
    return f"""<div class="compose-box" data-field="{key}" data-mode="{kind}">
    <label for="raw-{key}">{h(label)}</label>
    <textarea id="raw-{key}" rows="5" name="{key}">{h(plain)}</textarea>
    <template>{initial}</template></div>"""


def prepare(db,family,fields):
    """Keep the old plain-text grading/CSV/Newton schema independent of rich rendering."""
    from variants import expand,parameters
    form=dict(fields)
    rich={}
    images=set()
    for key in RICH.get(family,()):
        if 'html_'+key not in form:
            continue
        parser=Clean(db,split=key in MULTI)
        markup,plain=parser.finish(form['html_'+key])
        images.update(parser.images)
        if family=='question':
            for a,b in zip(markup,plain):
                expand(a,parameters(12,3))
                if re.findall(r'\{[a-z0-9]+\}',a)!=re.findall(r'\{[a-z0-9]+\}',b):
                    raise ValueError('Không tách định dạng ở giữa biến ngẫu nhiên.')
        if parser.images and key in MULTI and not all(plain):
            raise ValueError('Mỗi phương án có ảnh cần có chữ hoặc số để chấm bài.')
        if parser.images and not any(plain):
            plain=['Hình minh họa']
        form[key]='~'.join(plain)
        if any(plain):
            rich[key]=markup if key in MULTI else markup[0]
    return form,rich,images


def formatted(q,field,plain=None):
    value=q.get('rich',{}).get(field)
    if isinstance(value,str) and value:
        return value
    return h(q.get(field,'') if plain is None else plain).replace('\n','<br>')


def option(q,value):
    return q.get('styled_options',{}).get(value) or h(value)
