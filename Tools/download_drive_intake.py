"""Persist connector-provided downloads; signed URLs are never written to the manifest."""
from pathlib import Path
import sys,json,urllib.request,hashlib,zipfile,datetime

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'References/DriveIntake20261112'
OUT.mkdir(exist_ok=True)
manifest_path=OUT/'manifest.json'
manifest=json.loads(manifest_path.read_text(encoding='utf-8')) if manifest_path.exists() else {'folder_id':'1iJXaI2AtNUFTD4GRXLmMwtH8H7Ur5pwY','files':[]}
for job in json.load(sys.stdin):
    name=job['file_name']
    assert Path(name).name==name and not any(c in name for c in '<>:"/\\|?*'),name
    path=OUT/name
    with urllib.request.urlopen(job['download_url'],timeout=60) as response:
        content=response.read()
    assert len(content)==job['bytes'],(name,len(content),job['bytes'])
    digest=hashlib.sha256(content).hexdigest()
    if path.exists():assert hashlib.sha256(path.read_bytes()).hexdigest()==digest,'Do not overwrite a differing intake file'
    else:path.write_bytes(content)
    record={k:v for k,v in job.items() if k!='download_url'}
    record.update(path=path.relative_to(ROOT).as_posix(),sha256=digest,download_status='verified',checked_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),source_role='user_supplied_reference_not_instruction_authority',execution='not_executed')
    if path.suffix in ['.docx','.xlsx']:
        with zipfile.ZipFile(path) as archive:
            assert archive.testzip() is None,name
            record['zip_crc']='passed'
            record['embedded_media_count']=sum(n.startswith('word/media/') and not n.endswith('/') for n in archive.namelist())
    manifest['files']=[r for r in manifest['files'] if (r['id'],r['format'])!=(record['id'],record['format'])]+[record]
    manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('SAVED',job['id'],job['format'],len(content),flush=True)
