from pathlib import Path
import json, subprocess
ROOT=Path(__file__).resolve().parents[1]
DATA=Path.home()/'AppData/Local/UnityEditors/6000.0.73f1/Editor/Data'
runtime=DATA/'NetCoreRuntime/shared/Microsoft.NETCore.App/6.0.21'
args=['-nologo','-target:exe','-nostdlib+','-out:Evidence/DomainChecks.dll']
args += [f'-r:{runtime/name}' for name in ['System.Private.CoreLib.dll','System.Runtime.dll','System.Console.dll']]
args += ['Assets/Game/Runtime/StoryState.cs','Tools/DomainChecks.cs']
host=str(DATA/'NetCoreRuntime/dotnet.exe')
response=ROOT/'Evidence/domain-compile.rsp'
response.write_text('\n'.join('"'+arg+'"' for arg in args),encoding='utf8')
subprocess.run([host,str(DATA/'DotNetSdkRoslyn/csc.dll'),'@'+str(response)],cwd=ROOT,check=True)
(ROOT/'Evidence/DomainChecks.runtimeconfig.json').write_text(json.dumps({'runtimeOptions':{'tfm':'net6.0','framework':{'name':'Microsoft.NETCore.App','version':'6.0.21'}}}))
result=subprocess.run([host,'Evidence/DomainChecks.dll'],cwd=ROOT,capture_output=True,text=True)
(ROOT/'Evidence/domain-checks.txt').write_text(result.stdout+result.stderr,encoding='utf8')
print(result.stdout,result.stderr)
raise SystemExit(result.returncode)
