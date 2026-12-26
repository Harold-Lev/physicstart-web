"""Offline maintenance. Run with the same PHYSICSTART_DATA as the WSGI worker."""
import argparse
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

def backup(target):
    # Keep the main write lock, read through a second connection. No WAL copies.
    with frozen(), tempfile.TemporaryDirectory() as td, zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
        for path in database_files():
            tmp=Path(td)/'copy.db'
            with closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)) as src, closing(connect(tmp)) as dst:
                src.backup(dst)
                if dst.execute('PRAGMA quick_check').fetchone()[0]!='ok':
                    raise ValueError('Kiểm tra SQLite không đạt.')
            z.write(tmp,path.name)
            tmp.unlink()
    import json
    from storage import put,now
    if hasattr(target,'flush'):target.flush()
    length=target.tell() if hasattr(target,'tell') else Path(target).stat().st_size
    with closing(connect(data_dir()/'accounts.sqlite3')) as record,record:
        if record.execute("SELECT 1 FROM sqlite_master WHERE name='config'").fetchone():
            put(record,'last_backup',json.dumps([now(),length]))

def restore(source,folder):
    folder=Path(folder).expanduser()
    folder.mkdir(mode=0o700,parents=True,exist_ok=False)
    try:
        with zipfile.ZipFile(source) as z:
            names=z.namelist()
            if ('accounts.sqlite3' not in names or len(set(names))!=len(names)
                or any(not SAFE.fullmatch(n) for n in names)):
                raise ValueError('Gói sao lưu không hợp lệ.')
            for name in names:
                path=folder/name
                with z.open(name) as src, path.open('xb') as dst:
                    shutil.copyfileobj(src,dst)
                with closing(connect(path)) as db:
                    if db.execute('PRAGMA quick_check').fetchone()[0]!='ok':
                        raise ValueError('Dữ liệu sao lưu bị lỗi.')
                    table='users' if name=='accounts.sqlite3' else 'log'
                    db.execute(f'SELECT id FROM {table} LIMIT 1')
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
    sub.add_parser('backup').add_argument('file')
    r=sub.add_parser('restore')
    r.add_argument('file')
    r.add_argument('new_directory')
    args=parser.parse_args()
    if args.action=='backup':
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
