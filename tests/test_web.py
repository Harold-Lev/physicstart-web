"""Integration tests. No network, no real accounts. python -B tests/test_web.py"""
import csv
import http.cookies
import io
import json
import os
import re
import secrets
import sqlite3
import subprocess
import sys
import tempfile
import unittest
import zipfile
from contextlib import closing
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode,urlsplit
from wsgiref.util import setup_testing_defaults

# These tests must never read a deployment's real Gmail configuration.
os.environ['PHYSICSTART_MAIL']=str(Path(__file__).parent/'disabled-mail-for-tests')
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import admin, catalog, csvbank, newton, physics, storage, webapp, manage
from access import new_password
from content import BANK,HINTS,question_code
from variants import issue,grade

class Forms(HTMLParser):
    def __init__(self,doc):
        super().__init__()
        self.forms=[]
        self.feed(doc)
    def handle_starttag(self,tag,attrs):
        fields=dict(attrs)
        if tag=='form':
            self.forms.append({})
        if tag=='input' and fields.get('type')=='hidden':
            self.forms[-1][fields['name']]=fields.get('value','')
    def get(self,kind):
        return next(f for f in self.forms if f.get('p')==kind)

class Client:
    def __init__(self):
        self.cookies={}
        self.csrf=''
    def req(self,url='/',data=None,status=200,binary=False):
        env={}
        setup_testing_defaults(env)
        parsed=urlsplit(url)
        body=urlencode(data or {}).encode()
        env.update(PATH_INFO=parsed.path,QUERY_STRING=parsed.query,REQUEST_METHOD='POST' if data is not None else 'GET',
            CONTENT_LENGTH=str(len(body)),HTTP_COOKIE='; '.join(f'{k}={v}' for k,v in self.cookies.items()))
        env['wsgi.input']=io.BytesIO(body)
        env['wsgi.url_scheme']='https'
        meta=[]
        stream=webapp.application(env,lambda s,h:meta.extend([int(s.split()[0]),h]))
        try:
            result=b''.join(stream)
        finally:
            if hasattr(stream,'close'):stream.close()
        code,headers=meta
        for k,v in headers:
            if k=='Set-Cookie':
                for key,val in http.cookies.SimpleCookie(v).items():
                    self.cookies[key]=val.value
                assert all(x in v for x in ('HttpOnly','Secure','SameSite=Lax'))
        assert code==status,(url,status,code,result[-500:].decode(errors='ignore'))
        if code==303:return dict(headers)['Location']
        if binary:return result
        return result.decode()
    def login(self,user,pw,register=False,status=303):
        path='/register' if register else '/login'
        csrf=Forms(self.req(path)).forms[0]['csrf']
        addr=self.req(path,dict(name=user,password=pw,again=pw,csrf=csrf,role='admin'),status)
        if status==303:
            self.csrf=Forms(self.req(addr)).forms[0]['csrf']
        return addr
    def post(self,op,tab,status=303,**data):
        return self.req('/admin',dict(csrf=self.csrf,op=op,tab=tab,**data),status)
    def chat(self,msg,status=200,**extra):
        fields=dict(csrf=self.csrf,p='chat',ask=msg,b=0)
        fields.update(extra)
        return json.loads(self.req('/chat',fields,status))

def scalar(sql,params=()):
    with closing(storage.accounts()) as db:
        return db.execute(sql,params).fetchone()[0]

class Suite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        os.environ['PHYSICSTART_DATA']=cls.tmp.name
        cls.a=Client()
        cls.passwd=secrets.token_hex(10)
        cls.a.login('teacher',cls.passwd,True)
        with closing(storage.accounts()) as db:
            storage.change_role(db,'teacher','admin')
        assert cls.a.req(status=303)=='/login'
        cls.a.login('teacher',cls.passwd)
    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()
    def student(self):
        client=Client()
        name='s_'+secrets.token_hex(6)
        client.login(name,self.passwd,True)
        return client,name,scalar('SELECT id FROM users WHERE name=?',(name,))
    def row(self,family,b,i=0):
        with closing(storage.accounts()) as db:
            return db.execute('SELECT * FROM items WHERE family=? AND b=? AND i=?',(family,b,i)).fetchone()
    def test_accounts(self):
        s,name,uid=self.student()
        guest=Client()
        guest.req('/admin',status=403)
        self.assertNotIn('href="/admin"',s.req())
        self.assertIn('href="/admin"',self.a.req())
        s.req('/admin',status=403)
        s.post('lock','users',uid=1,status=403)
        self.a.req('/admin',dict(tab='users',op='lock',uid=uid,csrf='wrong'),403)
        self.a.post('lock','users',uid=1,status=409)
        with closing(storage.accounts()) as db:
            with self.assertRaises(ValueError):storage.change_role(db,'teacher','student')
            with self.assertRaises(sqlite3.IntegrityError):db.execute('DELETE FROM users WHERE id=1')
        self.a.post('lock','users',uid=uid)
        self.assertEqual(s.req(status=303),'/login')
        s.login(name,self.passwd,status=400)
        self.a.post('unlock','users',uid=uid)
        s.login(name,self.passwd)
        pw=secrets.token_hex(10)
        self.a.post('reset','users',uid=uid,password=pw)
        self.assertEqual(s.req(status=303),'/login')
        s.login(name,self.passwd,status=400)
        self.assertEqual(s.login(name,pw),'/password')
        self.assertEqual(s.req(status=303),'/password')
        s.req('/password',dict(csrf=s.csrf,old=pw,password=self.passwd,again=self.passwd),303)
        s.login(name,self.passwd)
        s.req('/logout',dict(csrf=s.csrf),303)
        self.assertEqual(s.req(status=303),'/login')
        for tab in admin.TABS:
            self.assertIn('Quản trị',self.a.req('/admin?tab='+tab))
        for tab in catalog.FAMILIES:
            self.assertIn('Xem trước',self.a.req('/admin?tab='+tab+'&edit=0'))
        self.assertIn(name,self.a.req(f'/admin?tab=users&uid={uid}'))
    def test_theory(self):
        c,_,uid=self.student()
        self.assertIn('Xem lý thuyết',c.req())
        directory=c.req('/?p=theory')
        self.assertIn('Chương II · Động học',directory)
        counts = [4,2,5,5,3,4,3,3,4,4,3,2,4,3,4,3,2,4,2,5,5,3,3,4,2,4,3,4,4,3,4,3,3,4]
        self.assertEqual(directory.count('class="paper unit"'),34)
        self.assertEqual(directory.count('class="chapter-title"'),7)
        for n,sections in enumerate(counts,1):
            target=f'/?p=theory&b={n}'
            self.assertIn(target.replace('&','&amp;'),directory)
            page=c.req(target)
            self.assertIn(f'Bài {n} · ',page)
            self.assertNotIn('|---|',page)
            self.assertIn('ref=si',page)
            if n > 1:self.assertIn(f'← Bài {n-1}',page)
            if n < 34:self.assertIn(f'Bài {n+1} →',page)
            self.assertEqual(page.count('<h2 id="muc-'),sections)
            for i in range(1,sections+1):
                self.assertIn(f'href="#muc-{i}"',page)
            self.assertIn('Gợi ý bài tập',page)
            self.assertNotIn('Xuất sang Trang tính',page)
            self.assertNotIn('**',page)
            self.assertIn((target+'&ex=1').replace('&','&amp;'),page)
            notice=c.req(target+'&ex=1')
            self.assertIn('Nội dung đang cập nhật',notice)
            self.assertIn(f'Quay lại lý thuyết Bài {n}',notice)
        self.assertIn('Sai số ngẫu nhiên trung bình',c.req('/?p=theory&b=3'))
        self.assertIn('|d| = s',c.req('/?p=theory&b=4'))
        self.assertIn('Định luật 2 Newton',c.req('/?p=theory&s=bai+15'))
        self.assertIn('Khối lượng riêng',c.req('/?p=theory&s=khoi+luong+rieng'))
        self.assertEqual(c.req('/?p=theory&s=3').count('class="paper unit"'),1)
        self.assertNotIn('<script>alert',c.req('/?p=theory&s=%3Cscript%3Ealert'))
        ref=c.req('/?p=theory&ref=si')
        self.assertEqual(ref.count('<tr>'),12)
        self.assertIn('k·|Δl|',ref)
        self.assertIn('10⁶ J',ref)
        c.req('/?p=theory&b=35',status=404)
        c.req('/bai1.md',status=404)
        try:
            self.a.post('settings','settings',**dict(storage.DEFAULTS,theory=0))
            c.req('/?p=theory&b=1',status=403)
            self.assertNotIn('Xem lý thuyết',c.req())
        finally:
            self.a.post('settings','settings',**storage.DEFAULTS)

    def test_grade_navigation(self):
        c,_,_=self.student()
        for grade, count in [('10',7),('11',4),('12',4)]:
            target = '/?p=theory&grade='+grade
            page=c.req(target)
            self.assertIn('aria-current="page">Lớp '+grade+'</a>',page)
            self.assertIn('href="/?p=theory&amp;grade=10">Lớp 10',page.replace(' aria-current="page"',''))
            for link in ('11','12'):
                self.assertIn('href="/?p=theory&amp;grade='+link+'"',page)
            self.assertEqual(page.count('href="#chuong-'),count)
            for n in range(1,count+1):
                self.assertEqual(page.count(f'href="#chuong-{n}"'),1)
                self.assertEqual(page.count(f'id="chuong-{n}"'),1)
            if grade=='10':
                self.assertEqual(page,c.req('/?p=theory'))
                continue
            self.assertEqual(page.count('Nội dung đang cập nhật'),count)
            self.assertNotIn('class="paper unit"',page)
            self.assertNotIn('ref=si',page)
            self.assertIn('Dao động' if grade=='11' else 'Vật lí nhiệt',page)
            for suffix in ('&b=1','&ref=si','&s=Newton','&b=1&ex=1'):
                self.assertEqual(page,c.req(target+suffix))
        c.req('/?p=theory&grade=9',status=404)
        try:
            self.a.post('settings','settings',**dict(storage.DEFAULTS,theory=0))
            c.req('/?p=theory&grade=11',status=403)
            c.req('/?p=theory&grade=12',status=403)
        finally:
            self.a.post('settings','settings',**storage.DEFAULTS)

    def test_mindmap(self):
        from xml.etree import ElementTree as ET
        import mindmap, theory
        c,_,_=self.student()
        page=c.req('/?p=theory')
        self.assertLess(page.index('href="#so-do"'),page.index('id="bai-1"'))
        self.assertLess(page.index('id="bai-34"'),page.index('id="so-do"'))
        self.assertIn('href="/?p=theory#so-do"',c.req('/?p=theory&b=34'))
        self.assertNotIn('href="/?p=theory#so-do"',c.req('/?p=theory&b=33'))
        self.assertIn('site.js?v=52',page)
        self.assertIn('theme.css?v=52',page)
        area=page.split('id="so-do"',1)[1]
        for name in ('out','in','wide','fit','percent'):
            self.assertEqual(area.count(f'id="map-{name}"'),1)
        self.assertEqual(set(mindmap.RECAP),set(theory.BOOK))
        self.assertEqual(len(theory.BOOK),34)
        drawing=ET.fromstring(mindmap.poster())
        anchors=drawing.findall('{http://www.w3.org/2000/svg}a')
        self.assertEqual([a.get('href') for a in anchors],[f'#on-{i}' for i in range(1,8)])
        self.assertNotIn('**',area)
        for i in range(1,8):
            self.assertEqual(area.count(f'id="on-{i}"'),1)
            group=area.split(f'id="on-{i}"',1)[1].split('</details>',1)[0]
            self.assertIn('class="map-example"',group)
            nums=[int(x) for x in re.findall(r'href="/\?p=theory&amp;b=(\d+)"',group)]
            self.assertEqual(nums,[n for n,row in theory.BOOK.items() if row[0]==i-1])
        for query in ('grade=11','grade=12','s=bai+1','s=zz','ref=si'):
            self.assertNotIn('id="so-do"',c.req('/?p=theory&'+query))

    def test_paused(self):
        c,_,uid=self.student()
        home=c.req()
        for label in ['Lộ trình học','Luyện tập','Gia sư Newton','Phòng thí nghiệm']:
            self.assertIn(label,home)
        for path in ['roadmap','practice','practice&kind=mc','q&b=1&i=0','lesson&b=3','result&id=1']:
            self.assertIn('Nội dung đang cập nhật',c.req('/?p='+path))
        for action in ['grade','ask']:
            c.req('/',dict(csrf=c.csrf,p=action),409)
        self.assertIn('Nội dung đang cập nhật',c.chat('B03-C041')['html'])
        self.assertIn('Sai số đo',c.chat('sai so la gi')['html'])
        self.assertIn('0,117 cm',c.req('/?p=lab'))
        self.assertNotIn('Cho bài tương tự',c.req('/?p=tutor'))
        for kind in catalog.KINDS:
            raw=self.a.req('/admin?tab=csv&sample='+kind,binary=True).decode('utf-8-sig')
            review=self.a.post('review','csv',raw=raw,status=200)
            self.a.post('import','csv',raw=raw,digest=Forms(review).forms[-1]['digest'])
        self.assertEqual(scalar("SELECT count(*) FROM items WHERE family='question' AND state='published'"),3)
        self.assertIn('Nội dung đang cập nhật',c.req('/?p=q&b=1&i=0'))
        self.assertIn('Nội dung đang cập nhật',c.chat('B01-C001')['html'])
        self.assertNotIn('180 câu hỏi',c.req())

if __name__=='__main__':
    unittest.main(verbosity=2)
