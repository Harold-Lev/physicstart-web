"""SQLite v4. One system connection, one private ATTACH per learner request.
Use SQLite's default rollback journal so progress and counters commit together.
"""
import datetime as dt
import json
import os
import secrets
import sqlite3
import time
from contextlib import closing
from pathlib import Path

EXERCISES_PAUSED = True
TZ = dt.timezone(dt.timedelta(hours=7))
FEATURES = {'theory':'Lý thuyết', 'find':'Tìm kiếm', 'roadmap':'Lộ trình học', 'practice':'Luyện tập',
            'lab':'Phòng thí nghiệm', 'tutor':'Gia sư Newton'}
SOLVERS = {'measure':'Xử lý dãy số đo và sai số dụng cụ',
           'errors':'Độ lệch, khoảng đo và truyền sai số',
           'motion':'Tốc độ, quãng đường và thời gian'}
LIMITS = {'rpm':('Tin mỗi phút',10,1,60), 'history':('Số tin mỗi lượt (số chẵn, hiển thị tối đa 80)',100,2,400),
          'length':('Ký tự mỗi tin',600,60,2000), 'audit':('Số dòng nhật ký',500,20,5000),
          'unknown':('Số câu cần bổ sung',100,10,1000), 'warning':('Cảnh báo dung lượng (%)',80,1,100)}
TOOLS={'calc':'Máy tính khoa học','units':'Chuyển đổi đơn vị','graph':'Vẽ đồ thị','pad':'Giấy nháp điện tử','flash':'Flashcard'}
LIMITS['tool_kb']=('KiB công cụ mỗi tài khoản',2048,64,16384)
DEFAULTS = dict({k:1 for k in [*FEATURES,*SOLVERS,*TOOLS]}, maintenance=0, **{k:v[1] for k,v in LIMITS.items()})
SCHEMA = """
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,name TEXT UNIQUE NOT NULL,salt BLOB,digest BLOB);
CREATE TABLE IF NOT EXISTS sessions(hash TEXT PRIMARY KEY,user_id INTEGER NOT NULL,csrf TEXT,expires INTEGER);
CREATE INDEX IF NOT EXISTS sessions_uid ON sessions(user_id);
CREATE INDEX IF NOT EXISTS sessions_exp ON sessions(expires);
CREATE TABLE IF NOT EXISTS limits(bucket TEXT PRIMARY KEY,attempts INTEGER,expires INTEGER);
CREATE INDEX IF NOT EXISTS limits_exp ON limits(expires);
CREATE TABLE IF NOT EXISTS config(k TEXT PRIMARY KEY,v TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS items(
 id INTEGER PRIMARY KEY, family TEXT NOT NULL, b INTEGER NOT NULL, i INTEGER NOT NULL,
 state TEXT NOT NULL, live TEXT, draft TEXT, rev INTEGER NOT NULL DEFAULT 0,
 modified INTEGER NOT NULL DEFAULT 1, UNIQUE(family,b,i));
CREATE INDEX IF NOT EXISTS published ON items(state,family);
CREATE TABLE IF NOT EXISTS versions(
 b INTEGER, i INTEGER, rev INTEGER, body TEXT NOT NULL, PRIMARY KEY(b,i,rev));
CREATE TABLE IF NOT EXISTS daily(
 day TEXT,uid INTEGER, attempts INTEGER DEFAULT 0,messages INTEGER DEFAULT 0,PRIMARY KEY(day,uid));
CREATE TABLE IF NOT EXISTS scores(
 b INTEGER,i INTEGER,n INTEGER,correct INTEGER,PRIMARY KEY(b,i));
CREATE TABLE IF NOT EXISTS topics(topic TEXT PRIMARY KEY,n INTEGER);
CREATE TABLE IF NOT EXISTS unknowns(
 id INTEGER PRIMARY KEY,phrase TEXT UNIQUE,n INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS audit(
 id INTEGER PRIMARY KEY,stamp INTEGER,actor TEXT,event TEXT,object TEXT);
CREATE TABLE IF NOT EXISTS chat_rate(uid INTEGER, stamp REAL);
CREATE INDEX IF NOT EXISTS rate_uid ON chat_rate(uid,stamp);
CREATE INDEX IF NOT EXISTS rate_time ON chat_rate(stamp);
CREATE TABLE IF NOT EXISTS imports(digest TEXT PRIMARY KEY);
"""
PRIVATE = """
CREATE TABLE IF NOT EXISTS log(id INTEGER PRIMARY KEY,b INTEGER,i INTEGER,seed INTEGER,
 token TEXT UNIQUE,ok INTEGER,reply TEXT);
CREATE INDEX IF NOT EXISTS by_question ON log(b,i,id);
CREATE TABLE IF NOT EXISTS chat(q TEXT,a TEXT);
CREATE TABLE IF NOT EXISTS conversation(id INTEGER PRIMARY KEY CHECK(id=1),thread INTEGER,context TEXT);
INSERT OR IGNORE INTO conversation VALUES(1,1,'{}');
"""

def data_dir():
    path = Path(os.environ.get('PHYSICSTART_DATA',Path.home()/'physicstart-data')).expanduser().resolve()
    path.mkdir(mode=0o700,parents=True,exist_ok=True)
    return path

def student_path(uid):
    return data_dir()/f'student-{int(uid)}.sqlite3'

def now():
    return int(time.time())

def today():
    return dt.datetime.now(TZ).date()

def connect(path):
    db = sqlite3.connect(path,timeout=8)
    db.row_factory=sqlite3.Row
    db.execute("PRAGMA trusted_schema=OFF")
    return db

def columns(db,table,specs):
    names={r['name'] for r in db.execute(f'PRAGMA table_info({table})')}
    for key,spec in specs.items():
        if key not in names:
            db.execute(f'ALTER TABLE {table} ADD COLUMN {key} {spec}')

def progress(uid):
    db=connect(student_path(uid))
    try:
        if db.execute('PRAGMA user_version').fetchone()[0]<4:
            with db:
                db.executescript('BEGIN IMMEDIATE;'+PRIVATE)
                columns(db,'log',{'rev':'INTEGER NOT NULL DEFAULT 1','stamp':'INTEGER'})
                columns(db,'chat',{'thread':'INTEGER NOT NULL DEFAULT 1'})
                db.execute('PRAGMA user_version=4')
        return db
    except Exception:
        db.close()
        raise

def attach(db,uid):
    if not student_path(uid).exists():
        progress(uid).close()
    db.execute('ATTACH DATABASE ? AS pupil',(str(student_path(uid)),))
    if db.execute('PRAGMA pupil.user_version').fetchone()[0]!=4:
        db.execute('DETACH DATABASE pupil')
        progress(uid).close()
        db.execute('ATTACH DATABASE ? AS pupil',(str(student_path(uid)),))
    import upgrade
    if not db.execute("SELECT 1 FROM pupil.sqlite_master WHERE name='toolbox'").fetchone():
        upgrade.pupil(db)
        upgrade.private_index(db)
        upgrade.tools(db)
    from platform57.schema import ensure
    ensure(db,"pupil")

def get(db,key,default=None):
    row=db.execute("SELECT v FROM config WHERE k=?",(key,)).fetchone()
    return row[0] if row else default

def put(db,key,value):
    db.execute("INSERT OR REPLACE INTO config VALUES(?,?)",(key,str(value)))

def settings(db):
    return {**DEFAULTS,**json.loads(get(db,'options','{}'))}

def trim(db,table,limit):
    if table not in ('audit','unknowns','chat'):
        raise ValueError()
    db.execute(f'''DELETE FROM {table} WHERE rowid IN (SELECT rowid FROM {table}
               ORDER BY rowid DESC LIMIT 128 OFFSET ?)''',(limit,))

def audit(db,actor,event,obj=''):
    db.execute('INSERT INTO audit(stamp,actor,event,object) VALUES(?,?,?,?)',
               (now(),actor,event,str(obj)[:150]))
    trim(db,'audit',settings(db)['audit'])

def add_score(db,b,i,n,ok):
    db.execute('''INSERT INTO scores VALUES(?,?,?,?) ON CONFLICT(b,i) DO UPDATE
                  SET n=n+excluded.n,correct=correct+excluded.correct''',(b,i,n,ok))

def activity(db,uid,attempts=0,messages=0):
    day=today().isoformat()
    if attempts or messages:
        db.execute('''INSERT INTO daily VALUES(?,?,?,?) ON CONFLICT(day,uid) DO UPDATE
          SET attempts=attempts+excluded.attempts,messages=messages+excluded.messages''',
                   (day,uid,attempts,messages))
    elif not db.execute('SELECT 1 FROM daily WHERE day=? AND uid=?',(day,uid)).fetchone():
        db.execute('INSERT OR IGNORE INTO daily(day,uid) VALUES(?,?)',(day,uid))

def migrate(db):
    """One transaction for central backfill. Child changes are additive and repeatable."""
    from catalog import bootstrap
    with db:
        db.executescript('BEGIN IMMEDIATE;'+SCHEMA)
        if get(db,'schema')=='4':
            return
        columns(db,'users',{'role':"TEXT NOT NULL DEFAULT 'student'",'locked':'INTEGER NOT NULL DEFAULT 0',
                            'force_change':'INTEGER NOT NULL DEFAULT 0'})
        for action,condition in [('DELETE','1'),('UPDATE',"(NEW.role!='admin' OR NEW.locked!=0)")]:
            db.execute(f"""CREATE TRIGGER IF NOT EXISTS last_admin_{action}
                BEFORE {action} ON users WHEN OLD.role='admin' AND OLD.locked=0 AND {condition}
                AND NOT EXISTS(SELECT 1 FROM users WHERE role='admin' AND locked=0 AND id!=OLD.id)
                BEGIN SELECT RAISE(ABORT,'last_admin'); END""")
        put(db,'instance',secrets.token_hex(16))
        put(db,'secret',secrets.token_hex(32))
        put(db,'generation',1)
        bootstrap(db)
        old=0
        for uid, in db.execute('SELECT id FROM users'):
            if not student_path(uid).exists():
                continue
            with closing(progress(uid)) as p:
                for b,i,n,ok in p.execute('SELECT b,i,count(*),sum(ok) FROM log GROUP BY b,i'):
                    add_score(db,b,i,n,ok)
                old+=p.execute('SELECT count(*) FROM chat').fetchone()[0]
        put(db,'previous_chats',old)
        put(db,'schema',4)
        db.execute('PRAGMA user_version=4')

def archive_exercises(db):
    # One-time reversible reset. Keep old IDs, revisions and private progress.
    if get(db,'exercise_reset_41'):
        return
    with db:
        db.execute('BEGIN IMMEDIATE')
        if get(db,'exercise_reset_41'):
            return
        count=db.execute("""UPDATE items SET state='deleted',modified=modified+1
                            WHERE family='question' AND state!='deleted'""").rowcount
        db.execute("DELETE FROM imports")
        db.execute("UPDATE config SET v=CAST(v AS INTEGER)+1 WHERE k='generation'")
        put(db,'exercise_reset_41',1)
        audit(db,'Hệ thống','Chuyển bài tập cũ vào thùng rác',str(count))

def accounts():
    db=connect(data_dir()/'accounts.sqlite3')
    try:
        version=db.execute('PRAGMA user_version').fetchone()[0]
        if version>4:
            raise RuntimeError("Phiên bản dữ liệu mới hơn mã nguồn")
        if version<4:
            migrate(db)
        archive_exercises(db)
        from richtext import ensure_schema
        ensure_schema(db)
        # v4.7 is additive. Old accounts default to light with the planet icon.
        if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='preferences'").fetchone():
            db.execute("""CREATE TABLE IF NOT EXISTS preferences(
                uid INTEGER PRIMARY KEY, theme TEXT NOT NULL DEFAULT 'light'
                CHECK(theme IN ('light','dark')), avatar BLOB)""")
        import upgrade
        upgrade.system(db)
        upgrade.performance(db)
        from platform57.schema import ensure
        ensure(db,"main")
        from lab62 import ensure as init_lab
        init_lab(db)
        return db
    except Exception:
        db.close()
        raise

def change_role(db,name,role):
    if role not in ('admin','student'):
        raise ValueError('Vai trò không hợp lệ.')
    with db:
        db.execute('BEGIN IMMEDIATE')
        row=db.execute('SELECT id,locked FROM users WHERE name=?',(name,)).fetchone()
        if not row or row['locked']:
            raise ValueError('Tài khoản chưa đăng ký hoặc đang bị khóa.')
        try:
            db.execute('UPDATE users SET role=? WHERE id=?',(role,row['id']))
        except sqlite3.IntegrityError:
            raise ValueError('Không thể hạ quyền quản trị viên cuối cùng.') from None
        db.execute('DELETE FROM sessions WHERE user_id=?',(row['id'],))
        audit(db,'Bash','Cấp quyền quản trị' if role=='admin' else 'Chuyển thành học sinh',name)
