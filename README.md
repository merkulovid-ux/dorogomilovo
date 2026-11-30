# Москва 2026: Дорогомиловский рубеж (DorogomilovoUnity)

[![Dorogomilovo CI & Process Gate](https://github.com/merkulovid-ux/dorogomilovo/actions/workflows/ci.yml/badge.svg)](https://github.com/merkulovid-ux/dorogomilovo/actions/workflows/ci.yml)

Референсно-ориентированная 3D-реконструкция экстерьера дома **Бережковская набережная, д. 4** и окружающего 800-метрового квартала Дорогомилово (Москва) в связке **Blender 5.2 LTS → Unity 6 URP (`6000.0.73f1`)**.

## Ключевые ссылки
- **Доска задач и спринтов (GitHub Project #5):** https://github.com/users/merkulovid-ux/projects/5
- **Канонический бэклог (Example Mapping):** [BACKLOG.md](BACKLOG.md)
- **Правила проекта и реконструкции:** [AGENTS.md](AGENTS.md), [00_Admin/TEAM_RULES.md](00_Admin/TEAM_RULES.md), [.ai-workspace/RECONSTRUCTION_WORKFLOW.md](.ai-workspace/RECONSTRUCTION_WORKFLOW.md)
- **Политика Git и публичного репозитория:** [00_Admin/GIT_TRACKING_POLICY.md](00_Admin/GIT_TRACKING_POLICY.md), [00_Admin/SPRINT_CLOSE_GIT_HYGIENE.md](00_Admin/SPRINT_CLOSE_GIT_HYGIENE.md)
- **Сторонние бесплатные CC0-ассеты и атрибуции:** [ATTRIBUTIONS.md](ATTRIBUTIONS.md)

## Принципы разработки
1. **Только экстерьер** (интерьеры исключены) и **только бесплатные легальные инструменты/CC0-ассеты**.
2. **Blender-first (`PROCESS-077`):** вся геометрия, UV-развёртки и внешние 3D-объекты сначала интегрируются в мастер-сцену `DorogomilovoUnified.blend`, затем экспортируются в Unity 6 URP по каноническому профилю `fbx_urp_explicit_pbr_v2`.
3. **Разделение приёмки:** `technical_verification`, `ai_review` и `human_acceptance` фиксируются раздельно.
4. **Scrum + Example Mapping:** строгий `WIP ≤ 1`, цикл `Planning → Development → QA → Review → Retro → Forecast`, автоматический gate `Tools/sprint_process.py` и двухуровневая синхронизация бэклога с GitHub Issues и Project #5.

## Быстрые команды проверки
```bash
# Проверка спринтового gate и юнит-тестов процесса
python3 Tools/sprint_process.py current
python3 Tools/test_sprint_process.py

# Fake-API тест и живая синхронизация BACKLOG.md -> GitHub Issues & Project #5
node --test Tools/test_github_project_sync.mjs
node Tools/sync_github_project.mjs
```

> Тяжёлые исходники (`/ArtSource/`, `/Builds/`, `/Evidence/`), личные фотореференсы (`/References/`) и сгенерированные кеши Unity намеренно исключены из публичного Git-репозитория в соответствии с [00_Admin/GIT_TRACKING_POLICY.md](00_Admin/GIT_TRACKING_POLICY.md).
