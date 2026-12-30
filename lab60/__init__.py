"""The authenticated lab page. Only the named public assets are served."""
from .approved import PNG
def assets():
    names='art geometry assemble sprites gesture app catalog names scene files render mechanics liquid meters electric waves light thermal field particle records'
    return {f:'image/png' for f in PNG} | {'/lab60/'+name+'.mjs':'application/javascript; charset=utf-8' for name in names.split()} | {'/lab60/lab.css':'text/css; charset=utf-8'}

def page(legacy,opened=False):
    return """<link rel="stylesheet" href="/lab60/lab.css?v=610">
    <div id="lab60"><h1>Phòng thí nghiệm</h1><p>Đang mở bàn thí nghiệm…</p></div>
    <details class="paper block" id="measure60" """+('open' if opened else '')+"""><summary>Phân tích sai số · 3 lần đo chiều dài</summary>"""+legacy+"""</details>
    <script type="module" src="/lab60/app.mjs?v=610"></script>"""
