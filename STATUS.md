# Состояние GAME-001 — 2026-11-09

Unity 6000.0.73f1 / URP, Windows, первое лицо. Модель дома №4 из Blender подключена к сцене и новой сборке.

- Blender 5.2.3 LTS: исходник, FBX и собственная кирпичная текстура созданы. 7 meshes, 10500 triangles.
- Unity Scene: passed, импортированные bounds 8.25 × 26.40 × 32.40 м; фасад развёрнут к реке.
- Windows Build: Succeeded, 93696717 bytes, 0 errors (Evidence/build-result.txt).
- Built-player integration: Errors: 0 (Evidence/PlayerSmokeVisible/result.txt). Проверены диалог, квест до запуска генератора, ворота, свет и JSON-сериализация.
- Кадры настоящей сборки просмотрены: Evidence/PlayerSmokeVisible/02-dialogue.png и 03-district.png.
- Unity EditMode: ранее 9/9 passed; сюжетная логика не менялась.
- Ручное прохождение, мышь и доступность всех маршрутов: не проверены полностью.

Предыдущий Evidence/district-reference.png снят до исправления ориентации и не представляет финальную сцену. Скрытый запуск PlayerSmoke дал чёрные кадры; визуальное подтверждение — только PlayerSmokeVisible.
География художественно сжата; модели и текстура оригинальные, панорамы используются как референс. Платных ассетов нет.

Запуск: Builds/Windows/Dorogomilovo.exe. Интеграция Blender: ArtSource/Blender/README.md.

Обновление района 2026-11-09: создан Blender-мастер участка 800x800 м: ArtSource/Blender/District/Berezhkovskaya800.blend. 119 зданий/частей, 717 элементов геоданных. Точность и ограничения: ArtSource/Blender/District/README.md. В игровую сборку эта география ещё не переносилась.
