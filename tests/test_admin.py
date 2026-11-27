import tempfile, unittest, shutil
from pathlib import Path
from core.admin import Admin
class AdminTest(unittest.TestCase):
    def test_save(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'config.yaml'; shutil.copy('config.example.yaml',p); a=Admin(p)
            a.save({'devices':{'offline_timeout':90}})
            self.assertEqual(a.read()['devices']['offline_timeout'],90)
            with self.assertRaises(ValueError): a.save({'devices':{'offline_timeout':0}})
            self.assertEqual(a.read()['devices']['offline_timeout'],90)

    def test_disabled_webhook(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'config.yaml'; shutil.copy('config.example.yaml',p)
            self.assertEqual(Admin(p).test('webhook')['status'],'skipped')
