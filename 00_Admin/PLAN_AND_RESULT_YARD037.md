# PLAN_AND_RESULT_YARD037 — СЗ-сектор северного газона у синего забора 2А

- **Backlog ID / Sprint ID:** `YARD-037` / `S15-08` (`2 SP`, Low-Med)
- **Дата старта:** `08.12.2026`
- **Роли RACI:** Responsible: Environment Artist (`game-environment-art`) | Accountable: Scrum Master | Informed: Пользователь

## Цель (Goal)
Сверить координаты с `YARD-017` (`domclick-04-workout`) во избежание дублей и доукомплектовать СЗ-сектор у тёмно-синего забора `2А` напротив ротонды (`093639/F0001–F0002`): чёрный турник-комплекс с наклонной коричневой доской/горкой, парковая скамья у забора, серая опора освещения, тонкая нижняя сетка (`h = 0.60 м`, `alpha-cutout`, без `MeshCollider`) по низу синего забора и V-образное дерево (летняя листва в `Season_Summer_Foliage`).

## Критерии приёмки (DoD)
- Бюджет `≤ 6 000` треуг., `UV0` 100%, без `MeshCollider` на тонких прутьях/сетке/листве, `COURTYARD_PROPORTIONS_AUDIT_PASS`.

## Фактический результат (Result)
*(Заполняется после выполнения и визуальной проверки.)*

## Result
- **Статус:** `needs_review` (`technical_verification: PASS`, `human_acceptance: pending`).
- **Факт:** `YARD037_COMPLETE tris=668` (`main=508, leaves=160`), `UV0` 100%; на `unity-yard037-nw-workout.png` подтверждены чёрный воркаут с наклонной доской, скамья+урна, серая опора, нижняя сетка `0.60 м` вдоль синего забора `2А` и V-дерево.
- **Финальная сборка:** `SEASON_GUARD_AUDIT_PASS 122/0/0`, `UNITY_EXIT_CODE=0`, `WALKABILITY 15/15`.
