using System;
using System.Collections.Generic;
using System.Linq;

namespace Nexus
{
    /// <summary>One body of the character editor with everything it can wear. Mirrors BASES in Art/cast.py; a test compares both with the model file.</summary>
    public sealed class BodyDef { public string Id, Name; public bool Female; public string[] Hair, Wear; }

    /// <summary>
    /// A character made in the editor. Plain fields, so that it fits into the save file and into a network message.
    /// Colours are indices or RGB numbers, never asset references. New hairstyles, outfits and sliders are added in the tables below.
    /// Looks never change strength.
    /// </summary>
    [Serializable]
    public class PersonLook
    {
        public int version = 1; public string name = "Courier"; public string body = "base_f1", hair = "bob", wear = "c_jogger"; public int skin = 3, hairColour = 2, eyes = 1; public float height = 1; public int colourA = -1, colourB = -1, colourC = -1; public List<Num> sliders = new List<Num>();

        public static readonly BodyDef[] Bodies =
        {
            new BodyDef { Id = "base_f1", Name = "Athletic", Female = true, Hair = new[] { "bob", "long", "pony", "afro", "undercut", "none" }, Wear = new[] { "c_jogger", "c_punk", "officer" } },
            new BodyDef { Id = "base_f2", Name = "Strong", Female = true, Hair = new[] { "bun", "curls", "crop", "bob", "none" }, Wear = new[] { "c_worker", "c_coat", "c_dress" } },
            new BodyDef { Id = "base_m1", Name = "Slim", Female = false, Hair = new[] { "quiff", "crop", "swept", "afro", "undercut", "none" }, Wear = new[] { "mechanic", "c_street", "c_punk" } },
            new BodyDef { Id = "base_m2", Name = "Broad", Female = false, Hair = new[] { "crop", "swept", "curls", "long", "none" }, Wear = new[] { "c_worker", "c_suit", "tycoon" } },
        };
        public static readonly Dictionary<string, string> HairNames = new Dictionary<string, string> { ["bob"] = "Bob", ["long"] = "Long", ["pony"] = "Ponytail", ["afro"] = "Afro", ["undercut"] = "Undercut", ["bun"] = "Bun", ["curls"] = "Curls", ["crop"] = "Short crop", ["quiff"] = "Quiff", ["swept"] = "Swept back", ["none"] = "Shaved" };
        public static readonly Dictionary<string, string> WearNames = new Dictionary<string, string> { ["c_jogger"] = "Track jacket", ["c_punk"] = "Night market", ["officer"] = "City watch coat", ["c_worker"] = "Dock hand", ["c_coat"] = "Long coat", ["c_dress"] = "Harbour dress", ["mechanic"] = "Garage hoodie", ["c_street"] = "Rooftop runner", ["c_suit"] = "Office suit", ["tycoon"] = "Postmaster coat" };
        /// <summary>Name and label of every face slider, -1 to 1. Blend shapes s_name_up and s_name_down.</summary>
        public static readonly (string Id, string Label)[] Sliders = { ("jaw", "Jaw width"), ("chin_length", "Chin length"), ("chin_out", "Chin depth"), ("cheekbones", "Cheekbones"), ("cheeks", "Cheeks"), ("nose_width", "Nose width"), ("nose_length", "Nose length"), ("nose_bridge", "Nose bridge"), ("nose_tip", "Nose tip"), ("mouth_width", "Mouth width"), ("lips", "Lips"), ("ears", "Ears"), ("brows", "Brow height") };
        /// <summary>Skin tints, multiplied with the light painted skin.</summary>
        public static readonly int[] Skins = { 0xFFFAF7, 0xFFEDE0, 0xF6DBC6, 0xEBC5A8, 0xD9AA88, 0xC08C69, 0xA2704F, 0x83563C, 0x65412F, 0x4A3026 };
        public static readonly int[] Hairs = { 0x1B1716, 0x2E211C, 0x4B3024, 0x6E452D, 0x99693F, 0xC79A5E, 0xE3C892, 0xD9D6D0, 0x8E8C8A, 0x8C2F1D, 0xB4432C, 0xC2417A, 0x3E6FA8, 0x2F8A7C, 0x6A4BA5 };
        public static readonly int[] Eyes = { 0x5A3A22, 0x86602F, 0x6E8A4A, 0x3F8F86, 0x4D83B8, 0x8EA3B3, 0x3A2A22, 0xB9782F };
        public static readonly int[] Cloths = { 0xC94530, 0xE2872F, 0xE0B54A, 0x7D9A4B, 0x3C8C73, 0x2E7F93, 0x35608F, 0x5A4A93, 0xA34A7E, 0xE9E1CF, 0xA9A196, 0x6A655F, 0x3A3B40, 0x1F2126, 0x6B4630, 0x9C6C42 };

        public static BodyDef Body(string id) => Bodies.FirstOrDefault(b => b.Id == id) ?? Bodies[0];
        public float Slider(string id) { foreach (var s in sliders) if (s.k == id) return s.v; return 0; }
        public void Slider(string id, float v) { v = Math.Max(-1, Math.Min(1, float.IsNaN(v) ? 0 : v)); sliders.RemoveAll(s => s.k == id); if (Math.Abs(v) > .004f && Sliders.Any(s => s.Id == id)) sliders.Add(new Num { k = id, v = v }); }

        /// <summary>Bring any data into the allowed range: old saves, hand edited files, messages from other clients.</summary>
        public PersonLook Clean()
        {
            var b = Body(body); body = b.Id; if (!b.Hair.Contains(hair)) hair = b.Hair[0]; if (!b.Wear.Contains(wear)) wear = b.Wear[0]; int In(int v, int n) => v < 0 || v >= n ? 0 : v; int C(int v) => v < 0 || v >= Cloths.Length ? -1 : v; skin = In(skin, Skins.Length); hairColour = In(hairColour, Hairs.Length); eyes = In(eyes, Eyes.Length); colourA = C(colourA); colourB = C(colourB); colourC = C(colourC);
            height = float.IsNaN(height) ? 1 : Math.Max(.94f, Math.Min(1.06f, height)); var old = sliders ?? new List<Num>(); sliders = new List<Num>(); foreach (var s in old) if (s != null && s.k != null) Slider(s.k, s.v);
            name = new string((name ?? "").Where(c => char.IsLetterOrDigit(c) || c == ' ' || c == '-' || c == '_' || c == '\'').Take(20).ToArray()).Trim(); if (name.Length < 2) name = "Courier"; version = 1; return this;
        }
        public PersonLook Copy() { var p = (PersonLook)MemberwiseClone(); p.sliders = sliders.Select(s => new Num { k = s.k, v = s.v }).ToList(); return p; }

        public static PersonLook Random(Random r)
        {
            T Pick<T>(IList<T> a) => a[r.Next(a.Count)]; var b = Pick(Bodies); var p = new PersonLook { body = b.Id, hair = Pick(b.Hair), wear = Pick(b.Wear), skin = r.Next(Skins.Length), hairColour = r.NextDouble() < .8 ? r.Next(10) : r.Next(Hairs.Length), eyes = r.Next(Eyes.Length), height = .95f+(float)r.NextDouble()*.1f };
            foreach (var s in Sliders) if (r.NextDouble() < .7) p.Slider(s.Id, (float)((r.NextDouble()+r.NextDouble())-1)*.9f); if (r.NextDouble() < .6) { p.colourA = r.Next(Cloths.Length); p.colourB = r.Next(Cloths.Length); } return p.Clean();
        }

        /// <summary>Short text form for network messages and sharing codes.</summary>
        public string Pack() => string.Join("|", new[] { "1", body, hair, wear, skin.ToString(), hairColour.ToString(), eyes.ToString(), ((int)Math.Round(height*100)).ToString(), colourA.ToString(), colourB.ToString(), colourC.ToString(), string.Join(",", Sliders.Select(s => ((int)Math.Round(Slider(s.Id)*100)).ToString())), name.Replace("|", "") });
        public static PersonLook Unpack(string t)
        {
            var p = new PersonLook(); var a = (t ?? "").Split('|'); if (a.Length < 13 || a[0] != "1") return p; int I(int i, int d) => int.TryParse(a[i], out int v) ? v : d; p.body = a[1]; p.hair = a[2]; p.wear = a[3]; p.skin = I(4, 3); p.hairColour = I(5, 2); p.eyes = I(6, 1); p.height = I(7, 100)/100f; p.colourA = I(8, -1); p.colourB = I(9, -1); p.colourC = I(10, -1); var s = a[11].Split(',');
            for (int i = 0; i < s.Length && i < Sliders.Length; i++) if (int.TryParse(s[i], out int v)) p.Slider(Sliders[i].Id, v/100f); p.name = a[12]; return p.Clean();
        }
    }
}
