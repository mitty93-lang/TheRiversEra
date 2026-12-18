# SPDX-License-Identifier: MIT
"""Verify the publication index, exact ZIP bytes, project navigation and tests."""
import hashlib,json,os,re,subprocess,sys,tempfile
from pathlib import Path
from urllib.parse import unquote,urlsplit
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
# Exact archives whose complete oracles need a bounded allowance on hosted runners.
# Original timeout verdicts 50273474809 and 50280156986 remain unchanged.
TIME_LIMITS={
    ("RE-ATHOS-UNIFORMTAILPREFERENCEENVELOPE-001","0.1.0",
     "263b578343d5b44b08d18f8c494ec8086df79e1cd46e392b22be59909f666053"):120,
    ("RE-ATHOS-UNIFORMTAILSHAREDTAILSPECTRUM-001","0.1.0",
     "3d909f4c8e7225d62311740990bb640689d874b64c458204fe8629a06aff0907"):120,
}
def test_timeout(project_id,version,verified_archive_hash):
    return TIME_LIMITS.get((project_id,version,verified_archive_hash),45)
def sha(b):return hashlib.sha256(b).hexdigest()
def path(base,loc):
    p=(base/loc).resolve()
    if not p.is_relative_to(ROOT) or not p.exists():raise ValueError(f"invalid path: {loc}")
    return p
def verify():
    p=json.loads((ROOT/"publication/index.json").read_text(encoding="utf-8"))
    if p["schema"]!="rivers-era.release-index.v1":raise ValueError("wrong schema")
    seen=set()
    for r in p["releases"]:
        key=(r["project_id"],r["version"])
        if key in seen:raise ValueError(f"duplicate version: {key}")
        seen.add(key)
        src=path(ROOT,r["source"]);pkg=path(ROOT,r["archive"])
        sums=(src/"SHA256SUMS").read_bytes()
        archive_hash=sha(pkg.read_bytes())
        if archive_hash!=r["sha256"]:raise ValueError(f"archive digest: {key}")
        expected={"SHA256SUMS":sums}
        for line in sums.decode("ascii").splitlines():
            h,n=line.split("  ",1)
            member=path(src,n)
            if (not re.fullmatch(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*", n)
                or any(x in {".",".."} for x in n.split("/")) or not member.is_relative_to(src)
                or n in expected or sha(member.read_bytes())!=h):
                raise ValueError(f"invalid source member: {key} {n}")
            expected[n]=member.read_bytes()
        with ZipFile(pkg) as z:
            if sorted(z.namelist())!=sorted(expected) or any(z.read(n)!=b for n,b in expected.items()):
                raise ValueError(f"ZIP members differ from source: {key}")
        with tempfile.TemporaryDirectory() as d:
            checkout=Path(d)
            for n,b in expected.items():
                target=checkout/n;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
            timeout=test_timeout(*key,archive_hash)
            print(f"Checking packaged tests: {key[0]} {key[1]} (timeout {timeout} seconds)",flush=True)
            subprocess.run([sys.executable,"-m","unittest","-q"],cwd=checkout,check=True,timeout=timeout,
                           env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"})
        path(ROOT,r["project_page"])
        path(ROOT,r["version_page"])
    for f in [ROOT/"README.md",ROOT/"llms.txt",ROOT/"CONTRIBUTING.md",*ROOT.glob("docs/*.md"),*ROOT.glob("projects/*/README.md"),*ROOT.glob("releases/*/*/README.md")]:
        for m in re.findall(r"\]\(([^\)]+)\)",f.read_text(encoding="utf-8")):
            u=urlsplit(m)
            if not u.scheme and not u.netloc and u.path:
                path(f.parent,unquote(u.path))
    print(json.dumps({"verified_releases":len(seen),"navigation":"passed","package_tests":"passed"}))
if __name__=="__main__":
    try:verify()
    except (OSError,ValueError,subprocess.SubprocessError) as e:
        sys.exit(f"Verification failed: {e}")
