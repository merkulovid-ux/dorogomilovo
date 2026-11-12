"""Local content-addressed media snapshots and isolated restore; no remote operations."""
import argparse,hashlib,json,shutil,subprocess,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];STORE=ROOT/'.local-versions';ROOTS=['ArtSource','References','Assets','Packages','ProjectSettings']
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
 return h.hexdigest()
def snap(name):
 if not re.fullmatch(r'[A-Za-z0-9_-]+',name):raise ValueError('Simple snapshot name required')
 target=STORE/'manifests'/(name+'.json')
 if target.exists():raise FileExistsError(target)
 files=sorted({p for root in ROOTS for p in (ROOT/root).rglob('*') if p.is_file() and '__pycache__' not in p.parts})
 total=sum(p.stat().st_size for p in files)
 if shutil.disk_usage(ROOT).free<total+2*1024**3:raise RuntimeError('Insufficient headroom for snapshot')
 objects=STORE/'objects';objects.mkdir(parents=True,exist_ok=True);records=[];new_bytes=0
 for p in files:
  stat=p.stat();digest=sha(p);obj=objects/digest
  if not obj.exists():
   tmp=objects/(digest+'.partial');shutil.copyfile(p,tmp)
   if sha(tmp)!=digest:raise RuntimeError('Copy integrity failed: '+str(p))
   tmp.replace(obj);new_bytes+=stat.st_size
  elif sha(obj)!=digest:raise RuntimeError('Stored object corrupted: '+digest)
  if p.stat().st_size!=stat.st_size or p.stat().st_mtime_ns!=stat.st_mtime_ns:raise RuntimeError('Source changed during snapshot: '+str(p))
  records.append({'path':p.relative_to(ROOT).as_posix(),'sha256':digest,'bytes':stat.st_size})
 git_result=subprocess.run(['git','rev-parse','--verify','HEAD'],cwd=ROOT,capture_output=True,text=True);commit=git_result.stdout.strip() if git_result.returncode==0 else None
 result={'name':name,'roots':ROOTS,'files':records,'file_count':len(records),'total_bytes':total,'new_object_bytes':new_bytes,'source_commit':commit,'limits':'Same-disk local version store; not off-device disaster backup. No remote/upload configured.'}
 target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k!='files'}))
def restore(name,relative):
 if not re.fullmatch(r'[A-Za-z0-9_-]+',name):raise ValueError('Simple snapshot name required')
 d=json.loads((STORE/'manifests'/(name+'.json')).read_text(encoding='utf-8'));r=next(r for r in d['files'] if r['path']==relative);base=(STORE/'restored'/name).resolve();dest=(base/relative).resolve()
 if not dest.is_relative_to(base):raise ValueError('Unsafe restore path')
 source=STORE/'objects'/r['sha256']
 if sha(source)!=r['sha256']:raise RuntimeError('Stored object integrity failed')
 dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dest);assert sha(dest)==r['sha256'];print(json.dumps({'restored':str(dest),'sha256':r['sha256'],'verified':True,'production_overwritten':False}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('action',choices=['snapshot','restore']);p.add_argument('name');p.add_argument('path',nargs='?');a=p.parse_args()
 if a.action=='snapshot':snap(a.name)
 else:restore(a.name,a.path)
