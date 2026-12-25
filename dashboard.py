"""Aggregate reporting; no queries against pupil databases."""
import csv,io,datetime as dt,os
from html import escape as h
from storage import today,settings
from hub import chart,panel,one,when
from access import Problem,Download
import manage,mailer

def mail(db):
    state='Đủ trường cấu hình · xem kết quả gửi bên dưới' if mailer.config() else 'Chưa cấu hình hoặc thiếu trường'
    out=panel('<h2>'+state+'</h2><p>Gửi thử bằng gmail_setup.py test trong Bash. Thư thử bằng Bash không tính vào thống kê web.</p>')
    counts=dict(db.execute("SELECT label,sum(n) FROM counts WHERE kind='Email' GROUP BY label"))
    out+=panel(f"<p>Thành công · {counts.get('Thành công',0)} — Thất bại · {counts.get('Thất bại',0)}</p>")
    return out+panel('<h2>Lỗi gần đây</h2>'+(''.join(f'<p>{when(t)} · {mailer.TITLES[k]} · {h(r)}</p>' for t,k,r in db.execute("SELECT stamp,kind,result FROM mail_log WHERE result!='OK' ORDER BY id DESC LIMIT 40")) or 'Chưa ghi nhận lỗi.'))

def report(db,a):
    day=today()
    first=dt.date.fromisoformat(a.get('start') or str(day-dt.timedelta(days=29)))
    last=dt.date.fromisoformat(a.get('end') or str(day))
    if not 0<=(last-first).days<=730:raise Problem('Chọn khoảng từ 1 đến 731 ngày.')
    span=(str(first),str(last))
    out=panel(f"""<form class="line5"><input name="tab" value="analytics" type="hidden"><label>Từ ngày<input type="date" name="start" value="{first}"></label>
    <label>Đến ngày<input type="date" name="end" value="{last}"></label><button class="btn">Xem</button><button class="btn" name="download" value="1">Xuất CSV</button></form>
    <small>Ngày Việt Nam. Đếm tài khoản khác nhau trong từng kỳ. Thời lượng, đăng ký và sự kiện chi tiết được ghi từ v5.0.</small>""")
    rows=[]
    def add(kind,label,v):rows.append([kind,label,v])
    for group,fmt in [('Ngày','%Y-%m-%d'),('Tuần','%Y-%W'),('Tháng','%Y-%m')]:
        nums=dict(db.execute("SELECT strftime(?,day),count(DISTINCT uid) FROM daily WHERE day BETWEEN ? AND ? GROUP BY 1 ORDER BY 1",(fmt,*span)))
        periods=dict.fromkeys((first+dt.timedelta(days=i)).strftime(fmt) for i in range((last-first).days+1))
        points=[(p,nums.get(p,0)) for p in periods]
        for p,v in points:add(group,p,v)
        out+=panel('<h3>Người hoạt động · '+group+'</h3>'+chart(points))
    users=one(db,'SELECT count(DISTINCT uid) FROM daily WHERE day BETWEEN ? AND ?',*span)
    total=one(db,'SELECT coalesce(sum(seconds),0) FROM study WHERE day BETWEEN ? AND ?',*span)
    cohort=db.execute("""SELECT count(*),count(d.uid) FROM people p LEFT JOIN daily d ON d.uid=p.uid AND d.day=date(p.joined,'unixepoch','+7 hours','+7 days')
       WHERE date(p.joined,'unixepoch','+7 hours') BETWEEN ? AND ? AND date(p.joined,'unixepoch','+7 hours','+7 days')<=?""",(*span,str(day))).fetchone()
    new=one(db,"SELECT count(*) FROM people WHERE date(joined,'unixepoch','+7 hours') BETWEEN ? AND ?",*span)
    open_count=one(db,"SELECT count(*) FROM tickets WHERE state=0 AND date(created,'unixepoch','+7 hours') BETWEEN ? AND ?",*span)
    data=list(db.execute('SELECT kind,label,sum(n) FROM counts WHERE day BETWEEN ? AND ? GROUP BY kind,label ORDER BY kind,3 DESC',span))
    votes={k:n for cat,k,n in data if cat=='Newton'}
    yes,no=votes.get('Hữu ích',0),votes.get('Chưa hữu ích',0)
    rate=lambda a,b:f'{100*a/b:.1f}%' if b else '—'
    metrics={'Người hoạt động':users,'Đăng ký mới':new,'Quay lại đúng ngày thứ 7':rate(cohort[1],cohort[0]),'Tổng phút học':round(total/60,1),
        'Phút / người hoạt động':round(total/60/users,1) if users else '—','Góp ý còn chờ':open_count,'Cuộc trò chuyện mới':votes.get('Cuộc trò chuyện',0),
        'Lượt đánh giá tích cực':rate(yes,yes+no),'Lượt đánh giá tiêu cực':rate(no,yes+no)}
    for k,v in metrics.items():add('Tổng quan',k,v)
    out+=panel('<div class="tiles5">'+''.join(f'<div><h3>{v}</h3>{k}</div>' for k,v in metrics.items())+'</div><small>Chỉ xét người đăng ký đã đủ 7 ngày. Đánh giá tính theo lượt bấm chọn. Dấu gạch ngang nghĩa là chưa đủ dữ liệu.</small>')
    for category in ('Bài đọc','Đánh dấu','Chức năng','Tìm kiếm','Không tìm thấy','Newton','Email'):
        sub=[(label,n) for cat,label,n in data if cat==category]
        for k,v in sub:add(category,k,v)
        out+=panel('<h3>'+category+'</h3>'+(''.join(f'<p>{h(k)} · {v}</p>' for k,v in sub[:15]) or 'Chưa có dữ liệu.'))
    totalbytes=manage.usage()
    groups={'Tổng SQLite':totalbytes,'Dữ liệu học sinh':sum(p.stat().st_size for p in manage.database_files() if p.name.startswith('student-'))}
    for title,table,col in [('Ảnh đại diện','preferences','avatar'),('Hình minh họa','figures','png'),('Bản nháp tự lưu','drafts','body'),('Lịch sử phiên bản','revisions','body'),('Lý thuyết bổ sung','texts','live'),('Góp ý','tickets','body')]:
        groups[title]=one(db,f'SELECT coalesce(sum(length(cast({col} as blob))),0) FROM {table}')
    sizes=''
    for k,b in groups.items():
        add('Dung lượng hiện tại (byte)',k,b);sizes+=f'<p>{k} · {b/1048576:.3f} MiB</p>'
    quota=int(os.environ.get('PHYSICSTART_QUOTA_MB',512))
    if totalbytes>=quota*1048576*settings(db)['warning']/100:sizes+='<p class="error">Gần đầy dung lượng SQLite. Kiểm tra Files ngay.</p>'
    out+=panel('<h3>Dung lượng hiện tại</h3>'+sizes+f'<small>Ngưỡng tham chiếu {quota} MiB. Các nhóm nội dung nằm trong tổng, chỉ tính phần dữ liệu chính. Xem Files để biết dung lượng thực tế gồm cả mã nguồn và bản sao lưu.</small>')
    if a.get('download'):
        buf=io.StringIO();w=csv.writer(buf);w.writerow(['Từ','Đến','Nhóm','Chỉ số','Giá trị'])
        for row in rows:w.writerow([*span,*row])
        return Download('PhysicStart-Stats.csv','text/csv; charset=utf-8',buf.getvalue().encode('utf-8-sig'))
    return out
