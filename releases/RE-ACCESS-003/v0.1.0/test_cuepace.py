from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest
from cuepace import inspect,parse,timestamp,visible

ROOT=Path(__file__).resolve().parent
def run(*args):
    return subprocess.run([sys.executable,str(ROOT/"cuepace.py"),*map(str,args)],capture_output=True,text=True)

class CueTests(unittest.TestCase):
    def test_hms_and_rollover(self):
        self.assertEqual(timestamp("01:02:03.456"),3723456)
        self.assertEqual(timestamp("59:59.999"),3599999)
        for bad in ("1:02.003","00:60.000","01:60:00.000","00:01,000","-1:01.000"):
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                timestamp(bad)

    def test_visible_markup(self):
        self.assertEqual(visible("<v Li><b>Tea&nbsp;&amp; café</b>"),"Tea\xa0& café")

    def test_fixture_summary(self):
        a=run(ROOT/"example.vtt","--summary")
        self.assertEqual(a.returncode,0,a.stderr)
        self.assertIn("3 cues; 1 flagged; peak 1440 wpm; 1 overlapping cues",a.stdout)
        self.assertIn("reading_rate, line_length, short_duration, overlap",a.stdout)

    def test_overlap_union(self):
        result=json.loads(run(ROOT/"example.vtt").stdout)
        self.assertEqual(result["covered_duration_ms"],7500)
        self.assertEqual(result["summed_cue_duration_ms"],7750)
        self.assertEqual(result["findings"][0]["timeline_line"],9)

    def test_nested_and_touching(self):
        data="WEBVTT\n\n00:00.000 --> 00:06.000\nA\n\n00:02.000 --> 00:03.000\nB\n\n00:06.000 --> 00:07.000\nC"
        result=inspect(parse(data),wpm=160,max_cpl=42,max_lines=2,min_ms=0,max_ms=7000)
        self.assertEqual(result["covered_duration_ms"],7000)
        self.assertEqual(result["overlap_cues"],1)

    def test_exact_wpm_boundary(self):
        cues=parse("WEBVTT\n\n00:00.000 --> 00:03.000\nOne two three four five six seven eight")
        args=dict(max_cpl=50,max_lines=2,min_ms=1000,max_ms=7000)
        self.assertEqual(inspect(cues,wpm=160,**args)["findings"],[])
        self.assertEqual(inspect(cues,wpm=159,**args)["findings"][0]["rules"],["reading_rate"])

    def test_style_region_note(self):
        inp="WEBVTT test\r\n\r\nSTYLE\r\n::cue {color: white}\r\n\r\nREGION\r\nid:r\r\n\r\nNOTE comments\r\n\r\na\r\n00:00.000 --> 00:02.000 region:r\r\nOne."
        self.assertEqual(len(parse(inp)),1)

    def test_file_bom_and_profile(self):
        with tempfile.TemporaryDirectory() as work:
            p=Path(work,"utf.vtt")
            p.write_bytes(("WEBVTT\r\n\r\n00:00.000 --> 00:03.000\r\nOne two three four five six seven.\r\n").encode("utf-8-sig"))
            a=run(p,"--profile","lower","--strict")
            b=run(p,"--profile","middle","--strict")
            self.assertEqual((a.returncode,b.returncode),(1,0))

    def test_invalid_order_and_structural_errors(self):
        invalid=("bad header","WEBVTT\n00:00.000 --> 00:01.000\n",
                 "WEBVTT\n\n00:01.000 --> 00:00.000\nA",
                 "WEBVTT\n\n00:03.000 --> 00:04.000\nA\n\n00:01.000 --> 00:02.000\nB",
                 "WEBVTT\n\n00:00.000 --> 00:01.000\nA\n00:01.000 --> 00:02.000\nB",
                 "WEBVTT\n\n\x00")
        for text in invalid:
            with self.subTest(text=text),self.assertRaises(ValueError):
                parse(text)
        result=run(ROOT/"example.vtt","--min-ms","8000")
        self.assertEqual(result.returncode,2)
        self.assertIn("invalid threshold range",result.stderr)

    def test_bounded_input_and_invalid_encoding(self):
        with tempfile.TemporaryDirectory() as work:
            p=Path(work,"fixture.vtt")
            p.write_bytes(b"x"*(4*1024*1024+1))
            self.assertIn("4 MiB",run(p).stderr)
            p.write_bytes(b"WEBVTT\n\n\xff")
            self.assertEqual(run(p).returncode,2)

    def test_normal_cli_leaves_input_untouched(self):
        source=ROOT/"example.vtt"
        b=source.read_bytes()
        self.assertEqual(run(source,"--strict").returncode,1)
        self.assertEqual(source.read_bytes(),b)
