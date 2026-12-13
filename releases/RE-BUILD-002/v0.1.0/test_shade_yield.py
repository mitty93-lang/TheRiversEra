import json
import math
from pathlib import Path
import subprocess
import sys
import unittest
from shade_yield import Window, read_instant, sun, window_gain

HERE=Path(__file__).parent
ARGS=("--time","2003-10-17T12:30:30-07:00","--lat","39.742476","--lon","-105.1786",
      "--facade","180","--width","2","--height","1.5","--depth",".6","--side-margin",".3","--gap",".15","--dni","800")

class ShadeTests(unittest.TestCase):
    def test_nrel_spa_reference(self):
        elevation, azimuth = sun(read_instant(ARGS[1]),39.742476,-105.1786)
        self.assertLess(abs((90-elevation)-50.11162),.25)
        self.assertLess(abs(azimuth-194.34024),.25)

    def test_time_zone_translation(self):
        self.assertEqual(sun(read_instant(ARGS[1]),39.742476,-105.1786),
                         sun(read_instant("2003-10-17T19:30:30Z"),39.742476,-105.1786))

    def test_profile_angle_45_degrees(self):
        r=window_gain(Window(180,2,2,1,0,0,.5),45,180,800)
        self.assertAlmostEqual(r["shaded_fraction"],.5)
        self.assertAlmostEqual(r["direct_heat_gain_w"], 800*math.sqrt(.5)*4*.5*.5)

    def test_gap_and_side_margin(self):
        cases=(Window(180,2,2,1,1.1,0,.5),Window(180,2,2,0,0,100,.5))
        for w in cases:
            self.assertEqual(window_gain(w,45,180,800)["shaded_fraction"],0)
        self.assertAlmostEqual(window_gain(Window(180,2,2,4,0,2,.5),45,200,800)["shaded_fraction"],1)

    def test_finite_width_ray_grid(self):
        w=Window(180,2,1.5,.8,.2,.1,.55)
        e,a=math.radians(40),math.radians(55)
        n=400
        rays=0
        for i in range(n):
            x=w.width*(i+.5)/n
            for j in range(n):
                z=w.height*(j+.5)/n
                rise=(w.height+w.gap-z)/math.sin(e)
                f=rise*math.cos(e)*math.cos(a)
                sx=x+rise*math.cos(e)*math.sin(a)
                rays += 0<=f<=w.depth and -w.side_margin<=sx<=w.width+w.side_margin
        r=window_gain(w,40,235,800)
        self.assertAlmostEqual(r["shaded_fraction"],rays/(n*n),delta=.002)
        self.assertAlmostEqual(r["shaded_fraction"],window_gain(w,40,125,800)["shaded_fraction"])

    def test_night_and_away_and_grazing(self):
        for el,az in ((-12,180),(40,0),(40,90),(90,None)):
            self.assertEqual(window_gain(Window(180,2,2,1,0,0,.5),el,az,800)["bare_direct_heat_gain_w"],0)

    def test_heat_gain_accounting(self):
        r=window_gain(Window(180,2,2,1,0,.2,.5),40,200,800)
        self.assertAlmostEqual(r["direct_heat_gain_w"]+r["blocked_direct_heat_gain_w"],r["bare_direct_heat_gain_w"])

    def test_rejects_invalid_input(self):
        for s in ("2003-10-17T12:30:30","foo","2003-19-17T12:30:30Z"):
            with self.assertRaises(ValueError):
                read_instant(s)
        with self.assertRaises(ValueError):
            window_gain(Window(180,2,2,1,0,0,1.1),40,180,800)
        with self.assertRaises(ValueError):
            window_gain(Window(180,2,2,1,0,0,.5),40,180,float("nan"))

    def test_cli_and_result(self):
        p=subprocess.run([sys.executable,"shade_yield.py",*ARGS],cwd=HERE,check=True,
                         text=True,capture_output=True,timeout=5)
        self.assertEqual(json.loads(p.stdout),json.loads((HERE/"EXAMPLE-RESULT.json").read_text()))

    def test_bad_cli_returns_no_data(self):
        r=subprocess.run([sys.executable,"shade_yield.py",*ARGS,"--width","nan"],cwd=HERE,
                         text=True,capture_output=True,timeout=5)
        self.assertEqual((r.returncode,r.stdout),(2,""))
