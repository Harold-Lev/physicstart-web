"""Small Workspace shell and embedding policy. Only allow existing study pages."""
from html import escape as h
import re
from .policy import require
from access import Problem
from storage import TOOLS
from lessons import hidden

def render(cfg):
    if not any(cfg.get(k) for k in (*TOOLS,'theory','book','tutor')):
        return '<p>Chưa có nguồn học tập nào đang mở.</p>'
    return '''<section id="desk57" aria-label="Bàn học">
    <div class="row57"><select id="layouts57" aria-label="Bố cục đã lưu và bố cục mẫu"></select>
    <button id="new57" class="btn small">＋ Tạo mới</button>
    <button id="save57" class="btn red small">Lưu bố cục</button>
    <details class="more57"><summary>Quản lý</summary><div id="manage57" class="paper"></div></details>
    <button id="full57">Toàn màn hình</button><output id="state57"></output></div>
    <div id="tabs57" class="row57" aria-label="Thẻ đang mở"></div>
    <div class="row57 controls57"><select id="sources57" aria-label="Mở thêm công cụ hoặc tài liệu"></select>
    <button id="add57">＋ Mở tab</button><button id="other57">Mở phía kia</button>
    <details class="more57"><summary>Tab</summary><div id="tabtools57" class="paper"></div></details>
    <details class="more57"><summary>Chia màn hình</summary><div id="split57" class="paper"></div></details>
    <button id="swap57">Hoán đổi</button><button id="solo57">Phóng to</button></div>
    <div id="panes57"><div id="grip57" tabindex="0" role="separator" aria-label="Điều chỉnh tỉ lệ" aria-valuemin="20" aria-valuemax="80"></div></div>
    <small id="hint57">Đổi vùng bằng cách chọn tab. Kéo thanh chia hoặc chọn thanh rồi nhấn phím mũi tên.</small>
    </section>'''
def pane(db,u,a,cfg,headers,body):
    p=a.get('p')
    if p not in ('theory','tools','book','tutor','notepad','lab') or p=='lab' and (a.get('mode') not in ('observe','practice') or 'preview' in a):raise Problem('Trang này không hỗ trợ nhúng.',403)
    require(cfg,'workspace')
    if p=='notepad':require(cfg,'book')
    if p=='theory' and a.get('b') and 'id="lesson-text"' not in body:
        body=body.replace('<main class="wrap">','<main class="wrap"><p>Không còn nội dung ở liên kết này. <a href="/?p=theory">Chọn bài khác</a></p>')
    if p=='tools' and a.get('open') and not db.execute('SELECT 1 FROM toolbox WHERE tool=? AND id=?',(a.get('tool'),a['open'])).fetchone():
        body=re.sub(r'<main .*?</main>','<main class="wrap"><p>Tệp không còn. Hãy đổi tab hoặc mở tài liệu khác.</p><a href="/?p=tools">Chọn công cụ khác</a></main>',body,flags=re.S)
    for i,(key,value) in enumerate(headers):
        if key=='X-Frame-Options':headers[i]=(key,'SAMEORIGIN')
        if key=='Content-Security-Policy':headers[i]=(key,value.replace("frame-ancestors 'none'","frame-ancestors 'self'"))
    body=re.sub(r'<header class="topbar">.*?</header>','',body,count=1,flags=re.S)
    return body.replace('<body class="','<body class="inPane57 ',1)
def notes():
    return '''<section class="paper panel5"><h2>Ghi chú nhanh</h2>
    <form data-op="free"><label>Nội dung<textarea name="note" rows="10" maxlength="1500" required placeholder="Gõ hoặc thả một đoạn văn vào đây…"></textarea></label>
    <button class="btn red">Lưu vào Sổ tay</button></form>
    <a href="/?p=book&amp;tab=free">Xem ghi chú đã lưu →</a></section>'''
def helptext():
    return '''<section class="paper panel5"><h2>Không gian học tập</h2><p>Mở Workspace, chọn một mẫu rồi thêm tab.
    Chọn Chia màn hình để đổi hướng, kéo thanh giữa hoặc dùng phím mũi tên. Chọn Quản lý để đặt mặc định.
    Lưu tài liệu trong công cụ trước khi đóng tab. Bố cục chỉ lưu liên kết.</p>
    <p>Nhấn Ctrl hoặc Cmd + K để tìm lệnh. Bôi chọn văn bản rồi chọn Gửi tới. Khi mất mạng, giữ trang đang mở.
    Vào Cài đặt → Đồng bộ và lưu trữ để kiểm tra phiên bản trước khi đóng.</p><a href="/?p=workspace">Mở Workspace →</a></section>'''
