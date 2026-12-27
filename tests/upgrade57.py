"""Upgrade a throwaway v5.2 dataset, restore a backup, then test user deletion in the copy."""
from contextlib import closing
from pathlib import Path
import json
import os
import secrets
import subprocess
import sys
import tempfile
import zipfile
from test_web import Client, storage, manage, scalar
from test_study import read_notes, PNG

old = Path(sys.argv[1]).resolve()
lesson = '/?p=theory&b=8'
with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    os.environ['PHYSICSTART_DATA'] = str(work / 'data')
    password = secrets.token_urlsafe(15)
    cookies = subprocess.check_output([sys.executable, '-B', '-c', """
import sys,os,json
sys.path.insert(0,'tests')
from test_web import Client, storage, closing
from test_study import read_notes, PNG
t=Client()
pw=os.environ['EXAMPLE_PASS']
t.login('teacher',pw,True)
with closing(storage.accounts()) as db:
    storage.change_role(db,'teacher','admin')
t.login('teacher',pw)
src=json.loads(t.post('illustration','theory',status=200,png=PNG))['src']
s=Client()
s.login('sample',pw,True)
from test_five import api
api(s,'profile',display='Bạn nhỏ',grade=10)
api(s,'star',source='lesson/10/8/0')
with closing(storage.accounts()) as db,db:
    db.execute("UPDATE people SET email='test@example.org' WHERE uid=2")
s.chat('Sai số là gì?')
s.req('/avatar',dict(csrf=s.csrf,png=PNG))
s.req('/settings',dict(op='theme',theme='dark',csrf=s.csrf),303)
with closing(storage.progress(2)) as db,db:
    db.execute("INSERT INTO log(b,i,seed,token,ok,reply) VALUES(1,0,10,'before',1,'42')")
rev=read_notes(s.req('/?p=theory&b=8'))['revision']
s.req('/notes',dict(op='save',grade=10,num=8,csrf=s.csrf,revision=rev,quote='Chuyển động',start=0,note='Học lại',color='blue'))
from test_kit import call,record
d=record('deck',{})
call(s,op='write',changes=[d,record('card',dict(deck=d['id'],front='A',back='B',due=100,count=1,state=1))])
call(s,'graph','write',changes=[record('graph',dict(curves=[dict(expr='x')],rows=[]))])
call(s,'pad','write',changes=[record('pad',dict(pages=[dict(items=[])],index=0))])
print(json.dumps([s.cookies,s.csrf,t.cookies,t.csrf,src]))
"""], cwd=old,env=dict(os.environ,EXAMPLE_PASS=password,PYTHONPATH=''), text=True)
    c, admin = Client(), Client()
    c.cookies,c.csrf,admin.cookies,admin.csrf,src=json.loads(cookies)
    def identity(db):
        return [tuple(row) for row in db.execute('SELECT id,salt,digest,role,name FROM users ORDER BY id')]
    with closing(storage.connect(work/'data'/'accounts.sqlite3')) as db:
        before=identity(db)
        photo_before=db.execute('SELECT avatar FROM preferences WHERE uid=2').fetchone()[0]
    for _ in range(3):
        with closing(storage.accounts()) as db:
            assert identity(db)==before
    for _ in range(3):
        doc=json.loads(c.req('/export'))
        assert doc['display']=='Bạn nhỏ' and doc['email']=='test@example.org'
        assert any(x['source']=='lesson/10/8/0' for x in doc['margin'])
        assert any(x['color']=='blue' and x['note']=='Học lại' for x in doc['margin'])
        assert any('b=8' in x['url'] for x in doc['visits'])
        assert len(doc['tools'])==4
    for file in ['gmail_setup.py','recovery.py','mailer.py']:
        assert (old/file).read_bytes()==(Path(__file__).resolve().parents[1]/file).read_bytes()
    assert c.req('/settings').count('class="theme-sample"')==2
    assert 'Sai số là gì?' in c.req('/?p=tutor')
    assert read_notes(c.req(lesson))['items'][0]['note']=='Học lại'
    assert admin.req(src,binary=True).startswith(b'\x89PNG')
    assert c.req('/avatar',binary=True)==photo_before and 'data-theme="dark"' in c.req('/settings')
    c.req('/settings',dict(op='theme',theme='dark',csrf=c.csrf),303)
    photo=c.req('/avatar',binary=True)
    backup=work/'before.zip'
    manage.backup(backup)
    assert manage.verify(backup)['format']==57
    manage.restore(backup,work/'restored')
    os.environ['PHYSICSTART_DATA']=str(work/'restored')
    admin.login('teacher',password)
    after=Client()
    after.login('sample',password)
    assert after.req('/avatar',binary=True)==photo
    assert '<html lang="vi" data-theme="dark">' in after.req('/settings')
    assert read_notes(after.req(lesson))['items'][0]['note']=='Học lại'
    assert 'Sai số là gì?' in after.req('/?p=tutor')
    with closing(storage.progress(2)) as db:
        assert db.execute("SELECT reply FROM log WHERE token='before'").fetchone()[0]=='42'
    after.req('/settings',dict(op='delete',confirm='delete',current=password,csrf=after.csrf),303)
    assert c.req(status=303)=='/login'
    assert admin.req(src,binary=True).startswith(b'\x89PNG')
    assert 'Tổng quan' in admin.req('/admin')
    assert not storage.student_path(2).exists()
    manage.backup(work/'after.zip')
    with zipfile.ZipFile(work/'after.zip') as z:
        assert 'student-2.sqlite3' not in z.namelist()
    manage.restore(work/'after.zip',work/'clean')
    os.environ['PHYSICSTART_DATA']=str(work/'clean')
    assert scalar('SELECT count(*) FROM preferences')==0
    assert scalar('SELECT count(*) FROM users')==1
    assert scalar("SELECT name FROM users")=='teacher'
    os.environ['PHYSICSTART_DATA']=str(work/'data')
    assert c.req('/avatar',binary=True)==photo
    print('PASS v5.2 -> v5.7, sessions, credentials, admin, private history, avatars, notes, backup + deletion')
