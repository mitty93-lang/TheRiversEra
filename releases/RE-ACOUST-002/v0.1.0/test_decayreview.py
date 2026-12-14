import hashlib,io,json,math,struct,subprocess,sys,tempfile,unittest,wave
from pathlib import Path
from decayreview import analyze,load_csv,load_wave

class Tests(unittest.TestCase):
    def signal(self,rt=.63,seconds=2,channels=1):
        buf=io.BytesIO()
        with wave.open(buf,"wb") as o:
            o.setparams((channels,2,16000,0,"NONE","not compressed"))
            frames=[]
            for i in range(int(seconds*16000)):
                v=round(19000*math.exp(-math.log(1000)*(i/16000)/rt))
                frames.append(struct.pack("<h",v if i%2 else -v))
                if channels==2:frames.append(struct.pack("<h",32767 if i==0 else 0))
            o.writeframes(b"".join(frames))
        return buf.getvalue()
    def test_closed_form_decay(self):
        for rt in (.25,.63,1.21):
            data=self.signal(rt,4)
            p,w,c=load_wave(data,1,0,5)
            r=analyze(p,w,hashlib.sha256(data).hexdigest(),c)
            self.assertEqual(r["t20"]["quality"],"usable-fit")
            self.assertEqual(r["t30"]["quality"],"usable-fit")
            for k in ("t20","t30"):self.assertAlmostEqual(r[k]["rt60_seconds"],rt,places=3)
    def test_analytic_clarity(self):
        p,w,c=load_wave(self.signal(),1,0,5)
        r=analyze(p,w,"",c)
        target=10*math.log10(math.exp(2*math.log(1000)*.08/.63)-1)
        self.assertAlmostEqual(r["clarity_db"],target,places=2)
    def test_channel_and_clip(self):
        p,w,c=load_wave(self.signal(channels=2),2,0,5)
        self.assertEqual(c,1)
        self.assertEqual(analyze(p,w,"",c)["t20"]["quality"],"insufficient-decay-range")
    def test_input_too_short_and_invalid_timing(self):
        with self.assertRaises(ValueError): analyze([1],.005,"",0)
        with self.assertRaises(ValueError): load_wave(self.signal(),1,9,5)
    def test_energy_record_gap(self):
        with self.assertRaises(ValueError): load_csv(b"bin,width_seconds,mean_square\n0,.005,1\n2,.005,.1\n")
    def test_insufficient_dynamic_range_refused(self):
        q=analyze([.5]*25,.005,"",0)
        self.assertEqual(q["t20"]["quality"],"insufficient-decay-range")
    def test_wav_export_cli_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d,"test.wav");p.write_bytes(self.signal())
            q=Path(d,"bins.csv")
            q.write_bytes(subprocess.check_output([sys.executable,"decayreview.py",str(p),"--emit-energy-csv"]))
            raw=json.loads(subprocess.check_output([sys.executable,"decayreview.py",str(p)]))
            binr=json.loads(subprocess.check_output([sys.executable,"decayreview.py",str(q)]))
            self.assertEqual(raw["t20"],binr["t20"])
            self.assertEqual(raw["t30"],binr["t30"])
    def test_public_analytic_fixture(self):
        r=subprocess.check_output([sys.executable,"decayreview.py","analytic-control-energy.csv"])
        self.assertEqual(r,Path("EXAMPLE-RESULT.json").read_bytes())
        obj=json.loads(r)
        self.assertGreater(obj["bins"],100)
        self.assertAlmostEqual(obj["t20"]["rt60_seconds"],.63,places=5)

if __name__=="__main__":unittest.main()
