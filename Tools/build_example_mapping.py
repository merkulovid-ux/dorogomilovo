"""Canonical backlog -> Example Mapping views; source observations stay evidence, not approvals."""
from pathlib import Path
import json, shutil, html, hashlib
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def write(p,d):(ROOT/p).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
backup=ROOT/'Evidence/ExampleMapping/before';backup.mkdir(parents=True,exist_ok=True)
for name in ['BACKLOG.json','BACKLOG.md']:
    if not (backup/name).exists():shutil.copy2(ROOT/name,backup/name)
inventory=read('References/PhotoAudit20261110/inventory.json')
notes={r['id']:r for f in (ROOT/'References/PhotoAudit20261110').glob('notes-*.json') for r in json.loads(f.read_text(encoding='utf-8'))}
assert len(notes)==106
for r in inventory['records']:
    assert r['id'] in notes
    r.update(notes[r['id']]);r['review_status']='opened_and_visually_reviewed'
    r['measurement_status']='no_new_metric_dimensions_inferred'
    if r['id']=='REF-008':
        r['review_note_before_user_confirmation']=r['notes']
        r['notes']='User confirms this fenced lawn is the dog area. Pink vertical-bar perimeter with green square-wire mesh, latched wicket/lock, low painted base, nearby slatted bench on cast ends and timber-clad bin. Full boundary, dimensions and equipment still unknown.'
        r['identity_status']='user_confirmed_dog_area'
inventory['reviewed_count']=len(inventory['records'])
inventory['limitations']='106 unique-byte source files are not106independent views. Crops/panoramas and repeated source families remain related. No survey accuracy or complete photo coverage claimed.'
write('References/PhotoAudit20261110/inventory.json',inventory)
sources={r['id']:r for r in inventory['records']}
new=read('References/CourtyardSearch20261110/sutochno-exterior.json')
new_notes={
 'NEW-004':'Зимний вид двора с другого балкона: без листвы видны связные гаражные ряды, внутренний проезд, переднее низкое строение с оранжевой стеной/серой крышей и деревья. Точка съёмки и соответствие фасадов4с2 ещё требуют привязки.',
 'NEW-005':'Новый зимний ракурс речного фасада: светлый кирпич, разные рамы и парапеты, тёплые витрины. Это фасадный контекст, не фото двора.',
 'NEW-006':'Новый вид в сторону двора/вокзала: средние и дальние кровли, остеклённый надстроенный объём, крыша дебаркадера и гостиница; нижний двор почти вне кадра.'}
prior_hashes={r['sha256'] for r in inventory['records']}
for r in new:
    r['notes']=new_notes[r['id']];r['status']='visually_reviewed';r['path']=r['file'];r['new_vs_inventory_exact_sha']=r['sha256'] not in prior_hashes
    sources[r['id']]=r
write('References/CourtyardSearch20261110/sutochno-exterior.json',new)
write('References/PhotoAudit20261110/source-index.json',{'sources':list(sources.values())})
photo_sources=list(sources.values())
pano_index=ROOT/'References/PanoramaAudit20261110/view-index.json'
if pano_index.exists():
    for r in json.loads(pano_index.read_text(encoding='utf-8'))['views']:
        sources[r['id']]=r
d=read('BACKLOG.json');old=read('Evidence/ExampleMapping/before/BACKLOG.json')
tasks={t['id']:t for t in d['tasks']}
if tasks['H4-002']['status']=='done':
    tasks['H4-002']['status']='queued';tasks['H4-002']['reopened_reason']='Photo audit found mislabeled house10/8/6 panorama sources; revalidate source-to-facade map.'
for t in d['tasks']:
    t.setdefault('example_mapping',{'rules':[{'id':t['id']+'-R01','text':t.get('done_when','Критерий приёмки требует уточнения.')}], 'examples':[], 'questions':[]})

def enrich(tid,rule,examples,questions=()):
    m=tasks[tid]['example_mapping'];rid=tid+'-R02'
    if not any(r['id']==rid for r in m['rules']):m['rules'].append({'id':rid,'text':rule})
    for i,(title,given,then,ids,status) in enumerate(examples,1):
        eid=tid+'-E'+str(i).zfill(2)
        if not any(e['id']==eid for e in m['examples']):m['examples'].append({'id':eid,'rule_id':rid,'title':title,'given':given,'when':'Проверяем соответствующий фрагмент реконструкции','then':then,'source_ids':ids,'check_status':status})
    for i,q in enumerate(questions,1):
        qid=tid+'-Q'+str(i).zfill(2)
        if not any(x['id']==qid for x in m['questions']):m['questions'].append({'id':qid,'text':q,'status':'open','resolution_owner':'source_research_or_user_review'})

pending='implementation_pending'
enrich('H4-002','Адрес, год и принадлежность ракурса проверяются по самому источнику, а не имени файла.',[
 ('Чужой двор ошибочно назван домом4','REF-037: метка10; REF-038: метка8','Не копировать двери дома10 и площадку дома8 в дом4.',['REF-037','REF-038'],'source_mislabel_confirmed'),
 ('Вход Экономики','REF-041: номер6 и2022год, хотя имя файла говорит о доме4/2025','Привязать к ENV-001; исправить карту источников.',['REF-041','PH-012'],'source_mislabel_confirmed')],['Какие ранее созданные детали опирались на эти неверно подписанные ракурсы?'])
enrich('H4-003','Остекление и парапеты описываются по конкретным ячейкам; одинаковый шаблон не считается точной реконструкцией.',[
 ('Разные рамы в одной группе','Белые, тёмные и оранжевая рамы на центральном фасаде','Различить профили, деления стекла, непрозрачные вставки и выносы плит.',['REF-047','REF-049','PH-044'],pending)],['Какие ячейки уже подтверждены вторым независимым ракурсом?'])
enrich('H4-005','Шесть подъездов подтверждены; индивидуальные варианты нельзя присваивать номерам по догадке.',[
 ('Один вход, два фото','PH-025/026 показывают одну дверь с перфорированным простенком','Один вариант входа: тёмные створки, двухсветная фрамуга, круглый светильник, домофон, проводка, лавка, урна, швеллеры и поручень.',['PH-025','PH-026'],pending),
 ('Бордовая дверь и наружная лестница','На другом источнике бордовая дверь, доска справа и лестница/мостик на фасаде','Сохранить отдельное семейство наблюдений; не объявлять вариантом того же подъезда без привязки.',['REF-023','REF-024'],pending)],['Как соотнести каждую дверь с номерами1–6?','Различия цвета относятся к разным входам или разным датам?'])
enrich('PHOT-052','Примеры входов должны действительно показывать жилые подъезды.',[
 ('Адресная табличка не номер подъезда','PH-021/022/024 показывают номер дома4','Не использовать их как доказательство номера жилого входа.',['PH-021','PH-022','PH-024'],'source_roles_corrected')],['Можно ли прочесть табличку над PH-026 из другого источника?'])
enrich('H4-006','Торцы имеют собственные окна, балконы, коммуникации и детали кровли.',[
 ('Торцевой фасад','Два оконных столбца, разновысотные кондиционеры, кабели и открытые угловые балконы','Воссоздать отдельный торец; не переносить сюда ритм длинного фасада.',['PH-027','PH-031','REF-046'],pending)],['Какие кровельные кронштейны видны на обоих торцах?'])
retail=[('Разные порталы магазинов','Trio, Flexform и Baxter отличаются непрозрачной створкой, логотипом и расположением дверей','Разнести порталы, каменные швы, петли/ручки, ступени с боковыми возвратами, цоколь и камеры под фасцией.',['PH-037','PH-038','PH-039','PH-048','PH-049'],pending)]
for tid in ['H4-004','PHOT-057']:enrich(tid,'Коммерческие входы и жилые подъезды — разные семейства объектов; вывески и ступени привязываются к месту.',retail,['Какая дата/вариант оформления принята для каждого портала?'])
garages=[('Гаражи соединены под деревьями','Пользователь подтвердил связность; летние фото скрывают стык, зимний вид открывает ряды','Сохранить связный контур, но уточнить каждое крыло и стык по зимнему/летнему ракурсам; узкий G-JOIN не принят.',['REF-004','REF-009','REF-017','REF-053','NEW-004'],pending),('Торцевое заполнение','Видна жёлто-коричневая панель с ромбовидным рисунком и серые металлические двери','Включить панель, швы кровли, слабый уклон, козырёк, ребра дверей, окраску и асфальтовые заплаты.',['REF-011','PH-003'],pending)]
for tid in ['YARD-002','PHOT-051']:enrich(tid,'Подтверждённая связность не означает подтверждённую форму скрытой кровли или число боксов.',garages,['Как проходит полный стык под деревьями?','Какие швы относятся к кровле, а какие к отдельным воротам?'])
enrich('YARD-003','Ограда на пользовательском фото с собакой идентифицирована пользователем как собачья площадка.',[
 ('Розовая ограда у дома','REF-008: пользователь подтвердил назначение','Розовые вертикальные прутья, зелёная мелкая прямоугольная сетка, калитка с засовом/замком, нижний цоколь; рядом деревянные планки лавки, литые боковины, урна и дорожка.',['REF-008'],'user_identity_confirmed_model_pending')],['Где полный периметр площадки и все калитки?','Какие снаряды находятся внутри, скрытые на данном ракурсе?','Какова высота ограды и шаг прутьев в метрах?'])
enrich('YARD-004','Детская площадка опирается на адресно проверенные фото, а не соседний двор.',[
 ('Гнездо и песочница','Домклик19: синее гнездо, деревянная А-рама, бордовое покрытие, синяя кромка песочницы','Сверить качели, башни с красной крышей, перила, лестницу и берёзовый квадратный бордюр; не брать синий комплекс дома8.',['REF-025','REF-038'],pending)],['Как площадка совмещается с гаражами и спортограждением без пересечений?'])
enrich('YARD-005','Спорт и турники требуют раздельной проверки оборудования и размещения.',[
 ('Рукоход рядом с оградой','Тёмные стойки, светлые перекладины и наклонная лавка на бордовом покрытии','Сохранить тип оборудования, близость деревьев и ограды; положение не считать измеренным.',['REF-022','REF-025'],pending)],['Подтверждён ли контур спортплощадки на плане двора?'])
enrich('YARD-006','Машины и разметка не должны перекрывать подтверждённые дорожки/входы.',[
 ('Парковка у скульптуры','Белые линии поперечных мест и изогнутый бордюр на PH-003','Восстановить проезд и линию парковки; число постоянных мест и конкретные машины не выводить из одного фото.',['PH-003','REF-009'],pending)],['Какие места размечены постоянно, а где временная стоянка?'])
enrich('YARD-007','Деревья и низкие посадки проверяются по месту, сезону и степени закрытия фасада.',[
 ('Многоуровневое озеленение','Берёзы/лиственные стволы, хвойные конусы, хосты, камни и кустарники','Развести типы и размеры крон; не ставить одинаковое дерево через равный шаг и не закрывать контрольную камеру ветками.',['PH-001','PH-006','PH-007','REF-005'],pending)],['Какие стволы можно независимо привязать на двух видах?'])
enrich('YARD-008','Малые объекты фиксируются с характерными деталями, а не заменяются произвольными аналогами.',[
 ('Скамьи и урны','Лавка со слатами/литыми боковинами; урна с вертикальными деревянными планками','Учитывать крепёж, ручки, ножки, форму верхнего кольца и различие зелёных цилиндрических урн.',['REF-008','REF-026','PH-026','PH-006'],pending),('Передний газон','Зелёные круглые люки и вентиляционный цилиндр с узкими вертикальными прорезями','Добавить их только после привязки; не заменять декоративными клумбами.',['REF-044'],pending)])
enrich('YARD-009','Покрытия и локальные перепады проверяются по фактуре и стыкам.',[
 ('Дорожка и малый мостик','Светлые прямоугольные плитки, трещины плиты и зелёные дуговые перила над узким пересечением','Восстановить реальный небольшой переход; не создавать большой деревянный мост.',['PH-007','REF-005'],pending)],['Что именно пересекает дорожка: лоток/канаву и какой глубины?'])
enrich('PHOT-053','Скульптура — две фигуры и конкретный профиль основания.',[
 ('Профиль постамента','Розовый зернистый камень, верхний валик, вогнутая талия, нижняя ступень и четыре отверстия2×2','Включить эти детали, общую круглую плиту, пальцы/стопы, пучки волос и радиальные складки пачек.',['PH-001','PH-002','PH-004','PH-008','PH-009'],pending)],['Каковы физические диаметры/высоты основания и фигур?','Что видно с обратной стороны основания?'])
enrich('PHOT-054','4с2 — котельная по пользователю; гаражные ворота и чужая дымовая труба не добавляются.',[
 ('Котельная перед гаражами','Серое строение/кровля по пользователю и зимнему виду; оранжевая стена видна за балеринами','Сопоставить стороны строения по независимым ориентирам, разнести дверь/козырёк/вентиляционные панели.',['REF-016','PH-003','PH-006','NEW-004'],pending)],['Какие оранжевые и серые поверхности точно принадлежат4с2?'])
economika=[('Дом6 — Экономика','Номер6, пять уровней окон, квадратные панели и клубный вход','Включить сетку облицовки, тёмные пояса, арку и пилястры, плиточную площадку, водосток, шлагбаум/считыватель, цепи/столбики, синюю будку и розовую ограду.',['PH-010','PH-011','PH-012','PH-013','PH-014','PH-015'],pending)]
for tid in ['ENV-001','PHOT-055']:enrich(tid,'Дом6 — отдельное здание; его вход и облицовка не принадлежат дому4 или котельной.',economika,['Какова реальная высота этажей/здания6 и размеры панелей?'])
enrich('PHOT-056','Ландшафт у балерин проверяется вместе с примыкающими проездами.',[
 ('Островок скульптуры','Кривой бордюр со швами, каменные окантовки клумб, хвойные конусы и тропинка','Сверять отношения объектов по фото; не превращать газон в пустой прямоугольник.',['PH-003','PH-006','PH-007','PH-008'],pending)])
enrich('YARD-001','На плане отдельно видны подтверждённые связи, карта и гипотезы размещения.',[
 ('Связность и координаты','Гаражи связаны; собачья площадка опознана; скрытые границы ещё неизвестны','Показывать разные статусы слоёв, включая котельную/Экономику и источник каждого контура.',['REF-008','REF-015','REF-053','NEW-004'],pending)],['Какие координаты опираются на независимые контрольные точки?'])
enrich('DATA-001','Каждый численный размер имеет источник и статус; пиксели перспективы не объявляются метрами.',[
 ('Рост персонажа','Пользователь указал1,76м','Коллайдер1,76м; уровень глаз1,64м явно помечен оценкой.',['REF-013'],'height_saved_in_scene'),
 ('Высота ограды неизвестна','Фото показывает форму прутьев, но нет масштаба','Хранить наблюдение без придуманной высоты.',['REF-008'],pending)])
enrich('VIS-001','Исправление принимается по геометрии и сопоставимому изображению; успешная сборка не заменяет визуальную приёмку.',[
 ('Исчезнувшая стена','Внешний контурCW и перевёрнутый базис коробок дали внутренние нормали','Стены направлены наружу; четыре луча снаружи попадают в ближние стены; просвечивание не маскируется двусторонним материалом.',['PH-027'],'Blender_outward4_and_Unity_four_rays_pass'),
 ('Кирпич после импорта','Три кирпичных материала были сведены к одной текстуре','Вернуть разные палитры, масштаб кладки и рельеф в Unity.',['REF-024','PH-044'],pending),
 ('Пробный свет','HDRI CC0 импортирован, окружение запечено, но сравнительный ракурс тёмный и закрыт ветками','Не считать свет готовым; убрать окклюзию контрольной камеры и проверить экспозицию/свет на той же геометрии.',['PH-043','PH-045'],'trial_not_accepted')],['Какая эталонная дневная погода принимается для сравнения?','Нормали всех мелких замкнутых деталей проверены по отдельности?'])
enrich('QA-001','Приёмка включает сопоставление референса, Blender и Unity с явными незакрытыми расхождениями.',[
 ('Технически успешная, визуально плохая сборка','Сборка0ошибок, но пользователь видит исчезающие стены и неверный двор','Визуальная приёмка отклонена; технический PASS не закрывает историю точности.',['PH-036'],'visual_rejected')])
enrich('PHOT-058','Все106исходников просмотрены; дополнительные фото и пользовательские уточнения сохраняются с происхождением.',[
 ('Полный пересмотр','106записей и106индивидуальных заметок; детальные кропы ограды/скамьи','Не утверждать, что106файлов равны106независимым фотографиям.',['REF-008','REF-037','NEW-004'],'review_complete_mapping_validation_pending')])

for t in d['tasks']:
    m=t['example_mapping'];m['refinement_status']='needs_examples' if not m['examples'] else 'open_questions' if m['questions'] else 'examples_recorded'
    for e in m['examples']:
        assert e['rule_id'] in {r['id'] for r in m['rules']}
        assert all(s in sources for s in e['source_ids'])
d['backlog_format']='example_mapping';d['example_mapping_method']='https://cucumber.io/docs/bdd/example-mapping/'
d['views']={'html':'BACKLOG.html','markdown':'BACKLOG.md','photo_audit':'References/PhotoAudit20261110/index.html'}
write('BACKLOG.json',d)
assert {t['id'] for t in old['tasks']} <= set(tasks)
stats={'stories':len(d['tasks']),'rules':sum(len(t['example_mapping']['rules']) for t in d['tasks']), 'examples':sum(len(t['example_mapping']['examples']) for t in d['tasks']),'questions':sum(len(t['example_mapping']['questions']) for t in d['tasks']), 'reviewed_sources':106,'new_source_photos':len(new)}
write('Evidence/ExampleMapping/validation.json',{'status':'data_checks_passed_browser_pending','stats':stats,'preserved_task_ids':len(old['tasks']),'missing_task_ids':[],'intentional_reopen':['H4-002'],'wip':[t['id'] for t in d['tasks'] if t['status']=='in_progress']})

def esc(s):return html.escape(str(s))
css='''body{font:16px/1.5 system-ui;color:#172c38;background:#f3f3ef;margin:0}header,main{max-width:1380px;margin:auto;padding:24px}header{position:sticky;top:0;background:#f3f3eff2;z-index:2;border-bottom:1px solid #ccd2d1}h1{font-size:28px;margin:0 0 8px}a{color:#174e82}input,select{font:inherit;padding:9px;margin:4px;border:1px solid #9aa9ae;border-radius:5px}input{width:40%}.legend span,.badge{display:inline-block;padding:4px 10px;margin:4px;border-radius:5px}.story{margin:18px 0;border:1px solid #bcc8cb;border-radius:9px;background:white;overflow:hidden}.story>summary{background:#ffe89c;padding:16px;cursor:pointer;font-weight:650}.cols{display:grid;grid-template-columns:1fr 1.3fr 1fr;gap:14px;padding:16px}.rule,.example,.question{padding:13px;margin-bottom:12px;border-radius:7px;border:1px solid #90a7ad}.rule{background:#dbeefd}.example{background:#e0f2d7}.question{background:#ffdfdf}.meta{font-size:13px;color:#425762}h3,h4{margin:0 0 8px}p{margin:6px 0}.empty{padding:15px;color:#66757e}.photo-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px}.photo{background:white;padding:15px;border:1px solid #ccd2d1;border-radius:8px}.photo img{width:100%;height:250px;object-fit:contain;background:#e5e8e6}.hidden{display:none}@media(max-width:850px){.cols{grid-template-columns:1fr}header{position:static}input{width:80%}}'''
cards=[]
for t in d['tasks']:
    m=t['example_mapping'];rules='';examples='';questions=''
    for r in m['rules']:
        workflow_link=f'<a href="{esc(r["workflow_document"])}" target="_blank">Рабочие правила реконструкции</a>' if r.get('workflow_document') else ''
        rules+=f'<div class="rule"><b>{esc(r["id"])}</b><p>{esc(r["text"])}</p>{workflow_link}</div>'
    for e in m['examples']:
        links=' · '.join(f'<a href="{esc(sources[s]["path"])}" target="_blank">{s}</a>' for s in e['source_ids'])
        examples+=f'<div class="example"><h4>{esc(e["title"])}</h4><p><b>Дано:</b> {esc(e["given"])}</p><p><b>Когда:</b> {esc(e["when"])}</p><p><b>Тогда:</b> {esc(e["then"])}</p><p>{links}</p><div class="meta">{esc(e["id"])} → {esc(e["rule_id"])} · {esc(e["check_status"])}</div></div>'
    for q in m['questions']:questions+=f'<div class="question"><b>{esc(q["id"])}</b><p>{esc(q["text"])}</p><small>Открыто; ответ не предполагается.</small></div>'
    if not examples:examples='<p class="empty">Конкретные примеры ещё не разобраны.</p>'
    if not questions:questions='<p class="empty">Открытые вопросы в этой карте ещё не зафиксированы. Это не подтверждение полноты.</p>'
    cards.append(f'<details class="story" data-status="{esc(t["status"])}" open><summary>{esc(t["id"])} · {esc(t["title"])} <span class="badge">{esc(t["status"])} / {esc(t.get("priority",""))}</span></summary><div class="cols"><section><h3>Правила</h3>{rules}</section><section><h3>Примеры</h3>{examples}</section><section><h3>Вопросы</h3>{questions}</section></div></details>')
script='''<script>const q=document.querySelector('#q'),s=document.querySelector('#status');function filter(){let n=0;for(const c of document.querySelectorAll('.story')){const ok=(!q.value||c.textContent.toLowerCase().includes(q.value.toLowerCase()))&&(s.value==='all'||s.value==='open'&&c.dataset.status!=='done'||s.value===c.dataset.status);c.classList.toggle('hidden',!ok);if(ok)n++}document.querySelector('#count').textContent=n+' историй показано'}q.addEventListener('input',filter);s.addEventListener('change',filter);filter();</script>'''
page=f'''<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Бережки — Example Mapping</title><style>{css}</style><header><h1>Бережки · Example Mapping</h1><p>{stats['stories']} историй · {stats['rules']} правил · {stats['examples']} примеров · {stats['questions']} вопросов. WIP≤1.</p><p>Основные данные: BACKLOG.json. Примеры описывают проверку, а зелёный цвет не означает, что модель принята.</p><div class="legend"><span style="background:#ffe89c">История</span><span style="background:#dbeefd">Правило</span><span style="background:#e0f2d7">Пример</span><span style="background:#ffdfdf">Вопрос</span></div><input id="q" placeholder="Поиск: собачья, гаражи, VIS-001…" aria-label="Поиск историй"><select id="status" aria-label="Фильтр статуса"><option value="open">Незавершённые</option><option value="all">Все</option><option value="in_progress">В работе</option><option value="queued">В очереди</option><option value="todo">Запланированы</option><option value="done">Завершены</option></select><span id="count"></span><p><a href="References/PhotoAudit20261110/index.html">106 просмотренных источников + новые фото</a> · <a href="References/PhotoAudit20261110/REVIEW.md">Выводы пересмотра</a> · <a href="https://cucumber.io/docs/bdd/example-mapping/">Метод Cucumber</a></p></header><main>{''.join(cards)}</main>{script}</html>'''
(ROOT/'BACKLOG.html').write_text(page,encoding='utf-8')
md=['# Бэклог — Example Mapping','', '[Открыть интерактивную карту](BACKLOG.html) · [Пересмотр фото](References/PhotoAudit20261110/index.html)','', 'Основные данные: BACKLOG.json. WIP≤1. Жёлтый: история; синий: правило; зелёный: конкретный пример; красный: вопрос. Цвет примера не означает выполненную реализацию. История старого бэклога сохранена в Evidence/ExampleMapping/before/BACKLOG.md.','']
for t in d['tasks']:
    m=t['example_mapping'];md.extend([f'## {t["id"]} — {t["title"]}', '',f'Статус: {t["status"]}. Уточнение карты: {m["refinement_status"]}.',''])
    for r in m['rules']:
        workflow_link=f' [Рабочие правила]({r["workflow_document"]}).' if r.get('workflow_document') else ''
        md.append(f'- 🔵 **{r["id"]}**: {r["text"]}{workflow_link}')
    for e in m['examples']:md.append(f'- 🟢 **{e["id"]}** ({e["rule_id"]}): Дано {e["given"]}. Когда {e["when"].lower()}. Тогда {e["then"]} Источники: '+', '.join(f'[{s}]({sources[s]["path"]})' for s in e['source_ids'])+f'. Проверка: {e["check_status"]}.')
    if not m['examples']:md.append('- 🟢 Примеры ещё не разобраны.')
    for q in m['questions']:md.append(f'- 🔴 **{q["id"]}**: {q["text"]}')
    md.append('')
(ROOT/'BACKLOG.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
photo_cards=[]
for r in photo_sources:
    rel='../../'+r['path'];photo_cards.append(f'<article class="photo"><h3>{r["id"]}</h3><a href="{esc(rel)}" target="_blank"><img src="{esc(rel)}" loading="lazy" alt="{r["id"]}"></a><p>{esc(r["notes"])}</p><p class="meta">{esc(r["path"])}</p></article>')
(ROOT/'References/PhotoAudit20261110/index.html').write_text(f'<!doctype html><html lang="ru"><meta charset="utf-8"><title>Пересмотр фото — Бережки</title><style>{css}</style><main><h1>106 исходников просмотрено + 3 новых снимка</h1><p>Нажмите изображение для исходного размера. Файлы из одного источника/кропы не являются независимыми измерениями. NEW-004 — новый зимний двор; NEW-005 — фасад; NEW-006 — дальний контекст.</p><p><a href="../../BACKLOG.html">Example Mapping</a></p><div class="photo-grid">'+''.join(photo_cards)+'</div></main></html>',encoding='utf-8')
print('EXAMPLE_MAPPING_DATA_PASS',stats,flush=True)
