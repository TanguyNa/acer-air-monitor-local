import unittest
from core.decoding import battery,sensors
class DecodeTests(unittest.TestCase):
    def test_battery(self):
        for raw,expected in [(227,(99,True)),(228,(100,True)),(97,(97,False)),(226,(98,True)),(255,None)]: self.assertEqual(battery(raw),expected)
    def test_sensors(self):
        self.assertEqual(set(sensors(1365).values()),{'READY'})
        self.assertEqual(list(sensors(2710).values()),['WARMING','READY','READY','WARMING','WARMING','WARMING'])
