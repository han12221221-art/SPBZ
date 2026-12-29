"""Restore a pinned GitHub source archive or open an offline copy. No upstream code runs."""
from pathlib import Path,PurePosixPath
import hashlib,os,zipfile,re,urllib.request as req
import json,sys,concurrent.futures,shutil,argparse,time
BASE=Path(__file__).resolve().parents[1]
def safe(name):
    parts=name.split('/')
    return all(not (s in ('','.','..') or s.casefold()=='.git' or re.search(r'[\\:?*"<>|\x00-\x1f]|[. ]$',s) or re.fullmatch(r'(?i)(con|prn|aux|nul|com\d|lpt\d)(\..*)?',s)) for s in parts)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def unpack(z,root,skip_first=True):
    if not root.resolve().is_relative_to(BASE.resolve()):raise ValueError(root)
    root.mkdir(exist_ok=True,parents=True)
    root=root.resolve()
    if os.name=="nt":root=Path('\\\\?\\'+str(root))
    count=0;extra=[];seen=set()
    for f in z.infolist():
        if f.is_dir():continue
        name=f.filename.partition('/')[2] if skip_first else f.filename
        if (f.external_attr>>16)&0o170000==0o120000 or not safe(name) or name.casefold() in seen:
            extra.append(name);continue
        seen.add(name.casefold());p=root/name
        if p.exists():
            if p.is_symlink() or p.is_dir():raise ValueError('Untrusted destination '+str(p))
            if p.stat().st_size!=f.file_size:raise ValueError('Different existing file '+str(p))
            count+=1;continue
        p.parent.mkdir(exist_ok=True,parents=True)
        if not p.parent.resolve().is_relative_to(root):raise ValueError(str(p))
        with z.open(f) as src,p.open('xb') as dest:shutil.copyfileobj(src,dest)
        count+=1
    return count,extra
def restore(r,mode='source'):
    full=mode=='source'
    key=r['folder'];assert safe(key) and re.fullmatch(r'[\w.-]+/[\w.-]+',r['repo']) and re.fullmatch('[0-9a-f]{40}',r['commit'])
    source=BASE/('源码包' if full else '技能包')/(key+'.zip')
    if not full and not r.get('pack'):return
    if full and not source.is_file():
        source.parent.mkdir(exist_ok=True,parents=True)
        url=f"https://codeload.github.com/{r['repo']}/zip/{r['commit']}"
        part=source.with_suffix('.download')
        with req.urlopen(url,timeout=180) as resp,part.open('wb') as f:shutil.copyfileobj(resp,f,1024*1024)
        with zipfile.ZipFile(part) as z:
            if z.comment.decode()!=r['commit'] or z.testzip() is not None:raise ValueError('Check failed')
        part.rename(source)
    if not full and sha(source)!=r['pack']:raise ValueError('Skill bundle checksum mismatch')
    target=BASE/('源码' if full else '技能')/key
    with zipfile.ZipFile(source) as z:
        if full and z.comment.decode()!=r['commit']:raise ValueError("Commit mismatch")
        n,omitted=unpack(z,target,full)
    print(r['id'],r['repo'],n,'files.',len(omitted),'archive-only',flush=True)
    return {'unpacked':n,'archive_only':omitted}
if __name__=='__main__':
    arg=argparse.ArgumentParser(description='python scripts/archive.py skills 或 source [项目编号 ...]')
    arg.add_argument('type',choices=['skills','source']);arg.add_argument('ids',nargs='*',type=int)
    a=arg.parse_args();rows=json.loads((BASE/'清单/projects.json').read_text('utf8'))
    for row in rows:
        if not a.ids or row['id'] in a.ids:restore(row,a.type)
