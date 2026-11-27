import unittest, time
from core.config import load_config
from core.devices import Devices

class TestDevices(unittest.TestCase):
    def setUp(self):
        self.d = Devices(load_config('config.example.yaml'))
        self.mac = '00:11:22:33:44:55'
        self.m = dict(TICK=int(time.time()), IAQ=12, PM25=4, PM10=8, CO2=500, VOC=0, TEMP=1598, HUM=79, LUX=1, SS=2710, BAT=100)
    def test_live_duplicate(self):
        self.assertEqual(self.d.process(self.mac,self.m),'live')
        self.assertEqual(self.d.process(self.mac,self.m),'duplicate')
    def test_invalid(self):
        self.assertEqual(self.d.process(self.mac,dict(self.m,TICK=0)),'invalid')
    def test_old(self):
        self.d.process(self.mac,self.m)
        self.assertEqual(self.d.process(self.mac,dict(self.m,TICK=self.m['TICK']-600)),'historical')
        self.assertEqual(self.d.process(self.mac,dict(self.m,TICK=self.m['TICK']-1)),'out_of_order')
        self.assertEqual(self.d.snapshot()[self.mac]['latest'],self.m)
    def test_multiple(self):
        self.d.process(self.mac,self.m)
        self.d.process('00:11:22:33:44:66',self.m)
        self.assertEqual(len(self.d.snapshot()),2)
