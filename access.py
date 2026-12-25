"""Authentication helpers shared by the WSGI entry and account controls."""
import secrets
import hashlib
import hmac
import sqlite3
import re
import time
from dataclasses import dataclass

class Problem(Exception):
    def __init__(self,message,status=400):
        super().__init__(message)
        self.status=status

@dataclass
class Download:
    name:str
    mime:str
    data:object

def credentials(password,salt):
    return hashlib.pbkdf2_hmac('sha256',password.encode(),salt,600_000)

def new_password(text):
    if not 10<=len(text)<=128 or not text.strip():
        raise ValueError('Chọn mật khẩu từ 10 đến 128 ký tự.')
    salt=secrets.token_bytes(16)
    return salt,credentials(text,salt)

def reset(db,uid,text,force=1):
    salt,digest=new_password(text)
    db.execute('UPDATE users SET salt=?,digest=?,force_change=? WHERE id=?',(salt,digest,force,uid))
    db.execute('DELETE FROM sessions WHERE user_id=?',(uid,))

def hash_token(token):
    return hashlib.sha256(token.encode()).hexdigest()

def limit_attempts(db,key,max_count=50):
    now=int(time.time())
    bucket=hash_token(key)
    db.execute("DELETE FROM limits WHERE bucket IN (SELECT bucket FROM limits WHERE expires<=? LIMIT 64)",(now,))
    db.execute("""INSERT INTO limits VALUES(?,1,?) ON CONFLICT(bucket) DO UPDATE SET
              attempts=CASE WHEN expires<=? THEN 1 ELSE attempts+1 END,
              expires=CASE WHEN expires<=? THEN excluded.expires ELSE expires END""",
               (bucket,now+300,now,now))
    return db.execute("SELECT attempts FROM limits WHERE bucket=?", (bucket,)).fetchone()[0]<=max_count

def authenticate(db,path,fields):
    name=fields.get('name','').strip().lower()
    password=fields.get('password','')
    if not re.fullmatch(r'[a-z0-9_]{3,32}',name) or not 1<=len(password)<=128:
        raise ValueError('Kiểm tra tên đăng nhập và mật khẩu.')
    if path=='/register':
        from storage import get, student_path
        salt,digest=new_password(password)
        # A deleted user may have been the highest INTEGER PRIMARY KEY.
        # Keep both old per-user filenames and stale admin links out of circulation.
        last=db.execute("SELECT coalesce(max(id),0) FROM users").fetchone()[0]
        uid=max(last,int(get(db,'last_deleted_uid',0)))+1
        while student_path(uid).exists():
            uid+=1
        try:
            return db.execute('INSERT INTO users(id,name,salt,digest) VALUES(?,?,?,?)',(uid,name,salt,digest)).lastrowid
        except sqlite3.IntegrityError:
            raise ValueError('Tên đăng nhập này đã được dùng.') from None
    row=db.execute('SELECT id,salt,digest,locked FROM users WHERE name=?',(name,)).fetchone()
    digest=credentials(password,row['salt'] if row else bytes(16))
    if row and hmac.compare_digest(row['digest'],digest) and not row['locked']:
        return row['id']
    raise ValueError('Tên đăng nhập hoặc mật khẩu chưa đúng, hoặc tài khoản đã bị khóa.')

def quiz_token(key,uid,b,i,seed,rev):
    msg=f'{uid}:{b}:{i}:{seed}:{rev}'.encode()
    return hmac.new(key.encode(),msg,'sha256').hexdigest()[:32]
