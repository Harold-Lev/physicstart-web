import tempfile,unittest,os
from unittest.mock import patch
from contextlib import closing
from test_web import Client,storage
class Health(unittest.TestCase):
    def test_dashboard(self):
        with tempfile.TemporaryDirectory() as d,patch.dict(os.environ,PHYSICSTART_DATA=d):
            c=Client();c.login('teacher','Example_teacher_52',True)
            c.req('/admin?tab=health',status=403)
            with closing(storage.accounts()) as db:storage.change_role(db,'teacher','admin')
            c.login('teacher','Example_teacher_52')
            with patch('mailer.config',return_value={'sender':'noreply@example.org'}),patch('mailer.deliver',return_value='OK') as send:
                self.assertIn('p95',c.req('/admin?tab=health'))
                send.assert_not_called()
                c.post('testmail','health',400)
                c.post('testmail','health',confirm='yes')
                send.assert_called_once_with({'sender':'noreply@example.org'},'noreply@example.org','test','')
                c.post('testmail','health',429,confirm='yes')
                page=c.req('/admin?tab=health')
                self.assertNotIn('noreply@example.org',page)
                self.assertIn('100.0%',page)
