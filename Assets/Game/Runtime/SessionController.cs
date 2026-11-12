using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace Dorogomilovo
{
    public sealed class SessionController : MonoBehaviour
    {
        public static SessionController Instance { get; private set; }
        public StoryState State { get; private set; } = new StoryState();
        public PlayerMotor player;
        public GameObject gate;
        public Light[] restoredLights;
        public Interactable Nearest { get; private set; }
        public string Overlay { get; private set; } = "start";
        public string Speaker { get; private set; }
        public string Speech { get; private set; }
        public List<Choice> Choices { get; } = new List<Choice>();
        public string Toast { get; private set; }
        float toastUntil;
        Interactable[] interactables;
        AudioSource audioSource;
        AudioClip chime;
        public bool HasOverlay => !string.IsNullOrEmpty(Overlay);
        public string SavePath => Path.Combine(Application.persistentDataPath, "dorogomilovo-slot1.json");
        public bool HasSave => File.Exists(SavePath) || File.Exists(SavePath + ".bak");
        public sealed class Choice
        {
            public string text;
            public Action action;
            public Choice(string text, Action action) { this.text = text; this.action = action; }
        }

        void Awake()
        {
            Instance = this;
            Application.targetFrameRate = 60;
            audioSource = gameObject.AddComponent<AudioSource>();
            chime = AudioClip.Create("Interaction", 4800, 1, 24000, false);
            var samples = new float[4800];
            for (int i = 0; i < samples.Length; i++) samples[i] = Mathf.Sin(i * 2 * Mathf.PI * 660 / 24000) * .07f * (1 - i / 4800f);
            chime.SetData(samples, 0);
        }
        void Start()
        {
            interactables = FindObjectsByType<Interactable>(FindObjectsInactive.Include, FindObjectsSortMode.None);
            ApplyWorld();
        }
        void OnDestroy() { if (Instance == this) Instance = null; if (chime) Destroy(chime); }
        void Update()
        {
            if (Time.unscaledTime > toastUntil) Toast = null;
            player.blocked = HasOverlay;
            if (Input.GetKeyDown(KeyCode.Escape))
            {
                if (Overlay == "start") return;
                Overlay = HasOverlay ? null : "pause";
            }
            if (Overlay == "start") return;
            if (Input.GetKeyDown(KeyCode.F5)) Save();
            if (Input.GetKeyDown(KeyCode.F9)) Load();
            if (Overlay == "dialogue" || Overlay == "ending" || Overlay == "pause") return;
            if (Input.GetKeyDown(KeyCode.I)) Overlay = Overlay == "inventory" ? null : "inventory";
            if (Input.GetKeyDown(KeyCode.J)) Overlay = Overlay == "journal" ? null : "journal";
            if (Input.GetKeyDown(KeyCode.M)) Overlay = Overlay == "map" ? null : "map";
            Nearest = null;
            if (HasOverlay) return;
            float best = float.MaxValue;
            foreach (var item in interactables)
            {
                if (!item || !item.gameObject.activeInHierarchy || !item.Available(State)) continue;
                float distance = Vector3.Distance(item.transform.position, player.transform.position + Vector3.up * .7f);
                Vector3 direction = item.transform.position + Vector3.up * .6f - Camera.main.transform.position;
                if (Vector3.Dot(Camera.main.transform.forward, direction.normalized) < .55f) continue;
                if (Physics.Linecast(Camera.main.transform.position, item.transform.position + Vector3.up * .6f, out var hit)
                    && hit.collider.GetComponentInParent<Interactable>() != item) continue;
                if (distance < item.radius && distance < best) { Nearest = item; best = distance; }
            }
            if (Nearest && Input.GetKeyDown(KeyCode.E)) Interact(Nearest.kind);
        }

        public void NewGame()
        {
            State = new StoryState(); Overlay = null; ApplyWorld(); Teleport();
            Notify("Дорогомилово, январь 2026. Серёжа ждёт у выхода из убежища.");
        }
        public void Close() { Overlay = null; player.blocked = false; }
        public void Show(string panel) { Overlay = panel; }
        public void Notify(string text) { Toast = text; toastUntil = Time.unscaledTime + 5; audioSource.PlayOneShot(chime); }
        void Say(string speaker, string text, params Choice[] choices)
        {
            Speaker = speaker; Speech = text; Choices.Clear(); Choices.AddRange(choices); Overlay = "dialogue"; player.blocked = true;
        }
        Choice Leave(string text = "До встречи.") => new Choice(text, Close);
        void Commit(string message) { ApplyWorld(); Close(); Notify(message); }

        public void Interact(InteractionKind kind)
        {
            switch (kind)
            {
                case InteractionKind.Sergey:
                    if (!State.questAccepted)
                        Say("ДЯДЯ СЕРЁЖА · бывший диспетчер", "Проснулся, инженер? В Москве теперь два вида света: тот, что в воспоминаниях, и тот, за который стреляют.\n\nМне бы корвалолу. Аптека за блокпостом ещё цела. Только у охраны инструкция: без печати не пускать. Электричества нет, а документооборот жив.",
                            new Choice("Я найду лекарство. Как пройти?", () => { State.AcceptQuest(); Say("СЕРЁЖА", "У подъезда висит распоряжение о техническом доступе. Ты ведь инженер — прочитай. Или обменяй консервы на проход. За складом ещё есть служебная калитка.\n\nАптека — справа, за поперечной улицей. Журнал на J, схема квартала на M.", Leave("Понял. Вернусь.")); }), Leave("Сначала осмотрюсь."));
                    else if (!State.medicineTaken)
                        Say("СЕРЁЖА", "Аптека за блокпостом, на восточной стороне квартала. По указателям не ошибёшься. Только сначала реши вопрос с проходом.", Leave());
                    else if (!State.medicineDelivered)
                        Say("СЕРЁЖА", "Нашёл? Ну, значит, отечественная фармацевтика ещё держится. На довоенных запасах, конечно.",
                            new Choice("Отдать лекарство", () => { State.DeliverMedicine(); ApplyWorld(); Say("СЕРЁЖА", "Спасибо. Вот 150 рублей — пока ещё деньги.\n\nРаз уж ты инженер: у набережной стоит резервный генератор. Предохранитель должен быть в ящике у склада. Верни свет хотя бы в этот двор. Может, люди перестанут бояться каждого шороха.", Leave("Попробую запустить генератор.")); }));
                    else if (!State.generatorRepaired)
                        Say("СЕРЁЖА", "Предохранитель ищи у западного склада. Генератор — на востоке, возле реки. Он старый, зато не требует обновить приложение перед запуском.", Leave());
                    else
                        Say("СЕРЁЖА", "Смотри. Окна светятся. Люди ещё не знают, кого благодарить, и это хорошо. Значит, сделали дело.\n\nЗа рекой тоже кто-то включил фонарь. Завтра попробуем связаться.",
                            new Choice(State.endingSeen ? "Посмотреть итог эпизода" : "Завершить эпизод: «Свет во дворе»", () => { State.Finish(); Overlay = "ending"; Save(); }), Leave("Ещё прогуляюсь по кварталу."));
                    break;
                case InteractionKind.Guard:
                    if (State.gateOpened) { Say("ОХРАННИК СЗО", "Проход открыт. Только генератор не трогай без дела. Хотя... если умеешь чинить, трогай.", Leave()); break; }
                    var options = new List<Choice>();
                    if (State.questAccepted)
                    {
                        if (State.noteRead) options.Add(new Choice("[Инженер] По распоряжению № 17 технический персонал проходит без печати.", () => { State.OpenGate(1); Commit("Открыт проход: охрана признала технический допуск."); }));
                        if (State.food > 0) options.Add(new Choice("[Обмен] Одна банка консервов за проход.", () => { State.OpenGate(2); Commit("Проход открыт. Консервы переданы охране."); }));
                    }
                    options.Add(new Choice("Есть другой путь?", () => Say("ОХРАННИК СЗО", "По инструкции — нет. А за западным складом инструкция заканчивается. Но я тебе этого не говорил.", Leave())));
                    options.Add(Leave("Я вернусь."));
                    Say("ОХРАННИК СЗО", "Стой. Проход в аптечный сектор по разрешению. Бумажному. Цифровые пропуска принимаем, когда появится цифровое электричество.", options.ToArray());
                    break;
                case InteractionKind.Notice:
                    State.noteRead = true;
                    Say("РАСПОРЯЖЕНИЕ № 17", "Технический персонал ТЭЦ-12 допускается к объектам резервного электроснабжения без дополнительной печати.\n\nВнизу карандашом: «Не отдавайте последние консервы за право делать свою работу».\n\nОткрыт аргумент в разговоре с охраной.", Leave("Запомнить и убрать листок."));
                    break;
                case InteractionKind.Passage:
                    if (!State.questAccepted) Say("СЛУЖЕБНАЯ КАЛИТКА", "За складом есть проход в аптечный сектор. Сначала стоит узнать у Серёжи, что происходит.", Leave("Вернуться."));
                    else { State.OpenGate(3); player.Teleport(new Vector3(-17, .1f, 6)); Commit("Вы прошли по техническому коридору за складом."); }
                    break;
                case InteractionKind.Medicine:
                    if (!State.gateOpened) break;
                    if (State.TakeMedicine()) Commit("Найден корвалол. Вернитесь к Серёже.");
                    break;
                case InteractionKind.Fuse:
                    if (State.TakeFuse()) Commit("Предохранитель положен в рюкзак.");
                    break;
                case InteractionKind.Generator:
                    if (State.generatorRepaired) Say("РЕЗЕРВНЫЙ ГЕНЕРАТОР", "Двигатель работает ровно. Линия двора запитана. Осталось рассказать Серёже.", Leave());
                    else if (!State.medicineDelivered) Say("РЕЗЕРВНЫЙ ГЕНЕРАТОР", "Сгорел предохранитель. Работы на полчаса. Но сначала нужно отнести Серёже лекарство.", Leave());
                    else if (!State.fuseTaken) Say("РЕЗЕРВНЫЙ ГЕНЕРАТОР", "Нужен предохранитель. Подходящий можно найти в техническом ящике у западного склада.", Leave());
                    else Say("РЕЗЕРВНЫЙ ГЕНЕРАТОР", "Контакты целы. Новый предохранитель вернёт питание на линию жилого двора.", new Choice("Установить предохранитель и запустить", () => { State.RepairGenerator(); Commit("Во дворе зажёгся свет. Серёжа должен это увидеть."); }), Leave("Пока отойти."));
                    break;
                case InteractionKind.Memorial:
                    Say("ЗАПИСКА НА СКАМЕЙКЕ", "«Мама, если вернёшься: мы у Серёжи, возле старого убежища. Дом не бросили. Просто здесь теплее».\n\nПод запиской лежит ключ на синей нитке.", Leave("Оставить записку на месте."));
                    break;
            }
        }
        public void ApplyWorld()
        {
            if (gate) gate.SetActive(!State.gateOpened);
            if (interactables != null) foreach (var item in interactables)
            {
                if (!item) continue;
                if (item.kind == InteractionKind.Medicine) item.gameObject.SetActive(!State.medicineTaken);
                if (item.kind == InteractionKind.Fuse) item.gameObject.SetActive(!State.fuseTaken);
            }
            if (restoredLights != null) foreach (var light in restoredLights) if (light) light.enabled = State.generatorRepaired;
        }
        void Teleport()
        {
            player.Teleport(new Vector3(State.x, State.y, State.z));
            if (Camera.main) Camera.main.GetComponent<FirstPersonCamera>().Snap();
        }
        public void Save()
        {
            var position = player.transform.position; State.x = position.x; State.y = position.y; State.z = position.z;
            try { SaveStore.Write(SavePath, State); Notify("Игра сохранена"); }
            catch (Exception e) { Debug.LogError(e); Notify("Не удалось сохранить игру. Проверьте доступ к папке сохранений."); }
        }
        public void Load()
        {
            if (!SaveStore.TryRead(SavePath, out var loaded, out bool backup)) { Notify("Нет исправного сохранения. Текущая игра не изменена."); return; }
            State = loaded; ApplyWorld(); Teleport(); Close(); Notify(backup ? "Загружена резервная копия сохранения" : "Игра загружена");
        }
    }
}
