from pathlib import Path
import json,hashlib,shutil
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text(encoding='utf-8'))
def write(p,d):(R/p).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
manifest=read('Assets/Game/Art/Reconstruction/manifest.json');brick=[m for m in manifest['materials'] if m['original_brick']]
paths=['Tools/export_unity_increment.py','Assets/Game/Editor/ReconstructionBuild.cs','Assets/Game/Art/Reconstruction/manifest.json']
write('Evidence/UnityReconstruction/material-export-diagnosis.json',{'task':'VIS-001','status':'source_diagnosis_confirmed_implementation_pending','brick_records':brick,'same_exported_bsdf_default_color':len({tuple(m['color']) for m in brick})==1,'finding':'Exporter reads default linked BSDF input and creates oneOriginalBrick.png; Unity replacesallbrickcolorswhiteandassignssametile. Proceduralpalette/bumpnotbaked.','files':[{ 'path':p,'sha256':hashlib.sha256((R/p).read_bytes()).hexdigest()} for p in paths],'validation':'Code and currentmanifest inspected; no Blender job or new Unity build run in this research increment.'})
b=read('BACKLOG.json');ts={t['id']:t for t in b['tasks']}
p=R/'Evidence/ExampleMapping/master-practices-before';p.mkdir(parents=True,exist_ok=True)
if not (p/'BACKLOG.json').exists():shutil.copy2(R/'BACKLOG.json',p/'BACKLOG.json')
ts['PANO-059']['status']='done'
ts['PANO-059']['completion_scope']='58 reviewed views /8 actualcamera points; all8horizontal360+targetedup/down, sourceidentities, limits, gallery andExampleMapping recorded. This satisfies recordedcoveragecriteria; notallsurfaces/allbluepoints exhausted. Local follow-up research remains questions inH4/YARDtasks.'
ts['VIS-001']['status']='in_progress';b['active_task']='VIS-001';b['next_task']='H4-002'
ts['VIS-001']['progress']='Wall-winding fix previously tested; export-code diagnosis confirms3brickpalettescollapse tooneOriginalBrick.png and linkedBSDFdefault0.8. Researchingmasterspracticescompleted; materialmaps/controlledcamera/lightcomparison next, notyetimplemented.'
ts['VIS-001']['next_increment']='Preserve3brickpalettes/normalroughness/UVscale in small exporttest; clearfixedcamera; compareBlenderUnitybeforefullplayerdelivery.'
ref='References/ToolResearch/MASTER_3D_PRACTICES_2026-11-10.md'
for tid in ['VIS-001','H4-002','H4-003','H4-006','YARD-003','YARD-008','YARD-009','TOOLS-001','DATA-001','QA-001']:
    ts[tid].setdefault('practice_refs',[])
    if ref not in ts[tid]['practice_refs']:ts[tid]['practice_refs'].append(ref)
m=ts['VIS-001']['example_mapping'];rid='VIS-001-R03'
if not any(r['id']==rid for r in m['rules']):m['rules'].append({'id':rid,'text':'Разные исходные кирпичные палитры, normal/roughness и физический масштаб проверяются на малом эталонном фрагменте Blender/Unity до полной повторной сборки.'})
if not any(e['id']=='VIS-001-E04' for e in m['examples']):m['examples'].append({'id':'VIS-001-E04','rule_id':rid,'title':'Три палитры сведены в одну текстуру','given':'Текущий manifest содержит Ochre/Warm/Lightbrick с одинаковым BSDFdefault0.8; импортёр назначает однуOriginalBrick.png','when':'Проверяем экспорт материала на эталонном фрагменте','then':'Различить палитры и карты, сравнить с Blender при одинаковом масштабе/камере; новый файл или успешная компиляция сами по себе не подтверждают вид.','source_ids':['REF-024','PH-044'],'check_status':'code_diagnosis_confirmed_fix_pending'})
assert [t['id'] for t in b['tasks'] if t['status']=='in_progress']==['VIS-001'];write('BACKLOG.json',b)
for name in ['CURRENT_STATE.md','HANDOFF.md']:
    p=R/'.ai-workspace'/name
    with p.open('a',encoding='utf-8') as f:f.write('\n\n2026-11-10 MASTER-PRACTICES research: first-personDICE/Bethesda/Insomniac/NaughtyDog+officialfSpy/COLMAP/Unitydocs reviewed; report References/ToolResearch/MASTER_3D_PRACTICES_2026-11-10.md. Methods mapped toexistingtasks, freeimplementationonly, no installs. PANO059completeditsrecordedcoveragecriteria(58views8points360horizontal), notallbluepointsexhausted; residualspecificsourcequestions retained. VIS001soleactive: actualcode+manifestprove3brickpalettescollapsed intooneOriginalBrick.png/defaultBSDF0.8; diagnosisJSONwithhashes saved. Next: smallmaterialexporttest preservingpalettes/maps/UVscale, unoccludedfixedcamera, actualBlenderUnitycomparison. No newmodel/export/render/build inthisresearchincrement.\n')
print('MASTER_PRACTICES_RECORDED; PANO-059 done withincoverage scope; VIS-001 soleactive; materialfix pending')
