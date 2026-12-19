"""WSGI entry point for the hosted PhysicStart app (Python 3.10+)."""
import hashlib
import hmac
import re
import secrets
import sqlite3
import time
from contextlib import closing
from html import escape
from http.cookies import SimpleCookie, CookieError
from urllib.parse import parse_qs
from pathlib import Path

from drawings import brand, document
from lessons import check_i, lesson_id, render, respond
from storage import accounts, progress
from variants import issue, grade

WEEK = 7 * 86400


def cookie(name, token, seconds):
    return ("Set-Cookie", f"{name}={token}; Path=/; Max-Age={seconds}; Secure; HttpOnly; SameSite=Lax")


def hash_token(token):
    return hashlib.sha256(token.encode()).hexdigest()


# The server exposes these two static files, never the surrounding directory.
ASSETS = {"/theme.css": "text/css; charset=utf-8", "/ink.woff": "font/woff"}


def form_page(path, csrf, message=""):
    signup = path == "/register"
    title = "Đăng ký" if signup else "Đăng nhập"
    other = ('Đã có tài khoản? <a href="/login">Đăng nhập</a>' if signup else
             'Chưa có tài khoản? <a href="/register">Đăng ký tại đây</a>')
    password_mode = "new-password" if signup else "current-password"
    note = ('<p class="directions">Dùng 3–32 chữ cái không dấu, chữ số hoặc dấu gạch dưới '
            'cho tên đăng nhập. Mật khẩu cần ít nhất 10 ký tự.</p>' if signup else "")
    alert = f'<p class="error" role="alert">{escape(message)}</p>' if message else ""
    subtitle = "Tạo tài khoản học sinh" if signup else "Vật lí 10"
    minimum = ' minlength="10"' if signup else ''
    return document(title, f"""
    <main class="auth"><section class="paper signin">
        {brand()}
        <h1>PhysicStart</h1>
        <p class="subtitle">{subtitle}</p>
        {note}{alert}
        <form action="{path}" method="post">
            <input type="hidden" name="csrf" value="{escape(csrf, quote=True)}">
            <label>Tên đăng nhập<input name="name" required maxlength="32"
                autocapitalize="none" spellcheck="false" autocomplete="username"></label>
            <label>Mật khẩu<input name="password" required type="password"
                maxlength="128"{minimum} autocomplete="{password_mode}"></label>
            <button class="btn red">{title}</button>
        </form>
        <p class="switch">{other}</p>
    </section></main>""", "account")


def error_page(message):
    return document("Thông báo", f"""
        <main class="auth"><section class="paper signin">
        {brand()}<h1>PhysicStart</h1><p role="alert">{escape(message)}</p>
        <a class="btn" href="/">Về trang chính</a></section></main>""", "account")


def credentials(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)


def limit_attempts(db, ip):
    now = int(time.time())
    key = hash_token(ip)
    with db:
        db.execute("DELETE FROM limits WHERE expires<=?", (now,))
        db.execute("""INSERT INTO limits VALUES(?,1,?) ON CONFLICT(bucket)
                      DO UPDATE SET attempts=attempts+1""", (key, now+300))
        return db.execute("SELECT attempts FROM limits WHERE bucket=?", (key,)).fetchone()[0] <= 100


def authenticate(db, path, fields):
    name = fields.get("name", "").strip().lower()
    password = fields.get("password", "")
    if not re.fullmatch(r"[a-z0-9_]{3,32}", name) or not 1 <= len(password) <= 128:
        raise ValueError("Kiểm tra tên đăng nhập và mật khẩu.")
    if path == "/register":
        if len(password) < 10:
            raise ValueError("Chọn mật khẩu dài ít nhất 10 ký tự.")
        salt = secrets.token_bytes(16)
        digest = credentials(password, salt)
        try:
            with db:
                return db.execute("INSERT INTO users(name,salt,digest) VALUES(?,?,?)",
                                  (name, salt, digest)).lastrowid
        except sqlite3.IntegrityError:
            raise ValueError("Tên đăng nhập này đã được dùng.") from None
    row = db.execute("SELECT id,salt,digest FROM users WHERE name=?", (name,)).fetchone()
    digest = credentials(password, row[1] if row else bytes(16))
    if row and hmac.compare_digest(digest, row[2]):
        return row[0]
    raise ValueError("Tên đăng nhập hoặc mật khẩu chưa đúng.")


def submit(db, fields):
    b = lesson_id(fields)
    if fields["p"] == "chat":
        ask = fields["ask"].strip()[:600]
        if not ask:
            raise ValueError()
        db.execute("INSERT INTO chat VALUES(?,?)", (ask, respond(b, ask)))
        return f"/?p=tutor&b={b}"
    if fields["p"] != "grade":
        raise ValueError()
    i = check_i(fields, b)
    seed = int(fields["seed"])
    token = fields["token"]
    answer = fields["answer"].strip()[:160]
    if not 0 <= seed < 2**52 or not answer or not re.fullmatch("[a-f0-9]{32}", token):
        raise ValueError()
    question = issue(b, i, seed)
    if question["options"]:
        index = int(answer)
        if index not in range(len(question["options"])):
            raise ValueError()
        answer = question["options"][index]
    db.execute("INSERT OR IGNORE INTO log(b,i,seed,token,ok,reply) VALUES(?,?,?,?,?,?)",
               (b, i, seed, token, grade(question, answer), answer))
    result = db.execute("SELECT id FROM log WHERE token=?", (token,)).fetchone()[0]
    return f"/?p=result&id={result}"


def application(environ, start_response):
    headers = [("Content-Type","text/html; charset=utf-8"), ("Cache-Control","no-store"),
               ("X-Content-Type-Options","nosniff"), ("X-Frame-Options","DENY"),
               ("Referrer-Policy","same-origin")]
    def send(status, body=""):
        if status[0] in "45" and not body.startswith("<!doctype"):
            body = error_page(body)
        data = body.encode()
        start_response(status, headers + [("Content-Length", str(len(data)))])
        return [data]
    def redirect(location):
        headers.append(("Location", location))
        return send("303 See Other")
    method = environ["REQUEST_METHOD"]
    path = environ.get("PATH_INFO","/")
    if path in ASSETS and method in {"GET", "HEAD"}:
        try:
            data = Path(__file__).with_name(path[1:]).read_bytes()
        except FileNotFoundError:
            return send("404 Not Found", "Thiếu tệp giao diện.")
        start_response("200 OK", [("Content-Type", ASSETS[path]),
                                   ("X-Content-Type-Options", "nosniff"),
                                   ("Cache-Control", "public, max-age=86400"),
                                   ("Content-Length", str(len(data)))])
        return [data] if method == "GET" else []
    if path not in {"/", "/login", "/logout", "/register"}:
        return send("404 Not Found","Không tìm thấy trang.")
    if method not in {"GET", "POST"} or (path == "/logout" and method != "POST"):
        return send("405 Method Not Allowed","Phương thức không phù hợp.")
    try:
        jar = SimpleCookie()
        jar.load(environ.get("HTTP_COOKIE",""))
        def value(key):
            return jar[key].value if key in jar else ""
        auth_form = path in {"/login","/register"}
        token_hash = hash_token(value("ps_session"))
        with closing(accounts()) as system:
            session = system.execute("""SELECT users.id,users.name,sessions.csrf
                        FROM sessions JOIN users ON users.id=sessions.user_id
                        WHERE hash=? AND expires>?""",(token_hash, int(time.time()))).fetchone()
            if method == "GET" and auth_form:
                if session:
                    return redirect("/")
                preauth = value("ps_form")
                if not re.fullmatch("[0-9a-f]{48}", preauth):
                    preauth = secrets.token_hex(24)
                    headers.append(cookie("ps_form", preauth, 3600))
                return send("200 OK", form_page(path, preauth))
            if not auth_form and not session:
                return redirect("/login")
            if method == "GET":
                query = parse_qs(environ.get("QUERY_STRING",""), max_num_fields=20)
                with closing(progress(session[0])) as db:
                    html = render(db, {k:v[-1] for k,v in query.items()}, session[1], session[2])
                return send("200 OK", html)
            size = int(environ.get("CONTENT_LENGTH") or 0)
            if not 0 < size <= 8192:
                return send("400 Bad Request","Biểu mẫu không hợp lệ.")
            raw = environ["wsgi.input"].read(size).decode()
            fields = {k:v[-1] for k,v in parse_qs(raw,max_num_fields=20).items()}
            expected = value("ps_form") if auth_form else session[2]
            submitted = fields.get("csrf","")
            if not expected or not submitted.isascii() or not hmac.compare_digest(expected.encode(),submitted.encode()):
                return send("403 Forbidden",'Phiên đã hết hạn. Hãy mở lại trang để tiếp tục.')
            if auth_form:
                if not limit_attempts(system, environ.get("REMOTE_ADDR","")):
                    return send("429 Too Many Requests","Vui lòng thử lại sau 5 phút.")
                try:
                    uid = authenticate(system, path, fields)
                except ValueError as exc:
                    return send("400 Bad Request",form_page(path,expected,str(exc)))
                session_token = secrets.token_hex(32)
                with system:
                    system.execute("DELETE FROM sessions WHERE expires<=? OR hash=?", (int(time.time()), token_hash))
                    system.execute("INSERT INTO sessions VALUES(?,?,?,?)",
                              (hash_token(session_token),uid,secrets.token_hex(24),int(time.time())+WEEK))
                headers.extend([cookie("ps_session",session_token,WEEK),cookie("ps_form","",0)])
                return redirect("/")
            if path == "/logout":
                with system:
                    system.execute("DELETE FROM sessions WHERE hash=?", (token_hash,))
                headers.append(cookie("ps_session","",0))
                return redirect("/login")
            with closing(progress(session[0])) as db, db:
                target = submit(db,fields)
            return redirect(target)
    except (ValueError, KeyError, OverflowError, CookieError):
        return send("400 Bad Request", 'Dữ liệu không hợp lệ. Hãy kiểm tra lại thông tin vừa nhập.')
