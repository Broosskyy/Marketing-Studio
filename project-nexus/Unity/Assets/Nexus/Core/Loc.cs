using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text.RegularExpressions;

namespace Nexus
{
    /// <summary>One line of a table. German files use "de", every later language "to".</summary>
    [Serializable] public class LocPair { public string en, de, to; public string Text => string.IsNullOrEmpty(to) ? de : to; }
    /// <summary>File format of Resources/Data/loc/de_*.json: { "rows": [ { "en": "Jump", "de": "Springen" } ] }</summary>
    [Serializable] public class LocTable { public List<LocPair> rows = new List<LocPair>(); }

    /// <summary>
    /// Translations. The English text in the source is the key, so a missing entry still reads well and the compiler sees every text.
    /// Tools/loc_check.py finds the texts without an entry.
    /// </summary>
    public static class Loc
    {
        public sealed class Tongue
        {
            public string Code, Name;
            public NumberFormatInfo Numbers;
            internal readonly Dictionary<string, string> Rows = new Dictionary<string, string>();
        }
        static Tongue Make(string code, string name, string point, string group)
        {
            var n = (NumberFormatInfo)NumberFormatInfo.InvariantInfo.Clone();
            n.NumberDecimalSeparator = point;
            n.NumberGroupSeparator = group;
            return new Tongue { Code = code, Name = name, Numbers = n };
        }
        /// <summary>Languages of the settings page. A new one needs a line here and its files Resources/Data/loc/{code}_*.json.</summary>
        public static readonly Tongue[] Languages = { Make("en", "English", ".", ","), Make("de", "Deutsch", ",", ".") };

        static Tongue now = Languages[0];
        /// <summary>"en", "de" ...</summary>
        public static string Language => now.Code;
        public static int Index => Array.IndexOf(Languages, now);
        public static event Action Changed;
        public static int Count => Has(now) ? now.Rows.Count : Languages[1].Rows.Count;
        static bool Has(Tongue t) => t != Languages[0];
        /// <summary>For test runs: texts that were asked for and have no entry.</summary>
        public static HashSet<string> Missing;

        public static void Add(LocTable table, string language = "de")
        {
            var to = Array.Find(Languages, l => l.Code == language);
            if (to == null || table?.rows == null) return;
            lines.Clear();
            foreach (var row in table.rows)
                if (!string.IsNullOrEmpty(row?.en) && !string.IsNullOrEmpty(row.Text)) to.Rows[row.en] = Tidy(row.Text);
        }

        /// <summary>"35 %" and "120 m" stay in one line: the space in front of a unit does not break.</summary>
        public static string Tidy(string s) => s.IndexOf(' ') < 0 ? s : unit.Replace(s, "$1\u00A0$2");
        static readonly Regex unit = new Regex(@"([0-9}]) (%|km/h|m|s|XP)(?![\p{L}\d])");

        public static void Use(string language)
        {
            var to = Array.Find(Languages, l => l.Code == language) ?? Languages[0];
            if (to == now) return;
            now = to;
            lines.Clear();
            Changed?.Invoke();
        }

        public static string T(string english)
        {
            if (now == Languages[0] || string.IsNullOrEmpty(english)) return english;
            if (now.Rows.TryGetValue(english, out var s)) return s;
            Missing?.Add(english);
            return english;
        }

        /// <summary>Translate a pattern with {0}, {1} and fill it. {0|point|points} takes the first word for one and the second for every other number.</summary>
        public static string F(string pattern, params object[] args)
        {
            string s = T(pattern);
            if (s.IndexOf('|') > 0) s = Regex.Replace(s, @"\{(\d+)\|([^|{}]*)\|([^|{}]*)\}", m => int.Parse(m.Groups[1].Value) is int i && i < args.Length && args[i] is int n && n == 1 ? m.Groups[2].Value : m.Groups[3].Value);
            return string.Format(now.Numbers, s, args);
        }

        /// <summary>Whole numbers with the separator of the language: 12,500 or 12.500.</summary>
        public static string N(long v) => v.ToString("N0", now.Numbers);
        public static string N(float v, string format) => v.ToString(format, now.Numbers);

        /// <summary>For the HUD: the whole line, or its pattern with the numbers taken out ("+150 credits" uses the entry "+{0} credits"). Lines that are already translated pass unchanged.</summary>
        public static string Line(string english)
        {
            if (string.IsNullOrEmpty(english)) return english;
            if (now.Rows.TryGetValue(english, out var s)) return s;
            if (lines.TryGetValue(english, out s)) return s;
            var numbers = new List<object>();
            string pattern = Regex.Replace(english, "[0-9]+(?:[.:,][0-9]+)*", m => { numbers.Add(m.Value.Length > 3 && int.TryParse(m.Value, out int v) ? N(v) : m.Value); return "{"+(numbers.Count-1)+"}"; });
            s = numbers.Count > 0 && english.IndexOf('{') < 0 && now.Rows.TryGetValue(pattern, out var g) ? string.Format(g, numbers.ToArray()) : now == Languages[0] && numbers.Count > 0 && english.IndexOf('{') < 0 ? string.Format(pattern, numbers.ToArray()) : english;
            if (lines.Count > 400) lines.Clear();
            return lines[english] = s;
        }
        static readonly Dictionary<string, string> lines = new Dictionary<string, string>();
        /// <summary>Has this language an entry for the text? English always has.</summary>
        public static bool Has(string english) => now == Languages[0] ? Languages[1].Rows.ContainsKey(english) : now.Rows.ContainsKey(english);

        // ---- [jump] in a text stands for the key or button of an action
        static readonly Regex token = new Regex(@"\[([a-z]+\d?)\]");
        /// <summary>Replaces [jump] by what the function names, for example "Space".</summary>
        public static string Keys(string text, Func<string, string> name) => string.IsNullOrEmpty(text) || text.IndexOf('[') < 0 ? text : token.Replace(text, m => name(m.Groups[1].Value));
        /// <summary>Cuts "[jump] jump, again in the air" into its texts and actions. Key is null for a text.</summary>
        public static List<(string text, string key)> Pieces(string line)
        {
            var l = new List<(string, string)>();
            int at = 0;
            foreach (Match m in token.Matches(line ?? ""))
            {
                string before = line.Substring(at, m.Index-at).Trim();
                if (before != "") l.Add((before, null));
                l.Add((null, m.Groups[1].Value));
                at = m.Index+m.Length;
            }
            string rest = (line ?? "").Substring(at).Trim();
            if (rest != "") l.Add((rest, null));
            return l;
        }
    }
}
