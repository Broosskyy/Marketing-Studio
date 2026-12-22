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
            if (table?.rows == null) return;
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
        public static bool Has(string english) => german.ContainsKey(english);
    }
}
