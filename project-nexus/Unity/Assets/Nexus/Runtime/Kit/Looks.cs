using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Colour schemes and shiny finishes. A finish sits on top of any scheme, so every combination exists.</summary>
    public static class Looks
    {
        public sealed class Paint { public string Name; public Color Primary, Secondary, Dark, Metal, Glow, Core; public float Metallic = .1f, Smooth = .72f; }
        static Color C(string h) { ColorUtility.TryParseHtmlString(h, out var c); return c; }   // sRGB: colour properties are converted by Unity, HDR ones are not
        static Paint[] paints; static Paint[] Make() => new[]
        {
            new Paint { Name = "Courier Cream", Primary = C("#F0E9DB"), Secondary = C("#D9482F"), Dark = C("#2B2D31"), Metal = C("#C99A4B"), Glow = C("#58F0D0"), Core = C("#FF9A3C") },
            new Paint { Name = "Midnight Post", Primary = C("#1F2C4D"), Secondary = C("#E8E6E0"), Dark = C("#12141B"), Metal = C("#C8CED6"), Glow = C("#7FB4FF"), Core = C("#D9ECFF"), Smooth = .82f },
            new Paint { Name = "Verdigris", Primary = C("#4E8F7E"), Secondary = C("#9C5B34"), Dark = C("#24302E"), Metal = C("#B9703F"), Glow = C("#C9FFD8"), Core = C("#FFD27A"), Metallic = .55f, Smooth = .55f },
            new Paint { Name = "Kilnfire", Primary = C("#2A2422"), Secondary = C("#7A1E12"), Dark = C("#151212"), Metal = C("#8C5A3C"), Glow = C("#FF6A1E"), Core = C("#FFC04A"), Smooth = .6f },
            new Paint { Name = "Opaline", Primary = C("#F5F1F4"), Secondary = C("#E8B8C8"), Dark = C("#8E8798"), Metal = C("#F2D9B8"), Glow = C("#FFB0D8"), Core = C("#FFE0F0"), Metallic = .05f, Smooth = .92f },
            new Paint { Name = "Insert Coin", Primary = C("#1C1330"), Secondary = C("#FF2E88"), Dark = C("#0C0818"), Metal = C("#2ED8F0"), Glow = C("#2ED8F0"), Core = C("#FFE03A"), Smooth = .85f },
        };
        public static Paint Of(int i) { paints = paints ?? Make(); return paints[Mathf.Clamp(i, 0, paints.Length-1)]; }
        /// <summary>Highest shiny family: 1 mercury, 2 energy veins, 3 deep sky, 4 hologram, 5 plasma, 6 pixel storm, 7 stained glass, 8 living ink.</summary>
        public const int Families = 8;
        public static readonly string[] FamilyNames = { "None", "Mercury", "Energy veins", "Deep sky", "Hologram", "Plasma", "Pixel storm", "Stained glass", "Living ink" };
        static readonly string[] A = { "", "#DDE6F2", "#6BFFC9", "#7D5BFF", "#6BE8FF", "#FF7A3C", "#FF2E88", "#FFB23C", "#F2C46A" }, B = { "", "#7C8CA8", "#1E8A5C", "#FF8AD8", "#FF8AF0", "#7A3CFF", "#2ED8F0", "#2E8CFF", "#3A2A78" };
        public static Color ShinyA(int f) => Kit.Hex(A[Mathf.Clamp(f, 0, Families)], 2.2f); public static Color ShinyB(int f) => Kit.Hex(B[Mathf.Clamp(f, 0, Families)], 1.8f);
        static readonly Dictionary<string, Material> cache = new Dictionary<string, Material>();
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() { cache.Clear(); paints = null; }

        static Material Variant(string key, string slot, Action<Material> edit) { if (cache.TryGetValue(key, out var m) && m) return m; m = new Material(Kit.Mat(slot)) { name = key }; edit(m); return cache[key] = m; }
        static void Finish(Material m, int family) { if (family <= 0) return; var s = m.GetVector(Kit.ScrollId); s.w = family; m.SetVector(Kit.ScrollId, s); m.SetColor(Kit.ShinyAId, ShinyA(family)); m.SetColor(Kit.ShinyBId, ShinyB(family)); }
        static bool Takes(string slot) => slot.StartsWith("armor_") && slot != "armor_glow" && slot != "armor_core" || slot == "visor" || slot.StartsWith("gun_body") || slot.StartsWith("gun_accent") || slot.StartsWith("gun_metal") || slot.StartsWith("car_paint") || slot == "tank_paint" || slot == "brass";

        /// <summary>Resolver for armour, weapons, companions and vehicles that follow the wearer's scheme.</summary>
        public static Func<string, Material> Suit(int paint, int family)
        {
            var p = Of(paint); return slot =>
            {
                bool colour = slot.StartsWith("armor_") || slot == "visor" || slot == "gun_glow" || (paint > 0 && (slot == "gun_body" || slot == "gun_accent" || slot == "gun_metal")); if (!colour && !(family > 0 && Takes(slot))) return null;
                return Variant($"{slot}|{paint}|{family}", slot, m =>
                {
                    var s = m.GetVector(Kit.SurfaceId); switch (slot)
                    {
                        case "armor_primary": case "gun_body": m.SetColor(Kit.ColorId, p.Primary); s.x = p.Metallic; s.y = p.Smooth; break; case "armor_secondary": case "gun_accent": m.SetColor(Kit.ColorId, p.Secondary); s.x = p.Metallic; s.y = p.Smooth; break;
                        case "armor_dark": m.SetColor(Kit.ColorId, p.Dark); break; case "armor_metal": case "gun_metal": m.SetColor(Kit.ColorId, p.Metal); break; case "armor_glow": case "gun_glow": m.SetColor(Kit.EmissionId, p.Glow.linear*6); break; case "armor_core": m.SetColor(Kit.EmissionId, p.Core.linear*9); break; case "visor": if (paint > 0) m.SetColor(Kit.ColorId, Color.Lerp(p.Core, p.Dark, .35f)); break;
                    }
                    m.SetVector(Kit.SurfaceId, s); m.SetColor(Kit.RevealId, p.Glow.linear*3); if (Takes(slot)) Finish(m, family);
                });
            };
        }
        public static Func<string, Material> Car(int skin)
        {
            if (skin == 0) return null; Color body = skin == 1 ? C("#16264A") : skin == 2 ? C("#E8E1D0") : C("#141026"); int fam = skin == 3 ? 3 : 0;
            return slot => slot != "car_paint" ? null : Variant("car|"+skin, slot, m => { m.SetColor(Kit.ColorId, body); Finish(m, fam); });
        }
        public static Color Rarity(Rarity r) { switch (r) { case Nexus.Rarity.Uncommon: return new Color(.45f, .85f, .5f); case Nexus.Rarity.Rare: return new Color(.36f, .66f, 1f); case Nexus.Rarity.Epic: return new Color(.72f, .46f, 1f); case Nexus.Rarity.Legendary: return new Color(1f, .68f, .25f); case Nexus.Rarity.Mythic: return new Color(1f, .33f, .5f); default: return new Color(.78f, .79f, .77f); } }
        public static void Trail(int i, out Color a, out Color b) { switch (i) { case 1: a = Kit.Hex("#8CFFC0", 2.2f); b = Fx.Violet; break; case 2: a = Color.white*4; b = Kit.Hex("#8CC4FF", 2.4f); break; case 3: a = Fx.Cyan; b = Fx.Magenta; break; default: a = Kit.Hex("#FFD9A0", 2.6f); b = Fx.Amber; break; } }
    }
}
