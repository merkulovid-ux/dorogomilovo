"""Preserve the actually viewed panorama captures and source-linked observations."""
from pathlib import Path
import json, hashlib, shutil, html
from urllib.parse import urlencode
R=Path(__file__).resolve().parents[1]
D=R/'References/PanoramaAudit20261110'
T=Path('C:/Users/U_M16X2/Documents/ПрП/Встречи/.playwright-mcp')
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
base='https://yandex.ru/maps/213/moscow/house/berezhkovskaya_naberezhnaya_4/Z04YcwFnSkYOQFtvfXt1cXhrZg==/'
points={
 'P001':([37.566580,55.739994],2025,None),
 'P002':([37.565851,55.739857],2022,'1297830855_673371797_23_1661259892'),
 'P003':([37.566631,55.739768],2023,'1297835507_673372743_23_1675075413'),
 'P004':([37.567213,55.739821],2025,'1297838975_673372176_23_1750076606'),
 'P005':([37.566155,55.740069],2022,'1297832667_673369556_23_1661259861')}
entries=[
 ('P001-A','P001-dog-area-and-gable-2025.png',24.192465,.770428,'Слева — собачья площадка по прямому уточнению пользователя. Полный периметр скрыт. Жёлтая газовая труба, наклонный кирпичный объём с серым металлическим колпаком, красная дверь, решётчатые ворота, белые сферы.',123.952185,60),
 ('P001-B','P001-viewB.png',101.140209,.770428,'Торец4: два столбца окон, кондиционеры, кабели, низкий остеклённый балкон с белой обшивкой, повороты газовой трубы.',105.528334,60),
 ('P001-C','P001-viewC.png',200.446672,.770428,'Соседний дом8 и проезд между8 и6. Не продолжение дома4.',105.528334,60),
 ('P001-D','P001-viewD.png',305.656581,.770428,'Экономика6: ограда, шлагбаум, оранжевый считыватель, короткие чёрные столбики, светильник на кронштейне; справа розовая ограда.',105.528334,60),
 ('P002-A','P002-neighbor10s4-2022.png',251.817676,0,'Соседнее10с4: светлое техническое строение с синими простенками. Не котельная4с2.',123.952185,60),
 ('P003-N','P003-north.png',0,5,'Зимний вид Web Cube15.01.2023: Экономика6 слева, торец4 справа, зелёно-синее металлическое ограждение и розовая ограда между ними. Снег закрывает покрытия.',123.952185,60),
 ('P004-A','P004-A.png',80.381881,0,'Набережная, проезжая часть, деревья, фонари, мост и противоположный берег. Контекст внешнего подхода.',123.952185,60),
 ('P004-B','P004-house.png',285,18,'Дом4 справа с Baxter, дом8 слева; въезд между домами, оранжевый шлагбаум, белые сферы, дорожки и газон. Два здания раздельны.',123.952185,60),
 ('P005-A','P005-A.png',292.681367,0,'Вход Экономики6: арка между пилястрами, тёмные дверные рамы, чёрная плиточная ступень с боковыми наклонными стенками. Это не жилой подъезд4.',123.952185,60),
 ('P005-B','P005-dog-boundary.png',110,0,'Вид к торцу4: розовая решётка слева от проезда, цепи на низких столбиках с другой стороны дороги, растения вдоль бордюра и парковка справа.',123.952185,60),
 ('P005-C','P005-fence-zoom.png',55,-3,'Увеличение: розовые рамы/вертикальные прутья, верхние поперечины, калитка с навесным замком, диагональный раскос. Внутри деревья, лавка и небольшая крытая конструкция неизвестного назначения. Нет оснований назвать её снарядом для собак.',68.654171,23.701239)]
views=[]
for ident,name,yaw,pitch,note,hfov,vfov in entries:
    dst=D/name
    if not dst.exists():shutil.copy2(T/name,dst)
    p=ident.split('-')[0];xy,year,pid=points[p]
    q={'l':'stv,sta','ll':'37.566827,55.740125','panorama[direction]':f'{yaw},{pitch}','panorama[full]':'true','panorama[point]':','.join(map(str,xy)),'panorama[span]':f'{hfov},{vfov}','z':'19'}
    if pid:q['panorama[id]']=pid
    views.append({'id':'PANO-'+ident,'point_id':p,'path':dst.relative_to(R).as_posix(),'sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'camera_lonlat':xy,'visible_year':year,'direction_yaw_pitch_deg':[yaw,pitch],'span_deg':[hfov,vfov],'source_url':base+'?'+urlencode(q),'notes':note,'rights':'reference screenshot only; not a game texture','coordinate_status':'Yandex UI camera position; not survey','selection':'blue map point; directions adjusted at the same point'})
write(D/'view-index.json',{'task':'PANO-059','views':views,'coverage':'5 camera positions /11 saved and visually inspected views. Only P001 has overlapping horizontal surround coverage. Not a complete tour; north end, central front and interior yard remain to inspect.'})
obs=read(D/'observations.json');obs['records'][0]['coverage']='A/B/C/D overlapping horizontal sweep; no complete vertical audit';write(D/'observations.json',obs)
review=read(R/'References/Courtyard/dog-area-source-review.json')
review['dog_area']['photo_review']['not_proven']='Full boundary, metric dimensions and hidden equipment; dog-area identity now user-confirmed.'
review['dog_area']['decision']='Keep user-confirmed dog area at visible pink fence. Initial P001 left side user-confirmed; compare P005 opposite side. Full outline remains unmeasured; do not substitute house8 municipal area.'
review['panorama_user_confirmation']={'date':'2026-11-10','statement':'там слева как-раз собачья площадка','source_id':'PANO-P001-A','linked_photo':'REF-008','limits':'Identity and relative placement confirmed; full boundary/metric dimensions not confirmed.'}
write(R/'References/Courtyard/dog-area-source-review.json',review)
d=read(R/'BACKLOG.json');ts={t['id']:t for t in d['tasks']}
def add(tid,eid,rid,title,given,then,ids):
    m=ts[tid]['example_mapping']
    if not any(e['id']==eid for e in m['examples']):m['examples'].append({'id':eid,'rule_id':rid,'title':title,'given':given,'when':'Сверяем источники с планом и моделью','then':then,'source_ids':ids,'check_status':'source_observed_model_pending'})
add('YARD-003','YARD-003-E02','YARD-003-R02','Площадка слева от торцевого въезда','Пользователь указал площадку слева на P001; противоположный вид P005 показывает розовую ограду','Связать с REF-008; сохранить калитку/замок, прутья, поперечины и деревья. Не рисовать невидимую границу.',['PANO-P001-A','PANO-P005-B','PANO-P005-C','REF-008'])
add('PANO-059','PANO-059-E01','PANO-059-R01','Проверенные точки и даты','Сохранены11видов из5точек, в том числе зима2023 и лето2022/2025','Хранить ссылку, год, направление, SHA256 и границы покрытия; не объявлять обход завершённым.',['PANO-P003-N','PANO-P004-B','PANO-P005-C'])
add('H4-006','H4-006-E02','H4-006-R02','Торцевое примыкание','Газовая труба огибает угол и спускается к цоколю; перед торцом наклонный кирпичный объём с красной дверью','Раздельно моделировать трубу с коленами/хомутами, наклонную крышку и дверь после проверки масштаба.',['PANO-P001-A','PANO-P001-B'])
m=ts['YARD-003']['example_mapping']
if not any(q['id']=='YARD-003-Q04' for q in m['questions']):m['questions'].append({'id':'YARD-003-Q04','text':'Каково назначение небольшой крытой конструкции за оградой P005 и относится ли весь видимый огороженный участок к площадке?','status':'open','resolution_owner':'source_research_or_user_review'})
ts['PANO-059']['progress']='11 saved views /5 positions; dog-area clarification linked. Full perimeter tour still pending.'
write(R/'BACKLOG.json',d)
esc=html.escape
cards=''.join(f'<article><h2>{v["id"]} · {v["visible_year"]}</h2><a href="{esc(Path(v["path"]).name)}"><img src="{esc(Path(v["path"]).name)}" loading="lazy"></a><p>{esc(v["notes"])}</p><a href="{esc(v["source_url"])}">Открыть панораму</a></article>' for v in views)
(D/'index.html').write_text('<!doctype html><meta charset="utf-8"><title>Обход панорам — дом4</title><style>body{font:17px sans-serif;background:#eef1f4;margin:24px}article{background:white;padding:18px;margin:20px 0}img{max-width:100%}</style><h1>Панорамы: первый инкремент</h1><p>5точек /11видов. Полный обход ещё не завершён. Координаты камеры из интерфейса не являются геодезической съёмкой. P001 слева — собачья площадка по пользователю; полный контур неизвестен.</p><a href="../../BACKLOG.html">Example Mapping</a>'+cards,encoding='utf-8')
for f in ['CURRENT_STATE.md','HANDOFF.md']:
    with (R/'.ai-workspace'/f).open('a',encoding='utf-8') as out:out.write('\n\n2026-11-10 PANO-059 increment01:11 screenshots/5 camera points saved, SHA256/source URL/year/direction in References/PanoramaAudit20261110/view-index.json and gallery. User confirms dog area left of initialP001; linked REF008 and opposite P005 pink fence/gate/lock/bench. Small roofed object inside remains unidentified. Example Mapping updated, geometry unchanged. Only P001 horizontal surround covered; north end/centralfront/interior yard remain pending. PANO059 soleactive; VIS001queued.\n')
assert len(views)==11 and all((R/v['path']).exists() for v in views)
print('PANO_INCREMENT_PASS',len(views),'views',len(points),'points')
