"""Reader controls shared across published editions."""
from html import escape as h
from hub import reader,person
from drawings import icon

def tools(db,u,a,cat,cfg):
    import chat
    g,n=int(a.get('grade',10)),int(a['b'])
    pos=db.execute('SELECT position FROM track WHERE grade=? AND num=?',(g,n)).fetchone()[0]
    mini=''
    if cfg['tutor']:
        mini=f"""<button id="bubble5" class="btn" aria-label="Mở Gia sư Newton">{icon('apple')}</button>
        <aside id="mini5" class="paper" hidden><div class="line5">
        <b>Gia sư Newton</b><button data-mini="1" title="Thu nhỏ">−</button><button data-mini="2">Toàn màn hình</button><button data-mini="0" title="Đóng">×</button></div>
        {chat.view(db,cat,u,dict(cfg,practice=0),{},True)}</aside>"""
    return f"""<section id="reader5" class="paper" data-position="{h(pos)}">
      <div class="line5"><button id="focus5" class="btn small">Tập trung</button><button id="style5">Kiểu đọc</button>
      <button id="time5">Đồng hồ</button><output id="timer5"></output>
      <button id="full5">Toàn màn hình</button><span id="percent5"></span></div>
      <progress max="100" value="0" aria-label="Tiến độ đọc"></progress>
      <div id="readOptions5" hidden><button class="btn small" id="mode5">Đổi sáng / tối</button>{reader(person(db,u['id']))}</div>
      <div id="clock5" hidden><div class="line5">
      <select id="preset5" aria-label="Chọn đồng hồ"><option value="25,5">25 / 5</option><option value="15,3">15 / 3</option>
      <option value="50,10">50 / 10</option><option value="custom">Tùy chỉnh</option><option value="up">Đếm giờ</option></select>
      <label>Phút học<input type="number" id="work5" min="1" max="240" value="25"></label>
      <label>Phút nghỉ<input type="number" id="rest5" min="1" max="90" value="5"></label>
      <button class="btn small" id="run5">Bắt đầu</button><button id="reset5">Đặt lại</button><button id="stop5">Kết thúc</button>
      <label><input type="checkbox" id="sound5"> Âm báo</label></div></div></section>
      <div class="line5"><button class="btn" id="download5">Tải bài ngoại tuyến</button>
      <a href="/?p=downloads">Bài đã tải</a><a href="/?p=feedback&amp;from=theory&amp;grade={g}&amp;b={n}">Góp ý về bài này</a></div>{mini}"""
