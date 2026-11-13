# Local reconstruction toolchain — verified14.11.2026

Use existing Blender Python3.13.13 with `Tools/run_reconstruction.py` to run project scripts. External C:/Python313/python.exe is currently absent; do not use the broken venv launcher. Wrapper adds project-owned package directories for this process only; no Blender globalsite changes or networkservice starts.

Example PowerShell:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe' Tools/run_reconstruction.py Tools/check_open3d_reconstruction.py
```

| Tool | Verified result | Boundary |
|---|---|---|
| fSpy desktop + importer1.0.3 | Existing desktop found; officialfixture imports/updates actual Blender5.2camera | House camera calibration not done |
| BlenderGIS | Existing addon, actual offlineEPSG3857 origin state | Raster/GDAL/onlineoperators not tested |
| PyCOLMAP4.2.1 | Existing CPU-capablePythonbinding imports under repairedrunner | Real-photo sparse reconstruction not yet performed |
| Open3D0.20.0 | Newly installed project Tools/open3d_vendor; actualgaragegeometry connected/closed +CPU ICP control passes | Syntheticshift control does not establish source-photo alignment |

Full receipts: Evidence/ToolIntegration20261114/blender-addons.json and open3d-check.json. Installation log open3d-existing-runtime.log. Re-running installers is unnecessary once these actual imports work.

NVIDIA-only training stacks (TRELLIS/NeRF) are deferred on current IntelUHD hardware, not installed or claimed working. VGGT weightterms and hardware need separate evaluation. No trials/card/payments, no external photo uploads. Open3D/SfM geometry must remain separate from measured source truth and accepted architectural model.
