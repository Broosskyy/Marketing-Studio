using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Factory colours of the weapon makers. A chosen paint or shiny finish goes over them.</summary>
    public static class Makers
    {
        public sealed class Maker
        {
            public string Name;
            public string Body, Accent, Dark, Metal, Glow;
            public float Metallic = .2f, Smooth = .62f;
        }

        /// <summary>Civil ceramics, clean and bright.</summary>
        static readonly Maker aurelia = new Maker { Name = "Aurelia Works", Body = "#E6DED0", Accent = "#C4482A", Dark = "#2A2D31", Metal = "#8D9296", Glow = "#58F0D0" };
        /// <summary>Dockyard steel: heavy, oiled, painted by hand.</summary>
        static readonly Maker saltgate = new Maker { Name = "Saltgate Forge", Body = "#39434A", Accent = "#B8792E", Dark = "#1B1E21", Metal = "#A98455", Glow = "#FF9A3C", Metallic = .75f, Smooth = .5f };
        /// <summary>Glass and measuring tools.</summary>
        static readonly Maker corrow = new Maker { Name = "Corrow Optics", Body = "#5A6E78", Accent = "#D8D4C8", Dark = "#1E242A", Metal = "#C4CBD0", Glow = "#7FB4FF", Metallic = .35f, Smooth = .55f };
        /// <summary>Devices built around pieces of the Fold.</summary>
        static readonly Maker foldlab = new Maker { Name = "Undertow Laboratory", Body = "#26222F", Accent = "#6A4E9C", Dark = "#121017", Metal = "#9A93A8", Glow = "#B07CFF", Metallic = .5f, Smooth = .78f };
        /// <summary>Surplus of the harbour watch.</summary>
        static readonly Maker watch = new Maker { Name = "Harbour Watch", Body = "#8C8364", Accent = "#2E5B58", Dark = "#23251F", Metal = "#7E7C72", Glow = "#9CF0B0", Metallic = .15f, Smooth = .38f };

        static readonly Dictionary<string, Maker> byModel = new Dictionary<string, Maker>
        {
            { "lark", aurelia }, { "lark_evo", aurelia }, { "tideblade", aurelia },
            { "gravel", saltgate }, { "gavel", saltgate }, { "bulwark", saltgate },
            { "longshore", corrow }, { "vesper", corrow }, { "twinfangs", corrow },
            { "arclight", foldlab }, { "helix", foldlab },
            { "sirocco", watch }, { "triad", watch },
        };
        static readonly Dictionary<string, Material> cache = new Dictionary<string, Material>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() => cache.Clear();

        /// <summary>Maker of a model such as "lark", or null.</summary>
        public static Maker Of(string model) => model != null && byModel.TryGetValue(model, out var m) ? m : null;

        /// <summary>Closing sentence for the item text, empty for everything that is not a weapon.</summary>
        public static string Line(string path)
        {
            var maker = Of(path?.Substring(path.LastIndexOf('/')+1));
            return maker == null ? "" : " "+Loc.F("Made by {0}.", maker.Name);
        }

        /// <summary>Puts the factory colours under the given scheme. Called for every model, only weapons change.</summary>
        public static Func<string, Material> Under(string model, Func<string, Material> scheme)
        {
            var maker = Of(model);
            if (maker == null || maker == aurelia) return scheme;
            return slot =>
            {
                if (!slot.StartsWith("gun_")) return scheme?.Invoke(slot);
                var chosen = scheme?.Invoke(slot);
                // Courier Cream only sets the light of a weapon. That belongs to the maker.
                bool plain = chosen == null || slot == "gun_glow" && chosen.name.StartsWith("gun_glow|0|0");
                return plain ? Factory(maker, slot) : chosen;
            };
        }

        static Material Factory(Maker maker, string slot)
        {
            string colour = slot == "gun_body" ? maker.Body : slot == "gun_accent" ? maker.Accent : slot == "gun_dark" ? maker.Dark : slot == "gun_metal" ? maker.Metal : slot == "gun_glow" ? maker.Glow : null;
            if (colour == null) return null;
            string key = maker.Name+"|"+slot;
            if (cache.TryGetValue(key, out var m) && m) return m;
            m = new Material(Kit.Mat(slot)) { name = key };
            ColorUtility.TryParseHtmlString(colour, out var c);
            if (slot == "gun_glow") m.SetColor(Kit.EmissionId, c.linear*6);
            else m.SetColor(Kit.ColorId, c);
            if (slot == "gun_body" || slot == "gun_accent")
            {
                var s = m.GetVector(Kit.SurfaceId);
                s.x = maker.Metallic;
                s.y = maker.Smooth;
                m.SetVector(Kit.SurfaceId, s);
            }
            return cache[key] = m;
        }
    }
}
