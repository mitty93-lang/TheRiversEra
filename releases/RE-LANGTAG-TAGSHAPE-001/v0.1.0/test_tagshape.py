import json,tempfile,subprocess,sys,zipfile,io
from itertools import product
from pathlib import Path
from unittest import TestCase,mock
from tagshape import evaluate,bundle,sha
class TagTests(TestCase):
    def test_native_fragment(self):
        p=Path("upstream/tag_arithmetic.py").read_bytes()
        self.assertEqual(sha(p),"f10a7fe2fe28329c98a15c73464bfa8a5293ec2878366bfa46b14ec3a6cc323a")
        a=p[p.index(b"TAG=re.compile"):p.index(b"\ndef core_shape")]
        b=p[p.index(b"        p=tag.split"):p.index(b"        return {\"input\":tag")]
        self.assertEqual(sha(a),"7f2c1cec4d42ae4b401b04f65dbf4ca935e3f33ef86f19371607426d8ceeb317")
        self.assertEqual(sha(b),"288378c6d460db8e38bd6c99224303796d71069ea41b30c05cbf451d7515e0f9")
        self.assertEqual({p.name for p in Path("upstream").iterdir()},{"LICENSE","NOTICE","tag_arithmetic.py"})
    def test_independent_role_shapes(self):
        count=0
        for lang,script,region,variant in product(("QQ","qQq","Q","99"),("","aBcD"),("","AA","987"),("","aBcdE","2aBC","abcde-ABCDE","a-b")):
            tag="-".join(x for x in (lang,script,region,variant)if x)
            o={"schema":"rivers.tagshape.lesson.v1","title":"Invented","cards":[{"id":"x","text":tag}]}
            got=evaluate(json.dumps(o).encode())["cards"][0]
            parts=tag.split("-");roles=[];status="parsed-core-shape"
            if not all(1<=len(x)<=8 and x.isalnum() and x.isascii() for x in parts):status="invalid-tag-tokenization"
            elif not parts[0].isalpha() or not 2<=len(parts[0])<=8:status="outside-core-profile"
            else:
                roles=[("language",parts.pop(0).lower())]
                if parts and len(parts[0])==4 and parts[0].isalpha():roles.append(("script",parts.pop(0).capitalize()))
                if parts and ((len(parts[0])==2 and parts[0].isalpha())or(len(parts[0])==3 and parts[0].isdigit())):roles.append(("region",parts.pop(0).upper()))
                seen=set();dupe=False
                for s in parts:
                    if not (5<=len(s)<=8 or(len(s)==4 and s[0].isdigit())):status="outside-core-profile";break
                    v=s.lower()
                    if v in seen:dupe=True
                    seen.add(v);roles.append(("variant",v))
                if status=="parsed-core-shape" and dupe:status="duplicate-variant"
            if status!="parsed-core-shape":roles=[]
            self.assertEqual(got["shape_status"],status);self.assertEqual(got["roles"],[{"role":k,"spelling":v}for k,v in roles])
            self.assertEqual(got["case_spelling"],"-".join(v for _,v in roles)if roles else None);count+=1
        self.assertEqual(count,120)
    def test_example_plain(self):
        raw=Path("EXAMPLE.json").read_bytes();r=evaluate(raw)
        self.assertEqual([x["shape_status"]for x in r["cards"]],["parsed-core-shape","duplicate-variant","outside-core-profile","private-use","invalid-tag-tokenization","parsed-core-shape"])
        self.assertEqual(bundle(raw),Path("EXAMPLE-PACKET.zip").read_bytes())
        with zipfile.ZipFile(io.BytesIO(bundle(raw))) as z:
            self.assertEqual(set(z.namelist()),{"manifest.json","worksheet.txt","answer-key.txt","lesson.json","report.json"})
            self.assertNotIn(b"shape_status",z.read("worksheet.txt"));self.assertIn(b"shape_status",z.read("answer-key.txt"))
    def test_invalid(self):
        x=json.loads(Path("EXAMPLE.json").read_bytes())
        for bad in (True,"é","a\n","A"*65,None,""):
            x["cards"][0]["text"]=bad
            with self.assertRaises(ValueError):evaluate(json.dumps(x).encode())
        with self.assertRaises(ValueError):evaluate(b'{"schema":1,"schema":2}')
    def test_actual_replay_and_limit(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"out.zip";raw=Path("EXAMPLE.json").read_bytes()
            run=lambda *a:subprocess.run([sys.executable,"-OB","tagshape.py",*a],capture_output=True)
            self.assertEqual(run("build","EXAMPLE.json",str(p)).returncode,0)
            self.assertEqual(run("verify","EXAMPLE.json",str(p),sha(p.read_bytes())).returncode,0)
            self.assertEqual(run("verify","EXAMPLE.json",str(p),"0"*64).returncode,2)
            with mock.patch("tagshape.MAX_PACKET",16):
                with self.assertRaises(ValueError):bundle(raw)
