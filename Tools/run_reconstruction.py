"""Run project reconstruction scripts with the already installed Blender Python.
Usage: <Blender python.exe> Tools/run_reconstruction.py Tools/some_script.py [args]
Avoids the broken external C:/Python313 base without changing Blender/site-packages.
"""
import sys,runpy
from pathlib import Path
R=Path(__file__).resolve().parents[1]
for folder in ['Tools/.venv-reconstruction/Lib/site-packages','Tools/open3d_vendor']:
 p=R/folder
 if p.exists():sys.path.insert(0,str(p))
script=Path(sys.argv[1]).resolve();assert script.is_relative_to(R)
sys.argv=sys.argv[1:];sys.path.insert(0,str(script.parent));runpy.run_path(str(script),run_name='__main__')
