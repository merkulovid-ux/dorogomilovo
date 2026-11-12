using UnityEngine;

namespace Dorogomilovo
{
    // Resolution-independent Russian UI; no web fonts or network dependencies.
    public sealed class GameHud : MonoBehaviour
    {
        GUIStyle heading, body, small, button, accent;
        Texture2D panel, buttonBg;
        readonly Color ink = new Color(.90f, .91f, .85f);
        readonly Color amber = new Color(.95f, .68f, .34f);
        void Init()
        {
            panel = Solid(new Color(.045f, .065f, .07f, .96f));
            buttonBg = Solid(new Color(.15f, .21f, .21f, 1));
            heading = new GUIStyle(GUI.skin.label) { fontSize = 32, fontStyle = FontStyle.Bold, wordWrap = true };
            heading.normal.textColor = ink;
            body = new GUIStyle(GUI.skin.label) { fontSize = 20, wordWrap = true, richText = false };
            body.normal.textColor = ink;
            small = new GUIStyle(body) { fontSize = 15 }; small.normal.textColor = new Color(.62f, .72f, .70f);
            accent = new GUIStyle(body) { fontSize = 17, fontStyle = FontStyle.Bold }; accent.normal.textColor = amber;
            button = new GUIStyle(GUI.skin.button) { fontSize = 18, alignment = TextAnchor.MiddleLeft, wordWrap = true, padding = new RectOffset(18, 18, 9, 9) };
            button.normal.background = buttonBg; button.normal.textColor = ink;
            button.hover.textColor = amber; button.active.textColor = amber;
        }
        static Texture2D Solid(Color c) { var t = new Texture2D(1, 1); t.SetPixel(0, 0, c); t.Apply(); return t; }
        void OnDestroy() { if (panel) Destroy(panel); if (buttonBg) Destroy(buttonBg); }
        void Box(Rect rect) { GUI.DrawTexture(rect, panel); }
        bool Btn(float x, float y, float w, string text, float h = 48) => GUI.Button(new Rect(x, y, w, h), text, button);

        void OnGUI()
        {
            var game = SessionController.Instance; if (!game) return;
            if (body == null) Init();
            float scale = Mathf.Min(Screen.width / 1280f, Screen.height / 720f);
            float left = (Screen.width - 1280 * scale) / 2;
            float top = (Screen.height - 720 * scale) / 2;
            GUI.matrix = Matrix4x4.TRS(new Vector3(left, top), Quaternion.identity, new Vector3(scale, scale, 1));
            if (game.Overlay != "start")
            {
                Box(new Rect(22, 20, 640, 90));
                GUI.Label(new Rect(40, 30, 600, 25), "ДОРОГОМИЛОВО / СВЕТ ВО ДВОРЕ", accent);
                GUI.Label(new Rect(40, 62, 600, 44), game.State.Objective, small);
                Box(new Rect(1008, 20, 250, 66));
                GUI.Label(new Rect(1026, 31, 220, 26), game.State.money + " ₽  /  " + game.State.experience + " ОПЫТА", accent);
                GUI.Label(new Rect(1026, 59, 220, 22), "ЯНВАРЬ 2026 · 16:40", small);
                Box(new Rect(22, 661, 1236, 40));
                GUI.Label(new Rect(38, 668, 1210, 26), "WASD / стрелки — идти    Shift — бег    E — действие    I — рюкзак    J — журнал    M — карта    F5 / F9 — сохранить / загрузить", small);
                if (game.Nearest && !game.HasOverlay)
                {
                    Box(new Rect(360, 575, 560, 56));
                    GUI.Label(new Rect(380, 588, 530, 34), "[ E ]  " + game.Nearest.title, body);
                }
                if (!game.HasOverlay)
                {
                    GUI.Label(new Rect(633, 344, 24, 30), "+", body);
                    if (Cursor.lockState != CursorLockMode.Locked)
                        GUI.Label(new Rect(390, 530, 550, 35), "Щёлкните по игре для управления мышью", accent);
                }
            }
            if (!string.IsNullOrEmpty(game.Toast))
            {
                Box(new Rect(290, 117, 700, 63));
                GUI.Label(new Rect(308, 130, 664, 46), game.Toast, accent);
            }
            switch (game.Overlay)
            {
                case "start":
                    Box(new Rect(55, 85, 625, 555));
                    GUI.Label(new Rect(88, 117, 550, 30), "МОСКВА 2026", accent);
                    GUI.Label(new Rect(86, 170, 555, 95), "ДОРОГОМИЛОВСКИЙ\nРУБЕЖ", heading);
                    GUI.Label(new Rect(88, 287, 540, 106), "После Чёрного Ноября город живёт кварталами. Найдите лекарство для старого диспетчера. Верните свет в один московский двор.", body);
                    if (Btn(88, 418, 540, "Начать эпизод · Свет во дворе")) game.NewGame();
                    GUI.enabled = game.HasSave;
                    if (Btn(88, 478, 540, "Продолжить сохранённую игру")) game.Load();
                    GUI.enabled = true;
                    GUI.Label(new Rect(88, 550, 540, 62), "От первого лица · WASD — идти · мышь — осмотреться\nE — действие · Esc — освободить курсор", small);
                    break;
                case "dialogue":
                    Box(new Rect(170, 187, 940, 454));
                    GUI.Label(new Rect(204, 213, 870, 32), game.Speaker, accent);
                    GUI.Label(new Rect(204, 257, 870, 178), game.Speech, body);
                    float cy = 439;
                    for (int i = 0; i < game.Choices.Count; i++)
                    {
                        var choice = game.Choices[i];
                        if (Btn(204, cy, 870, choice.text, 43)) { choice.action(); break; }
                        cy += 47;
                    }
                    break;
                case "pause":
                    Box(new Rect(395, 175, 490, 400));
                    GUI.Label(new Rect(431, 202, 430, 50), "ПАУЗА", heading);
                    if (Btn(431, 278, 418, "Продолжить")) game.Close();
                    if (Btn(431, 336, 418, "Сохранить игру")) game.Save();
                    if (Btn(431, 394, 418, "Загрузить игру")) game.Load();
                    if (Btn(431, 452, 418, "Главное меню")) game.Show("start");
                    if (Btn(431, 510, 418, "Выйти", 38)) Application.Quit();
                    break;
                case "inventory":
                    Sheet("РЮКЗАК", "Консервы: " + game.State.food + "\nНаличные: " + game.State.money + " рублей\n\n" +
                        (game.State.medicineTaken && !game.State.medicineDelivered ? "Корвалол — для Серёжи\n" : "") +
                        (game.State.fuseTaken && !game.State.generatorRepaired ? "Предохранитель — для резервного генератора\n" : "") +
                        (game.State.noteRead ? "Запись: технический допуск по распоряжению № 17" : ""), game);
                    break;
                case "journal":
                    Sheet("ЖУРНАЛ / СВЕТ ВО ДВОРЕ", Mark(game.State.questAccepted) + "Поговорить с Серёжей\n" +
                        Mark(game.State.gateOpened) + "Пройти в аптечный сектор\n" + Mark(game.State.medicineTaken) + "Найти корвалол\n" +
                        Mark(game.State.medicineDelivered) + "Отдать лекарство\n" + Mark(game.State.fuseTaken) + "Найти предохранитель\n" +
                        Mark(game.State.generatorRepaired) + "Вернуть свет во двор\n" + Mark(game.State.endingSeen) + "Рассказать Серёже", game);
                    break;
                case "map": DrawMap(game); break;
                case "ending":
                    string route = game.State.gateRoute == 1 ? "Вы убедили охрану: знания оказались полезнее печати." : game.State.gateRoute == 2 ? "Вы обменяли консервы на проход. В этом городе всё ещё есть цена." : "Вы нашли служебный проход и обошли блокпост.";
                    Sheet("ЭПИЗОД ЗАВЕРШЁН", "СВЕТ ВО ДВОРЕ\n\nСерёжа получил лекарство. В домах снова горит свет.\n\n" + route + "\n\n" + game.State.experience + " опыта · " + game.State.money + " рублей\n\nЗавтра — связь с другим берегом. Сегодня можно просто пройтись по освещённому двору.", game);
                    break;
            }
            GUI.matrix = Matrix4x4.identity;
        }
        static string Mark(bool done) => done ? "[+]  " : "[  ]  ";
        void Sheet(string title, string text, SessionController game)
        {
            Box(new Rect(235, 170, 810, 464));
            GUI.Label(new Rect(270, 200, 745, 45), title, heading);
            GUI.Label(new Rect(272, 268, 740, 278), text, body);
            if (Btn(272, 566, 740, "Вернуться в квартал · Esc")) game.Close();
        }
        void DrawMap(SessionController game)
        {
            Box(new Rect(215, 145, 850, 498));
            GUI.Label(new Rect(250, 166, 775, 45), "СХЕМА КВАРТАЛА", heading);
            GUI.Label(new Rect(250, 215, 775, 27), "СЕВЕР ↑    Аптечный сектор за поперечной улицей", small);
            Rect map = new Rect(270, 252, 560, 306);
            GUI.color = new Color(.22f,.28f,.28f); GUI.DrawTexture(map, Texture2D.whiteTexture);
            GUI.color = new Color(.40f,.46f,.44f); GUI.DrawTexture(new Rect(map.x, map.y+145, map.width, 30), Texture2D.whiteTexture);
            GUI.color = Color.white;
            Pin(map, -17, -17, "УБЕЖИЩЕ / СЕРЁЖА", amber);
            Pin(map, -21, -3, "СКЛАД", ink);
            Pin(map, 0, -3, "БЛОКПОСТ", amber);
            Pin(map, 18, 15, "АПТЕКА", ink);
            Pin(map, 24, -15, "ГЕНЕРАТОР", ink);
            Pin(map, game.player.transform.position.x, game.player.transform.position.z, "ВЫ", new Color(.4f,1,.7f));
            GUI.Label(new Rect(855, 293, 175, 180), "Обход блокпоста — у западного склада.\n\nНабережная — на востоке.", small);
            if (Btn(250, 581, 775, "Закрыть карту · M")) game.Close();
        }
        void Pin(Rect map, float x, float z, string label, Color color)
        {
            float px = map.x + (x + 35) / 70 * map.width;
            float py = map.y + (28 - z) / 56 * map.height;
            GUI.color = color; GUI.DrawTexture(new Rect(px-3,py-3,7,7), Texture2D.whiteTexture); GUI.color = Color.white;
            GUI.Label(new Rect(px+7, py-12, 200, 28), label, small);
        }
    }
}
