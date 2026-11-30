"""Register the bounded 16 November user corrections and rule-recall adoption."""
from pathlib import Path
import json, hashlib, datetime
R=Path(__file__).resolve().parents[1]
def read(p): return (R/p).read_text(encoding='utf-8-sig')
def write(p,s):
    path=R/p
    ending='\r\n' if path.exists() and b'\r\n' in path.read_bytes() else '\n'
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(s,encoding='utf-8',newline=ending)
def append(p,s):
    if s.strip() not in read(p): write(p,read(p).rstrip()+'\n\n'+s.strip()+'\n')
def save(p,d): write(p,json.dumps(d,ensure_ascii=False,indent=2)+'\n')
e='Evidence/Entry5RearGrilles20261116'
assert json.loads(read(e+'/v7-reopen-check.json'))['status']=='passed'
d=json.loads(read('BACKLOG.json')); d['updated']='2026-11-16'; d['active_task']=None
t=next(t for t in d['tasks'] if t['id']=='H4-005A'); t['status']='needs_review'
for name in ['v6-receipt.json','v6-rear-bolt-inspection.png','v7-receipt.json','v7-reopen-check.json','v7-overview.png']:
    p=e+'/'+name
    if p not in t['evidence']: t['evidence'].append(p)
rules=t['example_mapping']['rules']; examples=t['example_mapping']['examples']
for suffix,text,given,then in [
    ('04','Решётка за стеклом; болтовое крепление с обратной стороны двери','Пользователь16.11 уточнил порядок слоёв и крепление','V6/V7: реальный проём, стекло снаружи прутьев, болты сзади; размеры и число креплений — prior'),
    ('05','Ящичек слева и коробка справа только у подъезда1','Пользователь16.11 исключил эти объекты у остальных подъездов','V7подъезда5: удалить4части; сохранить отдельно Entry1OnlyBoxesUnregistered.blend; не копировать на2–6')]:
    rid='H4-005A-R'+suffix; eid='H4-005A-E'+suffix
    if not any(r['id']==rid for r in rules): rules.append(dict(id=rid,text=text))
    if not any(x['id']==eid for x in examples): examples.append(dict(id=eid,rule_id=rid,title=text,given=given,when='Refine isolated entrance5',then=then,source_ids=[],check_status='reopen_geometry_pass_human_acceptance_pending'))
parent=next(x for x in d['tasks'] if x['id']=='H4-005')
parent['user_variant_correction_20261116']='Only entrance1 has left/right boxes. Entrances2-6 must omit them; V7 fixes isolated5 only, other scene instances not verified.'
save('BACKLOG.json',d)
write('SPRINT_3.md',read('SPRINT_3.md').replace('|in_progress|','|needs_review|'))
summary='16.11 V6/V7 H4-005A: grille behind actual transmissive glazing, rear bolt mounts; user says side boxes only at entrance1. V7 removes4parts at entrance5 and preserves Entry1OnlyBoxesUnregistered.blend. Fresh reopenPASS and actual front/rear renders viewed. Bolt counts/measurements are priors. SourceV5/V6 preserved, no Unity/master change. H4-005Aneeds_review, WIP0; Sprint3active, camera/registration questions remain. Architect/artist discipline adopted in00_Admin/ARCHITECT_ARTIST_WORKFLOW.md. Hourly rule-recall heartbeat automation id=automation ACTIVE; read-only audit plus local log, not autonomous modeling.'
for p in ['.ai-workspace/CURRENT_STATE.md','.ai-workspace/HANDOFF.md','00_Admin/memory-bank/activeContext.md']:
    append(p,summary)
append('SPRINT_3_REVIEW.md','## Userfeedback16.11 — V6/V7\n\n'+summary+'\n\nQA:8straight rods behind2glass panes;8rear bolt heads;2door leaves manifold.81other meshes protected atV6; V7only4boxparts removed. User confirms layerorder/boltedattachment and entryexception, not metric sizes or bolt count. This is an increment addendum, no formal Sprint3closure/DoneSP. Next source-camera and world-anchor verification before Unity placement.')
lib=json.loads(read('References/Dimensions/library.json'))
priors=[('bolt_shank_diameter',.008,'m'),('bolt_head_across_corners',.016,'m'),('washer_diameter',.022,'m'),('bolts_per_window',4,'count'),('glass_to_bar_clearance',.071,'m'),('rear_rail_depth',.018,'m'),('rear_rail_height',.04,'m'),('plate_width',.034,'m'),('plate_depth',.012,'m'),('plate_height',.045,'m'),('bolt_shank_length',.04,'m'),('washer_thickness',.003,'m'),('head_depth',.008,'m'),('rail_width_extension',.09,'m')]
for key,value,unit in priors:
    key='entry5.v6.'+key
    if not any(r['key']==key for r in lib['records']): lib['records'].append(dict(key=key,value=value,unit=unit,status='candidate_model_prior_not_surveyed',source=e+'/v6-receipt.json; Tools/refine_entry5_rear_grilles.py',applies_to='isolated entry5V6/V7',notes='User confirms rear bolted grille behind glazing; numerical dimensions/count chosen for model, not measured.'))
save('References/Dimensions/library.json',lib)
append('AGENTS.md','## Архитектурный разбор — пользователь16.11.2026\nПеред изменением геометрии применять `00_Admin/ARCHITECT_ARTIST_WORKFLOW.md`: конструкция/плоскости, пропорции/ритм, видимые стыки/крепления, индивидуальные исключения, затем детали. Проверять порядок слоёв на реальной геометрии. Ежечасная сверка правил через heartbeat `automation` сохраняет журнал в `00_Admin/RulesRecall/`; это не разрешение начинать новые задачи или игнорировать паузу.')
append('.ai-workspace/RECONSTRUCTION_WORKFLOW.md','## Архитектурная перспектива —16.11.2026\nПользователь принял обязательный разбор по `../00_Admin/ARCHITECT_ARTIST_WORKFLOW.md`. При повторении модуля сначала проверять индивидуальные исключения; при слоистом узле проверять глубину/опоры/крепление, а не только фронтальный силуэт. Применяется в рамках RC-01..RC-12; не подтверждает гипотезы и не расширяет scope.')
team=read('00_Admin/TEAM_RULES.md')
team=team.replace('Antigravity advisory','разрешённую внешнюю консультацию').replace('Доступный разрешённый Antigravity — советник; показывать его реальный ответ.','Текущий провайдер определяется EXTERNAL_AI_CURRENT_POLICY.md: только OmniRoute через разрешённый бесплатный маршрут; показывать реальный ответ.')
team=team.replace('В этом Game пока нет Git-репозитория/удалённого Project: sync `not_configured`, не запускать Dogapp-команды и не писать в чужие issues.','В Game проверен локальный Git-репозиторий; удалённые remotes не настроены. Локальные commits допустимы в узком scope, remote sync `not_configured`; не запускать Dogapp-команды и не писать в чужие issues.')
write('00_Admin/TEAM_RULES.md',team)
append('00_Admin/TEAM_RULES.md','## Ежечасная сверка и архитектурный разбор —16.11.2026\nПо прямому запросу пользователя включён heartbeat `automation`, каждый час в текущем чате: перечитать применимые правила/настройки, сверить backlog/sprint и сохранить журнал. Он не запускает новую продуктовую работу и уважает паузу. Применять ARCHITECT_ARTIST_WORKFLOW.md перед моделированием и при QA. Устаревшие упоминания Antigravity в исторических шаблонах не дают разрешения на вызов: действует EXTERNAL_AI_CURRENT_POLICY.md.')
consult=read('00_Admin/AI_CONSULTANTS.md')
consult=consult.replace('## Контракт','## Текущий приоритет\n\nПо последнему указанию пользователя действует EXTERNAL_AI_CURRENT_POLICY.md: только OmniRoute; Antigravity/Higgsfield не вызывать. Сведения Antigravity ниже — историческая справка, не активное разрешение.\n\n## Контракт',1)
consult=consult.replace('Использовать оба доступных инструмента по ситуации,','Использовать только разрешённый OmniRoute по ситуации,')
write('00_Admin/AI_CONSULTANTS.md',consult)
paths=['AGENTS.md','.ai-workspace/rules/MASTER_INDEX.md','.ai-workspace/rules/PRECEDENCE_AND_ROUTING.md','.ai-workspace/rules/HOW_TO_USE.md','.ai-workspace/PROJECT_CONTEXT.md','.ai-workspace/CURRENT_STATE.md','.ai-workspace/HANDOFF.md','.ai-workspace/supplemental-standards/README.md','00_Admin/TEAM_RULES.md','00_Admin/AI_DEVELOPMENT_WORKFLOW.md','00_Admin/EXTERNAL_AI_CURRENT_POLICY.md','00_Admin/AI_CONSULTANTS.md','00_Admin/memory-bank/activeContext.md','.ai-workspace/RECONSTRUCTION_WORKFLOW.md','00_Admin/ARCHITECT_ARTIST_WORKFLOW.md','SPRINT_3.md','00_Admin/SPRINT_EVENTS.json','BACKLOG.json','.agents/skills/grill-me/SKILL.md','.agents/skills/grilling/SKILL.md']
save('00_Admin/RulesRecall/20261116-initial.json',dict(timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),automation_id='automation',scope='Applicable project rules and current settings; historical sources are context',active_task=None,review_task='H4-005A',current_sprint=3,next_event='Sprint3 Development; camera/source validation pending',wip=0,roles='architectural artist -> QA -> user pending',rule_hashes={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths},conflicts_resolved=['TEAM_RULES stale no-Git text corrected after actual git inspection','Antigravity legacy references explicitly subordinate to OmniRoute-only policy'],automation_verified='Actual automation.toml ACTIVE hourly target=current thread',limits=['Hourly execution depends on scheduler availability; quotas not bypassed','Human acceptance pending','No Unity promotion','Architecture discipline effect not yet measured']))
print('REGISTERED_V7_AND_RULES',len(lib['records']))
