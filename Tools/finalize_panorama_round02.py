from pathlib import Path
import json,shutil,hashlib
R=Path(__file__).resolve().parents[1];A=R/'References/PanoramaAudit20261110';T=Path('C:/Users/U_M16X2/Documents/ПрП/Встречи/.playwright-mcp')
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
v=read(A/'validation.json');c=read(A/'coverage.json');b=read(R/'BACKLOG.json')
assert v['status']=='pass' and not v['unreviewed_ids'] and c['saved_view_count']==58
assert c['camera_point_count']==8 and c['horizontal_complete_point_count']==8
assert [t['id'] for t in b['tasks'] if t['status']=='in_progress']==['PANO-059']
for record in read(A/'view-index.json')['views']:assert hashlib.sha256((R/record['path']).read_bytes()).hexdigest()==record['sha256']
v['browser_gallery_status']='pass';v['browser_checks']={'gallery_images_including_map':59,'broken_images':0,'local_links':72,'bad_local_links':0,'example_mapping_search_matches':10,'dog_crossview_images':8,'dog_crossview_broken_images':0,'dog_crossview_bad_links':0,'dog_backlog_example_matches':1,'header_acknowledges_bilateral_coverage':True};write(A/'validation.json',v)
p=R/'Evidence/ExampleMapping/validation.json';m=read(p);m['status']='data_checks_passed_browser_passed';m['browser_checks']={'panorama_examples_search':'pass','dog_bilateral_example_search':'pass','panorama_gallery_links':'72passed','dog_board_images':'8passed'};write(p,m)
for name,target in [('panorama-gallery-final.png','gallery-preview.png'),('panorama-coverage.png','coverage-preview.png'),('dog-crossview-board.png','dog-crossview-preview.png')]:
    if (T/name).exists():shutil.copy2(T/name,A/target)
text='''

2026-11-10 PANO-059 increment02:58 saved/actually reviewed panorama views from8 actual blue-point camera positions, all8 now cover360degrees horizontally; each has targeted up/down. Not fullsphere/notallbluepoints exhausted. Exact union caught6.95degreeP006gap; extraN0closedit. SourceURLs/camera/year/FOV/SHA256, perview reviews, coverage.svg/JSON and gallery saved;58filehashes pass,0unreviewed,59galleryimagesincludingmap loaded,72locallinks pass. ExampleMapping34stories61rules48examples32questions, IDs preserved/WIP1. User correction: dog area ALREADY photographed fromhouse4 andEconomika6 sides;8strongsources re-opened, source-linked board References/Courtyard/DogArea/index.html. Enough for first layout study: pinkfence, distinct narrowmesh-backedwicket near4 vswidegate near6, grass/path/bench/bin, trees/localbareground/smallroofedstructure. Do not generalize entireareaallbare/allgrass or claimunlocated. Only localhiddenjoins, metricdimensions, exactcounts and roofedstructurepurpose unresolved. Mainmodels/Unity unchanged this increment. PANO059 remainsactive for further source-tour/context; VIS001queued; user-facinggardenlayout readyfor reversible study. Crossviewreview/validation are evidence, not geometricacceptance.
'''
for name in ['CURRENT_STATE.md','HANDOFF.md']:
    p=R/'.ai-workspace'/name
    if 'PANO-059 increment02:58' not in p.read_text(encoding='utf-8'):
        with p.open('a',encoding='utf-8') as f:f.write(text)
p=R/'.ai-workspace/data/artifacts.json';d=read(p)
path='References/Courtyard/DogArea/index.html'
if not any(a['path']==path for a in d['artifacts']):d['artifacts'].append({'path':path,'source_ids':['yandex-panorama-audit-20261110','user-berezhki-photos'],'validation':'8 source views re-opened; browser images/links passed; bilateral relative placement confirmed; no metric geometry acceptance'})
write(p,d)
print('FINAL_PANO_EVIDENCE_PASS 58views8points8horizontalcomplete; dogarea bilateralcoverage; WIP1')
