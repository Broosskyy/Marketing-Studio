using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>
    /// Oaths take effect: watches what the hero does, hands it to the rules in Core/Oaths.cs and turns the answer into strength, light and, when a word
    /// breaks, into a visitor. Outside Harrenmark every factor is 1 and the word waits.
    /// </summary>
    public static class Law
    {
        public static readonly OathBook Book = new OathBook();
        static Gift gift = Gift.None;
        /// <summary>Is a word in force right now?</summary>
        public static bool On => Harren.Inside && Book.Now != null;
        public static float Speed => gift.Speed;
        public static float Flight => gift.Flight;
        public static float Taken => gift.Guard;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() { Book.Release(); gift = Gift.None; was = leaping = false; reach = 0; Saved = false; }

        static bool was, leaping; static float reach, leapNext, air, note;
        /// <summary>The lamb has already caught the hero once under this word.</summary>
        public static bool Saved { get; private set; }

        /// <summary>Every hit of the hero passes here before it counts. Returns the factor.</summary>
        public static float Dealt(Foe on, in Hit h)
        {
            if (!h.FromHero || !On || leaping) return 1;
            bool blade = h.Via == Source.Melee || h.Kind == Element.Blade; var hero = Game.Hero; float far = (on.Center-hero.Center).magnitude-on.Radius;
            if (!blade || far > 6) reach = Mathf.Max(reach, far);
            var o = Book.Now;
            if (o.Id == "sheathed" && !blade && Time.time > leapNext)
            {
                // The shot goes on to somebody else.
                leapNext = Time.time+.35f; Foe next = null; float best = 14*14;
                foreach (var f in Foe.All) { if (!f || f == on || !f.Alive || f.Side != 1) continue; float d = (f.Center-on.Center).sqrMagnitude; if (d < best) { best = d; next = f; } }
                if (next)
                {
                    var c = Tone(o); Fx.Beam(on.Center, next.Center, .09f, .16f, Color.white, c, true); leaping = true;
                    next.Take(new Hit { Damage = h.Damage*.45f*Book.Strength, Dir = (next.Center-on.Center).normalized, Point = next.Center, Normal = Vector3.up, Kind = h.Kind, FromHero = true, Via = Source.Power }); leaping = false;
                }
            }
            if (o.Id == "near" && far <= OathBook.Near) { float k = Mathf.Min(16, h.Damage*.09f)*Book.Strength; hero.Heal(k); hero.Shield = Mathf.Min(hero.MaxShield, hero.Shield+k*.7f); }
            return blade ? gift.Blade : gift.Shot;
        }
        /// <summary>The hero would fall. Whoever left no one behind is not left behind either, once.</summary>
        public static bool Catch(Hero h)
        {
            if (!On || Saved || Book.Now.Id != "together" || !Lamb.Now) return false;
            Saved = true; h.Health = h.MaxHealth*.45f; h.Invulnerable = 2; var c = Tone(Book.Now);
            Fx.Light(h.Center, c, 30, 16, .8f); Fx.Emit(Puff.Glow, h.Center, Vector3.up, 1, 40, 5, .25f, 1.2f, c); Sfx.Play("heal", h.Center, .9f); Lamb.Now.Cheer(); Hud.Note("The lamb would not let you fall");
            return true;
        }
        public static Color Tone(Oath o) => new Color((o.Colour >> 16 & 255)/255f, (o.Colour >> 8 & 255)/255f, (o.Colour & 255)/255f);

        public static void Swear(string id, bool quiet = false)
        {
            if (!Book.Swear(id)) return;
            Saved = false; air = 0; Records.Set("hm_oath", System.Array.FindIndex(OathBook.All, o => o.Id == id)+1); var now = Book.Now; var h = Game.Hero;
            Lamb.Follow(now.Id == "together" ? h : null);
            if (quiet) return;
            var c = Tone(now); Hud.Banner(Loc.T(now.Name).ToUpperInvariant(), now.Vow); Sfx.Play("stinger_anomaly", h.Center, .9f);
            Fx.Ring(h.transform.position, Vector3.up, .4f, 9, 1.1f, Color.white, c, .1f); Fx.Emit(Puff.Glow, h.Center, Vector3.up, 1, 50, 3.4f, .2f, 1.8f, c, 1); Fx.Light(h.Center, c, 24, 18, 1.4f);
            Harren.I.Report("sworn", 1);
        }
        public static void Release() { Book.Release(); gift = Gift.None; Records.Set("hm_oath", 0); Lamb.Follow(null); }
        /// <summary>Back in the country: the word waited at the gate.</summary>
        public static void Resume()
        {
            int n = Records.Get("hm_oath");
            if (n > 0 && n <= OathBook.All.Length) { if (Book.Now == null) Swear(OathBook.All[n-1].Id, true); else Lamb.Follow(Book.Now.Id == "together" ? Game.Hero : null); }
            else Book.Release();
        }
        public static void Rest() { gift = Gift.None; Lamb.Follow(null); }
        public static void Fell(Foe f) { if (On) Book.Foe(); }

        public static void Tick(Hero h, float dt)
        {
            if (Book.Now == null) { gift = Gift.None; reach = 0; return; }
            if (h.Dead || Conversation.Active || Cam.Directing) { reach = 0; return; }
            var o = Book.Now; bool now = h.Blade.Swinging, swing = now && !was; was = now;
            Foe close = null; float d = 16*16;
            foreach (var f in Foe.All) { if (!f || !f.Alive || !f.Awake || f.Side != 1) continue; float x = (f.transform.position-h.transform.position).sqrMagnitude; if (x < d) { d = x; close = f; } }
            var deed = new Conduct { Swing = swing, Reach = reach, Grounded = h.Grounded, Armored = h.Armored, Fight = close, Behind = Lamb.Now ? (Lamb.Now.transform.position-h.transform.position).magnitude : 0 };
            if (close) deed.Retreat = Vector3.Dot(Kit.Flat(h.Velocity), Kit.Flat(h.transform.position-close.transform.position).normalized);
            reach = 0;
            var news = Book.Tick(dt, deed);
            gift = Book.Now != null ? Book.Gift : Gift.None;
            if (gift.Energy > 0) h.Energy = Mathf.Min(h.MaxEnergy, h.Energy+gift.Energy*dt);
            if (gift.Heal > 0 && h.Health < h.MaxHealth) h.Heal(gift.Heal*dt);
            // Who comes down from the air on this word comes down like weather.
            if (o.Id == "aloft") { if (!h.Grounded) air += dt; else { if (air > 2.5f) Land(h, o); air = 0; } }
            note -= dt;
            switch (news)
            {
                case OathNews.Strained: Sfx.Ui("ui_error", .5f, .8f); if (note <= 0) { note = 12; Hud.Note(o.Rule); } break;
                case OathNews.Broken: Break(h, o); break;
                case OathNews.Kept: Keep(h, o); break;
            }
        }
        static void Land(Hero h, Oath o)
        {
            Vector3 p = h.transform.position; Combat.Blast(p, 7, 70*Book.Strength, true, Element.Impact, 16, 70);
            Fx.Ring(p, Vector3.up, .6f, 10, .6f, Color.white, Tone(o), .14f); Fx.Emit(Puff.Dust, p, Vector3.up, .9f, 18, 7, 1.2f, 1.2f, new Color(.8f, .75f, .67f, .6f)); Cam.Quake(p, .4f, 25); Sfx.Play("boss_step", p, .7f, 1.3f, 14);
        }
        static void Break(Hero h, Oath o)
        {
            Records.Set("hm_oath", 0); Lamb.Follow(null); var c = Tone(o);
            Hud.Banner("YOUR WORD IS BROKEN", "Somebody is coming to collect"); Sfx.Play("glass_break", h.Center, .8f, .8f); Fx.Emit(Puff.Chip, h.Center, Vector3.up, 1, 34, 7, .08f, 1.3f, c, .6f); Fx.Light(h.Center, c, 26, 14, .5f); Cam.Quake(h.Center, .35f, 20);
            Harren.I.Collect(h);
        }
        static void Keep(Hero h, Oath o)
        {
            bool first = Game.Profile.Raise("hm_kept_"+o.Id); var c = Tone(o);
            Hud.Banner("WORD KEPT", o.Name); Sfx.Ui("stinger_victory", .6f); Fx.Beam(h.transform.position, h.transform.position+Vector3.up*40, 1.1f, 1.4f, Color.white, c); Fx.Emit(Puff.Glow, h.Center, Vector3.up, 1, 60, 5, .24f, 2, c, 1);
            if (!first) return;
            Game.Profile.Earn(150); Game.Profile.Learn(120); Hud.Gain(150);
            if (Count == 3) Harren.I.Reward("oathknight");
        }
        /// <summary>How many different words were kept.</summary>
        public static int Count { get { int n = 0; foreach (var o in OathBook.All) if (Game.Profile.Flag("hm_kept_"+o.Id)) n++; return n; } }
    }

    /// <summary>What one sees of a word: a crown of short strokes behind the shoulders, motes that rise from the ground, and a small quiet display.</summary>
    public sealed class OathSight : MonoBehaviour
    {
        Transform crown; MeshRenderer strokes; Oath shown; float turn, fresh, puff, worn, size; bool good; Image ring, icon, strain; Text title, rule; CanvasGroup group;
        public static void Create(Transform root)
        {
            var s = new GameObject("OathSight").AddComponent<OathSight>(); s.transform.SetParent(root, false); s.Build();
        }
        void Build()
        {
            // Every stroke stands on the same circle; below, where the hips are, it stays open.
            var f = new Forge();
            for (int i = 0; i < 28; i++) { if (i > 11 && i < 17) continue; float tall = i%7 == 0 ? .07f : .038f; var q = Quaternion.Euler(0, 0, i*360f/28); f.At(q*new Vector3(0, .40f+tall, 0), q).Solid(Forge.Block(new Vector3(.007f, tall, .004f)), .002f); }
            crown = f.Make("oath_crown", transform, Garb.Lining); strokes = crown.GetComponent<MeshRenderer>(); strokes.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; crown.gameObject.SetActive(false);
            var c = Ui.Canvas(transform, "oath", 9); group = c.gameObject.AddComponent<CanvasGroup>(); group.alpha = 0; group.blocksRaycasts = false; group.interactable = false;
            var box = Ui.Box(c.transform, "oath").At(0, 1, Device.Small ? 40 : 34, -158, 460, 74, 0, 1);
            Ui.Img(box, Ui.Disc, new Color(0, 0, 0, .45f)).At(0, .5f, 0, 0, 66, 66, 0, .5f);
            ring = Ui.Img(box, Ui.Disc, Color.white).At(0, .5f, 3, 0, 60, 60, 0, .5f); ring.type = Image.Type.Filled; ring.fillMethod = Image.FillMethod.Radial360; ring.fillOrigin = 2;
            Ui.Img(box, Ui.Disc, new Color(.05f, .06f, .08f, 1)).At(0, .5f, 8, 0, 50, 50, 0, .5f); icon = Ui.Img(box, Ui.Icon("star"), Color.white).At(0, .5f, 19, 0, 28, 28, 0, .5f);
            title = Ui.Text(box, "", 25, Ui.Cream, TextAnchor.MiddleLeft, true, false, true).At(0, .5f, 80, 13, 380, 30, 0, .5f); rule = Ui.Text(box, "", 20, Ui.Muted, TextAnchor.MiddleLeft, false, false, true).At(0, .5f, 80, -14, 620, 26, 0, .5f);
            strain = Ui.Flat(box, Ui.Coral).At(0, .5f, 80, -32, 0, 4, 0, .5f);
        }
        static string Sign(string id) { switch (id) { case "sheathed": return "gun"; case "aloft": return "wing"; case "forward": return "shield"; case "together": return "heart"; case "bare": return "run"; default: return "sword"; } }
        void LateUpdate()
        {
            var h = Game.Hero; var o = Law.On ? Law.Book.Now : null; float dt = Time.deltaTime; bool see = o != null && h && !h.Dead;
            // Large for some seconds after the word, when it trembles and when it is kept for good. Otherwise the little lights around the feet are enough.
            if (Law.On && Law.Book.Strain > .1f) worn = Mathf.Max(worn, 1.5f); if (Law.On && Law.Book.Kept != good) { good = !good; if (good) worn = 6; } worn -= dt; size = Mathf.MoveTowards(size, worn > 0 ? 1 : 0, dt*.8f); bool wear = see && size > .01f && !Conversation.Active && !Cam.Directing; if (crown.gameObject.activeSelf != wear) crown.gameObject.SetActive(wear);
            bool show = see && Game.State == Mode.Play && !Cam.Directing && !Conversation.Active && !Hud.Blocking; group.alpha = Mathf.MoveTowards(group.alpha, show ? 1 : 0, Time.unscaledDeltaTime*4);
            if (!see) { shown = null; return; }
            var tone = Law.Tone(o); float k = Law.Book.Strength, bad = Law.Book.Strain;
            if (o != shown) { shown = o; fresh = 11; title.text = Loc.T(o.Name); rule.text = Loc.T(o.Vow)+"  "+Loc.T(o.Rule); icon.sprite = Ui.Icon(Sign(o.Id)); worn = 7; strokes.sharedMaterial = PilotMats.Of("hm_oath_"+o.Id, "#201C18", null, 1, 0, .3f, null, 0, 0, "surface", Ui.Hex(tone), 4.5f); }
            fresh -= dt; if (bad > .25f) fresh = Mathf.Max(fresh, 2); rule.color = new Color(Ui.Muted.r, Ui.Muted.g, Ui.Muted.b, Mathf.Clamp01(fresh)); title.color = Color.Lerp(Ui.Cream, Ui.Coral, bad);
            ring.fillAmount = Law.Book.Kept ? 1 : Law.Book.Way; ring.color = Law.Book.Kept ? Color.Lerp(tone, Color.white, .35f+.2f*Mathf.Sin(Time.time*2)) : tone; icon.color = Color.Lerp(tone, Ui.Coral, bad); strain.R().sizeDelta = new Vector2(240*bad, 4);
            // Behind the shoulders, larger with time, and it trembles when the word does.
            turn += dt*(9+60*bad); Vector3 back = -h.transform.forward, p = h.Center+Vector3.up*.42f+back*.34f; if (bad > 0) p += Random.insideUnitSphere*(.03f*bad);
            crown.SetPositionAndRotation(p, Quaternion.LookRotation(-back, Vector3.up)*Quaternion.Euler(0, 0, turn)); crown.localScale = Vector3.one*(Mathf.Lerp(.55f, .8f, k)*Mathf.SmoothStep(0, 1, size))*(1+.02f*Mathf.Sin(Time.time*2.2f));
            if ((puff -= dt) <= 0) { puff = Mathf.Lerp(.3f, .1f, k); var r = Random.insideUnitCircle*.6f; Fx.Emit(Puff.Glow, h.transform.position+new Vector3(r.x, .1f, r.y), Vector3.up, .1f, 1, .9f, .09f+.05f*k, 1.7f, Color.Lerp(tone, Ui.Coral, bad)); }
        }
    }

    /// <summary>The lamb of the shepherd's word. It trots behind, hops over things and is of no military use whatsoever.</summary>
    public sealed class Lamb : MonoBehaviour
    {
        public static Lamb Now { get; private set; }
        Transform body, head; readonly Transform[] legs = new Transform[4]; float ph, hop, joy, vy; Vector3 v; Hero who; bool gone; float fade = 1;
        static Material Wool => PilotMats.Of("hm_lambwool", "#EFE8D8", "fabric", .6f, 0, .05f); static Material Skin => PilotMats.Of("hm_lambskin", "#3B322C", null, 1, 0, .3f);
        public static void Follow(Hero h)
        {
            if (Now) { if (h) { Now.who = h; return; } Now.gone = true; Now = null; }
            if (!h) return;
            var l = new GameObject("lamb").AddComponent<Lamb>(); l.who = h; Vector3 p = h.transform.position-h.transform.forward*2.2f; if (Kit.Ground(p, out var g, 3, 12)) p = g.point;
            l.transform.SetPositionAndRotation(p, h.transform.rotation); l.Build(); Now = l; Fx.Emit(Puff.Glow, p+Vector3.up*.4f, Vector3.up, 1, 16, 2, .16f, 1, Color.white);
        }
        public void Cheer() => joy = 2.4f;
        void Build()
        {
            transform.localScale = Vector3.one*1.05f; body = Kit.Child(transform, "body", new Vector3(0, .42f, 0)); var f = new Forge();
            // Curls: many small round tufts on a round body.
            f.Skin((a, b) => { float w = a*Mathf.PI*2, u = (b-.5f)*Mathf.PI, r = 1+.07f*Mathf.Sin(a*50)*Mathf.Sin(b*28); return new Vector3(Mathf.Sin(w)*Mathf.Cos(u)*.17f*r, Mathf.Sin(u)*.165f*r, Mathf.Cos(w)*Mathf.Cos(u)*.27f*r); }, 40, 20, inside: Vector3.zero); f.At(new Vector3(0, .02f, -.28f)).Solid(Forge.Block(new Vector3(.035f, .05f, .035f)), .028f); f.Make("wool", body, Wool); f.Clear();
            head = Kit.Child(body, "head", new Vector3(0, .15f, .27f)); f.Skin((a, b) => { float w = a*Mathf.PI*2, u = (b-.5f)*Mathf.PI, z = Mathf.Sin(u), r = Mathf.Cos(u)*Mathf.Lerp(.085f, .055f, (z+1)*.5f); return new Vector3(Mathf.Sin(w)*r, Mathf.Cos(w)*r-.035f*z, z*.12f+.03f); }, 16, 10, inside: new Vector3(0, 0, .03f));
            foreach (int s in new[] { -1, 1 }) f.At(new Vector3(.105f*s, .035f, -.02f), Quaternion.Euler(0, 0, -14*s)).Solid(Forge.Block(new Vector3(.055f, .012f, .026f)), .010f);
            f.Slot = 1; f.At(new Vector3(0, .075f, -.03f)).Solid(Forge.Block(new Vector3(.06f, .035f, .055f)), .03f); f.Slot = 2; foreach (int s in new[] { -1, 1 }) f.At(new Vector3(.062f*s, .022f, .055f)).Solid(Forge.Block(new Vector3(.011f, .013f, .013f)), .009f);
            f.Make("face", head, Skin, Wool, PilotMats.Of("hm_eye", "#0A0A0C", null, 1, 0, .9f)); f.Clear();
            for (int i = 0; i < 4; i++) { legs[i] = Kit.Child(transform, "leg", new Vector3(i%2 == 0 ? -.085f : .085f, .34f, i < 2 ? .17f : -.17f)); f.Solid(Forge.Column(8, .026f, .022f, -.34f, .02f), .006f); f.Make("bone", legs[i], Skin); f.Clear(); }
        }
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0) return;
            if (gone) { fade -= dt*.5f; transform.localScale = Vector3.one*Mathf.Max(.01f, fade); if (fade <= 0) Destroy(gameObject); return; }
            if (!who) { gone = true; return; }
            Vector3 p = transform.position, to = Kit.Flat(who.transform.position-p); float far = to.magnitude, want = far < 2.4f ? 0 : Mathf.Clamp((far-2)*1.7f, 1.2f, 13);
            v = Vector3.MoveTowards(v, far > .1f ? to/far*want : Vector3.zero, 26*dt); Vector3 step = v*dt;
            if (step.sqrMagnitude > 1e-6f && Physics.SphereCast(p+Vector3.up*.9f, .2f, step.normalized, out _, .5f, L.Sight, QueryTriggerInteraction.Ignore)) step = Vector3.Cross(Vector3.up, step)*(Mathf.Sin(Time.time*.7f) > 0 ? 1 : -1);
            p += step;
            if (Kit.Ground(p, out var g, 1.4f, 30)) { if (p.y > g.point.y+.02f) { vy -= 20*dt; p.y = Mathf.Max(g.point.y, p.y+vy*dt); } else { vy = 0; p.y = Mathf.Lerp(p.y, g.point.y, 1-Mathf.Exp(-16*dt)); } } else p.y = Mathf.MoveTowards(p.y, who.transform.position.y, 6*dt);
            transform.position = p; if (v.sqrMagnitude > .1f || far > .5f) transform.rotation = Kit.Damp(transform.rotation, Quaternion.LookRotation(v.sqrMagnitude > .1f ? v : to), 8, dt);
            float s = v.magnitude; joy -= dt; ph += dt*(3+s*2.6f); hop = Kit.Damp(hop, joy > 0 ? 1 : Mathf.Clamp01(s/5), 6, dt);
            body.localPosition = new Vector3(0, .42f+Mathf.Abs(Mathf.Sin(ph))*.09f*hop, 0); body.localRotation = Quaternion.Euler(Mathf.Sin(ph*2)*7*hop, 0, 0); head.localRotation = Quaternion.Euler(s < .5f ? 18+14*Mathf.Sin(Time.time*.8f) : -6, 16*Mathf.Sin(Time.time*.55f), 0);
            for (int i = 0; i < 4; i++) legs[i].localRotation = Quaternion.Euler(Mathf.Sin(ph+(i == 0 || i == 3 ? 0 : Mathf.PI))*40*Mathf.Clamp01(s/3), 0, 0);
        }
    }
}
