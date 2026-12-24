using System;
using System.IO;
using System.Linq;

namespace Nexus
{
    /// <summary>How the save file was found.</summary>
    public enum Found { Nothing, Good, Backup, Newer, Damaged }

    /// <summary>
    /// Reads and writes the save file and never destroys one it cannot read. Until 0.2.4 a damaged file, or one written by a newer version of the game,
    /// led to a new start without a word, and the second save after that replaced the backup too.
    /// </summary>
    public sealed class SaveBox
    {
        readonly string folder, stem; readonly Func<string, SaveData> parse; readonly Func<SaveData, string> print;
        /// <summary>The main file is one we have read or written ourselves. Only then it may become the backup.</summary>
        bool trusted;

        public Found State { get; private set; }
        /// <summary>Copy of a file that could not be used, null when there was none.</summary>
        public string Kept { get; private set; }
        public string Path { get; }

        public SaveBox(string folder, string stem, Func<string, SaveData> parse, Func<SaveData, string> print)
        {
            this.folder = folder; this.stem = stem; this.parse = parse; this.print = print;
            Path = PathOf(SaveData.Current);
        }

        /// <summary>From version 4 on every version of the format has its own file. Copies of the game that are already with testers would otherwise overwrite it.</summary>
        string PathOf(int version) => System.IO.Path.Combine(folder, version <= 3 ? stem+".json" : $"{stem}_v{version}.json");

        /// <summary>There is a save the player can continue: one that was loaded, or written since.</summary>
        public bool Exists { get; private set; }

        /// <summary>The newest usable save, or null for a new start.</summary>
        public SaveData Load()
        {
            State = Found.Nothing; Kept = null; trusted = Exists = false;
            for (int v = SaveData.Current; v >= 3; v--)
            {
                string main = PathOf(v), back = main+".bak";
                var a = Read(main, out var how);
                if (a != null) { State = Found.Good; trusted = v == SaveData.Current; Exists = true; return a; }
                if (how != Found.Nothing) { State = how; Kept = Aside(main); }
                var b = Read(back, out var howBack);
                if (b != null) { State = how == Found.Newer ? Found.Newer : Found.Backup; Exists = true; return b; }
                if (howBack != Found.Nothing) { if (State == Found.Nothing) State = howBack; string k = Aside(back); Kept = Kept ?? k; }
                if (State != Found.Nothing) return null;
            }
            return null;
        }

        SaveData Read(string p, out Found how)
        {
            how = Found.Nothing;
            if (!File.Exists(p)) return null;
            how = Found.Damaged;
            try
            {
                var d = parse(File.ReadAllText(p));
                if (d == null || d.version <= 0) return null;
                if (d.version > SaveData.Current) { how = Found.Newer; return null; }
                how = Found.Good; return d;
            }
            catch (Exception) { return null; }
        }

        /// <summary>Copy next to the original, once per content.</summary>
        string Aside(string p)
        {
            try
            {
                var bytes = File.ReadAllBytes(p);
                if (bytes.Length == 0) return null;
                for (int i = 1; ; i++)
                {
                    string k = p+".kept"+i;
                    if (!File.Exists(k)) { File.Copy(p, k); return k; }
                    if (File.ReadAllBytes(k).SequenceEqual(bytes)) return k;
                }
            }
            catch (IOException) { return null; }
        }

        public void Save(SaveData d)
        {
            string t = Path+".tmp";
            File.WriteAllText(t, print(d));
            if (trusted && File.Exists(Path)) File.Copy(Path, Path+".bak", true);
            File.Copy(t, Path, true);
            File.Delete(t);
            trusted = Exists = true;
        }

        /// <summary>The player starts over: the old files stay as .old. The backup goes too, otherwise it would come back at the next start.</summary>
        public void Retire()
        {
            for (int v = SaveData.Current; v >= 3; v--)
            {
                foreach (var p in new[] { PathOf(v), PathOf(v)+".bak" })
                {
                    if (!File.Exists(p)) continue;
                    File.Copy(p, p+".old", true);
                    File.Delete(p);
                }
            }
            trusted = Exists = false;
        }
    }
}
