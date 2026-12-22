using System;
using System.Collections.Generic;

namespace Nexus.Net
{
    /// <summary>Gun numbers of the online game, in ticks. Taken from the Catalog, so that a weapon feels the same online and offline.</summary>
    public sealed class NetGun
    {
        public string Id;
        public int Index, Every, Reload, Mag, Pellets;
        public float Damage, Spread, Range, Speed, Blast, Crit, Zoom;
        public bool Auto;
    }

    /// <summary>How bodies move and how much they endure. Independent of the mode: every mode can be played with every rule profile.</summary>
    public sealed class RuleSet
    {
        public string Id, Name, Text;
        public float Health = 100, Shield, ShieldRate, ShieldWait = 4;
        public float Walk = 5, Sprint = 7.6f, Aim = 3.2f, SlideSpeed = 9.5f, DashSpeed = 24, Jump = 8.6f, Gravity = 25, HoverUp = 3.2f;
        public int AirJumps, Dashes, DashTicks = 9, DashWait = 180, HoverFuel;
        public float Damage = 1, CritCap = 3, MoveSpread = 1;
        public string[] Loadout;
        public float RespawnTime = 3.5f;
    }

    /// <summary>Kinds of bodies. Everything but People belongs to the wave mode.</summary>
    public enum Kind : byte { Person, Skitter, Lancer, Brute }

    public sealed class KindDef
    {
        public string Name;
        public float Health, Speed = 1, Radius = .42f, Height = 1.8f, Damage = 1, Reach = 2.6f, Skill;
        public string Gun;
        public int Points;
    }

    /// <summary>Tables shared by both sides. Their hash is compared in the handshake.</summary>
    public static class Tables
    {
        public const int Rate = 60;
        public const float Dt = 1f/Rate;
        public const ushort Version = 1;
        public static readonly NetGun[] Guns;
        static readonly Dictionary<string, NetGun> byId = new Dictionary<string, NetGun>();
        public static readonly RuleSet[] Rules;
        public static readonly KindDef[] Kinds;
        public static readonly string[] Ladder = { "sirocco", "lark", "triad", "vesper", "gravel", "lark_evo", "helix", "longshore", "arclight", "tideblade" };
        public const int Blade = 15;
        public static readonly uint Content;

        static Tables()
        {
            string[] ids = { "vesper", "lark", "lark_evo", "sirocco", "gravel", "longshore", "helix", "arclight", "triad" };
            Guns = new NetGun[ids.Length];
            for (int i = 0; i < ids.Length; i++) byId[ids[i]] = Guns[i] = Make(ids[i], i);
            Rules = new[]
            {
                new RuleSet
                {
                    Id = "hero", Name = "Hero", Text = "Shield, double jump, dash, hover and slide",
                    Shield = 100, ShieldRate = 30, ShieldWait = 4, Walk = 5.6f, Sprint = 8.6f, SlideSpeed = 11.5f, Jump = 9.2f,
                    AirJumps = 1, Dashes = 2, HoverFuel = 75, Damage = .85f, CritCap = 1.6f, MoveSpread = .6f,
                    Loadout = new[] { "lark", "gravel", "longshore", "helix" },
                },
                new RuleSet
                {
                    Id = "tactical", Name = "Tactical", Text = "No shield, one jump, careful aim. Hits count more",
                    Damage = 1, Walk = 4.4f, Sprint = 6.4f, Aim = 2.8f, Jump = 7.8f, MoveSpread = 2.2f, RespawnTime = 5,
                    Loadout = new[] { "lark", "vesper", "gravel", "longshore" },
                },
            };
            Kinds = new[]
            {
                new KindDef { Name = "", Health = 0, Skill = .5f },
                new KindDef { Name = "Skitter", Health = 45, Speed = 1.02f, Radius = .5f, Height = 1.1f, Damage = 14, Reach = 2.1f, Points = 1 },
                new KindDef { Name = "Lancer", Health = 110, Speed = .72f, Radius = .55f, Height = 2.1f, Damage = 7, Gun = "lark", Skill = .25f, Points = 2 },
                new KindDef { Name = "Brute", Health = 420, Speed = .55f, Radius = .85f, Height = 2.6f, Damage = 40, Reach = 3.2f, Points = 5 },
            };
            Content = Digest();
        }

        static NetGun Make(string id, int index)
        {
            var w = Catalog.Gun(id);
            int every = (int)MathF.Ceiling(3600f/w.Rpm);
            if (w.Mode == FireMode.Charge) every += (int)(w.Charge*Rate);
            return new NetGun
            {
                Id = id, Index = index, Every = Math.Min(250, every), Reload = Math.Min(250, (int)(w.Reload*Rate)), Mag = w.Mag, Pellets = w.Pellets,
                Damage = w.Damage, Spread = w.Spread*MathF.PI/180, Range = MathF.Min(w.Range, 200), Speed = w.Speed, Blast = w.Blast, Crit = w.Crit, Zoom = w.Zoom,
                Auto = w.Mode == FireMode.Auto,
            };
        }

        public static NetGun Gun(string id) => byId.TryGetValue(id, out var g) ? g : null;
        public static RuleSet Rule(string id) => Rules[id == "tactical" ? 1 : 0];

        /// <summary>FNV hash over everything that must be equal on both sides.</summary>
        static uint Digest()
        {
            uint h = 2166136261;
            void Add(string s)
            {
                foreach (char c in s) if (c != '\r') h = (h^c)*16777619;
            }
            // Rounded, because runtimes print and multiply floats slightly differently.
            int N(float f) => (int)MathF.Round(f*1000);
            foreach (var g in Guns) Add($"{g.Id}|{g.Every}|{g.Reload}|{g.Mag}|{g.Pellets}|{N(g.Spread)}|{N(g.Speed)}");
            foreach (var r in Rules) Add($"{r.Id}|{N(r.Walk)}|{N(r.Sprint)}|{N(r.Aim)}|{N(r.SlideSpeed)}|{N(r.DashSpeed)}|{N(r.Jump)}|{N(r.Gravity)}|{N(r.HoverUp)}|{r.AirJumps}|{r.Dashes}|{r.DashTicks}|{r.DashWait}|{r.HoverFuel}|{string.Join(",", r.Loadout)}");
            foreach (var t in Arenas.Texts) Add(t);
            return h;
        }
    }
}
