"""ReviewDesk Handoff: portable, explicit, offline document review."""
# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import argparse, hashlib, io, json, os, re, sqlite3, stat, shutil, sys, tempfile, zipfile
from contextlib import ExitStack, closing
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'upstream'))
import studio
CREDIT=studio.CREDIT
SCHEMA='reviewdesk.handoff.v1'
LIMIT=32; MAX_ZIP=2*1024*1024; MAX_JSON=32768
sha=lambda b:hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode()
def strict_json(b):
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d:raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    return json.loads(b,object_pairs_hook=unique)
def names_checked(names):
    if not isinstance(names,list) or not 1<=len(names)<=LIMIT:raise ValueError('select 1 to 32 documents')
    for n in names:studio.ident(n)
    if len({n.casefold() for n in names})!=len(names):raise ValueError('duplicate document names ignoring case')
    return sorted(names)
def current(root,names):
    root=studio.workspace(root); names=names_checked(names)
    result={}
    # Hold every SQLite RESERVED lock through the complete collection.
    # This serializes against the upstream's BEGIN IMMEDIATE writes.
    with ExitStack() as stack:
        for name in names:
            p=studio.doc(root,name)
            db=stack.enter_context(closing(sqlite3.connect(p,timeout=2,isolation_level=None)))
            db.execute('BEGIN IMMEDIATE')
            stack.callback(db.rollback)
            row=db.execute('SELECT revision,text FROM doc WHERE single=1').fetchone()
            if row is None:raise ValueError('document missing')
            rev,txt=row
            if type(rev)!=int or not 0<=rev<=10**9 or not isinstance(txt,str) or len(txt)>4096:raise ValueError('invalid document')
            b=txt.encode('utf-8')
            if len(b)>16384:raise ValueError('document exceeds byte limit')
            result[name]=(rev,b)
    return result
def manifest(snapshots):
    return {'schema':SCHEMA,'documents':[{'name':n,'revision':r,'bytes':len(b),'sha256':sha(b),'member':'documents/'+n+'.txt'} for n,(r,b) in sorted(snapshots.items())]}
def preview(root,names):
    snaps=current(root,names); m=manifest(snaps)
    # The visible text and revision are exactly the bytes bound by the manifest.
    return {'manifest':m,'confirmation':sha(enc(m)),'display':[{'name':n,'revision':r,'text':b.decode()} for n,(r,b) in snaps.items()]}
def safe_write(dest,b):
    dest=Path(dest)
    if dest.exists() or dest.is_symlink():raise FileExistsError('output exists')
    # Publish a fully written regular file using exclusive hard-link.
    fd,name=tempfile.mkstemp(prefix='.handoff-',dir=dest.parent)
    try:
        with os.fdopen(fd,'wb') as f:f.write(b);f.flush();os.fsync(f.fileno())
        os.link(name,dest)
    finally:os.unlink(name)
def package_bytes(snaps):
    m=manifest(snaps); bio=io.BytesIO()
    payload={'MANIFEST.json':enc(m)}
    payload.update({'documents/'+n+'.txt':b for n,(r,b) in snaps.items()})
    with zipfile.ZipFile(bio,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,b in sorted(payload.items()):
            info=zipfile.ZipInfo(name,(2026,12,24,0,0,0));info.external_attr=0o100644<<16
            z.writestr(info,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    return bio.getvalue()
def create(root,names,confirmation,dest):
    snaps=current(root,names); m=manifest(snaps)
    if confirmation!=sha(enc(m)):raise ValueError('approval does not match current selected snapshots')
    b=package_bytes(snaps);safe_write(dest,b)
    return {'file':str(dest),'bytes':len(b),'sha256':sha(b),'documents':m['documents']}
def verify(path):
    path=Path(path)
    if path.is_symlink() or not path.is_file():raise ValueError('regular archive required')
    with path.open('rb') as f: raw=f.read(MAX_ZIP+1)
    if len(raw)>MAX_ZIP:raise ValueError('archive too large')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        entries=z.infolist()
        if not 2<=len(entries)<=LIMIT+1 or len({x.filename.casefold() for x in entries})!=len(entries):raise ValueError('duplicate or invalid members')
        for e in entries:
            if e.is_dir() or e.flag_bits&1 or e.compress_type not in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED) or stat.S_IFMT(e.external_attr>>16) not in (0,stat.S_IFREG) or e.file_size>MAX_JSON:raise ValueError('unsupported archive member')
        m_bytes=z.read('MANIFEST.json')
        m=strict_json(m_bytes)
        if not isinstance(m,dict) or set(m)!={'schema','documents'} or m['schema']!=SCHEMA or not isinstance(m['documents'],list):raise ValueError('manifest schema mismatch')
        if not all(isinstance(x,dict) and set(x)=={'name','revision','bytes','sha256','member'} for x in m['documents']):raise ValueError('manifest record fields mismatch')
        names=names_checked([x['name'] for x in m['documents']])
        result={}
        for x in m['documents']:
            n=x['name'];r=x['revision'];member='documents/'+n+'.txt'
            if x['member']!=member or type(r)!=int or not 0<=r<=10**9 or type(x['bytes'])!=int or not 0<=x['bytes']<=16384:raise ValueError('invalid manifest record')
            b=z.read(member)
            if len(b)!=x['bytes'] or sha(b)!=x['sha256'] or len(b.decode('utf-8'))>4096:raise ValueError('document digest or size mismatch')
            result[n]=(r,b)
        if set(z.namelist())!={'MANIFEST.json',*('documents/'+n+'.txt' for n in names)} or m!=manifest(result) or m_bytes!=enc(m):raise ValueError('unexpected members or noncanonical manifest')
    return {'sha256':sha(raw),'bytes':len(raw),'manifest':m},result
def disposition(local,incoming):
    if local is None:return 'missing'
    return 'identical' if local[1]==incoming[1] else 'different'
def compare(root,path):
    rec,incoming=verify(path); root=studio.workspace(root)
    localpaths=list((root/'documents').glob('*.sqlite'))
    localnames={p.stem.casefold():p.stem for p in localpaths}
    if len(localnames)!=len(localpaths):raise ValueError('workspace contains case-colliding names')
    selected=[localnames[n.casefold()] for n in incoming if n.casefold() in localnames]
    local=current(root,selected) if selected else {}
    return {'package_sha256':rec['sha256'],'documents':[{'name':n,'incoming_revision':r,'local_name':localnames.get(n.casefold()),'local_revision':local.get(localnames.get(n.casefold()),(None,b''))[0],'status':disposition(local.get(localnames.get(n.casefold())),(r,b))} for n,(r,b) in sorted(incoming.items())]}
def restore(path,root,confirmation):
    rec,incoming=verify(path)
    if confirmation!=rec['sha256']:raise ValueError('restore must match inspected archive digest')
    root=Path(root)
    root.mkdir(mode=0o700)
    # This exclusive destination was created by this operation. Clean up only it on error.
    try:
        (root/'documents').mkdir(mode=0o700);(root/'exports').mkdir(mode=0o700)
        for n,(r,b) in incoming.items():
            p=root/'documents'/(n+'.sqlite')
            with p.open('xb'):pass
            studio.execute(p,{'op':'init','text':b.decode()})
        safe_write(root/'HANDOFF-ORIGIN.json',enc(rec))
        # Publish the workspace marker last, so partial restore is never accepted as a workspace.
        safe_write(root/'STUDIO.json',b'{"schema":"reviewdesk.studio.v2"}\n')
    except Exception:
        shutil.rmtree(root)
        raise
    return {'workspace':str(root),'documents':len(incoming),'origin':rec}
def guided(root,names,dest):
    p=preview(root,names)
    print(json.dumps(p,ensure_ascii=True,indent=2),file=sys.stderr)
    chosen=studio.scan(['Cancel','Approve exact document handoff'])
    if chosen!=1:return {'status':'cancelled'}
    return create(root,names,p['confirmation'],dest)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    q=p.add_subparsers(dest='action',required=True)
    x=q.add_parser('preview');x.add_argument('workspace');x.add_argument('names',nargs='+')
    x=q.add_parser('create');x.add_argument('workspace');x.add_argument('output');x.add_argument('confirmation');x.add_argument('names',nargs='+')
    x=q.add_parser('guided');x.add_argument('workspace');x.add_argument('output');x.add_argument('names',nargs='+')
    x=q.add_parser('verify');x.add_argument('archive')
    x=q.add_parser('compare');x.add_argument('workspace');x.add_argument('archive')
    x=q.add_parser('restore');x.add_argument('archive');x.add_argument('workspace');x.add_argument('confirmation')
    a=p.parse_args(); print(CREDIT,file=sys.stderr)
    try:
        if a.action=='preview':r=preview(a.workspace,a.names)
        elif a.action=='create':r=create(a.workspace,a.names,a.confirmation,a.output)
        elif a.action=='guided':r=guided(a.workspace,a.names,a.output)
        elif a.action=='verify':r=verify(a.archive)[0]
        elif a.action=='compare':r=compare(a.workspace,a.archive)
        else:r=restore(a.archive,a.workspace,a.confirmation)
        print(json.dumps(r,ensure_ascii=True,indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,OSError,UnicodeError,RuntimeError,sqlite3.Error,zipfile.BadZipFile) as e:p.exit(2,ascii(str(e))+'\n')
if __name__=='__main__':main()
