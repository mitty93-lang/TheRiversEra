import json,unittest
from pathlib import Path
from nfcinventory import audit,check
p=Path('inventory.json')
class Checks(unittest.TestCase):
 def test_projected_official_vectors(self):
    r=check(Path('vectors.txt').read_bytes());self.assertEqual(r['conformance_rows'],15);self.assertFalse(r['mismatched_lines'])
 def test_canonical_and_exact(self):
    r=audit(p.read_bytes());self.assertEqual(r['normalized_changes'],3);self.assertEqual(len(r['canonical_collisions']),2);self.assertEqual(len(r['exact_duplicate_groups']),1)
 def test_independent_node(self):
    r=audit(p.read_bytes());expected=json.loads(Path('INDEPENDENT-RESULT.json').read_bytes())
    for g in r['canonical_collisions']:
     for v in g['entries']:self.assertEqual(g['nfc'],expected[v['row']-1])
 def test_mismatch_control(self):
    r=check(b'0061;0062;0061;0062;0062;');self.assertEqual(r['mismatched_lines'],[1])
 def test_bad_input(self):
    for bad in (b'[null]',b'[""]',b'["\\ud800"]',b'["\\n"]'):
     with self.assertRaises(ValueError):audit(bad)
 def test_no_case_or_compatibility_folding(self):
    r=audit('["Ａ","A","a"]'.encode());self.assertFalse(r['canonical_collisions'])
