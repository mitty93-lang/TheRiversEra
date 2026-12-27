import unittest
from bookidreview import audit,key
class ISBNTest(unittest.TestCase):
    def test_published(self):self.assertEqual(audit(['978-0-11-000222-4'])['valid'],1)
    def test_cross_form_and_typo(self):
        v=audit(['0-306-40615-2','978-0-306-40615-7','978-0-306-40615-8','978-0-306-40O15-7'])
        self.assertEqual((v['duplicate_valid_groups'],v['checksum_issue_rows'],v['format_issue_rows']),([[1,2]],[3],[4]))
    def test_single_digit_perturbations(self):
        s='9780110002224'
        tests=0
        for i,c in enumerate(s):
            for v in '0123456789':
                if c!=v:
                    self.assertIsNone(key(s[:i]+v+s[i+1:])[1]);tests+=1
        self.assertEqual(tests,117)
    def test_invalid(self):
        self.assertEqual(key('978０110002224'),('',None))
        with self.assertRaises(ValueError):audit({})
