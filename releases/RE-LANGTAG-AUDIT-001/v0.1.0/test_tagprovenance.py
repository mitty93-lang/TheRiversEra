import json,subprocess,sys,unittest
from pathlib import Path
from tagprovenance import Registry
p=Path('iana-selected.txt'); raw=p.read_bytes(); db=Registry(raw)
class TagTests(unittest.TestCase):
    def test_registry_dates(self):
        self.assertEqual(db.date,'2026-11-30')
        with self.assertRaisesRegex(ValueError,'duplicate'):Registry(raw+b'%%\nType: language\nSubtag: en\n')
    def test_legacy_aliases(self):
        for tag,want in [('i-klingon','tlh'),('en-GB-oed','en-GB-oxendict'),('iw-IL','he-IL')]:
            with self.subTest(tag=tag):
                self.assertEqual(db.check(tag)['status'],'deprecated')
                self.assertEqual(db.check(tag)['suggestion'],want)
    def test_case_and_screen_reader_metadata(self):
        self.assertEqual(db.check('EN-gb')['suggestion'],'en-GB')
        self.assertEqual(db.check('zh-Hant-TW')['status'],'registered-whole-tag')
        self.assertEqual(db.check('en-Latn')['findings'][0]['issue'],'review-suppress-script')
    def test_out_of_profile_private_and_invalid(self):
        r={t:db.check(t)['status'] for t in ['en-u-ca-gregory','en_US','x-synthic','x-synthicsoft','xx-GB','qaa']}
        self.assertEqual(r,{'en-u-ca-gregory':'outside-core-profile','en_US':'invalid-tag-tokenization','x-synthic':'private-use',
                            'x-synthicsoft':'invalid-tag-tokenization','xx-GB':'unlisted-in-input-registry','qaa':'review'})
    def test_variant_prefix(self):
        self.assertEqual(db.check('EN-rozaj')['findings'][0]['issue'],'review-variant-prefix')
        self.assertEqual(db.check('sl-rozaj-rozaj')['status'],'duplicate-variant')
    def test_full_and_excerpt_controls(self):
        x=json.loads(Path('OFFICIAL-BENCHMARK.json').read_text())
        self.assertEqual(x['results'],[db.check(t) for t in Path('tags.txt').read_text().splitlines()])
        self.assertEqual(Path('INDEPENDENT-CHECK.txt').read_text().splitlines(),['he-IL','en-GB','zh-Hant-TW'])
    def test_cli(self):
        a=subprocess.check_output([sys.executable,'-B','tagprovenance.py',str(p),'--file','tags.txt'])
        self.assertEqual(json.loads(a),json.loads(Path('EXAMPLE-RESULT.json').read_text()))
