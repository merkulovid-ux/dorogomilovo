"""Bind adopted local RC rules to existing backlog stories, preserving statuses/history."""
from pathlib import Path
import json,re,hashlib
R=Path(__file__).resolve().parents[1];E=R/'Evidence/WorkflowAdoption20261110';DOC='.ai-workspace/RECONSTRUCTION_WORKFLOW.md'
def read(p):return json.loads((R/p).read_text(encoding='utf-8'))
def write(p,d):(R/p).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert (R/DOC).exists() and DOC in (R/'AGENTS.md').read_text(encoding='utf-8'), 'Rules must be written and connected before backlog changes'
before=read('Evidence/WorkflowAdoption20261110/BACKLOG.json.before');d=read('BACKLOG.json')
mapping={
'VIS-001':(['05','10','11'],'На малом фрагменте проверить три палитры, normal/roughness, UV-масштаб и читаемый свет. Сохранить Blender/Unity снимки из фиксированной незакрытой камеры до полной повторной сборки.'),
'H4-002':(['01','03'],'Связать источники с гранями/секциями и камерами; исключить ошибочные адреса. Отделить настроечные ориентиры от независимых проверочных; сохранить список расхождений.'),
'H4-003':(['02','03','04'],'Проверить ритм фасада целиком в контрольных видах; затем распределить реальные варианты балконных модулей по граням/этажам, сохраняя исключения.'),
'H4-004':(['05','06','07'],'Сверить отдельные материалы витрин/цоколя, масштаб профилей и локальные детали по фото. Атласы/декали применять по пользе; проёмы и выступы сохранять объёмными.'),
'H4-PLAN-001':(['01','03'],'Отделить параметры из документов от аналогов и оценок; найденный план проверить по внешним контрольным признакам. Интерьеры не создавать.'),
'H4-005':(['03','04'],'Создать семейства фактически разных входов с привязкой к источникам; проверить pivot, размеры и стыки. Номер подъезда не угадывать по похожей двери.'),
'H4-006':(['03','04'],'Проверить каждый торец отдельной камерой и сохранить его окна, кондиционеры, кабели, трубы и варианты угловых балконов; размеры хранить с источником.'),
'YARD-001':(['01','08'],'Свести уже имеющиеся виды с обеих сторон в опорную схему. Подтверждённые связи, картографические контуры и оценочные координаты отобразить раздельно.'),
'YARD-002':(['04','08'],'Собрать связные гаражные ряды из подтверждённых крыльев/типов ворот; скрытый стык оставить локальной гипотезой. Проверить общий контур и стыки в нескольких видах.'),
'YARD-003':(['04','08'],'Использовать обе сфотографированные стороны площадки. Различить узкую сетчатую калитку и широкие створки, траву/дорожку и грунт под кронами; проверять отдельные скрытые стыки, не откладывать весь объект.'),
'YARD-004':(['01','04'],'Проверить адресную принадлежность оборудования; собрать реальные семейства элементов и их взаимное положение. Каталожный аналог помечать аналогом до идентификации.'),
'YARD-005':(['01','04'],'Разделить подтверждённый тип оборудования и его оценочное размещение; проверить размеры/стыки модулей и соседство оград по источникам.'),
'YARD-006':(['08','11'],'Сверить проезды и постоянные границы парковки по нескольким видам. Коллизии/проход от первого лица проверить отдельно; временные машины не считать постоянной планировкой.'),
'YARD-007':(['04','07','11'],'Различить реальные типы/размеры крон и локальные покрытия; повторяемую растительность использовать экземплярами. Проверить обзор контрольных камер и измерить стоимость до заявлений об оптимизации.'),
'YARD-008':(['04','06'],'Собрать семейства подтверждённых оград, лавок, урн и ограничителей с размерами/pivot; атлас профилей применять условно, уникальные элементы и неизвестные функции сохранять отдельно.'),
'YARD-009':(['05','07'],'Разделить геометрию перепадов, базовые покрытия и локальные заплаты/грязь. Проверить масштаб фактуры и стыки; карту материала не выдавать за измеренный рельеф.'),
'DATA-001':(['01','03'],'Каждое численное значение хранить с единицей, источником и статусом. Камерную подгонку независимо проверить; неизвестные размеры не превращать в подтверждённые.'),
'ENV-001':(['03','04','05'],'Экономику6 проверять отдельными камерами; сохранить сетку панелей, вход/ступени и реальные оконные варианты. Тестировать модульные стыки и перенос материалов.'),
'UNITY-001':(['05','10','11'],'Сначала проверить эталонный фрагмент в URP, затем масштаб, нормали, материалы/карты и коллизии в сцене. Свет/пайплайн и пробные сцены изолировать; техническую и визуальную приёмку записать отдельно.'),
'QA-001':(['03','10','11'],'Открыть фактические контрольные изображения и проверить проход от первого лица, экспорт и измеренную производительность. Отдельно указать пропуски, визуальные расхождения и обратную связь пользователя.'),
'PHOT-051':(['01','08'],'Сопоставить крыши и ворота в нескольких видах; подтверждение связности сохранить отдельно от оценочной формы скрытого соединения.'),
'PHOT-052':(['03','04'],'Сопоставить конкретные входы по постоянным признакам; сохранить варианты и номера только при доказательстве. Проверить референсный вид до размножения шаблона.'),
'PHOT-053':(['04','09'],'Скульптуру/постамент сверить по нескольким ракурсам. Фотограмметрию применять только при пригодной серии, начиная с малого теста; при отсутствии серии продолжать редактируемую модель по источникам.'),
'PHOT-054':(['01','08'],'Сопоставить стороны котельной4с2 с гаражами и проездами; назначение/размеры отдельных скрытых элементов не заимствовать у соседнего10с4.'),
'PHOT-055':(['03','04'],'Проверить фасад и вход Экономики6 отдельными видами; относительную сетку и документальную этажность не считать измеренной высотой здания.'),
'PHOT-056':(['07','08'],'Свести бордюры, дорожки, стволы и клумбы у скульптуры в схему; сохранить локальные покрытия/маски по фото и отделить скрытые границы.'),
'PHOT-057':(['05','06','07'],'Разделить витрины, цоколь, таблички и локальный износ; проверить материалы/масштаб в движке, повторяемые профили и уникальные элементы хранить раздельно.')}
for t in d['tasks']:
    if t['id'] not in mapping:continue
    ids,check=mapping[t['id']];ids=['RC-'+i for i in ids]
    t['workflow_document']=DOC;t['workflow_rules']=['RC-02']+ids if 'RC-02' not in ids else ids
    t['workflow_checks']=[check];t['workflow_adoption_status']='rules_adopted_implementation_status_unchanged'
    rules=t['example_mapping']['rules'];existing=next((r for r in rules if r.get('adoption_tag')=='master3d20261110'),None)
    if existing is None:
        n=max([int(m.group(1)) for r in rules if (m:=re.search(r'-R(\d+)$',r['id']))]+[0])+1
        existing={'id':t['id']+'-R'+str(n).zfill(2),'adoption_tag':'master3d20261110'};rules.append(existing)
    existing.update({'text':', '.join(ids)+'. '+check,'workflow_document':DOC,'workflow_rules':ids})
d['working_rules']={'document':DOC,'adopted':'2026-11-10','basis':'User explicitly requested rules first, then backlog','scope':'project exterior; conditional methods applied where appropriate','implementation_acceptance':'separate from rule adoption'}
assert {t['id']:t['status'] for t in before['tasks']}=={t['id']:t['status'] for t in d['tasks']}
assert [t['id'] for t in d['tasks'] if t['status']=='in_progress']==['VIS-001']
write('BACKLOG.json',d)
managed=read('Evidence/WorkflowAdoption20261110/managed-rules-before.json')
after={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'.ai-workspace/rules').rglob('*') if p.is_file()}
assert after==managed,'Managed center files changed'
write('Evidence/WorkflowAdoption20261110/validation.json',{'status':'data_checks_passed_browser_pending','sequence':'ruleswrittenandAGENTSconnected_before_backlog_update','workflow_rule_count':11,'mapped_stories':len(mapping),'preserved_task_ids':len(d['tasks']),'task_statuses_unchanged':True,'managed_rules_unchanged':len(managed),'wip':['VIS-001'],'implementation':'not performed by adoption','independent_rule_review':'passed; no material issues','backups':'Evidence/WorkflowAdoption20261110/*.before'})
for name in ['CURRENT_STATE.md','HANDOFF.md']:
    p=R/'.ai-workspace'/name;mark='2026-11-10 WORKFLOW-ADOPTION'
    if mark not in p.read_text(encoding='utf-8'):
        with p.open('a',encoding='utf-8') as f:f.write('\n\n'+mark+': userrequiredrulesfirstthenbacklog. Local .ai-workspace/RECONSTRUCTION_WORKFLOW.md RC01..11 adoptedandlinkedfromAGENTSbeforebacklogmutation.27existingopenstories nowhaveapplicablerules+concretechecks; IDs/allstatuses preserved, VIS001soleactive. Managed9centerfileshashunchanged. Examples/views regenerated; adoptionnotimplementation/modelacceptance. Backups/evidence Evidence/WorkflowAdoption20261110. NextVIS001smallmaterialexportteststillpending.\n')
print('WORKFLOW_ADOPTION_PASS',len(mapping),'stories, statuses preserved, managed',len(managed),'unchanged')
