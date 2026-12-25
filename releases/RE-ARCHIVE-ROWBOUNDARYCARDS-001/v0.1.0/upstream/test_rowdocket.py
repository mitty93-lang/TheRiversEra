import csv
import io
from itertools import product
from pathlib import Path
import unittest
from rowdocket import audit

class RowTests(unittest.TestCase):
    def test_primary_examples(self):
        raw = Path(__file__).with_name('EXAMPLE.csv').read_bytes()
        r = audit(raw)
        self.assertEqual((r['records'],r['fields_per_record']), (3,3))
        self.assertEqual([(v['start_line'],v['end_line']) for v in r['spans']], [(1,1),(2,3),(4,4)])
    def test_independent_writer_reader(self):
        examples = ['', 'a', 'new\r\nline', 'newline\nx', 'comma,z','a"b','é', ' a ']
        for pair in product(examples, repeat=2):
            s = io.StringIO(newline='')
            csv.writer(s).writerows([pair, pair[::-1]])
            raw = s.getvalue()
            reader = csv.reader(io.StringIO(raw, newline=''), strict=True)
            expected = []
            for row in reader:
                self.assertEqual(len(row), 2)
                expected.append(reader.line_num)
            self.assertEqual([v['end_line'] for v in audit(raw.encode())['spans']], expected)
    def test_invalid(self):
        for raw in (b'a,b\nc,d', b'a,b\rc,d', b'a"b,c', b'"a"x,c',
                    b'"a,b', b'a,b\r\nc', b'a,\x00', b'\xff', b'\xef\xbb\xbfa,b', b''):
            with self.assertRaises(ValueError):
                audit(raw)
