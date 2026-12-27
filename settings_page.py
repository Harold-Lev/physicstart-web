"""Settings and the mandatory temporary-password form, rendered in Vietnamese."""
from html import escape as h

from account import AVATAR_EDGE, last_admin
from drawings import avatar, brand, document, icon
from lessons import header, hidden


def preview(mode, active):
    """Use the real interface palette and existing PhysicStart illustrations at both sizes."""
    name, symbol = ('Sáng', 'sun') if mode == 'light' else ('Tối', 'moon')
    return f"""<button class="theme-choice" name="theme" value="{mode}" type="submit"
            aria-pressed="{str(active).lower()}" aria-label="Giao diện {name.lower()}">
        <span class="theme-sample" data-theme="{mode}" aria-hidden="true">
            <span class="sample-header">{brand()}<i></i><i></i><i></i></span>
            <span class="sample-body">
                <span class="sample-title">Góc học tập</span>
                <span class="sample-card"><span>Lý thuyết<i></i></span>{icon('bulb', True)}</span>
                <span class="sample-card"><span>Luyện tập<i></i></span>{icon('practice', True)}</span>
            </span>
        </span>
        <span class="choice-caption">{icon(symbol)}{name}<span class="check-ring">{icon('check')}</span></span>
    </button>"""


def password_fields(toggle=True):
    parts = []
    for key, label in [('old', 'Mật khẩu hiện tại'), ('password', 'Mật khẩu mới'),
                       ('again', 'Xác nhận mật khẩu mới')]:
        mode = 'current-password' if key == 'old' else 'new-password'
        minimum = '' if key == 'old' else ' minlength="10"'
        eye = (f'<button type="button" class="reveal" data-field="{key}" hidden '
               f'aria-label="Hiện {label.lower()}" aria-pressed="false">{icon("eye")}</button>') if toggle else ''
        parts.append(f"""<div><label for="pw-{key}">{label}</label><div class="secret-field">
            <input id="pw-{key}" type="password" name="{key}" required maxlength="128"{minimum}
                   autocomplete="{mode}" autocapitalize="none" spellcheck="false">{eye}
        </div></div>""")
    return ''.join(parts)


def alert(message):
    return f'<p class="error" role="alert">{h(message)}</p>' if message else ''


def temporary(user, error=''):
    csrf = hidden(csrf=user['csrf'])
    return document('Đổi mật khẩu tạm thời', f"""<main class="auth"><section class="paper signin">
        {brand()}<h2>Đổi mật khẩu tạm thời</h2>
        <p class="directions">Chọn mật khẩu mới từ 10 đến 128 ký tự để tiếp tục.</p>{alert(error)}
        <form action="/password" method="post">{csrf}
        <div class="temporary-fields">{password_fields(False)}</div>
        <button class="btn red">Đổi và đăng nhập lại</button></form>
        <form action="/logout" method="post">{csrf}<button>Đăng xuất</button></form>
        </section></main>""", 'account', user['theme'])


def danger_zone(user, blocked, confirm, error):
    warning = ('Bạn sẽ mất toàn bộ dữ liệu cá nhân, gồm ảnh đại diện, tiến trình học, '
               'bài làm, ghi chú và lịch sử trò chuyện với Newton. Thao tác này không thể hoàn tác.')
    if blocked:
        return f"""<section class="paper danger-card" id="deletion"><div>
            <h2>{icon('bin')}Xóa tài khoản</h2>
            <p>Bạn là quản trị viên duy nhất đang hoạt động. Hãy cấp quyền cho một quản trị viên khác trước khi xóa tài khoản.</p>
            {alert(error)}</div></section>"""
    # Follow the confirmation link normally without JS. With JS the same form opens in a dialog.
    return f"""<section class="paper danger-card" id="deletion">
        <div><h2>{icon('bin')}Xóa tài khoản</h2><p>{warning}</p></div>
        <a id="ask-delete" class="btn danger-outline" href="/settings?confirm=delete#confirm-delete"
           aria-haspopup="dialog">Xóa tài khoản</a>
    </section>
    <section class="paper confirm-delete" id="confirm-delete" {'' if confirm else 'hidden'}>
        <h2 id="delete-title">Bạn có chắc muốn xóa tài khoản?</h2>
        <p id="delete-warning">Tài khoản <strong>{h(user['name'])}</strong> sẽ bị xóa vĩnh viễn.
        {warning}</p>
        {alert(error)}
        <form method="post" action="/settings#confirm-delete" id="delete-form">
            {hidden(csrf=user['csrf'], op='delete')}
            <label for="erase-current">Nhập mật khẩu hiện tại để xác nhận</label>
            <input id="erase-current" name="current" type="password" autocomplete="current-password"
                   required maxlength="128">
            <div class="confirmation-actions">
                <a class="btn" id="cancel-delete" href="/settings#deletion">Hủy</a>
                <button class="btn delete-final" type="submit" name="confirm" value="delete">Xóa vĩnh viễn</button>
            </div>
        </form>
    </section>"""


def view(db, user, cfg, query, password_error='', delete_error=''):
    import recovery,hub
    from platform57 import policy,security
    from storage import attach
    if 'pupil' not in [r[1] for r in db.execute('PRAGMA database_list')]:attach(db,user['id'])
    r=hub.person(db,user['id'])
    email_notice=dict(sent='Đã gửi mã xác thực.',failed='Chưa gửi được. Kiểm tra địa chỉ, liên kết hiện tại và thử lại sau 60 giây.',invalid=recovery.bad,linked='Đã xác thực và liên kết email.').get(query.get('email'),'')
    import kit
    theme = 'auto' if r['auto'] else user['theme']
    choices = ''.join(preview(mode, theme == mode) for mode in ('light', 'dark'))
    choices+=f'<button type="submit" class="theme-choice auto5" name="theme" value="auto" aria-pressed="{str(bool(r["auto"])).lower()}">Tự động theo thiết bị</button>'
    feedback = 'Đã lưu giao diện.' if query.get('saved') == 'theme' else ''
    confirm = bool(delete_error) or query.get('confirm') == 'delete'
    body = f"""<main class="wrap settings-main">
    <h1>Cài đặt</h1>
    <h2>Thông tin cá nhân</h2>{hub.panel(hub.identity(r))}<div class="preferences-grid">
        <section class="paper preference-card portrait-card">
            <h2>Ảnh đại diện</h2>
            <div class="portrait-wrap">
                <div class="portrait" id="avatar-large">
                    <span id="avatar-saved">{avatar(user)}</span>
                    <canvas hidden id="avatar-preview" width="{AVATAR_EDGE}" height="{AVATAR_EDGE}"
                        aria-label="Xem trước ảnh đại diện"></canvas>
                </div>
                <div class="portrait-controls">
                    <b class="account-name">{h(user['name'])}</b>
                    <form id="avatar-form" action="/avatar" method="post">
                        {hidden(csrf=user['csrf'])}
                        <input id="choose-avatar" type="file" hidden accept="image/png,image/jpeg,image/webp">
                        <button class="btn" id="pick-avatar" type="button" hidden>{icon('upload')}Chọn ảnh</button>
                        <div id="avatar-actions" hidden>
                            <button class="btn" type="submit" id="save-avatar">Lưu ảnh</button>
                            <button type="button" id="cancel-avatar">Hủy</button>
                        </div>
                        <noscript>Bật JavaScript để chọn và xem trước ảnh trên thiết bị.</noscript>
                    </form>
                </div>
            </div>
            <p class="setting-hint">JPG, PNG hoặc WebP, tối đa 12 MB.<br>Ảnh mới sẽ thay thế ảnh cũ.</p>
            <p role="status" class="setting-status" id="avatar-status"></p>
        </section>
        <section class="paper preference-card appearance-card">
            <div class="appearance-heading"><h2>Giao diện</h2>
                <p class="setting-status" id="theme-status" role="status">{feedback}</p></div>
            <form method="post" action="/settings" id="appearance">
                {hidden(csrf=user['csrf'], op='theme')}{choices}
            </form>
        </section>
    </div>
    {hub.panel('<h2>Chế độ đọc</h2>'+hub.reader(r))}
    <section class="paper panel5" id="style57"><h2>Giao diện và khả năng đọc</h2><p>Chọn mẫu để xem trước. Điều chỉnh cỡ chữ, giãn dòng và chiều rộng trong Chế độ đọc phía trên.</p></section>
    <section class="paper panel5" id="keys57"><h2>Phím tắt</h2></section>
    <h2>Tài khoản và bảo mật</h2>
    {policy.meter(db,user,cfg)}
    <p>Giới hạn riêng cho công cụ · {cfg['tool_kb']} KiB</p>
    <section id="email"  class="paper preference-card"><p role="status">{email_notice}</p>{recovery.panel(db,user)}</section>
    <section class="paper preference-card password-card"  id="password">
        <h2>{icon('lock')}Đổi mật khẩu</h2>
        <p class="setting-hint" id="password-help">Mật khẩu mới cần từ 10 đến 128 ký tự và phải khác mật khẩu hiện tại.</p>
        <form method="post" action="/password#password" id="password-form" aria-describedby="password-help">
            {hidden(csrf=user['csrf'])}
            <div class="password-grid">{password_fields()}</div>
            {alert(password_error)}
            <div class="password-actions">
                <p class="setting-hint">Sau khi đổi, bạn cần đăng nhập lại trên mọi thiết bị.</p>
                <button class="btn save-password">Đổi mật khẩu</button>
            </div>
        </form>
    </section>
    {security.panel(db,user,query)}
    {hub.sessions(db,user)}
    <h2>Dữ liệu cá nhân</h2>{hub.controls()}
    {danger_zone(user, last_admin(db, user), confirm, delete_error)}
    <h2>Trợ giúp</h2>{hub.panel('<a class="btn" href="/?tour=1">Xem lại hướng dẫn</a> '+hub.ui_links())}
    </main>"""
    return document('Cài đặt', header('settings', user, cfg)+body, 'settings', theme)
