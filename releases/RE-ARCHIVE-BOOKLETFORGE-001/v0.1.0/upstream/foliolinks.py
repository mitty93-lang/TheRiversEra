"""Review the internal package, manifest and reading order of EPUB ZIP files."""
import argparse
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZIP_STORED, ZipFile

OCF='{urn:oasis:names:tc:opendocument:xmlns:container}'
OPF='{http://www.idpf.org/2007/opf}'

def path_key(path):
    if (not path or '\\' in path or ':' in path or any(ord(c)<32 for c in path)
        or any(p in ('','.','..') for p in path.split('/'))):
        raise ValueError('invalid archive-relative resource path')
    return path

def resolve(base, raw):
    if re.search(r'%(?![0-9a-fA-F]{2})',raw) or re.search(r'%2f|%5c',raw,re.I):
        raise ValueError('malformed or encoded resource separator')
    parsed=urlsplit(raw)
    if parsed.scheme or parsed.netloc or '?' in raw or '#' in raw:
        raise ValueError('only local manifest paths are supported')
    path=unquote(parsed.path,encoding='utf-8',errors='strict')
    if path.startswith('/'):
        raise ValueError('absolute resource path is unsupported')
    dest=base.split('/')[:-1]
    for seg in path.split('/'):
        if seg=='.':
            continue
        if seg=='..':
            if not dest:
                raise ValueError('manifest link escapes archive root')
            dest.pop()
        else:
            dest.append(seg)
    return path_key('/'.join(dest))

def audit(path):
    if path.stat().st_size>32_000_000:
        raise ValueError('archive exceeds 32 MB')
    with ZipFile(path) as z:
        entries=z.infolist()
        if len(entries)>4096 or sum(x.file_size for x in entries)>128_000_000:
            raise ValueError('archive member limits exceeded')
        files={}
        for e in entries:
            if e.orig_filename!=e.filename or e.flag_bits&1:
                raise ValueError('unsupported archive member')
            k=path_key(e.filename.rstrip('/') if e.is_dir() else e.filename)
            if k in files:
                raise ValueError('duplicate archive member')
            files[k]=e
        if (not entries or entries[0].filename!='mimetype' or entries[0].compress_type!=ZIP_STORED
            or entries[0].extra or entries[0].file_size!=20 or z.read(entries[0])!=b'application/epub+zip'):
            raise ValueError('mimetype must be the first stored member with exact EPUB bytes and no extra field')
        def xml(name):
            entry=files.get(name)
            if not entry or entry.is_dir() or entry.file_size>256_000:
                raise ValueError('missing or oversized XML package file')
            data=z.read(entry).decode('utf-8')
            if re.search(r'<!\s*(DOCTYPE|ENTITY)\b',data,re.I):
                raise ValueError('XML declarations with DTD/entities are outside this profile')
            return ET.fromstring(data)
        container=xml('META-INF/container.xml')
        if container.tag!=OCF+'container':
            raise ValueError('unexpected OCF namespace')
        rfs=container.findall(OCF+'rootfiles/'+OCF+'rootfile')
        if len(rfs)!=1 or rfs[0].get('media-type')!='application/oebps-package+xml':
            raise ValueError('expected a single OCF package rootfile')
        root=path_key(rfs[0].get('full-path',''))
        if root.startswith('META-INF/') or root=='mimetype':
            raise ValueError('package path refers to reserved container data')
        doc=xml(root)
        if doc.tag!=OPF+'package':
            raise ValueError('unexpected package namespace')
        manifest=doc.find(OPF+'manifest')
        spine=doc.find(OPF+'spine')
        if manifest is None or spine is None:
            raise ValueError('package requires manifest and spine')
        items={}
        for item in manifest.findall(OPF+'item'):
            i=item.get('id')
            if not i or i in items or not item.get('href'):
                raise ValueError('manifest item ID or href is missing or duplicated')
            target=resolve(root,item.get('href'))
            e=files.get(target)
            if target=='mimetype' or target.startswith('META-INF/') or not e or e.is_dir():
                raise ValueError('manifest target is absent or reserved')
            items[i]=target
        order=[]
        for row in spine.findall(OPF+'itemref'):
            i=row.get('idref')
            if i not in items:
                raise ValueError('spine references an unknown manifest ID')
            order.append(items[i])
        if not order:
            raise ValueError('spine is empty')
        return dict(package=root,manifest_resources=len(items),reading_order=order)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path)
    a=p.parse_args()
    try:
        r=audit(a.input)
    except (OSError,ValueError,BadZipFile,ET.ParseError,RuntimeError,NotImplementedError) as exc:
        p.exit(2,f'foliolinks: {exc}\n')
    print(json.dumps(r,indent=2))

if __name__=='__main__':
    main()
