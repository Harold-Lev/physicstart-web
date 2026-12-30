import unittest,os,tempfile
from unittest.mock import patch
from test_web import Client
from lab60 import assets

class Integration(unittest.TestCase):
    def test_entry_and_isolation(self):
        with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,PHYSICSTART_DATA=folder):
            c=Client()
            self.assertNotIn('lab60/app',c.req('/?p=lab',status=303))
            c.login('visitor','LocalOnly-Lab-60',True)
            self.assertNotIn('lab60/app',c.req('/?p=theory&b=8'))
            page=c.req('/?p=lab')
            self.assertIn('lab60/app.mjs',page)
            self.assertIn('0,117 cm',page)
            self.assertIn('2,000 cm',c.req('/?p=lab&v0=1&v1=2&v2=3'))
            for name in assets():
                self.assertTrue(c.req(name,binary=True))
            c.req('/lab60/__init__.py',status=404)
            self.assertIn('ps-shell-6.1.0',c.req('/sw.js'))
