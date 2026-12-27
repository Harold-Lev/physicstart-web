"""Offline maintenance. Run with the same PHYSICSTART_DATA as the WSGI worker."""
import argparse
import json,hashlib,secrets,time
import os
import re
import shutil
import sqlite3
import tempfile
import zipfile
from pathlib import Path
from contextlib import closing,contextmanager
from storage import data_dir,accounts,change_role,connect

SAFE=re.compile(r'(?:accounts|student-[0-9]+)\.sqlite3')

def database_files():
    return [p for p in data_dir().iterdir() if SAFE.fullmatch(p.name) and p.is_file() and not p.is_symlink()]

def usage():
    return sum(p.stat().st_size for p in data_dir().iterdir()
               if p.is_file() and not p.is_symlink() and p.name.endswith(('.sqlite3','-journal','-wal','-shm')))

@contextmanager
def frozen():
    path=data_dir()/'accounts.sqlite3'
    if not path.is_file():
        raise ValueError('Chưa có accounts.sqlite3. Kiểm tra lại PHYSICSTART_DATA.')
    with closing(connect(path)) as lock:
        lock.execute('BEGIN IMMEDIATE')
        try:
            yield
        finally:
            lock.rollback()

def sanitize(db):
    tables={row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    db.execute('PRAGMA secure_delete=ON')
    for table in ('sessions','devices','presence','challenge','codes','trusted','limits'):
        if table in tables:db.execute('DELETE FROM '+table)
    if 'config' in tables:db.execute("DELETE FROM config WHERE k='secret'")
    db.commit()
    db.execute('VACUUM')

def backup(target):
    from platform57.schema import version
    stamp=int(time.time())
    digests=hashlib.sha256()
    meta=dict(format=57,created=stamp,versions={})
    # Keep the main write lock, read through a second connection. No WAL copies.
    with frozen(), tempfile.TemporaryDirectory() as td, zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
        for path in sorted(database_files()):
            tmp=Path(td)/'copy.db'
            with closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)) as src, closing(connect(tmp)) as dst:
                src.backup(dst)
                if path.name=='accounts.sqlite3':sanitize(dst)
                v=str(version(dst,'main'))
                meta['versions'][v]=meta['versions'].get(v,0)+1
                if dst.execute('PRAGMA quick_check').fetchone()[0]!='ok':
                    raise ValueError('Kiểm tra SQLite không đạt.')
            fingerprint(digests,path.name,tmp)
            z.write(tmp,path.name)
            tmp.unlink()
        z.comment=json.dumps(dict(meta,digest=digests.hexdigest())).encode()
    from storage import put,now
    if hasattr(target,'flush'):target.flush()
    length=target.tell() if hasattr(target,'tell') else Path(target).stat().st_size
    with closing(connect(data_dir()/'accounts.sqlite3')) as record,record:
        if record.execute("SELECT 1 FROM sqlite_master WHERE name='config'").fetchone():
            put(record,'last_backup',json.dumps([now(),length]))

def fingerprint(digest,name,path):
    digest.update(name.encode()+b'\0')
    check=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(262144),b''):check.update(block)
    digest.update(check.digest())

def verify(source):
    with tempfile.TemporaryDirectory() as td:
        return restore(source,Path(td)/'check',True)

def restore(source,folder,check_only=False):
    from platform57.schema import version,STEPS
    sig=hashlib.sha256()
    folder=Path(folder).expanduser()
    folder.mkdir(mode=0o700,parents=True,exist_ok=False)
    try:
        with zipfile.ZipFile(source) as z:
            names=z.namelist()
            meta=json.loads(z.comment) if z.comment else {}
            if not isinstance(meta,dict) or z.comment and (meta.get('format')!=57 or not meta.get('digest')):raise ValueError('Định dạng backup không tương thích.')
            if sum(x.file_size for x in z.infolist())>shutil.disk_usage(folder).free-2097152:raise ValueError('Thiếu chỗ kiểm tra.')
            if not meta:print('Cảnh báo · bản cũ không có dấu kiểm toàn gói. Chỉ dùng bản sao tin cậy.')
            if ('accounts.sqlite3' not in names or len(set(names))!=len(names)
                or any(not SAFE.fullmatch(n) for n in names)):
                raise ValueError('Gói sao lưu không hợp lệ.')
            for name in sorted(names):
                path=folder/name
                with z.open(name) as src, path.open('xb') as dst:
                    shutil.copyfileobj(src,dst)
                fingerprint(sig,name,path)
                with closing(connect(path)) as db:
                    role='main' if name=='accounts.sqlite3' else 'pupil'
                    if db.execute('PRAGMA user_version').fetchone()[0]>4 or version(db,'main')>STEPS[role][-1][0]:
                        raise ValueError('Phiên bản dữ liệu mới hơn mã nguồn.')
                    if db.execute('PRAGMA integrity_check').fetchone()[0]!='ok':
                        raise ValueError('Dữ liệu sao lưu bị lỗi.')
                    table='users' if name=='accounts.sqlite3' else 'log'
                    db.execute(f'SELECT id FROM {table} LIMIT 1')
                    if role=='main':
                        db.execute('SELECT id,name,role,salt,digest FROM users LIMIT 1')
                        db.execute('SELECT k,v FROM config LIMIT 1')
                        if not check_only:
                            sanitize(db)
                            db.execute("INSERT INTO config VALUES('secret',?)",(secrets.token_hex(32),))
                            db.commit()
            if meta and sig.hexdigest()!=meta['digest']:raise ValueError('Dấu kiểm không khớp. Không phục hồi.')
            return meta
    except Exception:
        shutil.rmtree(folder)
        raise

def main():
    os.umask(0o077)
    parser=argparse.ArgumentParser(description='Quản trị PhysicStart')
    sub=parser.add_subparsers(dest='action',required=True)
    for name in ('grant','demote'):
        sub.add_parser(name).add_argument('username')
    sub.add_parser('migrate')
    sub.add_parser('verify').add_argument('file')
    sub.add_parser('backup').add_argument('file')
    r=sub.add_parser('restore')
    r.add_argument('file')
    r.add_argument('new_directory')
    args=parser.parse_args()
    if args.action=='verify':print('Bản sao hợp lệ',verify(args.file))
    elif args.action=='backup':
        path=Path(args.file).expanduser()
        with path.open('xb') as target:
            try:
                backup(target)
            except Exception:
                path.unlink(missing_ok=True)
                raise
        print('Đã sao lưu',path.resolve())
    elif args.action=='restore':
        restore(args.file,args.new_directory)
        print('Đã khôi phục vào thư mục mới. Hãy kiểm tra trước khi chuyển cấu hình.')
    else:
        with closing(accounts()) as db:
            if args.action=='migrate':
                print('Dữ liệu v5 tại',data_dir())
                for key,sql in [('Tài khoản','SELECT count(*) FROM users'),
                                ('Câu hỏi',"SELECT count(*) FROM items WHERE family='question'"),
                                ('Lượt làm','SELECT coalesce(sum(n),0) FROM scores')]:
                    print(key,db.execute(sql).fetchone()[0])
            else:
                change_role(db,args.username.lower(),'admin' if args.action=='grant' else 'student')
                print('Đã cập nhật quyền. Hãy đăng nhập lại.')

if __name__=='__main__':
    try:
        main()
    except (ValueError,OSError,sqlite3.Error,zipfile.BadZipFile) as e:
        raise SystemExit('Dừng thao tác. '+str(e))
