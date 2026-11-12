using System;

namespace Dorogomilovo
{
    // All persistent world facts live here. Scene objects are projections of these facts.
    [Serializable]
    public sealed class StoryState
    {
        public int version = 1;
        public int chapter;
        public bool questAccepted;
        public bool medicineTaken;
        public bool medicineDelivered;
        public bool fuseTaken;
        public bool generatorRepaired;
        public bool gateOpened;
        public bool noteRead;
        public bool endingSeen;
        public int gateRoute; // 0 none, 1 persuasion, 2 barter, 3 service passage
        public int food = 2;
        public int money = 350;
        public int experience;
        public float x = -17;
        public float y = 0.1f;
        public float z = -19;

        public string Objective
        {
            get
            {
                if (!questAccepted) return "Поговорите с Дядей Серёжей у убежища";
                if (!medicineTaken) return gateOpened ? "Найдите лекарство в аптеке за блокпостом" : "Найдите путь за блокпост: разговор, обмен или обход";
                if (!medicineDelivered) return "Вернитесь к Серёже с лекарством";
                if (!generatorRepaired) return fuseTaken ? "Установите предохранитель в генератор у набережной" : "Найдите предохранитель на техническом складе";
                return "Вернитесь к Серёже: в квартале снова есть свет";
            }
        }

        public bool AcceptQuest() { if (questAccepted) return false; questAccepted = true; chapter = 1; return true; }
        public bool OpenGate(int route)
        {
            if (!questAccepted || gateOpened || route < 1 || route > 3) return false;
            if (route == 1 && !noteRead) return false;
            if (route == 2 && food < 1) return false;
            if (route == 2) food--;
            gateOpened = true; gateRoute = route; return true;
        }
        public bool TakeMedicine()
        {
            if (!questAccepted || !gateOpened || medicineTaken) return false;
            medicineTaken = true; return true;
        }
        public bool DeliverMedicine()
        {
            if (!medicineTaken || medicineDelivered) return false;
            medicineDelivered = true; money += 150; experience += 100; chapter = 2; return true;
        }
        public bool TakeFuse() { if (fuseTaken) return false; fuseTaken = true; return true; }
        public bool RepairGenerator()
        {
            if (!medicineDelivered || !fuseTaken || generatorRepaired) return false;
            generatorRepaired = true; experience += 100; return true;
        }
        public bool Finish()
        {
            if (!generatorRepaired || endingSeen) return false;
            endingSeen = true; chapter = 3; money += 200; return true;
        }

        public bool IsValid()
        {
            return version == 1 && food >= 0 && money >= 0 && experience >= 0 && chapter >= 0 && chapter <= 3
                && gateRoute >= 0 && gateRoute <= 3 && gateOpened == (gateRoute != 0)
                && (!gateOpened || questAccepted) && (!medicineTaken || gateOpened)
                && (!medicineDelivered || medicineTaken) && (!generatorRepaired || (medicineDelivered && fuseTaken))
                && (!endingSeen || generatorRepaired)
                && Finite(x) && Finite(y) && Finite(z) && Math.Abs(x) <= 60 && Math.Abs(z) <= 60 && y >= -5 && y <= 30;
        }
        static bool Finite(float v) => !float.IsNaN(v) && !float.IsInfinity(v);
    }

}
