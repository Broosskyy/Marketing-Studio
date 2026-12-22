using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.IO;
using System.Text;
using System.Threading;

namespace Nexus.Net
{
    /// <summary>
    /// Append-only text file that survives a crash. Every line carries a checksum. A background thread writes and syncs to disk,
    /// then reports back, so that a slow disk never holds up a match and no answer is sent before it is safe.
    /// </summary>
    public sealed class Journal : IDisposable
    {
        readonly FileStream file;
        readonly BlockingCollection<(byte[] line, Action done)> todo = new BlockingCollection<(byte[], Action)>();
        readonly ConcurrentQueue<Action> finished = new ConcurrentQueue<Action>();
        readonly Thread thread;
        public string Error { get; private set; }
        public long Lines { get; private set; }
        public long Syncs;
        /// <summary>Longest time one sync took, in milliseconds.</summary>
        public double Slowest;

        public Journal(string path)
        {
            file = new FileStream(path, FileMode.Append, FileAccess.Write, FileShare.Read);
            thread = new Thread(Work) { IsBackground = true, Name = "journal" };
            thread.Start();
        }

        /// <summary>Queue one record. The action runs in Pump once the record is on disk.</summary>
        public void Append(string payload, Action done = null)
        {
            Lines++;
            todo.Add((Encoding.UTF8.GetBytes(Seal(payload)), done));
        }

        void Work()
        {
            var batch = new List<Action>();
            var watch = new System.Diagnostics.Stopwatch();
            foreach (var first in todo.GetConsumingEnumerable())
            {
                try
                {
                    watch.Restart();
                    file.Write(first.line, 0, first.line.Length);
                    if (first.done != null) batch.Add(first.done);
                    while (todo.TryTake(out var more))
                    {
                        file.Write(more.line, 0, more.line.Length);
                        if (more.done != null) batch.Add(more.done);
                    }
                    file.Flush(true);
                    Syncs++;
                    Slowest = Math.Max(Slowest, watch.Elapsed.TotalMilliseconds);
                    foreach (var d in batch) finished.Enqueue(d);
                }
                catch (IOException e)
                {
                    // Nobody is told that something was saved when it was not.
                    Error = e.Message;
                }
                batch.Clear();
            }
        }

        /// <summary>Runs the reports of everything that reached the disk. Call it from the server loop.</summary>
        public void Pump()
        {
            while (finished.TryDequeue(out var a)) a();
        }

        public void Dispose()
        {
            todo.CompleteAdding();
            thread.Join();
            file.Dispose();
            Pump();
        }

        // ---- line format: eight hex digits of CRC-32, a space, the payload
        static readonly uint[] table = Table();

        static uint[] Table()
        {
            var t = new uint[256];
            for (uint i = 0; i < 256; i++)
            {
                uint c = i;
                for (int k = 0; k < 8; k++) c = (c & 1) != 0 ? 0xEDB88320^c >> 1 : c >> 1;
                t[i] = c;
            }
            return t;
        }

        public static uint Crc(string s)
        {
            uint c = 0xFFFFFFFF;
            foreach (byte b in Encoding.UTF8.GetBytes(s)) c = table[(c^b) & 255]^c >> 8;
            return c^0xFFFFFFFF;
        }

        public static string Seal(string payload) => Crc(payload).ToString("x8")+" "+payload+"\n";

        static bool Open(string line, out string payload)
        {
            payload = null;
            if (line.Length < 10 || line[8] != ' ') return false;
            payload = line.Substring(9);
            return uint.TryParse(line.Substring(0, 8), System.Globalization.NumberStyles.HexNumber, null, out uint c) && c == Crc(payload);
        }

        /// <summary>
        /// Reads all good records. Everything from the first bad line on is cut off, that is the record the crash interrupted.
        /// Damage is the number of whole lines that were lost behind it, which must be zero after a mere crash.
        /// </summary>
        public static List<string> Read(string path, bool repair, out int damage)
        {
            var l = new List<string>();
            damage = 0;
            if (!File.Exists(path)) return l;
            byte[] all = File.ReadAllBytes(path);
            int at = 0;
            while (at < all.Length)
            {
                int end = Array.IndexOf(all, (byte)'\n', at);
                if (end < 0 || !Open(Encoding.UTF8.GetString(all, at, end-at), out string p)) break;
                l.Add(p);
                at = end+1;
            }
            if (at == all.Length) return l;
            for (int i = at; i < all.Length-1; i++) if (all[i] == '\n') damage++;
            if (!repair) return l;
            File.WriteAllBytes(path+".damaged", all);
            using (var f = new FileStream(path, FileMode.Open, FileAccess.Write))
            {
                f.SetLength(at);
                f.Flush(true);
            }
            return l;
        }

        /// <summary>Writes a complete file under another name first, so that the old one stays valid until the new one is.</summary>
        public static void WriteWhole(string path, IEnumerable<string> payloads)
        {
            string t = path+".tmp";
            using (var f = new FileStream(t, FileMode.Create, FileAccess.Write))
            {
                int n = 0;
                foreach (var p in payloads)
                {
                    byte[] b = Encoding.UTF8.GetBytes(Seal(p));
                    f.Write(b, 0, b.Length);
                    n++;
                }
                byte[] e = Encoding.UTF8.GetBytes(Seal("END\t"+n));
                f.Write(e, 0, e.Length);
                f.Flush(true);
            }
            if (File.Exists(path)) File.Delete(path);
            File.Move(t, path);
        }

        /// <summary>Null when the file is missing or not complete.</summary>
        public static List<string> ReadWhole(string path)
        {
            if (!File.Exists(path)) return null;
            var l = Read(path, false, out _);
            if (l.Count == 0 || l[l.Count-1] != "END\t"+(l.Count-1)) return null;
            l.RemoveAt(l.Count-1);
            return l;
        }
    }
}
