import csv,io,json,math,random,subprocess,sys,unittest
from pathlib import Path
from mapcell import LAT_LIMIT,cover,extent,position

ROOT=Path(__file__).resolve().parent


class MapCellTest(unittest.TestCase):
    def test_osm_published_hachiko(self):
        self.assertEqual(position(139.7006793,35.6590699,18),{'zoom':18,'x':232798,'y':103246})

    def test_ogc_world_grid(self):
        r=cover(-180,-LAT_LIMIT,180,LAT_LIMIT,8)
        self.assertEqual(r['tile_count'],65536)
        self.assertEqual(extent(0,0,0)['west'],-180)
        self.assertAlmostEqual(extent(0,0,0)['north'],85.0511287798066)

    def test_half_open_edges_do_not_add_extra_tiles(self):
        b=extent(3,2,4)
        r=cover(b['west'],b['south'],b['east'],b['north'],4)
        self.assertEqual(r['ranges'],[{'x_min':3,'x_max':3,'y_min':2,'y_max':2}])

    def test_antimeridian_splits_at_zoom_four(self):
        r=cover(170,-10,-170,10,4)
        self.assertEqual(r['tile_count'],4)
        self.assertEqual([x['x_min'] for x in r['ranges']],[0,15])

    def test_antimeridian_deduplicates_world_tile(self):
        r=cover(170,-10,-170,10,0)
        self.assertEqual(len(r['ranges']),1)
        self.assertEqual(r['tile_count'],1)

    def test_point_date_line_alias(self):
        self.assertEqual(position(180,0,5),position(-180,0,5))
        self.assertEqual(position(0,-LAT_LIMIT,5)['y'],31)

    def test_reject_degenerate_invalid_or_nan_input(self):
        for bbox in ((1,0,1,3),(180,0,-180,3),(1,-90,3,10),(-181,1,2,3),(0,0,1,math.nan)):
            with self.assertRaises(ValueError):
                cover(*bbox,4)
        with self.assertRaises(ValueError):
            extent(16,0,4)

    def test_csv_guard_and_expected_mirror_points(self):
        run=subprocess.run([sys.executable,ROOT/'mapcell.py','cover','170','-10','-170','10','4','--csv'],
                           capture_output=True,text=True,check=True)
        out=list(csv.DictReader(io.StringIO(run.stdout)))
        self.assertEqual({(int(x['x']),int(x['y'])) for x in out},{(0,7),(0,8),(15,7),(15,8)})
        fail=subprocess.run([sys.executable,ROOT/'mapcell.py','cover','170','-10','-170','10','4','--csv','--max-tiles','2'],
                            capture_output=True,text=True)
        self.assertEqual(fail.returncode,2)
        self.assertEqual(fail.stdout,'')

    def test_independent_geographic_rectangular_intersection(self):
        rng=random.Random(28)
        for _ in range(120):
            z=rng.randrange(5)
            w,e=[rng.uniform(-179,179) for _ in range(2)]
            s,n=sorted([rng.uniform(-80,80) for _ in range(2)])
            crosses=w>e
            geometry=[]
            for x in range(1<<z):
                for y in range(1<<z):
                    b=extent(x,y,z)
                    overlap=lambda lo,hi: max(lo,b['west'])<min(hi,b['east'])
                    hor=(overlap(w,180) or overlap(-180,e)) if crosses else overlap(w,e)
                    if hor and max(s,b['south'])<min(n,b['north']):
                        geometry.append((x,y))
            rows=cover(w,s,e,n,z)['ranges']
            found={(x,y) for r in rows for x in range(r['x_min'],r['x_max']+1)
                   for y in range(r['y_min'],r['y_max']+1)}
            self.assertEqual(set(geometry),found)

    def test_inverse_tile_extents_retain_representative_centroids(self):
        for z in (0,3,18,24):
            n=1<<z
            x,y=n//2,n//3
            b=extent(x,y,z)
            p=position((b['east']+b['west'])/2,(b['south']+b['north'])/2,z)
            self.assertEqual((p['x'],p['y']),(x,y))
