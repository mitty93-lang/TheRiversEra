from datetime import date,timedelta
from itertools import product
import unittest
from archivewindow import audit
class Dates(unittest.TestCase):
    def test_loc_known(self):
        a,b=audit(['2004-06/2006-08','2004-02-01/2005-02-08'])['records']
        self.assertEqual(a['possible'],['2004-06-01','2006-08-31'])
        self.assertEqual(a['guaranteed'],['2004-06-30','2006-08-01'])
        self.assertEqual(b['possible'],b['guaranteed'])
    def test_independent_date_enumeration(self):
        starts=[date(2024,2,x) for x in range(1,30)];ends=[date(2024,3,x) for x in range(1,32)]
        pairs=list(product(starts,ends))
        d=date(2024,2,1)
        core=[d+timedelta(days=i) for i in range(60) if all(s<=d+timedelta(days=i)<=e for s,e in pairs)]
        x=audit(['2024-02/2024-03'])['records'][0]
        self.assertEqual(x['guaranteed'],[str(core[0]),str(core[-1])])
    def test_uncertain_same_month(self):
        self.assertIsNone(audit(['2024-02/2024-02'])['records'][0]['guaranteed'])
    def test_invalid(self):
        for x in ['2023-02-29','2025/2024','2000?','../2025','2025-03-01T12:00','0000']:
            with self.assertRaises(ValueError):audit([x])
