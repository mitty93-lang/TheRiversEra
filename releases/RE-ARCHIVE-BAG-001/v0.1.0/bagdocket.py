"""Verify archived BagIt payload bytes and Payload-Oxum without extracting."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import stat
from zipfile import BadZipFile, ZipFile

def audit(path):
    if path.stat().st_size > 16_000_000:
        raise ValueError('archive exceeds 16 MB')
    with ZipFile(path) as z:
        files = {}
        members = z.infolist()
        if len(members) > 2048 or sum(i.file_size for i in members) > 32_000_000:
            raise ValueError('archive member limit exceeded')
        seen = set()
        for info in members:
            name = info.orig_filename
            canonical = name.rstrip('/')
            if (name != info.filename or canonical in seen or '\\' in name or ':' in name
                or any(c in ('','.','..') for c in canonical.split('/'))
                or any(ord(c)<32 or ord(c)==127 for c in name)
                or stat.S_IFMT(info.external_attr>>16) not in (0, stat.S_IFREG,stat.S_IFDIR)):
                raise ValueError('unsupported or duplicate ZIP member name/type')
            if info.flag_bits & 1:
                raise ValueError('encrypted members are unsupported')
            seen.add(canonical)
            if not info.is_dir():
                files[name]=info
        if 'fetch.txt' in files:
            raise ValueError('fetch bags are outside the offline profile')
        def tag(name):
            if name not in files or files[name].file_size>512_000:
                raise ValueError(f'missing or oversized {name}')
            return z.read(files[name]).decode('utf-8')
        decl = tag('bagit.txt').splitlines()
        if decl != ['BagIt-Version: 1.0','Tag-File-Character-Encoding: UTF-8']:
            raise ValueError('expected a UTF-8 BagIt 1.0 declaration')
        manifest = {}
        for line in tag('manifest-sha256.txt').splitlines():
            m=re.fullmatch(r'([0-9a-fA-F]{64})[ \t]+(data/[^\t]+)',line)
            if not m:
                raise ValueError('invalid SHA-256 manifest line')
            digest, key = m.groups()
            if key in manifest or '%' in key:
                raise ValueError('duplicate or percent-encoded manifest path')
            manifest[key] = digest.lower()
        actual = {n for n in files if n.startswith('data/')}
        if set(manifest)!=actual or not actual:
            raise ValueError('SHA-256 manifest does not cover the exact nonempty payload')
        total=0
        for name, digest in manifest.items():
            h=sha256()
            with z.open(files[name]) as stream:
                while block:=stream.read(65536):
                    total+=len(block)
                    if total>32_000_000:
                        raise ValueError('expanded payload too large')
                    h.update(block)
            if h.hexdigest()!=digest:
                raise ValueError('payload SHA-256 does not match')
        oxum=f'{total}.{len(actual)}'
        declared=None
        if 'bag-info.txt' in files:
            matches=[s for s in tag('bag-info.txt').splitlines() if s.lower().startswith('payload-oxum:')]
            if matches:
                if len(matches)!=1 or not re.fullmatch(r'[0-9]{1,12}\.[0-9]{1,12}',matches[0].split(':',1)[1].strip()):
                    raise ValueError('invalid Payload-Oxum')
                declared=matches[0].split(':',1)[1].strip()
                if tuple(map(int,declared.split('.'))) != (total,len(actual)):
                    raise ValueError('Payload-Oxum does not match observed bytes and count')
        return dict(verified_files=len(actual),payload_bytes=total,computed_oxum=oxum,declared_oxum=declared)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path)
    a=p.parse_args()
    try:
        r=audit(a.input)
    except (OSError,ValueError,BadZipFile,RuntimeError,NotImplementedError) as exc:
        p.exit(2,f'bagdocket: {exc}\n')
    print(json.dumps(r,indent=2))

if __name__=='__main__':
    main()
