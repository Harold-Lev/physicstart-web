"""Feedback visibility, public help pages and editable project information."""
import secrets,re,json
from html import escape as h
from access import Problem,limit_attempts
from storage import get,put,now,audit
from hub import panel,form,pager,select,when,one,PAGES
from lessons import hidden
import texts
TYPES=('Sai nội dung','Lỗi hiển thị','Lỗi chức năng','Newton trả lời chưa phù hợp','Đề xuất tính năng','Vấn đề tài khoản','Khác')
STATES=('Chưa xử lý','Đang xem xét','Đã xử lý','Đã đóng')
ABOUT={
'PhysicStart là gì?':'Góc học Vật lí trực tuyến dành cho học sinh THPT. Bắt đầu từ một bài trong sách, đánh dấu chỗ cần nhớ rồi quay lại ôn tập theo nhịp của bạn.',
'Vì sao có PhysicStart?':'Khi thiếu kiến thức nền, một công thức mới có thể khiến việc tự học trở nên khó khăn. Dự án giúp học sinh tìm lại khái niệm, đọc theo từng mục và đặt câu hỏi khi cần.',
'Bạn có thể làm gì?':'Đọc lý thuyết, xem sơ đồ tư duy, ghi chú, hỏi Gia sư Newton và thử đo đạc trong phòng thí nghiệm.',
'Đội ngũ phát triển':'Chưa công bố danh sách thành viên.',
'Liên hệ':'Sau khi đăng nhập, hãy chọn Góp ý để liên hệ quản trị viên.'}
FAQ=[
('Đăng ký và đăng nhập thế nào?','Chọn Đăng ký, nhập tên không dấu, mật khẩu từ 10 ký tự và xác nhận. Nếu dịch vụ email đã bật, nhập email và kiểm tra thư. Dùng tên đăng nhập khi quay lại.'),
('Quên mật khẩu thì làm gì?','Chọn Quên mật khẩu ở trang đăng nhập. Dùng email đã xác thực, nhập mã 6 chữ số trong 5 phút rồi đặt mật khẩu mới. Chưa liên kết email hoặc không nhận được mã? Liên hệ Admin để xin mật khẩu tạm.'),
('Liên kết hoặc thay đổi email ở đâu?','Vào Cài đặt → Email liên kết. Nhập email mới, xác nhận mật khẩu hiện tại rồi dùng mã trong thư. Mã mới thay mã cũ. Không chia sẻ mã.'),
('Đồng bộ sang thiết bị khác thế nào?','Đăng nhập cùng tài khoản khi có mạng. Tiến độ được gửi theo đợt, có thể chậm khoảng một phút. Đóng trang đột ngột có thể làm mất phần chưa gửi.'),
('Làm sao để đánh dấu và ghi chú?','Bôi chọn chữ trong bài, chọn một màu hoặc bấm + Ghi chú. Bấm lại vào đoạn đã tô để sửa. Đổi ý nghĩa màu trong Cài đặt.'),
('Tìm lại ghi chú thế nào?','Mở Sổ tay của tôi. Tìm theo từ khóa, chọn nhiều mục để chuyển thư mục. Mở Thùng rác để khôi phục. Dùng In và chọn Lưu dưới dạng PDF để xuất.'),
('Dùng chế độ tập trung ra sao?','Mở bài học và nhấn Tập trung. Đổi Kiểu đọc hoặc chọn Đồng hồ. Sau khi đặt lại, chọn một chu kỳ học và nghỉ rồi bấm Bắt đầu. Đóng thẻ sẽ kết thúc bộ đếm trên thẻ đó.'),
('Gia sư Newton giúp được gì?','Newton tìm câu trả lời trong kiến thức đã có và thực hiện một số phép tính lập trình sẵn. Hãy kiểm tra lại với giáo viên. Đừng gửi thông tin cá nhân.'),
('Báo lỗi và xem trả lời ở đâu?','Chọn Góp ý, nêu thao tác và hiện tượng. Xem mã và câu trả lời trong Góp ý của tôi.'),
('Tại sao một số mục đang cập nhật?','Lộ trình học và Luyện tập đang tạm dừng. Bạn có thể dùng Lý thuyết, Sổ tay và Tìm kiếm.'),
('Cài lên điện thoại hoặc máy tính thế nào?','Android với Chrome, mở menu ⋮ rồi chọn Cài đặt ứng dụng hoặc Thêm vào màn hình chính. Trên iPhone hoặc iPad, mở Safari → Chia sẻ → Thêm vào Màn hình chính. Trên máy tính dùng Chrome hoặc Edge, chọn biểu tượng cài đặt ở thanh địa chỉ hoặc mục Ứng dụng trong menu nếu có.'),
('Đọc khi mất mạng thế nào?','Mở bài khi đang có mạng, bấm Tải bài ngoại tuyến ở cuối trang. Mở Bài đã tải để xem hoặc xóa. Chỉ lưu nội dung công khai. Trên máy dùng chung, người khác có thể xem các bài đã tải. Hãy xóa khi dùng xong.')]
PRIVACY=[
('Công cụ học tập','Tài khoản lưu bộ thẻ, lịch ôn, cài đặt công cụ, đồ thị và giấy nháp em lưu. Bản nháp, lịch sử tính toán và dữ liệu tạm có thể nằm trong thẻ trình duyệt của phiên đăng nhập. Hãy đồng bộ hoặc xuất tệp trước khi đăng xuất. Các tệp đã tải về máy cần được quản lý riêng.'),
('Dữ liệu tài khoản','Website lưu tên đăng nhập, mật khẩu đã băm kèm muối, tên hiển thị, lớp, ảnh, tùy chọn, email đã xác thực và các phiên đăng nhập. Cookie duy trì phiên và bảo vệ biểu mẫu. Thông tin thiết bị rút gọn giúp bạn quản lý phiên.'),
('Việc học và hỗ trợ','SQLite lưu vị trí đọc, lần truy cập, thời gian hoạt động ước tính, ghi chú, đánh dấu, bài làm cũ, truy vấn, hội thoại và phản hồi. Hồ sơ và sổ tay dành cho chính bạn. Admin nhận góp ý, số liệu tổng hợp và các chủ đề Newton cần bổ sung. Không gửi bí mật qua biểu mẫu.'),
('Email và vận hành','Khi bật Gmail, địa chỉ nhận và thư xác thực được chuyển qua Google. Máy chủ chỉ lưu dạng kiểm tra có khóa của OTP. Địa chỉ IP được dùng để giới hạn yêu cầu. Nhà cung cấp lưu trữ có thể có nhật ký truy cập, gồm địa chỉ trang. Không nhập dữ liệu nhạy cảm vào ô tìm kiếm.'),
('Quản lý dữ liệu','Trong Cài đặt, tải bản JSON, xuất ghi chú, xóa lịch sử hoặc xóa tài khoản. Xóa tài khoản xóa dữ liệu riêng đang dùng. Số liệu tổng hợp, bản sao lưu do quản trị viên quản lý và thư đã gửi có thể còn tồn tại. Nội dung xuất bản của Admin là nội dung chung.'),
('Thiết bị','Đồng hồ lưu trên thẻ trình duyệt. Tài nguyên giao diện và bản bài học bạn tải nằm trên thiết bị. Không kèm ghi chú cá nhân. Bạn có thể xóa trong Bài đã tải. Đăng xuất khi dùng máy chung.')]
TERMS=[
('Học tập có trách nhiệm','Bảo vệ mật khẩu, đăng xuất trên thiết bị dùng chung và chỉ tải lên ảnh bạn có quyền sử dụng. Không gửi thư rác hoặc tìm cách truy cập dữ liệu người khác.'),
('Kiểm tra kết quả','Newton dựa vào nội dung và phép tính có sẵn, có thể hiểu sai câu hỏi. Đối chiếu với sách và hỏi giáo viên trước khi áp dụng. Tuân thủ hướng dẫn an toàn của giáo viên khi thực hành.'),
('Nội dung và dữ liệu','Báo lỗi bằng mục Góp ý. Lưu bản sao ghi chú quan trọng trước khi xóa dữ liệu. Tính năng thử nghiệm có thể thay đổi.')]

def origin(db,a):
    p=a.get('from','home')
    if p=='settings':return '/settings',''
    if p not in (*PAGES,'home','theory','lab','tutor','practice','roadmap'):p='home'
    url='/?p='+p
    if p=='theory' and a.get('b'):
        g,n=int(a.get('grade') or 10),int(a['b'])
        title=texts.published(db,g,n)['title']
        return url+f'&grade={g}&b={n}',f'Lớp {g} · Bài {n} · {title}'
    return url,''

def file_ticket(db,u,f):
    uid=u['id']
    if not limit_attempts(db,'feedback:'+str(uid),4):
        db.commit();raise Problem('Tối đa 4 góp ý trong 5 phút.',429)
    url,lesson=origin(db,f)
    title,body=f['title'].strip(),f['body'].strip()
    if not 0<len(title)<=120 or not 0<len(body)<=3000 or f['kind'] not in TYPES:raise Problem('Kiểm tra nội dung góp ý.')
    code='PS-'+secrets.token_hex(5).upper()
    db.execute('INSERT INTO tickets(code,uid,kind,title,body,url,lesson,created,stamp) VALUES(?,?,?,?,?,?,?,?,?)',
               (code,uid,f['kind'],title,body,url,lesson,now(),now()))
    return dict(message='Đã gửi · '+code,goto='/?p=feedback#'+code)
def feedback(db,u,a,admin=False):
    params=[];where=' WHERE 1'
    if not admin:
        where+=' AND uid=?';params.append(u['id'])
        row=db.execute('SELECT a FROM chat WHERE mid=?',(a.get('reply',''),)).fetchone()
        k=TYPES[3] if row else TYPES[0]
        if row:a=dict(a,**{'from':'tutor'})
        url,lesson=origin(db,a)
        fields=hidden(**{key:a.get(key,'') for key in ('from','grade','b')})+select('kind',{x:x for x in TYPES},k)
        fields+='<label>Tiêu đề<input name="title" maxlength="120" required></label><label class="long5">Mô tả<textarea name="body" rows="5" maxlength="3000" required>'+h(('Newton trả lời: '+row[0])[:2400] if row else '')+'</textarea></label>'
        out=panel(f'<p>{h(lesson)} · {h(url)}</p><small>Kiểm tra nội dung trước khi gửi cho Admin. Đừng ghi mật khẩu hay mã OTP.</small>'+form('ticket','Gửi góp ý',fields))+'<h2>Góp ý của tôi</h2>'
    else:
        if a.get('state'):where+=' AND state=?';params.append(int(a['state']))
        if a.get('s'):where+=' AND instr(lower(code||title||body||kind),lower(?))';params.append(a['s'][:100])
        out=f'<form class="line5">{hidden(tab="support")}{select("state",{"":"Mọi trạng thái",**dict(enumerate(STATES))},a.get("state"))}<input name="s" value="{h(a.get("s",""))}" placeholder="Tìm mã, loại, mô tả"><button class="btn">Lọc</button></form>'
    total=one(db,'SELECT count(*) FROM tickets'+where,*params)
    if not total:out+=panel('Chưa có góp ý nào.')
    for t in db.execute('SELECT * FROM tickets'+where+' ORDER BY created DESC,rowid DESC LIMIT 15 OFFSET ?',(*params,max(0,int(a.get('pg',1))-1)*15)):
        body=f"""<small>{t['code']} · {h(t['kind'])} · {STATES[t['state']]}</small><h3>{h(t['title'])}</h3>
        <p class="multiline">{h(t['body'])}</p><a href="{h(t['url'])}">{h(t['lesson'] or t['url'])}</a>
        <p class="fine">Gửi {when(t['created'])} · Cập nhật {when(t['stamp'])}</p>"""
        if admin:
            body+=f"""<form method="post" action="/admin">{hidden(tab='support',csrf=u['csrf'],op='reply',code=t['code'])}
            {select('state',dict(enumerate(STATES)),t['state'])}<label>Trả lời người gửi<textarea name="answer" maxlength="3000">{h(t['answer'])}</textarea></label>
            <label>Ghi chú nội bộ<textarea name="memo" maxlength="2000">{h(t['memo'])}</textarea></label><button class="btn">Cập nhật</button></form>"""
        elif t['answer']:body+='<b>Admin trả lời</b><p class="multiline">'+h(t['answer'])+'</p>'
        out+=panel(body,t['code'])
    links=pager(a,total,15)
    return out+(links.replace('href="/?','href="/admin?') if admin else links)
def faq(db):
    if not get(db,'faq_seed') and not db.in_transaction:db.execute('BEGIN IMMEDIATE')
    if not get(db,'faq_seed'):
        db.executemany('INSERT INTO faq(question,answer) VALUES(?,?)',FAQ)
        put(db,'faq_seed',1)
    return list(db.execute('SELECT * FROM faq ORDER BY id'))
def info(db,p):
    from release62 import VERSION
    if p=='help':
        return panel('<input id="faq5" placeholder="Tìm câu hỏi…" type="search" aria-label="Tìm câu hỏi">'+''.join(f'<details><summary>{h(q)}</summary><p class="multiline">{h(a)}</p></details>' for _,q,a in faq(db)))
    rows={'privacy':PRIVACY,'terms':TERMS,'about':list(json.loads(get(db,'about',json.dumps(ABOUT))).items())+[('Phiên bản','PhysicStart Web v'+VERSION)]}[p]
    if p=="privacy":rows=list(rows)+[("Thí nghiệm cá nhân","Các phiên học lưu trên thiết bị theo tài khoản. Nếu quản trị viên cho phép, bạn có thể chủ động lưu cấu hình lên máy chủ hoặc chia sẻ ảnh chụp cấu hình có hạn 1–30 ngày. Người có liên kết và tài khoản có thể tạo bản sao. Thu hồi không xóa bản sao người nhận đã lưu. Bạn có thể xóa bản máy chủ và thu hồi liên kết tại Thí nghiệm của tôi. Ghi chú và lịch sử đo không đi kèm.")]
    return ''.join(panel(f'<h2>{h(title)}</h2><p class="multiline">{h(text)}</p>') for title,text in rows)
def editor(db,u):
    pre='<form method="post" action="/admin">'+hidden(csrf=u['csrf'],tab='helpdesk')
    about=json.loads(get(db,'about',json.dumps(ABOUT)))
    out=panel('<h2>Giới thiệu</h2>'+pre+''.join(f'<label>{h(k)}<textarea name="part{i}" required maxlength="2000">{h(about[k])}</textarea></label>' for i,k in enumerate(ABOUT))+'<button class="btn" name="op" value="about">Lưu giới thiệu</button></form>')
    for i,q,a in [(0,'',''),*faq(db)]:
        delete='<button class="plain" name="op" value="drop" data-confirm="Xóa câu hỏi này?">Xóa</button>' if i else ''
        out+=panel(f"""<details><summary>{h(q or '+ Thêm câu hỏi')}</summary>{pre}{hidden(id=i)}
        <label>Câu hỏi<input name="question" maxlength="240" value="{h(q)}" required></label>
        <label>Trả lời<textarea name="answer" required maxlength="3000">{h(a)}</textarea></label>
        <button name="op" value="faq" class="btn">Lưu</button> {delete}</form></details>""")
    return out
def handle(db,u,f):
    op=f['op']
    if op=='reply':
        state=int(f['state'])
        if state not in range(4):raise Problem('Trạng thái chưa đúng.')
        db.execute('UPDATE tickets SET answer=?,memo=?,state=?,stamp=? WHERE code=?',(f['answer'][:3000],f['memo'][:2000],state,now(),f['code']))
    elif op=='about':
        put(db,'about',json.dumps({k:f[f'part{i}'][:2000] for i,k in enumerate(ABOUT)},ensure_ascii=False))
    elif op=='drop':db.execute('DELETE FROM faq WHERE id=?',(int(f['id']),))
    elif op=='faq':
        q,a=f['question'][:240],f['answer'][:3000]
        if int(f['id']):db.execute('UPDATE faq SET question=?,answer=? WHERE id=?',(q,a,int(f['id'])))
        else:db.execute('INSERT INTO faq(question,answer) VALUES(?,?)',(q,a))
    else:raise Problem('Thao tác không hợp lệ.')
    audit(db,u['name'],'Cập nhật hỗ trợ',op)
    return '/admin?tab='+f['tab']+'&saved=1'
