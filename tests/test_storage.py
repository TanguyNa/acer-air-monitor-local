import unittest,time
from core.storage import Storage
class TestStorage(unittest.TestCase):
    def test_roundtrip(self):
        s=Storage(':memory:'); t=int(time.time()); d={'TICK':t,'TEMP':1234};s.add('a',d);s.add('a',d);self.assertEqual(s.query('a',t-1,t+1),[d]);self.assertEqual(s.query('b',0,t+1),[])
