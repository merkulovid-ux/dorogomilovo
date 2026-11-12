"""Compile against installed Unity reference assemblies without launching the editor.
This is a C# compilation check, not a Unity import/build or gameplay test.
"""
from pathlib import Path
import os
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get('UNITY_EDITOR_DATA', str(Path.home() / 'AppData/Local/UnityEditors/6000.0.73f1/Editor/Data')))
(ROOT / 'Evidence').mkdir(exist_ok=True)
refs = list((DATA / 'NetStandard/ref/2.1.0').glob('*.dll')) + list((DATA / 'Managed/UnityEngine').glob('*.dll'))

def compile_group(group, references):
    args = ['-nologo', '-target:library', '-langversion:9', '-nostdlib+', f'-out:Evidence/Dorogomilovo.{group}.dll']
    args += [f'-r:{p}' for p in references]
    args += [str(p) for p in (ROOT / f'Assets/Game/{group}').glob('*.cs')]
    run = subprocess.run([str(DATA / 'NetCoreRuntime/dotnet.exe'), str(DATA / 'DotNetSdkRoslyn/csc.dll')] + args, cwd=ROOT, capture_output=True, text=True)
    report = run.stdout + run.stderr + f'\nEXIT={run.returncode}\n'
    (ROOT / f'Evidence/{group.lower()}-compile.txt').write_text(report, encoding='utf-8')
    print(group, report)
    return run.returncode

if compile_group('Runtime', refs):
    raise SystemExit(1)
refs += [p for p in (DATA / 'Managed').glob('UnityEditor*.dll') if p.name != 'UnityEditor.dll']
refs += list((DATA / 'Resources/PackageManager/ProjectTemplates/libcache/com.unity.template.3d-cross-platform-17.0.12/ScriptAssemblies').glob('Unity.*.dll'))
refs += [ROOT / 'Evidence/Dorogomilovo.Runtime.dll']
raise SystemExit(compile_group('Editor', refs))
