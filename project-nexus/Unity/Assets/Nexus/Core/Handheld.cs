using System;
using System.Collections.Generic;
using System.Text;

namespace Nexus
{
    /// <summary>How strong a phone or tablet is. Decides the first quality level and the first frame rate.</summary>
    public enum PhoneClass { Weak, Middle, Strong, Top }

    /// <summary>Numbers for phones and tablets that need no engine: start options, version code, size of a finger, thumb reach, device classes.</summary>
    public static class Handheld
    {
        /// <summary>Smallest side of a touch target in dp. One dp is a 160th of an inch, 48 dp are 7.6 mm.</summary>
        public const float Finger = 48;
        /// <summary>A thumb that holds the device at the lower corner reaches this far without a new grip, in dp (about 62 mm).</summary>
        public const float Thumb = 390;

        /// <summary>Splits an option line like a shell would: at blanks, except between double quotes.</summary>
        public static List<string> Split(string line)
        {
            var l = new List<string>();
            var word = new StringBuilder();
            bool quoted = false, any = false;
            foreach (char c in line ?? "")
            {
                if (c == '"') { quoted = !quoted; any = true; continue; }
                if (char.IsWhiteSpace(c) && !quoted)
                {
                    if (any) l.Add(word.ToString());
                    word.Clear();
                    any = false;
                    continue;
                }
                word.Append(c);
                any = true;
            }
            if (any) l.Add(word.ToString());
            return l;
        }

        /// <summary>The number Android compares when an update is installed: 0.2.4 is 204, 0.3.0 is 300, 1.12.3 is 11203. Text after the numbers does not count.</summary>
        public static int VersionCode(string version)
        {
            int[] n = new int[3];
            var parts = (version ?? "").Split('.');
            for (int i = 0; i < 3 && i < parts.Length; i++)
            {
                int k = 0;
                while (k < parts[i].Length && parts[i][k] >= '0' && parts[i][k] <= '9') k++;
                int.TryParse(parts[i].Substring(0, k), out n[i]);
            }
            if (n[1] > 99 || n[2] > 99) throw new ArgumentException("version parts after the first one go up to 99: "+version);
            return Math.Max(1, n[0]*10000+n[1]*100+n[2]);
        }

        /// <summary>Frame rates offered on a display. 40 and 45 are even shares of fast displays, they are calmer than an uneven 60 would be.</summary>
        public static int[] Rates(int refresh)
        {
            if (refresh >= 118) return new[] { 30, 40, 60, 120 };
            if (refresh >= 88) return new[] { 30, 45, 60, 90 };
            return new[] { 30, 60 };
        }

        /// <summary>
        /// memory in MB as the system reports it (a phone sold with 8 GB reports about 7400), cores, highest clock in MHz, memory the graphics driver admits in MB.
        /// Memory decides whether the game fits, the processor whether it is fast. Unknown values are 0 and do not lift the class.
        /// </summary>
        public static PhoneClass Class(int memory, int cores, int clock)
        {
            if (memory < 3600 || cores < 6) return PhoneClass.Weak;
            if (memory < 5500 || clock > 0 && clock < 2300) return PhoneClass.Middle;
            if (memory < 7200 || clock < 2900) return PhoneClass.Strong;
            return PhoneClass.Top;
        }
        /// <summary>First quality level: Very low, Low, Medium, Medium. High stays a choice, because no phone has been measured yet.</summary>
        public static int Level(PhoneClass c) => c == PhoneClass.Weak ? 0 : c == PhoneClass.Middle ? 1 : 2;
        /// <summary>First frame rate. More than 60 costs battery and heat, so it stays a choice.</summary>
        public static int Rate(PhoneClass c) => c == PhoneClass.Weak ? 30 : 60;
        /// <summary>Memory the process may use before it gives back textures, in MB.</summary>
        public static int Budget(PhoneClass c) => c == PhoneClass.Weak ? 1300 : c == PhoneClass.Middle ? 1700 : c == PhoneClass.Strong ? 2300 : 2900;
    }
}
