import json,subprocess,sys,unittest
from pathlib import Path
from outlineproof import outline
class OutlineTests(unittest.TestCase):
    def test_structure(self):
        a=outline(b'<h1>Title</h1><h2>One</h2><h4>Details</h4><h2>Next</h2>')
        self.assertEqual(a['heading_count'],4)
        self.assertEqual([w['rule'] for w in a['warnings']],['skipped-level-descending'])
        self.assertEqual(a['warnings'][0]['to_level'],4)
    def test_native_and_aria_levels(self):
        a=outline(b'<h1>Title</h1><h2 aria-level=3>Topic</h2><div role=heading aria-level=4>Subtopic</div>')
        self.assertEqual([h['level'] for h in a['headings']],[1,3,4])
    def test_hidden_and_inert(self):
        a=outline(b'<h1>Clue<span hidden>discard</span><br><img alt="Works"></h1><section inert><h2>Skip</h2></section><div aria-hidden="true"><h2>Skip</h2></div>')
        self.assertEqual(a['heading_count'],1)
        self.assertEqual(a['headings'][0]['text'],'Clue Works')
    def test_empty_and_aria_reference(self):
        a=outline(b'<h1>A</h1><div role=heading>Missing level</div><h2></h2><h2 aria-labelledby="other"></h2>')
        self.assertEqual([w['rule'] for w in a['warnings']],['aria-heading-level-review','empty-heading-candidate','referenced-name-review'])
    def test_no_heading_and_multiple_h1(self):
        self.assertEqual(outline(b'<p>Not a heading</p>')['warnings'],[{'rule':'no-heading'}])
        self.assertEqual(outline(b'<h1>A</h1><h1>B</h1>')['level_one_count'],2)
    def test_no_rendering_and_positions(self):
        a=outline(b'<script>document.write("<h3>fake</h3>")</script>\n  <h2>Only</h2>')
        self.assertEqual((a['heading_count'],a['headings'][0]['line'],a['headings'][0]['column']),(1,2,3))
    def test_cli(self):
        v=subprocess.check_output([sys.executable,'-B','outlineproof.py','sample-after.html','--before','sample-before.html'])
        self.assertEqual(json.loads(v),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
