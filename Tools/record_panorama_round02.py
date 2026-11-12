"""Record source-backed Example Mapping changes for the eight-point panorama tour."""
from pathlib import Path
import json, shutil, hashlib
from urllib.parse import urlsplit, parse_qs, urlencode, urlunsplit
R=Path(__file__).resolve().parents[1];D=R/'References/PanoramaAudit20261110'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
# Keep the original P003-N source identity (pitch5) separate from the new exact N0.
p=D/'P003-round.json';rows=read(p)
for row in rows:
    if row['label']=='N':row['label']='N0'
write(p,rows)
p=D/'P003-review.json';review=read(p)
for v in review['views']:
    if v['id']=='PANO-P003-N':v['id']='PANO-P003-N0'
write(p,review)
p=D/'view-index.json';idx=read(p)
for v in idx['views']:
    if v['id']=='PANO-P003-N' and v['path'].endswith('/P003-N.png'):
        v['path']='References/PanoramaAudit20261110/P003-north.png'
        v['sha256']=hashlib.sha256((R/v['path']).read_bytes()).hexdigest()
        v['direction_yaw_pitch_deg']=[0,5]
        u=urlsplit(v['source_url']);q=parse_qs(u.query);q['panorama[direction]']=['0,5']
        v['source_url']=urlunsplit((u.scheme,u.netloc,u.path,urlencode(q,doseq=True),u.fragment))
        v['notes']='Original winter view Web Cube15.01.2023, north heading0/pitch5; Economika6 left, house4 south gable right, snow and bare trees.'
        for key in ['capture_metadata','review_file','observed','inference_limits']:v.pop(key,None)
        v['visual_review_status']='historical_visually_reviewed'
write(p,idx)
backup=R/'Evidence/ExampleMapping/panorama-round02-before';backup.mkdir(parents=True,exist_ok=True)
for name in ['BACKLOG.json','BACKLOG.md','BACKLOG.html']:
    if not (backup/name).exists():shutil.copy2(R/name,backup/name)
d=read(R/'BACKLOG.json');ts={t['id']:t for t in d['tasks']}
def example(tid,title,given,then,ids):
    m=ts[tid]['example_mapping']
    if any(e['title']==title for e in m['examples']):return
    eid=tid+'-E'+str(max([int(e['id'].rsplit('E',1)[1]) for e in m['examples']]+[0])+1).zfill(2)
    m['examples'].append({'id':eid,'rule_id':m['rules'][-1]['id'],'title':title,'given':given,'when':'Сопоставляем панорамы с планом и экстерьером','then':then,'source_ids':ids,'check_status':'visual_source_reviewed_model_pending'})
def question(tid,text):
    m=ts[tid]['example_mapping']
    if any(q['text']==text for q in m['questions']):return
    qid=tid+'-Q'+str(max([int(q['id'].rsplit('Q',1)[1]) for q in m['questions']]+[0])+1).zfill(2)
    m['questions'].append({'id':qid,'text':text,'status':'open','resolution_owner':'source_research_or_user_review'})
example('H4-003','Балконы привязаны к грани и этажу','P003/P004/P007/P008 показывают открытые верхние и разные закрытые нижние балконы; P001 — отдельное белое остекление заднего угла','Разнести ячейки по граням и этажам; не клонировать один стеклопакет/парапет по всей колонне и между торцами.',['PANO-P003-UP','PANO-P004-UP','PANO-P007-UP','PANO-P008-W','PANO-P001-B'])
example('H4-006','Тонкий кабель и детали под парапетом','Зимний южный торец почти целиком виден без листвы; светлый вертикальный кабель отличается от жёлтой газовой трубы','Записать отдельную трассу кабеля, положения кондиционеров, окон и малых верхних креплений. Назначение креплений и размеры не угадывать.',['PANO-P003-UP','PANO-P001-UP'])
example('H4-004','Портал Trio и каменная площадка','Парные стеклянные двери с наружными петлями/длинными ручками, тёмная панель логотипа, верхняя полоса остекления, широкая площадка с низким подступенком','Сверить направление дверей, фасцию, цоколь, швы плит и боковой возврат ступени; малый предмет под фасцией оставить кандидатом камеры до подтверждения.',['PANO-P006-N','PANO-P006-H3','PANO-P006-DOWN','PANO-P006-UP'])
example('YARD-003','Покрытие и неизвестная конструкция за оградой','На P005 в основном грунт/листва под деревьями; видны калитка с замком, лавка и малая крытая конструкция','Не заполнять весь участок сплошным газоном; сетка подтверждается REF008, её не приписывать нечёткому P005. Назначение крытой конструкции остаётся открытым.',['PANO-P005-N','PANO-P005-C','REF-008'])
example('YARD-008','Разные ограничители и технические объекты','P001: жёлтая полусфера у поворота и белые изношенные ограничители; P008: столбики с красными полосами/квадратными основаниями, P007: низкий серый короб','Разделить формы/окраску; короба, бирюзовые кожухи и тумбу шлагбаума описать без неподтверждённых функций. Урна у ограды покрыта чёрным мешком.',['PANO-P001-DOWN','PANO-P008-DOWN','PANO-P007-N','PANO-P005-E'])
example('YARD-009','Ступени, бордюры и разные крышки','P004 показывает узкую приподнятую полосу у проезда, поперечный треснувший шов и разные круглые крышки; P006/P007 показывают плиточные стыки и прямоугольную решётку','Сохранить разные покрытия и перепады; асфальтовый шов не называть лотком, крышки не объединять в один тип и не выводить метры из перспективы.',['PANO-P004-DOWN','PANO-P006-DOWN','PANO-P007-DOWN'])
example('YARD-007','Передний газон и разные кроны','Видны круглый зелёный люк, геометрический цветник, молодые деревья и крупный старый ствол с открытыми корнями','Привязать объекты к полосам газона/дорожек; сохранить различия размеров и форм крон, виды растений и размеры пока не подтверждены.',['PANO-P006-S','PANO-P004-N'])
example('ENV-001','Экономика6: фасад и вход со всех сторон','P005/P002 показывают квадратные швы облицовки, тёмные пояса, арку/пилястры, парные верхние отверстия, наружную лестницу и разные кондиционеры','Сверить геометрию входа, наклонные боковые стенки, ступени, ребристый низ козырька и вентиляционные отверстия отдельно от соседнего10с4.',['PANO-P005-UP','PANO-P005-W','PANO-P002-N'])
example('H4-002','Площадки и подписи соседей','Зимняя панорама показывает дом8/салон и соседнюю цветную площадку; текущее название организации в UI не обязано совпадать с вывеской2023года','Не переносить площадку8 и инженерные детали10с4 во двор4; различать физическую вывеску на съёмке и текущие подсказки карты.',['PANO-P003-S','PANO-P003-W','PANO-P002-W'])
example('PANO-059','Круговой охват проверяется по углам','Восемь точек, круговые горизонтальные серии, отдельные виды вверх/вниз и обзоры деталей','Проверять объединение углов, просмотр каждого файла, точку/год и хеш. Окклюзии остаются пробелами даже при360°. Все доступные синие точки пока не объявлять исчерпанными.',['PANO-P001-UP','PANO-P002-N','PANO-P003-UP','PANO-P004-W','PANO-P005-E','PANO-P006-N','PANO-P007-UP','PANO-P008-S'])
question('PANO-059','Есть ли доступные точки внутри двора4, позволяющие увидеть подъезды, котельную и скрытый стык гаражей? Проверенные внешние точки этого не показывают.')
question('YARD-008','Каковы реальные функции низкого серого короба, бирюзовых вертикальных кожухов и оранжевой тумбы?')
question('H4-003','Как разнести все угловые балконные ячейки по этажам и граням без смешения летних/зимних и передних/задних ракурсов?')
ts['PANO-059']['progress']='Eight actual camera points, full horizontal series and targeted up/down views. Exact counts/coverage in References/PanoramaAudit20261110/coverage.json. Interior-yard/garage-junction view not obtained.'
ts['PANO-059']['status']='in_progress';d['active_task']='PANO-059'
assert [t['id'] for t in d['tasks'] if t['status']=='in_progress']==['PANO-059']
write(R/'BACKLOG.json',d)
# Correct over-specific labels while preserving the first review in independent-review.json.
review=read(R/'References/Courtyard/dog-area-source-review.json')
review['panorama_round02']={'source_index':'References/PanoramaAudit20261110/view-index.json','confirmed':'User identifies dog area at left of P001. Rose fence/lock/bench visible on opposite P005.','observed_ground':'Mostly bare earth/leaf litter in2022, not uniform lawn.','uncertain':'Full boundary, small roofed structure purpose, hidden equipment, all metric dimensions.','mesh_source':'Fine green mesh visible on userREF008, not independently resolved P005.'}
write(R/'References/Courtyard/dog-area-source-review.json',review)
source_id='yandex-panorama-audit-20261110'
p=R/'.ai-workspace/data/sources.json';s=read(p)
if not any(x['id']==source_id for x in s['sources']):s['sources'].append({'id':source_id,'path':'References/PanoramaAudit20261110/view-index.json','role':'visual_reference_observations; user-visible blue-point camera selections','rights':'reference_screenshots_only_not_game_assets','uncertainty':'UI coordinates notsurvey; occlusion/datevariants; full yard and all bluepoints notexhausted'})
write(p,s)
p=R/'.ai-workspace/data/artifacts.json';a=read(p)
for path in ['References/PanoramaAudit20261110/index.html','References/PanoramaAudit20261110/coverage.svg','References/PanoramaAudit20261110/coverage.json']:
    if not any(x['path']==path for x in a['artifacts']):a['artifacts'].append({'path':path,'source_ids':[source_id],'validation':'see References/PanoramaAudit20261110/validation.json; no model acceptance inferred'})
write(p,a)
print('PANORAMA_BACKLOG_ROUND02_PASS',len(d['tasks']),'stories; geometry unchanged')
