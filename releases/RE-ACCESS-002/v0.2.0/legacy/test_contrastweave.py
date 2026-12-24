import json, subprocess,sys,tempfile,unittest
from pathlib import Path
from contrastweave import audit,duplicate_safe,lum,measure,rgb

ROOT=Path(__file__).parent
WHITE=rgb('#FFFFFF')
BLACK=rgb('#000000')
def formula_sample(fg='#647C72',rule='aa-text',bg='#FFFFFF'):
    return dict(tokens=dict(f=fg,b=bg),pairs=[dict(id='sample',foreground='f',background='b',rule=rule)])

class Tests(unittest.TestCase):
    def test_w3c_extremes_and_symmetry(self):
        self.assertAlmostEqual(measure(WHITE,BLACK,BLACK),21)
        self.assertAlmostEqual(measure(BLACK,WHITE,WHITE),21)
        self.assertEqual(measure(WHITE,WHITE,BLACK),1)

    def test_srgb_branch(self):
        self.assertAlmostEqual(lum((.04045,0,0)),.2126*.04045/12.92)
        c=11/255
        self.assertAlmostEqual(lum((0,c,0)),.7152*((c+.055)/1.055)**2.4)

    def test_boundary_rounding_not_compliance(self):
        pair=audit(formula_sample())['themes'][0]['pairs'][0]
        self.assertEqual(pair['display_ratio'],'4.50:1')
        self.assertAlmostEqual(pair['ratio'],4.498804585330822)
        self.assertFalse(pair['passes'])

    def test_same_pair_different_rules(self):
        for name,want in (('aa-text',True),('aa-large-text',True),('aaa-text',False),
                          ('aaa-large-text',True),('aa-nontext',True)):
            self.assertEqual(audit(formula_sample('#767676',name))['themes'][0]['pairs'][0]['passes'],want)

    def test_alpha_matches_known_opaque_equivalent(self):
        self.assertAlmostEqual(measure(rgb('#00000080'),WHITE,WHITE),measure(rgb('#7F7F7F'),WHITE,WHITE))
        self.assertAlmostEqual(measure(BLACK,rgb('#FFFFFF80'),BLACK),measure(BLACK,rgb('#808080'),BLACK))
        self.assertEqual(measure(rgb('#00000000'),WHITE,BLACK),1)

    def test_transparent_surface_requires_explicit_canvas(self):
        sample=formula_sample(bg='#FFFFFF80')
        with self.assertRaisesRegex(ValueError,'opaque canvas'):
            audit(sample)
        sample['tokens']['canvas']='#00000000'
        sample['pairs'][0]['canvas']='canvas'
        with self.assertRaisesRegex(ValueError,'must be opaque'):
            audit(sample)
        sample['tokens']['canvas']='#000000'
        self.assertEqual(len(audit(sample)['themes']),1)

    def test_themes_are_checked_independently(self):
        a=formula_sample();a['themes']={'night':{'f':'#FFFFFF','b':'#000000'}}
        r=audit(a)
        self.assertEqual([t['failures'] for t in r['themes']],[1,0])
        self.assertEqual(r['failures'],1)

    def test_invalid_manifests(self):
        for d in (formula_sample('bad'),formula_sample(rule='bad'),{'tokens':{},'pairs':[]},
                  {'tokens':{'f':'#FFFFFF'},'pairs':[]},{**formula_sample(),'themes':{'x':{'z':'#000000'}}}):
            with self.assertRaises(ValueError):audit(d)
        d=formula_sample();d['pairs']*=2
        with self.assertRaisesRegex(ValueError,'duplicate'):audit(d)
        with self.assertRaisesRegex(ValueError,'duplicate'):
            json.loads('{"a":7,"a":8}',object_pairs_hook=duplicate_safe)

    def test_cli_artifact_and_failure_gate(self):
        base=[sys.executable,'contrastweave.py','example.json']
        a=subprocess.run(base,cwd=ROOT,check=True,text=True,capture_output=True,timeout=5)
        self.assertEqual(json.loads(a.stdout),json.loads((ROOT/'EXAMPLE-RESULT.json').read_text()))
        b=subprocess.run([*base,'--fail'],cwd=ROOT,text=True,capture_output=True,timeout=5)
        self.assertEqual(b.returncode,1)
        self.assertEqual(a.stdout,b.stdout)

    def test_cli_bad_json_has_no_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/'bad.json';f.write_text('{"tokens":{},"tokens":{}}')
            r=subprocess.run([sys.executable,'contrastweave.py',str(f)],cwd=ROOT,capture_output=True,text=True,timeout=5)
            self.assertEqual((r.returncode,r.stdout),(2,''))
            self.assertIn('duplicate',r.stderr)
