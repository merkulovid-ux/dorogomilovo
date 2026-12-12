from pathlib import Path
import numpy as np
from PIL import Image

def inspect(root,prefix):
    for name in ['A','A_road','C']:
        def rgb(key):
            frame=Image.open(root/f'{prefix}_{name}_{key}.png').convert('RGB')
            assert frame.size==(900,720)
            return np.array(frame,dtype=float)
        delta=rgb('night')-rgb('off')
        snow=delta[576:].mean(axis=(0,1))
        print(name,'bottom RGB',snow.round(2),'mean absolute',round(abs(delta).mean(),3))
        if name=='C':
            assert abs(delta).mean()<.5
        else:
            assert snow[2]>snow[1]>snow[0]>2

if __name__=='__main__':
    import sys
    inspect(Path('Evidence/Sprint28/Visual'),'p' if '--player' in sys.argv else 'u')
