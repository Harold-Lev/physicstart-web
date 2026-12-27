"""Account operations. Called inside the existing session / CSRF checked WSGI transaction."""
import base64
import binascii
import logging
import sqlite3
import struct
import zlib

from access import Problem, authenticate, hash_token, limit_attempts, reset
from richtext import clean_png
from storage import attach, get, put, student_path

AVATAR_EDGE = 160


def set_theme(db, uid, theme):
    from hub import option
    option(db,uid,auto=int(theme=='auto'))
    if theme=='auto':return
    if theme not in ('light', 'dark'):
        raise Problem('Hãy chọn giao diện sáng hoặc tối.')
    db.execute("""INSERT INTO preferences(uid,theme) VALUES(?,?)
                  ON CONFLICT(uid) DO UPDATE SET theme=excluded.theme""", (uid, theme))


def avatar(db, uid, fields):
    if fields is None:
        row = db.execute('SELECT avatar FROM preferences WHERE uid=?', (uid,)).fetchone()
        if not row or row[0] is None:
            raise Problem('Tài khoản chưa có ảnh đại diện.', 404)
        return 200, row[0], 'image/png'
    if not limit_attempts(db, 'avatar:'+str(uid), 20):
        db.commit()
        raise Problem('Bạn đã đổi ảnh nhiều lần. Hãy thử lại sau 5 phút.', 429)
    try:
        raw = base64.b64decode(fields.get('png', ''), validate=True)
        if len(raw) > 128*1024:
            raise ValueError()
        w, h = struct.unpack_from('>II', raw, 16)
        if not 0 < w == h <= AVATAR_EDGE:
            raise ValueError()
        data = clean_png(raw)
    except (ValueError, binascii.Error, struct.error, zlib.error):
        db.commit()  # Count malformed upload attempts too.
        raise Problem('Ảnh không hợp lệ. Hãy chọn lại ảnh JPG, PNG hoặc WebP.') from None
    # One bounded, metadata-free frame per account. Never keep the source or its name.
    db.execute('PRAGMA main.secure_delete=ON')
    db.execute("""INSERT INTO preferences(uid,avatar) VALUES(?,?)
                  ON CONFLICT(uid) DO UPDATE SET avatar=excluded.avatar""", (uid, data))
    return {'saved': True}


def verify_password(db, user, current):
    if not limit_attempts(db, 'pw:'+str(user['id']), 10):
        db.commit()
        raise Problem('Bạn đã thử nhiều lần. Hãy đợi 5 phút rồi thử lại.', 429)
    try:
        authenticate(db, '/login', {'name': user['name'], 'password': current})
    except ValueError:
        db.commit()
        raise Problem('Mật khẩu hiện tại chưa đúng.') from None


def change_password(db, user, fields):
    old, new, again = (fields.get(k, '') for k in ('old', 'password', 'again'))
    if not old or not new or not again:
        raise Problem('Hãy điền đủ cả ba ô mật khẩu.')
    if new != again:
        raise Problem('Hai lần nhập mật khẩu mới chưa khớp.')
    if new == old:
        raise Problem('Mật khẩu mới phải khác mật khẩu hiện tại.')
    if not 10 <= len(new) <= 128 or not new.strip():
        raise Problem('Mật khẩu mới cần từ 10 đến 128 ký tự và không thể chỉ gồm dấu cách.')
    verify_password(db, user, old)
    reset(db, user['id'], new, 0)


def last_admin(db, user):
    return user['role'] == 'admin' and not db.execute(
        "SELECT 1 FROM users WHERE role='admin' AND locked=0 AND id!=? LIMIT 1",
        (user['id'],)).fetchone()


def erase_account(db, user, fields):
    """Erase the signed-in user only. All personal rows commit together, including pupil.*."""
    if fields.get('confirm') != 'delete':
        raise Problem('Hãy xác nhận trước khi xóa tài khoản.')
    if last_admin(db, user):
        raise Problem('Hãy cấp quyền cho một quản trị viên khác đang hoạt động trước khi xóa tài khoản.', 409)
    uid, name = user['id'], user['name']
    verify_password(db, user, fields.get('current', ''))
    path = student_path(uid)
    if path.is_symlink():
        raise Problem('Không thể kiểm tra tệp dữ liệu cá nhân. Hãy liên hệ quản trị viên.', 409)
    private = path.is_file()
    if private:
        attach(db, uid)
    db.execute('PRAGMA secure_delete=ON')
    if private:
        # Remove only this learner's contribution to the exercise counters.
        for b, i, total, correct in db.execute(
                "SELECT b,i,count(*),coalesce(sum(ok),0) FROM pupil.log GROUP BY b,i"):
            db.execute("""UPDATE scores SET n=max(0,n-?),correct=max(0,correct-?)
                          WHERE b=? AND i=?""", (total, correct, b, i))
            db.execute('DELETE FROM scores WHERE b=? AND i=? AND n=0', (b, i))
        for table in ('docs','receipts','log', 'chat', 'conversation', 'margin','track','queries','visits','threads','folders','toolbox'):
            if db.execute("SELECT 1 FROM pupil.sqlite_master WHERE type='table' AND name=?", (table,)).fetchone():
                db.execute('DELETE FROM pupil.'+table)
    db.execute("DELETE FROM figlinks WHERE owner LIKE ?",(f'autosave:{uid}:%',))
    for table in ('people','study','codes','tickets','drafts'):
        db.execute('DELETE FROM '+table+' WHERE uid=?',(uid,))
    db.execute('DELETE FROM daily WHERE uid=?', (uid,))
    db.execute('DELETE FROM chat_rate WHERE uid=?', (uid,))
    db.execute('DELETE FROM sessions WHERE user_id=?', (uid,))
    db.execute('DELETE FROM preferences WHERE uid=?', (uid,))
    keys = ['name:'+name,'feedback:'+str(uid),'mail:uid:'+str(uid)] + [prefix+str(uid) for prefix in ('pw:', 'avatar:', 'backup:', 'image:')]
    db.executemany('DELETE FROM limits WHERE bucket=?', [(hash_token(key),) for key in keys])
    db.execute("UPDATE audit SET actor='Tài khoản đã xóa' WHERE actor=?", (name,))
    db.execute("UPDATE audit SET object='Tài khoản đã xóa' WHERE object=?", (name,))
    put(db, 'last_deleted_uid', max(uid, int(get(db, 'last_deleted_uid', 0))))
    db.execute('DELETE FROM users WHERE id=?', (uid,))  # Also guarded by last_admin_DELETE.
    db.commit()
    if private:
        # An interrupted cleanup can only leave an empty database. Never unlink live data
        # before the transaction commits. Serialize removal with backup and registration.
        try:
            db.execute('DETACH DATABASE pupil')
            db.execute('BEGIN IMMEDIATE')
            if not db.execute('SELECT 1 FROM users WHERE id=?', (uid,)).fetchone():
                path.unlink(missing_ok=True)
        except (OSError, sqlite3.Error):
            logging.exception('Could not remove an empty pupil database after account deletion')
