"""Download publicly observed photo URLs, retaining provenance and failures."""
from pathlib import Path
import concurrent.futures
import hashlib
import io
import json
import urllib.request
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'References/PhotoExpansion20261110/root'
rows=[]
for file in OUT.glob('*_sources.json'):
    rows.extend(json.loads(file.read_text(encoding='utf-8')))
prior=json.loads((OUT/'manifest.json').read_text(encoding='utf-8')) if (OUT/'manifest.json').exists() else []
cached={r['image_url']:r for r in prior if r.get('local_file') and (ROOT/r['local_file']).exists()}
rows=list({r['image_url']:r for r in rows}.values())

def get(item):
    if item['image_url'] in cached:return cached[item['image_url']]
    r=dict(item)
    try:
        req=urllib.request.Request(r['image_url'],headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req,timeout=25) as response:blob=response.read(15000001)
        assert len(blob)<15000000
        im=Image.open(io.BytesIO(blob));im.verify();im=Image.open(io.BytesIO(blob))
        h=hashlib.sha256(blob).hexdigest();file=OUT/('ya-'+h[:16]+'.jpg');file.write_bytes(blob)
        r.update(local_file=str(file.relative_to(ROOT)),sha256=h,size=list(im.size),rights='reference_only; author rights retained; redistribution not inferred',review_status='pending_visual_review',object='source_gallery_candidate')
    except Exception as exc:r['error']=type(exc).__name__+': '+str(exc)[:150]
    return r

with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:results=list(pool.map(get,rows))
(OUT/'manifest.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Downloaded',sum('local_file'in r for r in results),'of',len(results))
