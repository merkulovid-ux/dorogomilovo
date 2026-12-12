"""Inventory saved Unity scenes against the local Blender export lists. Read only."""
import json,re
from pathlib import Path

def inventory(path):
    text=path.read_text(encoding="utf-8-sig")
    objects={}
    for chunk in text.split("--- !u!1 &")[1:]:
        block=chunk.split("--- !u!",1)[0].replace("\n    "," ")
        m=re.search(r"^  m_Name: (.*)$",block,re.M)
        if not m:continue
        name=m[1].strip()
        name=json.loads(name) if name.startswith('"') else name.strip("'")
        objects.setdefault(name,[]).append("  m_IsActive: 1" in block)
    return objects

def run():
    scenes=Path("Assets/Game/Scenes")
    def exported(n):
        data=json.loads(Path(f"Evidence/Sprint{n}/Visual/preview.json").read_text())
        return {m['name'] for m in data['meshes']}
    expected=exported(27)
    print("S26 names absent from S27 export",sorted(exported(26)-expected))
    print("S27 added",sorted(expected-exported(26)))
    for f in ["ProjectSettings/EditorBuildSettings.asset","Library/LastSceneManagerSetup.txt"]:
        if Path(f).exists():print(f,re.findall(r'path: (.*?\.unity)',Path(f).read_text()))
    base=inventory(scenes/"DistrictUnifiedV41.unity")
    for path in sorted(scenes.glob("*.unity")):
        groups=inventory(path)
        matches={k for k in expected if groups.get('S27 '+k)==[True]}
        print(path.stem,len(matches),"/",len(expected))
        if path.stem=="Sprint27District":
            print("Base names missing",sorted(base.keys()-groups.keys()))
            print("Base active counts reduced",[k for k in base if sum(groups.get(k,[]))<sum(base[k])])
            print("Missing/inactive",sorted(expected-matches))
            print("QA26 booth",groups.get('QA26 booth'))
            assert matches==expected
if __name__=="__main__":run()
