from pathlib import Path
import unittest
from headermesh import audit

class TestMesh(unittest.TestCase):
    def test_order_and_inline(self):
        a=audit(Path('example.html').read_text())
        self.assertEqual(a['issue_count'],0)
        self.assertEqual(a['tables'][0]['checks'][0]['headers'],
             [{'id':'period','text':'Period 2026'},{'id':'quarter','text':'Quarter'},{'id':'value','text':'Count'}])
    def test_repeat_duplicate_dangling_missing(self):
        r=audit(Path('invalid.html').read_text())
        self.assertEqual(r['issue_count'],4)
        self.assertEqual(set(r['tables'][0]['checks'][0]['issues']),{'not_same_table_header:lost','repeated:cost','ambiguous_id:cost'})
    def test_no_cross_table(self):
        r=audit('<table><th id=a>A</table><table><td headers=a>X</table>')
        self.assertEqual(r['tables'][0]['checks'][0]['issues'],['not_same_table_header:a'])
    def test_scope_not_classified(self):
        self.assertEqual(audit('<table><th scope=row>A<td>B</table>')['tables'],[])
    def test_nested_heading_text_excluded(self):
        r=audit('<table><th id=a>A<table><td>hidden</table>B<td headers=a>x</table>')
        self.assertEqual(r['tables'][0]['checks'][0]['headers'],[{'id':'a','text':'A B'}])
    def test_self_reference(self):
        self.assertEqual(audit('<table><th id=a headers=a>A</table>')['tables'][0]['checks'][0]['issues'],['self_reference:a'])

    def test_empty_placeholder_and_occupied_icon(self):
        r=audit('<table><td></td><th id=a>A</th><td headers=a>X</td><td><img alt=x></td></table>')
        self.assertEqual([c['issues'] for c in r['tables'][0]['checks']],[[],['missing_explicit_headers']])
