"""Verify a source/render pair against a recorded snapshot, without accepting likeness."""
from pathlib import Path
import hashlib,json,argparse
ROOT=Path(__file__).resolve().parents[1]
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def verify(record,root=ROOT):
    for field in ('source','render'):
        path=(root/record[field]).resolve()
        if not path.is_relative_to(root.resolve()):raise ValueError('Path outside project')
        if not path.is_file():return {'status':'missing','field':field}
        if digest(path)!=record[field+'_sha256']:return {'status':'stale','field':field}
    return {'status':'current','version':record['version'],'camera_mode':record['camera_mode'],'likeness_acceptance':'not_inferred'}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('manifest');a=p.parse_args()
    result=verify(json.loads(Path(a.manifest).read_text(encoding='utf-8')))
    print(json.dumps(result));raise SystemExit(0 if result['status']=='current' else 1)
