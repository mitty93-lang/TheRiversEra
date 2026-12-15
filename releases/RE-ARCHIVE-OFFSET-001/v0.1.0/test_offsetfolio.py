import calendar
from datetime import datetime, timezone
import unittest
from offsetfolio import audit, normalize

class OffsetTests(unittest.TestCase):
    def test_standard(self):
        self.assertEqual(normalize('1985-04-12T23:20:50.52Z')[0], '1985-04-12T23:20:50.52Z')
        self.assertEqual(normalize('1996-12-19T16:39:57-08:00')[0], '1996-12-20T00:39:57Z')
    def test_epochs(self):
        for y in (1999, 2000, 2024, 2100):
            for month in range(1, 13):
                for sign in (1, -1):
                    for h, m in ((0, 45), (5, 30), (14, 0)):
                        local = f'{y}-{month:02d}-01T00:05:12'
                        zone = f'{"+" if sign > 0 else "-"}{h:02d}:{m:02d}'
                        epoch = calendar.timegm((y, month, 1, 0, 5, 12)) - sign * (h*3600+m*60)
                        expected = datetime.fromtimestamp(epoch, timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
                        self.assertEqual(normalize(local+zone)[0], expected)
    def test_metadata(self):
        r = audit(['2000-01-01T00:00:00.123456789012345678-00:00',
                   '2000-01-01t01:00:00.123456789012345678+01:00'])
        self.assertEqual(r['same_instant'][0]['rows'], [1, 2])
        self.assertEqual(r['records'][0]['local_offset_signal'], 'negative_zero')
    def test_bad(self):
        for x in ('2001-02-29T00:00:00Z', '2000-01-01T24:00:00Z', '2016-12-31T23:59:60Z',
                  '2024-01-01T00:00:00+24:00', '2024-01-01T00:00:00', None,
                  '0001-01-01T00:00:00+00:01'):
            with self.assertRaises(ValueError):
                audit([x])
