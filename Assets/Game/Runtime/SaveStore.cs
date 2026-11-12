using System;
using System.IO;
using System.Text;
using UnityEngine;

namespace Dorogomilovo
{
    public static class SaveStore
    {
        public static void Write(string path, StoryState state)
        {
            if (state == null || !state.IsValid()) throw new InvalidDataException("Некорректное состояние игры");
            Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(path)));
            string temporary = path + ".tmp";
            File.WriteAllText(temporary, JsonUtility.ToJson(state, true), new UTF8Encoding(false));
            if (File.Exists(path)) File.Replace(temporary, path, path + ".bak");
            else File.Move(temporary, path);
        }

        public static bool TryRead(string path, out StoryState state, out bool backup)
        {
            backup = false;
            if (TryReadOne(path, out state)) return true;
            if (TryReadOne(path + ".bak", out state)) { backup = true; return true; }
            return false;
        }
        static bool TryReadOne(string path, out StoryState state)
        {
            state = null;
            try
            {
                if (!File.Exists(path)) return false;
                string json = File.ReadAllText(path);
                // JsonUtility supplies defaults for missing fields; reject incomplete envelopes.
                if (!json.Contains("\"version\"") || !json.Contains("\"questAccepted\"") || !json.Contains("\"z\"")) return false;
                var candidate = JsonUtility.FromJson<StoryState>(json);
                if (candidate == null || !candidate.IsValid()) return false;
                state = candidate; return true;
            }
            catch (Exception e) when (e is IOException || e is ArgumentException || e is UnauthorizedAccessException) { return false; }
        }
    }
}
