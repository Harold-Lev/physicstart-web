"""Safe local merge from an extracted v6.0 Update directory. Never deploys."""
from pathlib import Path
import argparse
import re
import hashlib
import ast

SOURCE = Path(__file__).resolve().parent
PATCHES = {'PROGRESS.md': [],
 'health.py': [("\nVERSION='5.7'\nstarted=now()\n", "\nVERSION='6.0'\nstarted=now()\n")],
 'lessons.py': [("    elif page=='lab':\n        content=lab(a,cat,cfg)\n    elif page=='tutor':\n",
                 "    elif page=='lab':\n"
                 '        import lab60\n'
                 "        content=lab60.page(lab(a,cat,cfg), 'v0' in a)\n"
                 "    elif page=='tutor':\n")],
 'sw.js': [("'use strict';\n"
            "const build='ps-shell-5.7.0',books='ps-public-lessons';\n"
            'const '
            "extra=['math52','calc','unitdata','units','csv52','graph','pad','flash'].map(k=>'/'+k+'.js?v=57');\n",
            "'use strict';\n"
            "const build='ps-shell-6.0.0',books='ps-public-lessons';\n"
            'const '
            "extra=['math52','calc','unitdata','units','csv52','graph','pad','flash'].map(k=>'/'+k+'.js?v=57');\n"),
           ('  }\n'
            '  const '
            "fallback=u.pathname==='/'&&u.searchParams.get('p')==='tools'?'/tools-offline.html':'/offline.html';\n",
            '  }\n'
            "  if(u.pathname.startsWith('/lab60/')){\n"
            '    e.respondWith((async()=>{\n'
            '      const c=await caches.open(build);\n'
            "      try{const r=await fetch(req,{cache:'no-cache',credentials:'omit'});\n"
            "        if(r.ok && /javascript|text\\/css/.test(r.headers.get('Content-Type')))await "
            'c.put(req,r.clone()).catch(()=>{});\n'
            '        return r\n'
            '      }catch{ return await c.match(req)||Response.error() }\n'
            '    })());return;\n'
            '  }\n'
            '  const '
            "fallback=u.pathname==='/'&&u.searchParams.get('p')==='tools'?'/tools-offline.html':'/offline.html';\n")],
 'webapp.py': [('from platform57.security import cookie\n'
                '# Only the explicitly named assets are publicly accessible.\n'
                'ASSETS = {\n'
                '    "/sw.js":"application/javascript; charset=utf-8", '
                '"/offline.js":"application/javascript; charset=utf-8",\n',
                'from platform57.security import cookie\n'
                'import lab60\n'
                '# Only the explicitly named assets are publicly accessible.\n'
                'ASSETS = {\n'
                '    **lab60.assets(),\n'
                '    "/sw.js":"application/javascript; charset=utf-8", '
                '"/offline.js":"application/javascript; charset=utf-8",\n'),
               ('        try:\n'
                '            content=Path(__file__).with_name(path[1:]).read_bytes()\n'
                '        except FileNotFoundError:\n'
                "            return fail(404,'Thiếu tệp giao diện.')\n"
                "        headers[0]=('Cache-Control','public, no-cache' if path in "
                "('/sw.js','/app.webmanifest','/offline.html') else 'public, max-age=86400')\n"
                '        return send(200,content,ASSETS[path])\n',
                '        try:\n'
                '            content=(Path(__file__).parent / path[1:]).read_bytes()\n'
                '        except FileNotFoundError:\n'
                "            return fail(404,'Thiếu tệp giao diện.')\n"
                "        headers[0]=('Cache-Control','public, no-cache' if path.startswith('/lab60/') or "
                "path in ('/sw.js','/app.webmanifest','/offline.html') else 'public, max-age=86400')\n"
                '        return send(200,content,ASSETS[path])\n')]}
NEW = ['apply_lab60.py', 'lab60/__init__.py', 'lab60/app.mjs', 'lab60/catalog.mjs', 'lab60/electric.mjs', 'lab60/field.mjs', 'lab60/files.mjs', 'lab60/lab.css', 'lab60/light.mjs', 'lab60/liquid.mjs', 'lab60/mechanics.mjs', 'lab60/meters.mjs', 'lab60/names.mjs', 'lab60/particle.mjs', 'lab60/records.mjs', 'lab60/render.mjs', 'lab60/scene.mjs', 'lab60/thermal.mjs', 'lab60/waves.mjs', 'tests/lab60.mjs', 'tests/test_lab60.py']
BASE = 'b4d572afee4d4a65a9f71b709dbf6e5bc38ad4e585c5aeb8da42c05e79107004'

def require(ok, why):
    if not ok:
        raise SystemExit(why)

def merge(target, check=True, clean=False):
    target = target.resolve()
    require(target != SOURCE and (target/'drawings.py').is_file(), 'Chọn đúng thư mục v5.7 ở ngoài gói Update.')
    protected = target/'drawings.py'
    old = protected.read_bytes()
    if clean:
        require(hashlib.sha256(old).hexdigest() == BASE, 'Chỉ dùng --clean-zip với bản ZIP gốc.')
    else:
        require(re.search(rb'<meta\b[^>]*google-site-verification[^>]*>',old,re.I),
                'Không thấy thẻ xác minh trong drawings.py. Đối chiếu nhánh đang triển khai trước khi cập nhật.')
    todo = {}
    for name, patches in PATCHES.items():
        path = target/name
        require(not path.is_symlink() and path.is_file(), 'Thiếu tệp gốc '+name)
        before = path.read_bytes()
        endings = b'\r\n' if b'\r\n' in before else b'\n'
        text = before.replace(b'\r\n',b'\n').decode('utf8')
        if name == 'PROGRESS.md':
            title = '# PhysicStart 6.0 · Phòng thí nghiệm tự do'
            text += '\n'+title+(SOURCE/name).read_text(encoding='utf8').split(title,1)[1]
        else:
            for original, replacement in patches:
                require(text.count(original)==1 and replacement not in text,'Xung đột tại '+name+'. Chưa ghi tệp. Hãy so sánh với v5.7.')
                text = text.replace(original,replacement)
        if name.endswith('.py'):
            ast.parse(text)
        require(all(line in text for line in before.decode('utf8').splitlines() if 'google-site-verification' in line),'Dừng để giữ xác minh Google.')
        todo[path] = text.encode('utf8').replace(b'\n',endings)
    for name in NEW:
        path=target/name
        require(target in path.resolve().parents and not path.exists() and not path.is_symlink(),'Đích đã tồn tại hoặc không hợp lệ · '+name)
        todo[path]=(SOURCE/name).read_bytes()
    print('Đã kiểm tra',len(todo),'tệp. drawings.py không nằm trong danh sách ghi.')
    if check:
        return
    for path,data in todo.items():
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
    require(old==protected.read_bytes(),'Cần kiểm tra thay đổi bên ngoài ở drawings.py.')
    print('Đã ghép trên máy. Hãy xem git diff và chạy kiểm thử trước khi commit.')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('repository',type=Path)
    cli.add_argument('--apply',action='store_true')
    cli.add_argument('--clean-zip',action='store_true',help='Chỉ để thử với v5.7 ZIP nguyên bản ở thư mục tạm.')
    a=cli.parse_args()
    merge(a.repository,not a.apply,a.clean_zip)
