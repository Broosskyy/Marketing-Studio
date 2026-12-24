using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// The one place where a blow becomes something to see, hear and feel. Everything that takes damage calls Land once, after its own rules
    /// (plates, shields, weak spots) have been applied; the hero calls Suffer. The strength class comes from Core/Combat/Impacts.cs, and pause, camera,
    /// vibration, particles, sounds, number and hit marker follow from it. Weapon code only adds its own sound (the blade, the shot).
    ///
    /// For other areas:
    ///   Impact.Land(target, hit, dealt, max, weight, kill)   a blow reached a body
    ///   Impact.Net(point, dir, blow, surface)                the same for bodies whose health lives on a server
    ///   Impact.Shot(weapon, from, kick)                      camera and controller of a shot, by weapon class
    ///   Impact.Last, Impact.On                               what the newest blow was and whom it met, for the hit marker
    /// </summary>
    public static class Impact
    {
        /// <summary>The newest blow and the target it met.</summary>
        public static Blow Last { get; private set; }
        public static ITarget On { get; private set; }
        /// <summary>Pause the newest blow asked for. Kept for the tests, where time itself does not stop.</summary>
        public static float Held { get; private set; }
        /// <summary>Number of blows per class since the start, for the tests.</summary>
        public static readonly int[] Count = new int[11];
        /// <summary>Told about every blow against the hero: attack or null, how it ended, what it took.</summary>
        public static event System.Action<AttackDef, Blow, float> Suffered;
        /// <summary>Look of the bullets in use, set by the shot right before it lands.</summary>
        public static int Skin;

        static int frame = -1, sounds;
        static Vector3 at;
        static float ready;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() { Suffered = null; Last = 0; On = null; Held = 0; System.Array.Clear(Count, 0, Count.Length); Skin = 0; frame = -1; ready = 0; }

        /// <summary>Was the newest blow graded in this frame?</summary>
        public static bool Fresh => frame == Time.frameCount;
        /// <summary>Already drawn at this place in this frame? Weapon code that still draws its own sparks is then silent.</summary>
        public static bool Covers(Vector3 p) => frame == Time.frameCount && (at-p).sqrMagnitude < 1;

        static Source Via(in Hit h)
        {
            if (h.Via != Source.Unknown) return h.Via;
            if (h.Gun != null || h.Kind == Element.Kinetic) return Source.Gun;
            if (h.Kind == Element.Blade || h.Kind == Element.Impact) return Source.Melee;
            return h.Kind == Element.Blast ? Source.Blast : Source.Power;
        }

        /// <summary>A blow reached a body on the hostile side or a prop. Dealt is what was taken off, max the full health, weight the enemy's own number.</summary>
        public static Blow Land(ITarget on, in Hit h, float dealt, float max, float weight, bool kill)
        {
            var facts = new BlowFacts { Damage = dealt, Max = max, Stagger = h.Stagger/Mathf.Max(.5f, weight), Push = h.Push/Mathf.Max(.5f, weight), Kept = h.Kept <= 0 ? 1 : h.Kept, Crit = h.Crit, Heavy = h.Heavy, Kill = kill, Shielded = h.Shielded, Broken = h.Broken };
            var blow = Impacts.Grade(facts);
            Last = blow;
            On = on;
            Count[(int)blow]++;
            if (h.Damage >= 9000 || dealt >= 8000) return blow;     // cleaned up by the game, not beaten
            var d = Impacts.Of(blow);
            var via = Via(h);
            Vector3 p = h.Point == default ? on.Center : h.Point, n = h.Normal == default ? -h.Dir : h.Normal;
            if (n.sqrMagnitude < .01f) n = Vector3.up;
            if (h.FromHero && Settings.Numbers) Hud.Number(on, p, dealt, blow);
            Show(p, n, h.Dir, on.Surface, h.Kind, via, blow, d);
            Sound(p, on.Surface, h.Kind, via, blow, d);
            if (h.FromHero) Feel(p, via, blow, d);
            return blow;
        }
        /// <summary>Things that break: the feel of the blow without a number, because nobody fights a crate.</summary>
        public static void Prop(ITarget on, in Hit h)
        {
            if (!h.FromHero || h.Damage >= 9000) return;
            var via = Via(h);
            var blow = via == Source.Gun ? Blow.Light : h.Heavy || h.Damage > 60 ? Blow.Heavy : Blow.Medium;
            Feel(h.Point == default ? on.Center : h.Point, via, blow, Impacts.Of(blow));
        }
        /// <summary>A vehicle of the player is hit: metal and sparks, without number or hit marker.</summary>
        public static void Dent(ITarget on, in Hit h)
        {
            Vector3 p = h.Point == default ? on.Center : h.Point;
            Sfx.Play("impact_armour", p, .7f, h.Damage > 20 ? .85f : 1.05f, 7, .05f);
            Fx.Clank(p, h.Normal == default ? -h.Dir : h.Normal, h.Dir, h.Damage > 20 ? 1.4f : .9f);
        }
        /// <summary>For bodies whose health lives on a server: the picture, sound and feel without a pause.</summary>
        public static void Net(Vector3 p, Vector3 dir, Blow blow, int surface, bool mine) => At(p, dir, blow, Element.Kinetic, surface, mine, Source.Gun);
        /// <summary>
        /// A blow given only by place, direction, strength and element, for beings and abilities without a weapon and without a target of their own. Surface as in
        /// ITarget: 0 body, 1 pixel, 2 metal. Mine: the player caused it and shall feel it. The strength comes from Impacts.Grade.
        /// </summary>
        public static void At(Vector3 p, Vector3 dir, Blow blow, Element kind, int surface = 0, bool mine = false, Source via = Source.Power)
        {
            var d = Impacts.Of(blow);
            Last = blow;
            On = null;
            Count[(int)blow]++;
            Show(p, -dir, dir, surface, kind, via, blow, d);
            Sound(p, surface, kind, via, blow, d);
            if (mine) Feel(p, via, blow, d);
        }

        // ---- picture
        static void Show(Vector3 p, Vector3 n, Vector3 dir, int surface, Element kind, Source via, Blow blow, ImpactDef d)
        {
            frame = Time.frameCount;
            at = p;
            float far = Cam.View ? Vector3.Distance(Cam.Position, p) : 10, size = d.Size*(via == Source.Gun ? .75f : 1);
            switch (blow)
            {
                case Blow.Immune: Fx.Deflect(p, n, size); return;
                case Blow.Shield: Fx.Cells(p, n, size); return;
                case Blow.Armour: Fx.Clank(p, n, dir, size); return;
            }
            Fx.Strike(p, n, dir, surface, Skin, kind, size, d.Glow*Families.Near(far, size*.8f, Access.Calm), blow == Blow.Critical || blow == Blow.Kill);
            if (blow == Blow.Broken) Fx.Shards(p, n, 1.2f);
        }

        // ---- sound: material below, strength class on top, family of the element as colour
        static void Sound(Vector3 p, int surface, Element kind, Source via, Blow blow, ImpactDef d)
        {
            // A volley into a crowd would play the same three layers twenty times in one frame: the ear only needs the first few.
            if (frame != lastFrame) { lastFrame = frame; sounds = 0; }
            if (++sounds > 4) return;
            bool quiet = via == Source.Gun;
            if (blow != Blow.Immune && blow != Blow.Shield && blow != Blow.Armour)
                Sfx.Play(surface == 1 ? "hit_pixel" : surface == 2 ? "hit_metal" : "hit_flesh", p, (quiet ? .4f : .7f)*(blow == Blow.Light ? .8f : 1), blow >= Blow.Heavy && blow <= Blow.Kill ? .88f : 1, 6, .035f);
            if (d.Layer != null) Sfx.Play(d.Layer, p, d.Volume*(quiet ? .6f : 1), d.Pitch, 7, .05f);
            if (blow != Blow.Immune && kind != Element.Kinetic && kind != Element.Impact && kind != Element.Blast && kind != Element.Blade) Sfx.Play("fam_"+Families.Of(Families.Of(kind).Family).Sound, p, .4f, 1, 6, .08f);
        }
        static int lastFrame;

        // ---- body of the player
        static void Feel(Vector3 p, Source via, Blow blow, ImpactDef d)
        {
            var h = Game.Hero;
            if (!h) return;
            float far = Vector3.Distance(h.Center, p), stop = Impacts.Stop(blow, via, far, NetPlay.Active), now = Time.unscaledTime;
            // Two pauses in a row feel like a stutter, unless the second one is the stronger.
            if (stop > 0 && (now > ready || stop > Held+.02f))
            {
                Held = stop;
                ready = now+stop+.1f;
                Game.HitStop(stop);
            }
            float share = via == Source.Gun ? blow >= Blow.Critical && blow <= Blow.Kill ? .35f : 0 : 1;
            if (share <= 0) return;
            if (d.Shake > 0) Cam.Quake(p, d.Shake*share, 14);
            if (via == Source.Melee && far < 6 && d.Punch > 0) Cam.Punch(d.Punch);
            if (far < 9) Controls.Rumble(d.Low*share, d.High*share, d.Buzz);
        }

        /// <summary>Camera and controller of one shot, by the class of the weapon. The pose belongs to the arms.</summary>
        public static void Shot(WeaponDef w, Vector3 from, float kick)
        {
            var r = Gunplay.Feel(w);
            Cam.Quake(from, r.Shake*(.6f+.4f*kick), 10);
            Controls.Rumble(r.Low, r.High, r.Buzz);
        }

        // ---- the hero is hit
        /// <summary>
        /// Answer to a blow against the hero. Parry, block, shield, armour and flesh each have their own picture and sound, so that the
        /// player knows without looking at the bars what just happened.
        /// </summary>
        public static void Suffer(Hero h, in Hit hit, Blow blow, float shield, float health)
        {
            Suffered?.Invoke(hit.Attack, blow, shield+health);
            var d = Impacts.Of(blow);
            Last = blow;
            On = h;
            Count[(int)blow]++;
            Vector3 c = h.Center, back = -hit.Dir.normalized, p = c+back*.5f, front = h.transform.forward;
            switch (blow)
            {
                case Blow.Parried:
                    p = c+front*.85f+Vector3.up*.15f;
                    Sfx.Play("parry", c);
                    Fx.Parry(p, front);
                    if (!NetPlay.Active) Game.HitStop(d.Stop);
                    Cam.Punch(-d.Punch);
                    Controls.Rumble(d.Low, d.High, d.Buzz);
                    return;
                case Blow.Blocked:
                    Sfx.Play("block", c, d.Volume*Mathf.Lerp(.7f, 1, hit.Damage/40), Mathf.Lerp(1.08f, .88f, hit.Damage/50));
                    Fx.Guard(c+front*.55f, front, Mathf.Lerp(.85f, 1.25f, hit.Damage/45), hit.Attack != null && !hit.Attack.Parry);
                    Fx.Emit(Puff.Spark, c+front*.6f, front, .5f, 6+(int)Mathf.Min(8, hit.Damage*.3f), 8, .05f, .3f, Fx.Amber);
                    Fx.Emit(Puff.Dust, h.transform.position, -front, .5f, 3, 2, .3f, .5f, new Color(.8f, .75f, .67f, .4f));
                    Cam.Quake(c, .06f+hit.Damage*.004f, 20);
                    return;
                case Blow.Broken:
                    Sfx.Play("guard_break", c);
                    Fx.Shards(c+front*.6f, front, .8f);
                    Fx.Split(c+front*.55f, 1);
                    Cam.Quake(c, d.Shake, 20);
                    Controls.Rumble(d.Low, d.High, d.Buzz);
                    return;
            }
            if (shield > 0)
            {
                Sfx.Play("hit_shield", c, .6f, 1, 5, .08f);
                Fx.Cells(p, back, Mathf.Lerp(.8f, 1.5f, shield/40));
            }
            if (health > 0)
            {
                // Armour rings, cloth and skin do not.
                Sfx.Play(h.Armored ? "hurt_suit" : "hurt_body", c, Mathf.Lerp(.5f, 1, health/35), 1, 5, .08f);
                Fx.Emit(h.Armored ? Puff.Spark : Puff.Dust, p, back, .5f, h.Armored ? 8 : 3, h.Armored ? 6 : 1.6f, h.Armored ? .045f : .25f, .4f, h.Armored ? Fx.Coral : new Color(.8f, .6f, .5f, .5f));
            }
        }
        /// <summary>The hero goes down: a dull end without an explosion. Light and colour leave, they do not burst.</summary>
        public static void Down(Hero h)
        {
            Sfx.Play("downed", h.Center, 1, 1, 9);
            Fx.Emit(Puff.Dust, h.transform.position, Vector3.up, .9f, 9, 2.2f, .5f, .9f, new Color(.8f, .75f, .67f, .5f), .5f);
            if (h.Armored) Fx.Emit(Puff.Spark, h.Center, Vector3.up, .9f, 10, 3, .04f, .7f, Fx.Teal, .3f);
            Controls.Rumble(.8f, .2f, .35f);
        }
        /// <summary>Back on the feet: light gathers from outside to the body, the opposite of every hit.</summary>
        public static void Back(Hero h)
        {
            Sfx.Play("revive", h.Center, .9f, 1, 9);
            Fx.Shell(h.Center, 1.9f, .45f, .6f, Fx.Teal*.28f, Fx.Amber*.22f);
            Fx.Ring(h.transform.position+Vector3.up*.1f, Vector3.up, 2.6f, .4f, .6f, Fx.White, Fx.Teal, .08f);
            Fx.Accent(Family.Heal, h.Center, Vector3.up, Vector3.up, .8f);
        }
    }
}
