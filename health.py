"""Bounded, anonymous per-worker measurements. No URLs, parameters or identities."""
import json, math, os, sqlite3, sys, time
from collections import deque
from threading import Lock
from contextlib import closing
from html import escape
import mailer, manage
from access import Problem, limit_attempts
from storage import get, put, settings, now, today, dt
from hub import when, panel, one

from release62 import VERSION
started=now()
recent=deque(maxlen=4096)
errors=deque(maxlen=80)
mutex=Lock()
groups={'/admin':'Quản trị','/api':'Học tập','/notes':'Ghi chú','/chat':'Newton','/':'Trang học',
        '/email':'Email','/forgot':'Khôi phục','/settings':'Cài đặt','/avatar':'Ảnh đại diện',
        '/login':'Đăng nhập','/register':'Đăng ký','/tools-data':'Công cụ'}
messages={400:'Kiểm tra dữ liệu nhập',403:'Kiểm tra quyền hoặc phiên',404:'Không tìm thấy mục',
          405:'Phương thức không hỗ trợ',409:'Xung đột dữ liệu',413:'Vượt giới hạn',
          429:'Thử quá thường xuyên',500:'Lỗi xử lý',503:'Dịch vụ tạm ngưng hoặc lỗi lưu trữ'}

def observe(path,code,ms):
    if path.startswith('/api/v1/'):path='/api'
    t=now()
    with mutex:
        recent.append((t,code,ms))
        if code>=400:
            errors.append((t,groups.get(path,'Khác'),code,messages.get(code,'Không hoàn tất yêu cầu')))

def size(n):
    return f'{n:,} B' if n<1024 else f'{n/1024:,.1f} KiB' if n<1048576 else f'{n/1048576:,.2f} MiB'

def volumes(db):
    total=manage.usage()
    avatar=one(db,'SELECT coalesce(sum(length(avatar)),0) FROM preferences')
    system=learn=notes=tools=skipped=0
    for p in manage.database_files():
        try:
            n=p.stat().st_size
            if p.name=='accounts.sqlite3':
                system=n
                continue
            learn+=n
            with closing(sqlite3.connect(p.as_uri()+'?mode=ro',uri=True,timeout=.1)) as src:
                src.execute('PRAGMA trusted_schema=OFF')
                names={r[0] for r in src.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                if 'margin' in names:
                    notes+=src.execute('SELECT coalesce(sum(length(cast(quote||note AS blob))),0) FROM margin').fetchone()[0]
                if 'toolbox' in names:
                    tools+=src.execute('SELECT coalesce(sum(bytes),0) FROM toolbox').fetchone()[0]
        except (sqlite3.Error,OSError):
            skipped+=1
    quota=max(1,int(os.environ.get('PHYSICSTART_QUOTA_MB',512)))
    warn=settings(db)['warning']
    out=f'<h2>Dữ liệu SQLite · {size(total)}</h2><p>Hệ thống {size(system)} · Tệp học tập {size(learn)}</p>'
    for label,n in [('Ảnh đại diện',avatar),('Ghi chú và trích đoạn',notes),('Công cụ',tools),
                    ('Học tập khác và cấu trúc bảng',max(0,learn-notes-tools)),('Hệ thống khác và nhật ký',max(0,total-learn-avatar))]:
        out+=f'<label>{label} · {size(n)} · {100*n/max(1,total):.1f}%<progress value="{n}" max="{max(1,total)}"></progress></label>'
    out+=f'<small>Đo tệp cơ sở dữ liệu và nhật ký SQLite. Phân nhóm ước tính theo byte nội dung. Mốc tham chiếu {quota} MiB, cảnh báo {warn}%. Tổng hosting còn có mã nguồn, bản sao lưu và tệp khác. Kiểm tra Files để biết số thực.</small>'
    if skipped:out+=f'<p>Chưa phân nhóm được {skipped} tệp đang bận.</p>'
    if total>=quota*1048576*warn/100:out+='<p class="error">Đã vượt ngưỡng cảnh báo dung lượng.</p>'
    return panel(out)

def test_mail(db,fields):
    cfg=mailer.config()
    if not cfg or fields.get('op')!='testmail' or fields.get('confirm')!='yes':
        raise Problem('Kiểm tra cấu hình và xác nhận gửi thử.')
    if not limit_attempts(db,'health:mail',1):
        db.commit()
        raise Problem('Chờ 5 phút giữa hai lần thử.',429)
    ok=mailer.send(db,cfg['sender'],'test')
    return '/admin?tab=health&test='+('ok' if ok else 'fail')

def mail(db,user,a):
    from admin import form,button
    counts=dict(db.execute("SELECT label,sum(n) FROM counts WHERE kind='Email' GROUP BY label"))
    ok,bad=counts.get('Thành công',0),counts.get('Thất bại',0)
    rate=f'{100*ok/(ok+bad):.1f}%' if ok+bad else 'Chưa có dữ liệu'
    success=one(db,"SELECT max(stamp) FROM mail_log WHERE result='OK'")
    err=db.execute("SELECT stamp,result FROM mail_log WHERE result!='OK' ORDER BY id DESC LIMIT 1").fetchone()
    allowed={'OAuth hoặc yêu cầu sai','Cần cấp quyền lại','Quyền, proxy hoặc hạn mức','Vượt hạn mức','Lỗi dịch vụ','Lỗi kết nối hoặc cấu hình'}
    cfg=mailer.config()
    out='<h2>Gmail API · '+('Đã cấu hình' if cfg else 'Chưa đủ cấu hình')+'</h2>'
    out+=f'<p>Thành công {ok} · Thất bại {bad} · Tỷ lệ {rate}</p><p>Trong 1.000 lượt gần nhất, lần thành công cuối vào {when(success) if success else "chưa rõ"}.</p>'
    if err:out+='<p>Lỗi gần nhất · '+when(err[0])+' · '+(err[1] if err[1] in allowed else 'Lỗi dịch vụ')+'</p>'
    if cfg:
        out+=form(user,'health')+'<label><input type="checkbox" required name="confirm" value="yes"> Gửi đến chính hộp thư dự án, tối đa 1 lần mỗi 5 phút</label>'+button('testmail','Gửi thư kiểm tra',True)+'</form>'
        if a.get('test') in ('ok','fail'):out+='<p role="status">'+('Đã gửi thư thử.' if a['test']=='ok' else 'Gửi thử thất bại. Xem loại lỗi ở trên.')+'</p>'
    return panel(out)

def page(db,user,a):
    from admin import table
    db.commit()
    hours=int(a.get('hours',1))
    if hours not in (1,6,24):hours=1
    with mutex:
        measured=[r for r in recent if r[0]>=now()-hours*3600]
        logs=list(reversed(errors))
    active=one(db,'SELECT count(distinct uid) FROM daily WHERE day>=?',str(today()-dt.timedelta(days=6)))
    info=panel(f'<h2>PhysicStart v{VERSION}</h2><p>Python {sys.version.split()[0]} · SQLite {sqlite3.sqlite_version} · Đã kết nối</p><p>Tiến trình web khởi động lúc {when(started)} (giờ Việt Nam)</p>')
    out='<h2>Hiệu năng</h2>'+' · '.join(f'<a href="/admin?tab=health&amp;hours={i}">{i} giờ</a>' for i in [1,6,24])
    n=len(measured)
    times=sorted(r[2] for r in measured)
    p95=f'{times[math.ceil(n*.95)-1]:.2f} ms' if n>=20 else 'cần 20 mẫu'
    mean=f'{sum(times)/n:.2f} ms' if n else 'chưa có mẫu'
    out+=f'<p>{hours} giờ qua · {n} yêu cầu · Trung bình {mean} · p95 {p95}</p>'
    out+=' · '.join(f'{k}xx — {sum(r[1]//100==k for r in measured)}' for k in (4,5))
    out+=f'<p>{active} tài khoản hoạt động trong 7 ngày qua.</p><small>Tối đa 4.096 yêu cầu WSGI gần nhất, đo đến khi trả tiêu đề tại tiến trình này. Reload sẽ đặt lại mẫu và nhật ký lỗi.</small>'
    stamp,length=json.loads(get(db,'last_backup','[0,0]'))
    backup='<h2>Sao lưu</h2>'+((when(stamp)+' · '+size(length)) if stamp else 'Chưa có lần sao lưu được ghi nhận.')
    if now()-stamp>7*86400:backup+='<p class="error">Nên tạo bản sao lưu mới.</p>'
    backup+='<p><a class="btn" href="/admin?tab=backup">Sao lưu ngay</a></p>'
    log='<h2>Nhật ký lỗi · tối đa 80 dòng</h2>'
    log+=table(['Thời gian','Nhóm','Loại','Mã','Diễn giải'],[(when(t),g,'Máy chủ' if c>=500 else 'Yêu cầu',c,m) for t,g,c,m in logs]) if logs else 'Chưa ghi nhận lỗi.'
    return info+panel(out)+volumes(db)+mail(db,user,a)+panel(backup)+panel(log)
