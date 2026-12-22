using System;
using System.Collections.Generic;

namespace Nexus
{
    [Serializable] public class LocPair { public string en, de; }
    /// <summary>File format of Resources/Data/loc/de_*.json: { "rows": [ { "en": "Jump", "de": "Springen" } ] }</summary>
    [Serializable] public class LocTable { public List<LocPair> rows = new List<LocPair>(); }

    /// <summary>Translations. The English text is the key, so a missing entry still reads well.</summary>
    public static class Loc
    {
        static readonly Dictionary<string, string> german = new Dictionary<string, string>();
        /// <summary>"en" or "de".</summary>
        public static string Language = "en";
        public static event Action Changed;
        public static int Count => german.Count;

        public static void Add(LocTable table)
        {
            if (table?.rows == null) return; lines.Clear();
            foreach (var row in table.rows)
                if (!string.IsNullOrEmpty(row?.en) && !string.IsNullOrEmpty(row.de)) german[row.en] = row.de;
        }

        public static void Use(string language)
        {
            if (Language == language) return;
            Language = language;
            Changed?.Invoke();
        }

        public static string T(string english) => Language == "de" && english != null && german.TryGetValue(english, out var s) ? s : english;
        /// <summary>Translate a pattern with {0}, {1} and fill it.</summary>
        public static string F(string pattern, params object[] args) => string.Format(T(pattern), args);
        /// <summary>For the HUD: the whole line, or its pattern with the numbers taken out ("+150 credits" uses the entry "+{0} credits"). Lines that are already translated pass unchanged.</summary>
        public static string Line(string english)
        {
            if (Language != "de" || string.IsNullOrEmpty(english)) return english;
            if (german.TryGetValue(english, out var s)) return s;
            if (lines.TryGetValue(english, out s)) return s;
            var numbers = new List<object>();
            string pattern = System.Text.RegularExpressions.Regex.Replace(english, "[0-9]+(?:[.:,][0-9]+)*", m => { numbers.Add(m.Value); return "{"+(numbers.Count-1)+"}"; });
            s = numbers.Count > 0 && english.IndexOf('{') < 0 && german.TryGetValue(pattern, out var g) ? string.Format(g, numbers.ToArray()) : english;
            if (lines.Count > 400) lines.Clear();
            return lines[english] = s;
        }
        static readonly Dictionary<string, string> lines = new Dictionary<string, string>();
        public static bool Has(string english) => german.ContainsKey(english);
    }
}
