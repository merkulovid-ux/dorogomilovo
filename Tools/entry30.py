import sys,json
from pathlib import Path
import numpy as np
from PIL import Image

root=Path(sys.argv[1])
assert (root/'exit.txt').read_text().strip()=='0'
log=(root/'player.log').read_text(errors='replace')
assert 'Exception:' not in log and 'Shader error' not in log
sheet=Image.new('RGB',(900,540))
results={}
for i in range(6):
    for j,d in enumerate(['approach','near']):
        key=f'E{6-i}_{d}'
        def read(suffix):
            return Image.open(root/f'p_{key}{suffix}.png').convert('RGB')
        im=read('')
        assert im.size==(900,720)
        sheet.paste(im.resize((225,180)),(i%2*450+j*225,i//2*180))
        def lum(s):
            return np.array(read(s).convert('L'),dtype=float)
        full=lum('')
        error=float(abs(full-lum('_restore')).mean())
        assert error<0.05,(key,error)
        areas={'wall':(253,174,350,380),'door':(402,299,425,370),'transom':(383,172,433,219),'floor':(363,508,533,562),'lens':(433,98,465,133)} if not j else {'wall':(108,150,264,392),'door':(376,262,411,355),'transom':(343,37,439,141),'floor':(360,550,540,652)}
        samples={'restore_mae':error}
        for state in ['', '_unlit','_noLens']+(['_bare'] if i<2 else []):
            l=lum(state)
            samples[state or 'on']={k:round(float(l[y:b,x:a].mean()),2) for k,(x,y,a,b) in areas.items()}
        results[key]=samples
        print(key,samples['on'])
sheet.save(root/'all.jpg',quality=95)
(root/'entry.json').write_text(json.dumps(results,indent=2))
