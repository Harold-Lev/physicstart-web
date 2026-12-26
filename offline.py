"""A separate, account-free serialization of the published textbook only."""
import base64
from html import escape as h
import texts,richtext
from access import Problem

def edition(db,a,headers):
    g,n=int(a['grade']),int(a['b'])
    doc=texts.published(db,g,n)
    def image(match):
        row=db.execute('SELECT png FROM figures WHERE token=?',(match[1],)).fetchone()
        if not row:raise Problem('Chưa tải đủ hình minh họa.',409)
        return 'data:image/png;base64,'+base64.b64encode(row[0]).decode()
    import re
    body=re.sub(r'(?<=<img src=")'+richtext.SRC.pattern,image,doc['body'])
    headers.append(('X-PhysicStart','public-lesson'))
    title=f'Lớp {g} · Bài {n} · '+h(doc['title'])
    return f"""<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{title}</title><link rel="stylesheet" href="/theme.css?v=52"><link rel="stylesheet" href="/five.css?v=52">
    <script defer src="/offline.js?v=52"></script><main class="wrap"><a class="btn" href="/offline.html">Bài đã tải</a>
    <h1>{title}</h1><p>Bản ngoại tuyến · <a href="/?p=theory&amp;grade={g}&amp;b={n}">Mở bài trực tuyến để ghi chú</a></p>
    <article class="paper reading rich-view">{body}</article></main></html>"""
