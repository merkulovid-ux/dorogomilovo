"""Run in the project root after capturing the saved scene and Player."""
from pathlib import Path
import hashlib,json
from PIL import Image,ImageChops,ImageStat
root=Path("Evidence/Sprint27")
d=root/"Visual"
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(skip=None):
    original=json.loads((root/'original.json').read_text('utf-8-sig'))
    assert sha(Path('Assets/Game/Scenes/DistrictUnifiedV41.unity'))==original['Hash'].lower()
    views=json.loads((d/'views.json').read_text())['views']
    assert len({v['name'] for v in views})==len(views)==24
    assert views==json.loads((d/'preview.json').read_text())['views']
    for log,marker in [('save','S27_SAVED 15'),('reload','S27_REOPENED 24'),('build','S27_BUILT'),('player','S27_PLAYER_OK Sprint27District 24 Direct3D11')]:
        text=(d/(log+'.log')).read_text('utf8',errors='replace')
        assert marker in text and 'NullReferenceException' not in text and 'Device Removed' not in text,log
    errors={}
    for v in views:
        name=v['name']
        frames=[]
        for prefix in 'bup':
            f=d/f'{prefix}_{name}.png'
            if skip==f.name:raise FileNotFoundError(f)
            im=Image.open(f).convert('RGB')
            assert im.size==(900,720) and max(ImageStat.Stat(im).stddev)>3,f
            frames.append(im)
        errors[name]=round(sum(ImageStat.Stat(ImageChops.difference(*frames[1:])).mean)/3,3)
    assert ImageChops.difference(Image.open(d/'u_G.png').convert('RGB'),Image.open(d/'u_G_opaque.png').convert('RGB')).getbbox()
    return errors
if __name__=='__main__':
    errors=check()
    try:check('p_F.png')
    except FileNotFoundError as e:assert str(e).endswith('p_F.png')
    else:raise AssertionError('missing shot accepted')
    print('72 frames, negative test passed',errors)
    (root/'differences.json').write_text(json.dumps(errors,indent=2))

    files=[Path('Assets/Game/Scenes/Sprint27District.unity'),Path('Assets/Game/Scenes/DistrictUnifiedV41.unity'),
           Path('Builds/Sprint27/Berezhki.exe'),Path('Builds/Sprint27/Berezhki_Data/level0'),
           d/'District27.blend',d/'preview.json',d/'views.json',root/'after.json',root/'axes.json',
           *sorted(d.glob('*.png')),*sorted(d.glob('*.log'))]
    manifest=root/'manifest.sha256'
    current=''.join(f'{sha(f)}  {f.as_posix()}\n' for f in files)
    if manifest.exists():assert manifest.read_text()==current,'hash mismatch'
    else:manifest.write_text(current)
