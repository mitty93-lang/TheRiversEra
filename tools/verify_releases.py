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
    # GroupResolution exceeded 45 seconds twice. Isolated replay took 31.385 seconds.
    ("RE-ATHOS-UNIFORMTAILGROUPRESOLUTION-001","0.1.0",
     "ab1ed7c6c9daf9706189578181233832999f3cf8ce18e3d32d56d7c32ec20e62"):120,
    # FlagCalibration completed separately in 47.351 seconds after exceeding 45.
    ("RE-SPACE-ORBITTIEDIAGNOSTICFLAGCALIBRATION-001","0.1.0",
     "790956edfea1cc947b31657ec615bfb73501163725401f0fe529ba5290b6b8b4"):120,
    # PhaseRetention completed separately in 46.951 seconds after exceeding 45.
    ("RE-SPACE-ORBITTIEDIAGNOSTICPHASERETENTION-001","0.1.0",
     "0c891076e6cbbb510cc03c898f0d766fa556f4d1fe7766fcb0717f78630e6dd6"):120,
    # PhasePairs completed separately in 63.470 seconds after exceeding 45.
    ("RE-ORBITTIEDIAGNOSTICPHASEPAIRS-001","0.1.0",
     "3d4c570b677feaf95c2e5e89d2dd8d4b8ca7f6773806cbd5e180a8e1b01d65a4"):120,
    # AdaptiveSourcePrecision completed separately in 64.938 seconds after exceeding 45.
    ("RE-ATHOS-UNIFORMTAILADAPTIVESOURCEPRECISION-001","0.1.0",
     "c4e9de8b5a34114544f46ee9f0636fc7fc0afcbb79fc7cb607a5d43151fc025e"):120,
    # PhaseFrontier completed separately in 60.832 seconds after exceeding 45.
    ("RE-SPACE-ORBITTIEDIAGNOSTICPHASEFRONTIER-001","0.1.0",
     "16324c20dde4e1991b72793c4bc08adee816c9a1ba968794fec8a16e7762236a"):120,
    # PhaseSpeedPivot completed separately in 72.213 seconds after exceeding 45.
    ("RE-SPACE-ORBITTIEDIAGNOSTICPHASESPEEDPIVOT-001","0.1.0",
     "2786df09d58346939d6c86b47518b949c4cdabcdc30fcad3270d4f5e8fa0b45f"):120,
    # RecallTelemetry completed separately in 48.262 seconds after exceeding 45.
    ("RE-SPACE-ORBITTIEDIAGNOSTICRECALLTELEMETRY-001","0.1.0",
     "6535bc2579ad3be9fb785759f93c2b69770d84f52ade9b145b68c3e0b8d373c6"):120,
    # ForwardPairs timed out at 45s and completed separately in 67.166s.
    ("RE-SPACE-ORBITTIEDIAGNOSTICFORWARDPAIRS-001","0.1.0",
     "8f8a6ebe84c22b2044bfc1bc84e2f0f6d770bff0fa926d0d6bbd75634ae35140"):120,
    # Mixed source-loss oracle ran for 55.497s in isolation after exceeding 45s.
    ("RE-ATHOS-UNIFORMTAILMIXEDSOURCELOSS-001","0.1.0",
     "5b8a8f958bc3a7dc3effc3ed5c21a6fe78ab4c331fe5bbb1a73d7a7297b56807"):120,
    ("RE-ATHOS-UNIFORMTAILPREFERENCEENVELOPE-001","0.1.0",
     "263b578343d5b44b08d18f8c494ec8086df79e1cd46e392b22be59909f666053"):120,
    ("RE-ATHOS-UNIFORMTAILSHAREDTAILSPECTRUM-001","0.1.0",
     "3d909f4c8e7225d62311740990bb640689d874b64c458204fe8629a06aff0907"):120,
}
def test_timeout(project_id,version,verified_archive_hash):
    return TIME_LIMITS.get((project_id,version,verified_archive_hash),45)
# CPython 3.14 emits two negative zeroes for this archived CLI fixture.
# Use its original numeric behavior without modifying the archive or expected bytes.
WORKBOOK=("RE-QUANTUM-001","0.2.0",
          "d6ad293c40817df246143aaf7893c7764ebebd999298e37c502b22309cfe9f4a")
# The archived output includes the Unicode database version.
CARDS=("RE-ARCHIVE-NORMALIZATIONCARDS-001","0.1.0",
       "f547359c41f871c145ccb8e5225aab5c7b3bfa7664e9f8cc18fb949e193ebef2")
def test_python(project_id,version,verified_archive_hash):
    key=(project_id,version,verified_archive_hash)
    # The exact Fraction oracle exceeded 120s on CPython locally.
    # PyPy 3.11 ran the same two tests in 24.372s. Keep the existing
    # interpreter when unavailable and retain the full suite and deadline.
    if key==("RE-ATHOS-UNIFORMTAILPREFERENCEENVELOPE-001","0.1.0",
             "263b578343d5b44b08d18f8c494ec8086df79e1cd46e392b22be59909f666053"):
        import shutil
        runtime=shutil.which("pypy3.11")
        if runtime:
            return str(Path(runtime).absolute())
    if ((sys.version_info >= (3,14) and key==WORKBOOK) or
            (sys.version_info[:2]!=(3,12) and key==CARDS)):
        import shutil
        exe=shutil.which("python3.12")
        if not exe:
            raise ValueError("Pinned archive requires python3.12 on PATH for byte-exact replay")
        return str(Path(exe).absolute())
    return sys.executable

def sha(b):return hashlib.sha256(b).hexdigest()
def path(base,loc):
    p=(base/loc).resolve()
    if not p.is_relative_to(ROOT) or not p.exists():raise ValueError(f"invalid path: {loc}")
    return p
EPUB_STUDIO=("RE-ARCHIVE-EPUB-001","0.2.0",
             "89b37c4dcb34357c84d7159338073db833cf0955c48dce9f80410bf8ecfe7765")
def verify_package(r):
    key=(r["project_id"],r["version"])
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
        exe=test_python(*key,archive_hash)
        env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"}
        if (*key,archive_hash)==EPUB_STUDIO:
            # Both documented entry points. The studio integration script
            # executes assertions directly and has no unittest.TestCase.
            import time
            deadline=time.monotonic()+timeout
            subprocess.run([exe,"-B","test_studio.py"],cwd=checkout,check=True,timeout=timeout,env=env)
            subprocess.run([exe,"-B","-m","unittest","-v"],cwd=checkout/"legacy",
                           check=True,timeout=max(0,deadline-time.monotonic()),env=env)
        else:
            subprocess.run([exe,"-m","unittest","-q"],cwd=checkout,check=True,timeout=timeout,env=env)
    path(ROOT,r["project_page"])
    path(ROOT,r["version_page"])


def verify():
    p=json.loads((ROOT/"publication/index.json").read_text(encoding="utf-8"))
    if p["schema"]!="rivers-era.release-index.v1":raise ValueError("wrong schema")
    seen=set()
    for r in p["releases"]:
        key=(r["project_id"],r["version"])
        if key in seen:raise ValueError(f"duplicate version: {key}")
        seen.add(key)
    # Each suite has its own temporary checkout. Consume every result so
    # exceptions in either worker still fail the release gate.
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=2) as pool:
        for _ in pool.map(verify_package,p["releases"]):
            pass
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
