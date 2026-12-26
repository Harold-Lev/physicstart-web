"""WSGI integration tests using disposable accounts, no internet and no browser required."""
from contextlib import closing
from html import unescape
import io
import json
import os
from pathlib import Path
import re
import tempfile
import unittest
import zipfile
from unittest.mock import patch
from test_web import Client, Forms, storage, scalar
import catalog, lessons, manage, notebook, richtext, theory, texts, variants, webapp

PNG='iVBORw0KGgoAAAANSUhEUgAAABQAAAAUCAYAAACNiR0NAAAAK0lEQVQ4T2NkaGj4z0BFwDhqIMWhORqGFAchw2gYjoYhGSEwmmzICDQ0LQBwYCgBWrYfLAAAAABJRU5ErkJggg=='
BODY='<h2>Ví dụ</h2><p>Đo <u data-meaning="Lượng vật chất">khối lượng</u> tại lớp.</p>'
T=dict(grade=11,num=2,ch=0,title='Dao động',html_body=BODY,modified=0,edit=0)
URL='/?p=theory&grade=11&b=2'


def read_notes(doc):
    return json.loads(unescape(re.search('data-initial="(.*?)"',doc)[1]))


class Suite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        os.environ['PHYSICSTART_DATA']=cls.tmp.name
        cls.a,cls.s,cls.t=Client(),Client(),Client()
        cls.a.login('editor','temporary00',True)
        with closing(storage.accounts()) as db:
            storage.change_role(db,'editor','admin')
        cls.a.login('editor','temporary00')
        cls.s.login('first','temporary01',True)
        cls.t.login('second','temporary02',True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def upload(self):
        return json.loads(self.a.post('illustration','theory',status=200,png=PNG))['src']

    def note(self,client,status=200,**data):
        f=dict(csrf=client.csrf,op='save',grade=10,num=8)
        f.update(data)
        return json.loads(client.req('/notes',f,status))

    def test_originals(self):
        with closing(storage.accounts()) as db:
            for n in range(1,35):
                original=texts.original(n)['body']
                self.assertIn('data-meaning=',original)
                for bad in ('⃗','𝒫','�','ₙ','ₓ','ₜ','ᵢ','**'):
                    self.assertNotIn(bad,original)
                cleaned=richtext.Clean(db,theory=True).finish(original)[0][0]
                self.assertEqual(texts.plain(cleaned),texts.plain(original))
                self.assertEqual(original.count('data-meaning'),cleaned.count('data-meaning'))
                page=self.s.req('/?p=theory&b='+str(n))
                self.assertNotIn('Sửa lý thuyết',page)
                self.assertIn('id="margins"',page)
                self.assertIn('/workspace.js?v=52',page)
                self.assertIn('data-mode="textbook"',self.a.req('/admin?tab=theory&edit='+str(n)))
        ref=self.s.req('/?p=theory&ref=si')
        self.assertIn('class="vec"',ref)
        self.assertNotIn('𝒫',ref)
        self.assertIn('class="power"',ref)
        self.assertIn('<sub>tb</sub>',ref)
        self.assertIn('Sửa lý thuyết',self.a.req('/?p=theory&b=3'))
        self.assertIn('Thêm lý thuyết',self.a.req('/admin?tab=theory&grade=12'))
        self.assertIn('editor(',self.s.req('/workspace.js?v=52'))
        self.assertEqual(self.s.req('/notation.woff?v=46',binary=True)[:4],b'wOFF')

    def test_permissions_and_upload(self):
        self.s.req('/admin?tab=theory&edit=0',status=403)
        self.s.post('publish','theory',status=403,**T)
        self.s.post('publish','question',status=403,html_stem='Đề')
        self.s.post('illustration','theory',status=403,png=PNG)
        self.a.req('/admin',dict(tab='theory',op='illustration',png=PNG,csrf='invalid'),403)
        self.a.post('illustration','theory',status=400,png='aW52YWxpZA==')
        self.a.post('illustration','theory',status=400,png=PNG[:38]+'AAAA'+PNG[42:])
        url=self.upload()
        self.assertTrue(self.a.req(url,binary=True).startswith(richtext.PNG))
        self.s.req(url,status=404)
        self.s.req('/notes',dict(op='save',grade=10,num=8,csrf='bad'),403)
        self.s.req('/notes',status=405)
        Client().req(url,status=403)
        for bad in ('<script>1</script>','<img src="https://example.org/a.png">','<img src="/figure?id='+'9'*32+'">','<svg/>'):
            self.a.post('preview','theory',status=400,**dict(T,num=76,html_body=bad))

    def test_new_theory(self):
        src=self.upload()
        html=BODY+f'<p onclick="bad()"><b><i><strike>Định dạng</strike></i></b><img src="{src}" alt="Vật" onload="bad()"></p>'
        test=dict(T,html_body=html)
        p=self.a.post('preview','theory',status=200,**test)
        self.assertIn('Xem trước',p)
        self.assertNotIn('bad()',p)
        self.a.post('draft','theory',**test)
        self.assertNotIn('Lượng vật chất',self.s.req(URL))
        self.s.req(src,status=404)
        self.a.post('publish','theory',status=409,**test)
        self.a.post('publish','theory',**dict(test,modified=1,edit=2))
        self.assertIn('b=2',self.s.req('/?p=theory&grade=11'))
        doc=self.s.req(URL)
        for text in ('data-meaning="Lượng vật chất"','<b><i><s>','<h2 id="muc-1">Ví dụ','grade=11',src):
            self.assertIn(text,doc)
        self.assertEqual(self.s.req(src,binary=True),self.a.req(src,binary=True))
        self.assertIn('Tạm',self.a.post('preview','theory',status=200,**dict(test,modified=2,edit=2,title='Tạm')))
        self.a.post('draft','theory',**dict(test,modified=2,edit=2,html_body='Mới'))
        self.assertIn('Lượng vật chất',self.s.req(URL))
        self.a.post('hide','theory',grade=11,num=2,modified=3)
        self.s.req(src,status=404)
        self.assertNotIn('Lượng vật chất',self.s.req(URL))
        self.assertIn('Mới',self.a.req('/admin?tab=theory&grade=11&edit=2'))
        self.a.post('publish','theory',**dict(T,grade=10,num=35,ch=6,title='Phần mở rộng'))
        directory=self.s.req('/?p=theory&grade=10')
        self.assertLess(directory.index('id="bai-35"'),directory.index('id="so-do"'))
        self.assertIn('Phần mở rộng',self.s.req('/?p=theory&s=mo+rong'))
        self.assertIn('Sơ đồ tư duy →',self.s.req('/?p=theory&b=35'))

    def test_pupil_notes(self):
        url='/?p=theory&b=8'
        first=read_notes(self.s.req(url))
        text=texts.plain(theory.read(8)[1])
        key='vận tốc'
        data=dict(revision=first['revision'],start=text.index(key),quote=key)
        self.note(self.s,400,**data,color='orange')
        self.note(self.s,400,**dict(data,start=0),color='green')
        self.note(self.s,409,**dict(data,revision='stale'),color='pink')
        for color in notebook.PALETTE:
            saved=self.note(self.s,**data,color=color,note='riêng tư <img onerror=oops>')
            current=saved['items'][0]
            self.assertEqual(current['color'],color)
        self.assertNotIn('riêng tư &lt;img',self.t.req(url))
        self.assertNotIn('<img onerror=oops>',self.s.req(url))
        mine=Client()
        mine.login('first','temporary01')
        self.assertEqual(saved,read_notes(mine.req(url)))
        selection=dict(id=current['id'],revision=first['revision'],version=1)
        self.note(self.t,404,**selection,op='delete')
        self.note(mine,**selection,note='Đã sửa',color='')
        self.note(self.s,409,**selection,op='delete')
        self.note(self.s,**dict(selection,version=2),op='delete')
        self.assertEqual(len(read_notes(self.s.req(url))['items']),4)
        self.assertFalse(read_notes(self.s.req('/?p=theory&b=9'))['items'])
        with patch('storage.EXERCISES_PAUSED',True):
            self.a.post('settings','settings',**dict(storage.DEFAULTS,theory=0))
            try:self.note(self.s,403,**data,color='green')
            finally:self.a.post('settings','settings',**storage.DEFAULTS)
        buf=io.BytesIO()
        manage.backup(buf)
        with zipfile.ZipFile(buf) as z:
            self.assertIn('accounts.sqlite3',z.namelist())
            self.assertTrue(any(n.startswith('student-') for n in z.namelist()))

    def test_update_and_reattach(self):
        url='/?p=theory&b=12'
        data=dict(T,grade=10,ch=1,edit=12,num=12,html_body='<p>🍏 Ném xiên về phía trước</p>')
        orig=self.s.req(url)
        self.a.post('draft','theory',**data)
        self.assertEqual(self.s.req(url),orig)
        self.a.post('publish','theory',**dict(data,modified=1))
        rev=read_notes(self.s.req(url))['revision']
        self.note(self.s,num=12,revision=rev,quote='Ném xiên',start=2,note='Ghi nhớ')
        self.a.post('publish','theory',**dict(data,modified=2,html_body='<p>Ví dụ. 🍏 Ném xiên về phía trước</p>'))
        self.assertEqual(read_notes(self.s.req(url))['items'][0]['start'],9)
        self.a.post('hide','theory',num=12,grade=10,modified=3)
        self.assertIn('Chuyển động ném ngang',self.s.req(url))
        saved=read_notes(self.s.req(url))['items'][0]
        self.assertEqual(saved['note'],'Ghi nhớ')
        self.assertEqual(saved['start'],-1)

    def test_rich_question(self):
        url=self.upload()
        img=f'<img src="{url}" alt="Minh họa">'
        f=dict(kind='mc',tag='Đồ thị',b=1,html_stem='Tính <b>{a}</b>'+img,
          html_answer='<font color="#b42b32" style="background-color:rgb(169,237,187)">{a}</font>'+img,
          html_distract='<i>{double}</i>'+img+' ~ <s>{triple}</s>',html_why='Đọc hình'+img,
          html_hint='<u>Đọc trục</u>'+img)
        view=self.a.post('preview','question',status=200,**f)
        self.assertIn('background-color:#a9edbb',view)
        self.assertIn('color:#b42b32',view)
        self.assertIn('Đọc hình<img',view)
        self.assertEqual(view.count('data-mode="normal"'),5)
        self.a.post('publish','question',**f)
        self.s.req(url,status=404)
        self.assertIn('Nội dung đang cập nhật',self.s.req('/?p=q&b=1&i=0'))
        with closing(storage.accounts()) as db:
            cat=catalog.current(db)
            i=next(i for i,q in cat.bank[1].items() if q['tag']=='Đồ thị')
            seen=set()
            for seed in range(40):
                q=cat.issue(1,i,seed)
                ans=q['answers'][0]
                seen.add(q['options'].index(ans))
                self.assertTrue(variants.grade(q,ans))
                self.assertIn('color:#b42b32',richtext.option(q,ans))
                self.assertIn('<i>',richtext.option(q,str(int(ans)*2)))
                self.assertNotIn('{a}',richtext.formatted(q,'stem'))
            self.assertEqual(len(seen),3)
        with patch.object(webapp,'EXERCISES_PAUSED',False),patch.object(lessons,'EXERCISES_PAUSED',False),patch.object(storage,'EXERCISES_PAUSED',False):
            doc=self.s.req(f'/?p=q&b=1&i={i}')
            self.assertIn('<img src="'+url,doc)
            self.assertIn('color:#b42b32',doc)
            self.assertTrue(self.s.req(url,binary=True).startswith(richtext.PNG))
            fields=next(form for form in Forms(doc).forms if form.get('p')=='grade')
            fields['answer']=cat.issue(1,i,int(fields['seed']))['options'].index(cat.issue(1,i,int(fields['seed']))['answers'][0])
            result=self.s.req(self.s.req('/',fields,303))
            self.assertIn('Chính xác!',result)
            self.assertIn('Đọc hình<img',result)
        for kind,ans in [('tf','Đúng'),('short','3,5')]:
            self.a.post('preview','question',status=200,**dict(f,kind=kind,html_answer=ans+img,html_distract=''))


if __name__=='__main__':
    unittest.main(verbosity=2)
