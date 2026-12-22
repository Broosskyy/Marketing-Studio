using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Active abilities. Four slots, filled from PowerBook, share one way of paying and cooling down.
    /// The three paths live in PowersTech.cs, PowersInner.cs and PowersMystic.cs. Grenade, slow time and the ultimate "Daybreak" are here.
    /// </summary>
    public sealed partial class Powers : MonoBehaviour
    {
        /// <summary>One ability with its running cooldown. The object stays the same when the ability changes slots.</summary>
        public sealed class Skill
        {
            public string Key, Id, Name, Icon;
            public float Cost, Wait, Left;
            public PowerDef Def;
        }

        /// <summary>The four slots, always filled. The HUD reads name, icon, cost, wait and time left from here.</summary>
        public readonly Skill[] Skills = new Skill[PowerBook.Slots];
        /// <summary>Raised after a power went off, with its id.</summary>
        public event System.Action<string> Cast;

        static readonly List<ITarget> list = new List<ITarget>();
        readonly Dictionary<string, Skill> known = new Dictionary<string, Skill>();
        Hero hero;
        float grenadeWait, slow, ult = -1;
        bool ultFired;
        MeshRenderer ultOrb;

        public bool Channeling => beam >= 0 || volley >= 0 || ult >= 0;
        public bool Slowing => slow > 0;
        /// <summary>Damage factor from Kindle.</summary>
        public float Heat => kindle > 0 ? 1.35f : 1;
        public float Haste => kindle > 0 ? 1.22f : 1;

        public void Init(Hero h)
        {
            hero = h;
            InitTech();
            InitInner();
            Fill();
            Game.Profile.Changed += Fill;
        }
        void OnDestroy()
        {
            if (Game.Profile != null) Game.Profile.Changed -= Fill;
            Dismiss();
        }
        /// <summary>Follow the current profile, after a new game or a loaded save.</summary>
        public void Watch()
        {
            Game.Profile.Changed -= Fill;
            Game.Profile.Changed += Fill;
            Fill();
        }
        /// <summary>Read the slots from the profile. Cooldowns travel with the ability.</summary>
        public void Fill()
        {
            for (int i = 0; i < Skills.Length; i++)
            {
                string id = PowerBook.Slot(Game.Profile, i);
                if (!known.TryGetValue(id, out var s))
                {
                    var d = PowerBook.Get(id);
                    known[id] = s = new Skill { Id = id, Name = d.Name, Icon = d.Icon, Cost = d.Cost, Wait = d.Wait, Def = d };
                }
                s.Key = "skill"+(i+1);
                Skills[i] = s;
            }
        }

        // ---- paying
        bool Ready(Skill s, int slot)
        {
            if (hero.Busy || Channeling) return false;
            if (slot >= Rules.Now.PowerSlots) return Refuse("This slot is closed in this mode");
            if (s.Def.Suit && !hero.Armored) return Refuse("Suit up to use this ability");
            if (s.Left > 0) return Refuse(null);
            if (hero.Energy < s.Cost) return Refuse("Energy low");
            return true;
        }
        static bool Refuse(string why)
        {
            if (why != null) Hud.Note(Loc.T(why));
            Sfx.Ui("ui_error", .5f);
            return false;
        }
        void Pay(Skill s)
        {
            hero.Energy -= s.Cost;
            s.Left = Game.Dev ? .4f : s.Wait*hero.Cooldown*Rules.Now.PowerWait;
        }

        public void Tick(float dt)
        {
            foreach (var s in known.Values) s.Left = Mathf.Max(0, s.Left-dt);
            for (int i = 0; i < Skills.Length; i++)
                if (Controls.Down(Skills[i].Key)) Use(i);
            Extras(dt);
            TickTech(dt);
            TickInner(dt);
            if (ult >= 0) Ult(dt);
        }

        /// <summary>Press the button of a slot.</summary>
        public void Use(int slot)
        {
            var s = Skills[slot];
            if (s.Id == "aegis" && shield > 0)
            {
                Emp();
                return;
            }
            if (s.Id == "blink" && Again()) return;
            if (!Ready(s, slot)) return;
            Pay(s);
            Go(s);
            Cast?.Invoke(s.Id);
        }
        void Go(Skill s)
        {
            switch (s.Id)
            {
                case "seekers": Missiles(); break;
                case "aegis": Shield(); break;
                case "drone": Drone(); break;
                case "nano": Nano(); break;
                case "turret": Turret(); break;
                case "sunbeam": StartBeam(s); break;
                case "blink": Blink(s.Def); break;
                case "volley": StartVolley(s); break;
                case "corona": Corona(s.Def); break;
                case "kindle": Kindle(); break;
                case "well": Well(); break;
                case "frost": Frost(s.Def); break;
                case "storm": Storm(s.Def); break;
                case "rise": Rise(s.Def); break;
                case "bubble": Bubble(); break;
            }
        }
        System.Collections.IEnumerator After(float seconds, System.Action act)
        {
            yield return new WaitForSeconds(seconds);
            if (hero && !hero.Dead) act();
        }
        /// <summary>Where a power lands: the aim point, at most this far away.</summary>
        Vector3 Spot(float range)
        {
            Vector3 from = hero.Center, d = hero.Guns.AimPoint-from;
            Vector3 at = d.magnitude > range ? from+d.normalized*range : hero.Guns.AimPoint;
            return at;
        }

        // ---- grenade, slow time, ultimate button
        void Extras(float dt)
        {
            grenadeWait -= dt;
            if (Controls.Down("ultimate") && ult < 0 && !hero.Busy) TryUltimate();
            if (Controls.Down("grenade") && grenadeWait <= 0 && !hero.Busy) Grenade();
            if (Controls.Down("slow"))
            {
                if (slow > 0) EndSlow();
                else if (hero.Armored && hero.Energy > 25 && Rules.Now.SlowTime)
                {
                    slow = 5;
                    Game.TimeWarp = .32f;
                    Sfx.Ui("time_slow_in");
                }
            }
            if (slow <= 0) return;
            slow -= Time.unscaledDeltaTime;
            hero.Energy -= 9*Time.unscaledDeltaTime;
            if (slow <= 0 || hero.Energy <= 0) EndSlow();
        }
        void TryUltimate()
        {
            if (!Rules.Now.Ultimate) Refuse("No ultimate in this mode");
            else if (!hero.Armored) Refuse("Suit up to use this ability");
            else if (hero.Ult < 1) Refuse(Loc.F("Ultimate at {0}%", (int)(hero.Ult*100)));
            else Ultimate();
        }
        void EndSlow()
        {
            slow = 0;
            Game.TimeWarp = 1;
            Sfx.Ui("time_slow_out");
        }
        void OnDisable()
        {
            if (slow <= 0) return;
            slow = 0;
            Game.TimeWarp = 1;
        }
        void Grenade()
        {
            grenadeWait = 2.6f;
            hero.Rig.Do("throw", 1.35f, true);
            Vector3 f = hero.Rig.HandR.position+hero.transform.forward*.4f+Vector3.up*.4f;
            var b = Bolt.Shoot(f, Cam.Forward*24+Vector3.up*5+hero.Velocity*.5f, 125*hero.Power, true, Fx.Amber, Fx.Coral, .16f, "weapons/grenade");
            b.Gravity = 18;
            b.Life = 1.9f;
            b.Blast = 5.2f;
            b.Bouncy(3);
            b.OnHit = hero.Guns.Hit;
            Sfx.Play("swing", f, .6f);
        }

        // ---- ultimate: rise, gather a small sun, let it go
        void Ultimate() { ult = 0; ultFired = false; hero.Ult = 0; hero.Invulnerable = 5; if (!hero.Flying) hero.TakeOff(); hero.Rig.Do("ultimate_charge"); Sfx.Play("ultimate_charge", hero.Center, 1, 1, 30); Sfx.Duck(3); Game.Slow(.55f, 1.4f); ultOrb = Fx.Surface(transform, Fx.Sphere, 6, Fx.White*2, Fx.Amber*1.6f, new Vector4(.15f, 0, 0, 0), .05f); Hud.Banner("DAYBREAK", ""); }
        void Ult(float dt)
        {
            ult += dt; hero.Velocity = Vector3.up*Mathf.Lerp(9, 0, ult/1.6f); Vector3 c = hero.Center+Vector3.up*2.6f; if (!ultFired) { float k = Mathf.Clamp01(ult/2.1f); ultOrb.transform.position = c; ultOrb.transform.localScale = Vector3.one*(.2f+k*1.9f)*(1+.05f*Mathf.Sin(Time.time*50)); Vector3 r = Random.onUnitSphere*Kit.R(4, 9); Fx.Emit(Puff.Glow, c+r, -r, 0, 2, 9, .5f, .7f, Kit.Pick(Fx.Amber, Fx.White, Fx.Teal)); if (Kit.Chance(dt*18)) Fx.Beam(c, c+r*.6f, .4f, .14f, Fx.White, Fx.Amber, true); Fx.Light(c, Fx.Amber, 20+k*50, 40, .08f); Cam.Quake(c, dt*1.2f*k, 40); }
            if (!ultFired && ult > 2.1f)
            {
                ultFired = true; hero.Rig.Do("ultimate_release"); Destroy(ultOrb.gameObject); Look.Exposure = 2.2f; Sfx.Play("ultimate_blast", c, 1, 1, 80); Game.HitStop(.12f); Fx.Shell(c, 2, 46, 1.1f, Fx.White*2, Fx.Amber); Fx.Shell(c, 1, 34, .8f, Fx.Amber, Fx.Coral); Fx.Warp(c, 70, .9f, .16f); Fx.Light(c, Fx.Amber, 240, 120, 1.2f); for (int i = 0; i < 3; i++) Fx.Ring(c, Quaternion.Euler(i*60, i*35, 0)*Vector3.up, 2, 42, 1.1f, Fx.White, i == 1 ? Fx.Teal : Fx.Amber, .08f); if (Kit.Ground(c, out var g, 0, 60)) { Fx.Ring(g.point, g.normal, 1, 45, 1.2f, Fx.White, Fx.Amber, .12f); Fx.Emit(Puff.Dust, g.point, Vector3.up, .9f, 60, 22, 4, 2.4f, new Color(.85f, .78f, .66f, .7f), 6); } Fx.Emit(Puff.Spark, c, Vector3.up, 1, 160, 40, .14f, 1.6f, Fx.Amber); Cam.Quake(c, 1, 120);
                Combat.Around(c, 60, 1, list); StartCoroutine(Rays(list.ToArray(), c)); Combat.Blast(c, 44, 900*hero.Power, true, Element.Energy, 26, 400, hero.Guns.Hit); Game.Report("ultimate");
            }
            if (ult > 3.4f) ult = -1;
        }
        System.Collections.IEnumerator Rays(ITarget[] t, Vector3 c) { for (int i = 0; i < 16; i++) { var tg = t.Length > 0 ? t[i%t.Length] : null; Vector3 p = tg != null && tg.Alive ? tg.Center+Random.insideUnitSphere*2 : c+Kit.Flat(Random.onUnitSphere)*20+Vector3.down*10; Fx.Beam(c, p, 1.1f, .3f, Fx.White*2, Fx.Amber); Fx.Explode(p, 3.4f, Boom.Gold, i%3 == 0); Combat.Blast(p, 4, 90*hero.Power, true, Element.Energy, 8, 40, hero.Guns.Hit); yield return new WaitForSeconds(.06f); } }
    }
}
