using System;
using System.Collections;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// The way there and back. The third gate on Concord Plaza wakes when the opening is over. The country is loaded while somebody walks up to it, so that
    /// the crossing itself is only a step. Every way in and out ends here: gate, save, title and the end of a session.
    /// </summary>
    public sealed partial class Harren
    {
        static readonly Vector3 Door = new Vector3(0, .12f, 84);
        const float Near = 70;
        NxModel cityGate, homeGate;
        Material cityDisc, homeDisc;
        AudioSource hum;
        float glow, breathe;
        bool shown;
        /// <summary>Is the gate on the plaza awake?</summary>
        public static bool Open => Prototypes.On && Game.Profile.Flag("opening_done");

        void Gate()
        {
            cityGate = Kit.Spawn("city/portal_gate", Door, Quaternion.Euler(0, 180, 0), World.I.City);
            cityDisc = Disc(cityGate);
            Seal(cityGate.transform);
            Use.Add(Door+Vector3.back*1.6f+Vector3.up*1.2f, 4, () => Loc.T("Cross over to Harrenmark"), () => Go(), () => Open && !Inside && !crossing);
            Mark.Add("harren", "Gate to Harrenmark", "rift", Door, new Color(1, .72f, .36f), () => Open);
        }
        static Material Disc(NxModel gate)
        {
            var n = gate.Node("disc");
            if (!n) return null;
            // Mat() shares equal materials; this one breathes on its own.
            var m = new Material(Fx.Mat(7, Fx.Amber, Fx.Coral, Vector4.one, .4f));
            n.GetComponent<MeshRenderer>().sharedMaterial = m;
            return m;
        }
        /// <summary>What tells this gate from the two beside it: two long banners, and the wax seal of the letter that came through first.</summary>
        static void Seal(Transform gate)
        {
            var f = new Forge();
            var red = PilotMats.Of("hm_banner", "#8E2F2A", "fabric", .5f, 0, .15f); var blue = PilotMats.Of("hm_banner_b", "#2C4A6E", "fabric", .5f, 0, .15f); var gold = PilotMats.Of("hm_gold", "#C79A45", "brushed", .4f, 1, .62f, "#F0D59A", 1); var wax = PilotMats.Of("hm_wax", "#A3231F", null, 1, 0, .72f, "#C8463C", .4f, .3f);
            foreach (int s in new[] { -1, 1 })
            {
                f.Slot = 2; f.At(new Vector3(4.6f*s, 0, .4f)).Solid(Forge.Column(8, .06f, .05f, 0, 5.4f), .01f); f.At(new Vector3(4.6f*s, 5.2f, .4f)).Solid(Forge.Block(new Vector3(.62f, .035f, .035f)), .01f); f.At(new Vector3(4.6f*s, 5.55f, .4f)).Solid(Forge.Column(6, .02f, .1f, -.12f, .08f), .01f);
                f.Slot = s < 0 ? 0 : 1; f.M = Matrix4x4.identity; float x0 = 4.6f*s;
                f.Skin((a, b) => { float w = (a-.5f)*1.06f, y = 5.16f-3.5f*b-(b > .86f ? (b-.86f)*3.2f*(1-Mathf.Abs(a-.5f)*2)*-1f : 0); return new Vector3(x0+w, y, .4f+.07f*Mathf.Sin(a*7+b*3)*b+.05f*Mathf.Sin(b*9)); }, 10, 14, null, true);
            }
            f.Make("banners", gate, red, blue, gold);
            f.Clear(); f.At(new Vector3(0, 0, 0), Quaternion.Euler(90, 0, 0)).Turn(q => { float b = 1-q; return b < .5f ? new Vector2(b*2*.52f, .10f+.03f*Mathf.Sin(b*30)) : new Vector2(.52f*(1-(b-.5f)*.14f), .10f-(b-.5f)*.24f); }, 26, 14, (a, b) => b < .7f ? .035f*Mathf.Sin(a*31.4f)+.02f*Mathf.Sin(a*69) : 0);
            f.Slot = 1; f.At(new Vector3(0, 0, .15f)).Solid(Forge.Block(new Vector3(.045f, .24f, .02f)), .01f); f.At(new Vector3(0, .07f, .15f)).Solid(Forge.Block(new Vector3(.17f, .045f, .02f)), .01f);
            var seal = f.Make("seal", gate, wax, gold); seal.localPosition = new Vector3(0, 6.05f, .5f);
            foreach (var r in gate.GetComponentsInChildren<MeshRenderer>()) if (r.name == "banners" || r.name == "seal") r.gameObject.layer = gate.gameObject.layer;
        }

        float quiet;
        /// <summary>Near the gate: get the country ready, let the disc breathe, and once show that it woke.</summary>
        void Threshold(Hero h)
        {
            if (Inside) { if (homeDisc) Breathe(homeDisc, 1); return; }
            bool open = Open;
            float d = (h.transform.position-Door).magnitude;
            if (cityGate.gameObject.activeSelf != Prototypes.On) cityGate.gameObject.SetActive(Prototypes.On);
            glow = Mathf.MoveTowards(glow, open ? 1 : .04f, Time.deltaTime*.6f);
            if (d < 160) Breathe(cityDisc, glow);
            if (!open || Game.State != Mode.Play) return;
            if (d < Near) Wake();
            if (hum == null && d < 60) { hum = Sfx.Loop("portal_loop", cityGate.transform, 6); hum.volume = .35f*Sfx.Effects; }
            // A chapter that has just ended keeps its last moment: the gate waits for some quiet.
            if (Director.Busy) quiet = Time.time+12;
            if (shown || d > 48 || Time.time < quiet || Director.Busy || Busy(h) || Cam.Directing || Conversation.Active || Hud.Blocking || Game.Profile.Flag("hm_gate")) return;
            shown = true;
            Game.Profile.Raise("hm_gate");
            StartCoroutine(Awaken());
        }
        void Breathe(Material m, float k)
        {
            if (!m) return;
            breathe += Time.deltaTime;
            m.SetVector("_P", new Vector4(k, 1, 1, 1));
            m.SetColor("_ColorA", Fx.Amber*(k*(.85f+.15f*Mathf.Sin(breathe*1.3f))));
            m.SetColor("_ColorB", Fx.Coral*(k*.8f));
        }
        /// <summary>The first time: warm light falls out of a gate that was dark, and wheat comes with it.</summary>
        IEnumerator Awaken()
        {
            Vector3 c = Door+Vector3.up*3.2f; glow = 0;
            Sfx.Play("portal_open", c, .9f, .8f, 30);
            Cam.Direct(() => Radio.Play(HarrenTalks.Get("gate")), new Cam.Shot { A = c+new Vector3(-9, 1.5f, -17), B = c+new Vector3(-3, -.8f, -12), LookA = c, LookB = c+Vector3.up*.4f, Time = 4.6f, FovA = 48, FovB = 38 });
            float t = 0;
            while (t < 4.4f)
            {
                t += Time.deltaTime;
                float k = Mathf.Clamp01(t/2);
                if (Kit.Chance(Time.deltaTime*50*k)) Fx.Emit(Puff.Chip, c+new Vector3(Kit.R(-2.4f, 2.4f), Kit.R(-2.4f, 2.4f), -.4f), Vector3.back+Vector3.up*.25f, .45f, 1, 4.5f, .06f, 3.2f, new Color(.93f, .76f, .38f));
                if (Kit.Chance(Time.deltaTime*22*k)) Fx.Emit(Puff.Glow, c+UnityEngine.Random.insideUnitSphere*2.2f, Vector3.back, .4f, 1, 2, .22f, 2, Fx.Amber);
                yield return null;
            }
            Fx.Light(c+Vector3.back*3, Fx.Amber, 30, 26, 1.8f);
        }

        // ---------------------------------------------------------------- the step
        static bool Busy(Hero h) => h.Dead || Race.I.Active || Parkour.I.Active || VoxelZone.Inside || Showroom.Inside || Mawgrid.Now || Postmaster.Now || BridgeToll.Now || NetPlay.Active;
        /// <summary>Through the gate on the plaza.</summary>
        public void Go()
        {
            var h = Game.Hero;
            if (crossing) return;
            if (Director.Busy || Busy(h)) { Hud.Note("One delivery at a time. The gate waits."); Sfx.Ui("ui_error"); return; }
            StartCoroutine(Cross(cityGate, true, null, true));
        }
        /// <summary>Back to the plaza, from wherever one is.</summary>
        public void Home() { if (!crossing && !Game.Hero.Dead) StartCoroutine(Cross(homeGate, false, null, true)); }

        IEnumerator Cross(NxModel gate, bool there, string to, bool step)
        {
            var h = Game.Hero; crossing = true; CrossWorst = 0;
            if (Vehicle.Now) Vehicle.Now.Exit();
            Controls.Locked = true;
            if (there) Wake();
            Vector3 c = (gate ? gate.transform.position : h.transform.position)+Vector3.up*3;
            if (step && gate)
            {
                Vector3 f = gate.transform.forward;
                Sfx.Play("portal_open", c, .8f, 1.1f, 20);
                Fx.Light(c+f*2, Fx.Amber, 26, 20, 1.2f);
                Cam.Direct(() => { }, new Cam.Shot { A = Cam.Position, B = c+f*2.2f, LookA = Cam.Position+Cam.Forward*6, LookB = c-f*4, Time = 1.5f, FovA = 55, FovB = 74 });
                yield return new WaitForSecondsRealtime(1.05f);
            }
            float wait = 0;
            while (there && !ready && wait < 40) { wait += Time.unscaledDeltaTime; Controls.Locked = true; yield return null; }
            bool done = false;
            Hud.Fade(() => { Cam.Skip(); Put(h, there, to); done = true; });
            while (!done) yield return null;
            Controls.Locked = false;
            for (int i = 0; i < 20; i++) { yield return null; CrossWorst = Mathf.Max(CrossWorst, Time.unscaledDeltaTime*1000); }
            crossing = false;
            if (there) Welcome(step);
        }
        void Put(Hero h, bool there, string to)
        {
            Vector3 p; float yaw;
            if (there)
            {
                string a = to ?? "gate"; p = On(a); yaw = Yaw(a);
                if (to == null) p = Drop(p+Quaternion.Euler(0, yaw, 0)*Vector3.forward*3.2f);
            }
            else { p = Drop(Door+Vector3.back*4.2f); yaw = 180; }
            h.Lock = null;
            h.Teleport(p, yaw);
            h.Safe = p;
            Cam.Snap();
            Sfx.Play("teleport", p, .7f, .8f);
        }
        static Vector3 Drop(Vector3 p) { World.Prepare(p); return Kit.Ground(p, out var g, 6, 20) ? g.point+Vector3.up*.05f : p; }

        /// <summary>What one sees first. The long look over the valley only comes once.</summary>
        void Welcome(bool step)
        {
            Game.Music();
            bool first = Game.Profile.Raise("hm_seen");
            if (!first || !step) { Hud.Banner("HARRENMARK", Loc.T("The land that keeps its word")+"  ·  "+Prototypes.Tag); return; }
            Vector3 p = Game.Hero.transform.position, town = At("market"), castle = At("castle_yard"), way = Kit.Flat(town-p).normalized, side = Vector3.Cross(Vector3.up, way);
            Cam.Direct(() => { Hud.Banner("HARRENMARK", Loc.T("The land that keeps its word")+"  ·  "+Prototypes.Tag); Radio.Play(HarrenTalks.Get("arrival"), () => Begin()); },
                // From behind her shoulder down the road between the two posts, until the hill gives the valley free.
                new Cam.Shot { A = Out(-3.4f, 42.7f, -39), B = Out(-.8f, 44.2f, -8), LookA = Out(2.5f, 39.5f, -8), LookB = town+Vector3.up*10, Time = 5.5f, FovA = 54, FovB = 44 },
                new Cam.Shot { A = Vector3.Lerp(p, town, .45f)+Vector3.up*34-side*24, B = Vector3.Lerp(p, town, .62f)+Vector3.up*27-side*6, LookA = town+Vector3.up*4, LookB = castle+Vector3.up*8, Time = 5, FovA = 46, FovB = 34 });
        }

        // ---------------------------------------------------------------- other ways in
        /// <summary>From the title or a save: without the gate, at a place of the country.</summary>
        public void Direct(string to = null)
        {
            Wake();
            StartCoroutine(From(to));
        }
        IEnumerator From(string to)
        {
            Hud.Loading(true); Controls.Locked = true;
            while (!ready) yield return null;
            Hud.Loading(false);
            yield return Cross(null, true, to, to == null);
        }
        /// <summary>After loading a save: was the player over there?</summary>
        public static void Resume()
        {
            if (!I || !Prototypes.On || Records.Get("hm_inside") == 0) return;
            int n = Mathf.Clamp(Records.Get("hm_place"), 0, HarrenPlan.Places.Length-1);
            I.Direct(HarrenPlan.Places[n].Travel ? HarrenPlan.Places[n].Anchor : "post_station");
        }
        /// <summary>For testers from the title: everything in the country from the beginning, on a copy of the profile.</summary>
        public static void Fresh()
        {
            var d = Game.Profile.Data;
            d.flags.RemoveAll(f => f.StartsWith("hm_")); d.records.RemoveAll(r => r.k.StartsWith("hm_"));
            Game.Dev = Game.DevMode;
            I.Direct();
        }

        void Doors()
        {
            homeGate = Kit.Spawn("city/portal_gate", On("gate"), Quaternion.Euler(0, Yaw("gate"), 0), root);
            homeDisc = Disc(homeGate);
            Seal(homeGate.transform);
            Use.Add(homeGate.transform.position+homeGate.transform.forward*1.6f+Vector3.up*1.2f, 4, "Back to Concord Plaza", () => Home(), () => Inside && !crossing);
            var c = new Color(.98f, .78f, .42f);
            Mark.Add("hm_gate", "Gate to Meridian", "rift", At("gate"), new Color(.45f, .9f, .8f), () => Inside);
            for (int i = 0; i < HarrenPlan.Places.Length; i++)
            {
                var p = HarrenPlan.Places[i];
                if (!p.Travel || !Has(p.Anchor)) continue;
                Mark.Add(HarrenPlan.Prefix+p.Anchor, p.Name, p.Icon, On(p.Anchor), c, () => Inside && Known(p.Anchor));
            }
        }
        /// <summary>One can travel to what one has seen.</summary>
        public static bool Known(string anchor) => anchor == "post_station" || Game.Profile.Flag("hm_been_"+anchor);
        float lookAround;
        void Discover(Vector3 p, float dt)
        {
            // New places wait until the fight is over.
            if ((lookAround -= dt) > 0 || Tense || Cam.Directing || Conversation.Active) return;
            lookAround = .5f;
            for (int i = 0; i < HarrenPlan.Places.Length; i++)
            {
                var w = HarrenPlan.Places[i];
                if (!w.Travel || !Has(w.Anchor)) continue;
                Vector3 d = p-At(w.Anchor);
                if (Kit.Flat(d).sqrMagnitude > w.R*w.R || Mathf.Abs(d.y) > 60) continue;
                Records.Set("hm_place", i);
                if (w.Anchor != "post_station" && Game.Profile.Raise("hm_been_"+w.Anchor)) { Hud.Banner(Loc.T(w.Name).ToUpper(), "Now on your map"); Sfx.Ui("ui_objective"); Game.Profile.Learn(25); }
                return;
            }
        }
    }
}
