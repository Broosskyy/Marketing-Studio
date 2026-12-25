using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>What the string of beads does to others: cracks like a whip, throws beads that come back, winds itself around somebody, and tears for the ultimate.</summary>
    public sealed partial class BeadsGuise
    {
        public override bool Climbs => true; public override float ClimbSpeed => 5.6f;
        protected override float Hunter => .35f;
        public override float Pace => Now == null ? Guarding ? .45f : Chase : Now == Def.Ultimate ? .85f : Now == Def.Far || Now.Id == "scatter" || Now.Id == "sort" ? .8f : binding != null ? 0 : .32f;
        string said; int saidLead = -1; public override string Line { get { if (saidLead != lead) { saidLead = lead; said = Loc.T(Def.Name)+"  ·  "+Loc.T(names[lead]); } return said; } }

        /// <summary>A bead away from the cord.</summary>
        struct Off { public bool On, Back; public Vector3 P, V; public ITarget Aim, Last; public float T, Wait; public int Hits, Most; public BeingAct Act; }
        readonly Off[] off = new Off[N]; readonly TrailRenderer[] tails = new TrailRenderer[N]; bool moving;
        static readonly int[] casts = { 6, 5, 8, 9, 2, 12, 1 };           // after the leading one: marble, rope, felt, celadon, painted, wood, bone
        bool whipping; ITarget binding; int beat; float reachTo = 1, ramRest; readonly List<ITarget> near = new List<ITarget>();

        int Spare() { if (!off[Lead].On) return Lead; foreach (int b in casts) if (!off[b].On) return b; return -1; }
        protected override bool CanCast => Spare() >= 0;
        protected override bool Able(BeingAct a) { if (a.Id != "coil") return true; float gap = Turn(a.Reach); Facing = null; return gap >= 0 && gap < a.Reach; }

        protected override void Start(BeingAct a)
        {
            switch (a.Id)
            {
                case "crack_r": case "crack_l": case "crack_down":
                    float gap = Turn(a.Reach+2.5f); whipping = true; reachTo = Prey != null ? Mathf.Clamp((gap+Prey.Radius+.35f)/all, .62f, 1) : .95f;
                    if (gap > a.Reach-.8f && H.Grounded) H.Velocity = Ahead*Mathf.Min((gap-a.Reach+1.6f)*5, 13); else if (H.Grounded) H.Velocity *= .5f;
                    Sfx.Play("bead_whip", H.Center, .8f, a.Heavy ? .8f : Kit.R(.95f, 1.08f), 5); break;
                case "cast_bead": Facing = Cam.Yaw; break;
                case "sort":
                    lead = (lead+1)%leads.Length; Order(); Sfx.Play("bead_sort", H.Center, .8f, .9f+lead*.08f, 5); Fx.Flare(P[1], 1.5f, .3f, Light, Fx.White); Fx.Emit(Puff.Glow, P[1], Vector3.up, 1, 10, 2, .14f, .5f, Light); break;
                case "scatter": Turn(18); Sfx.Play("bead_whip", H.Center, .8f, 1.25f, 5); break;
                case "coil": Turn(a.Reach); binding = Prey; beat = 0; (binding as Foe)?.Bind(.7f); Sfx.Play("bead_whip", H.Center, .9f, .7f, 5); break;
                case "unstrung":
                    beat = 0; H.Invulnerable = Mathf.Max(H.Invulnerable, .8f); loose = true; cordOn = 0; Sfx.Play("bead_snap", H.Center, 1, .8f, 12); Sfx.Play("bead_spill", H.Center, 1, 1.1f, 12); Fx.Ring(Pos, Vector3.up, .5f, 8, .6f, Light, Fx.White, .16f); Fx.Warp(H.Center, 6, .5f, .08f); Cam.Quake(H.Center, .4f, 20); Game.Slow(.45f, .35f);
                    for (int i = 0; i < N; i++) { int b = at[i]; off[b] = new Off { On = true, P = P[i], V = (P[i]-H.Center).normalized*7+Vector3.up*6+Random.insideUnitSphere*4, Act = null, Most = 99 }; }
                    break;
            }
        }
        protected override void During(BeingAct a, float dt)
        {
            if (whipping && T > a.Hit+(a.Length-a.Hit)*.5f) whipping = false;
            if (a.Id == "coil")
            {
                if (binding == null || !binding.Alive) { Break(); return; }
                Vector3 d = Kit.Flat(binding.Center-H.Center); float want = binding.Radius+.75f, m = d.magnitude; H.Velocity = d.normalized*Mathf.Clamp((m-want)*9, -4, 26)+Vector3.up*Mathf.Clamp((binding.Center.y-H.Center.y)*(H.Grounded && binding.Center.y < H.Center.y+1.4f ? 0 : 5), -8, 12); Facing = Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg;
                if (T < a.Hit || beat >= a.Beats || T < a.Hit+beat*a.Every) return; if (m > want+2.4f && beat == 0 && T < a.Hit+.35f) return; beat++; (binding as Foe)?.Bind(.45f);
                if (Hurt(binding, a.Damage*Force, a, d.normalized, Kind, false, 0)) Extra(binding, .4f); Sfx.Play("bead_squeeze", binding.Center, .7f, .85f+beat*.07f, 5); squeeze = 1;
            }
            else if (a == Def.Ultimate) Storm(a, dt);
        }
        float squeeze;
        protected override void Strike(BeingAct a)
        {
            switch (a.Id)
            {
                case "crack_r": case "crack_l": case "crack_down":
                    int n = Arc(a, H.Center, Ahead, Kind, Force, .35f); Vector3 end = H.Center+Ahead*all*reachTo; foreach (var t in Hits) Extra(t, a.Heavy ? 1 : .6f);
                    Sfx.Play("bead_crack", end, a.Heavy ? 1 : .75f, a.Heavy ? .8f : Kit.R(.95f, 1.1f), 9); Fx.Flare(end, a.Heavy ? 2.4f : 1.3f, .1f, Fx.White, Light); Foe.MakeNoise(end, 24);
                    if (a.Heavy)
                    {
                        if (Kit.Ground(end, out var g, 1.5f, 3)) { Fx.Ring(g.point, g.normal, .3f, 3.4f, .4f, Light, Fx.White, .2f); Fx.Emit(Puff.Dust, g.point, Vector3.up, .8f, 14, 5, .8f, 1, new Color(.8f, .75f, .67f, .6f), .6f); Fx.Emit(Puff.Chip, g.point, Vector3.up, .6f, 9, 6, .08f, 1.2f, Color.white); if (Lead == Glass) Fx.Crystals(g.point, g.normal, 1.3f, 7, 1.6f); else if (Lead == Amber) Fx.Shock(g.point+Vector3.up*.3f, 2, .35f, Light); }
                        Cam.Punch(1.4f); Cam.Quake(end, .22f, 18);
                    }
                    else if (n > 0) Cam.Punch(.5f);
                    break;
                case "cast_bead": Cast(a, H.Guns.AimPoint, H.Guns.Target, 0); break;
                case "scatter":
                    Combat.Around(H.Center+Ahead*7, 20, 1, near); near.RemoveAll(t => Physics.Linecast(H.Center, t.Center, L.Sight, QueryTriggerInteraction.Ignore));
                    for (int i = 0; i < 5; i++) { var t = near.Count > 0 ? near[i%near.Count] : null; Cast(a, t?.Center ?? H.Center+Quaternion.Euler(0, (i-2)*13, 0)*Ahead*14, t, i*.055f, i); } Cam.Punch(.8f); break;
            }
        }
        protected override void Finish(BeingAct a, bool broken)
        {
            whipping = false;
            if (a.Id == "coil" && binding != null)
            {
                var b = binding; binding = null; if (b.Alive && (!broken || beat >= a.Beats)) { Vector3 way = Kit.Flat(b.Center-H.Center).normalized; if (Hurt(b, a.Last*Force, a, way, Kind)) Extra(b, 1); (b as Foe)?.Pull(way*7+Vector3.up*5); Sfx.Play("bead_crack", b.Center, 1, .7f, 10); Fx.Ring(b.Center, Vector3.up, .4f, 3, .4f, Light, Fx.White, .16f); Fx.Emit(Puff.Chip, b.Center, Vector3.up, 1, 12, 6, .08f, 1, Color.white); Cam.Punch(1.2f); Game.HitStop(.05f); H.Velocity = -way*5; }
            }
            if (a == Def.Ultimate) { loose = false; cordOn = N; for (int i = 0; i < N; i++) if (off[i].On) { off[i].Back = true; off[i].T = 0; } }
        }

        /// <summary>What the leading bead adds to the strength of a blow, and to whoever was hit.</summary>
        float Force => Lead == Iron ? 1.12f : Lead == Moss ? .88f : Lead == Glass ? .92f : .94f;
        void Extra(ITarget t, float k)
        {
            switch (Lead)
            {
                case Glass: (t as Foe)?.Chill(.30f*k); Fx.Emit(Puff.Chip, t.Center, Vector3.up, 1, 4, 4, .05f, .6f, Color.white); break;
                case Iron: (t as Foe)?.Pull(Vector3.zero); Fx.Emit(Puff.Spark, t.Center, Vector3.up, 1, 8, 8, .05f, .35f, Fx.Amber); break;
                case Moss: H.Heal(4.5f*k); Fx.Emit(Puff.Glow, H.Center, Vector3.up, .7f, 3, 1.4f, .13f, .7f, Fx.Lime, .5f); break;
                case Amber:
                    int n = 0; foreach (var o in Combat.Targets.ToArray()) { if (n >= 2 || o == t || o.Side != 1 || !o.Alive || (o.Center-t.Center).sqrMagnitude > 36) continue; n++; Fx.Lightning(t.Center, o.Center, .10f, Fx.White, Fx.Amber, .18f, 1); o.Take(new Hit { Damage = 15*k*H.Power, Stagger = 14, Point = o.Center, Dir = (o.Center-t.Center).normalized, Kind = Element.Shock, FromHero = true, Via = Source.Power }); }
                    break;
            }
        }

        // ---- the whip
        void Whip()
        {
            var a = Now; if (a == null) { whipping = false; return; }
            bool down = a.Heavy; float s = a.Id == "crack_l" ? -1 : 1, yaw = (Facing ?? H.transform.eulerAngles.y), lag = down ? .032f : .030f, t0 = down ? .0f : .01f, len = down ? .27f : .21f; Vector3 c = Pos, f = Quaternion.Euler(0, yaw, 0)*Vector3.forward, r = Quaternion.Euler(0, yaw, 0)*Vector3.right; float back = Mathf.Clamp01((T-a.Hit-.05f)/.25f);
            for (int i = 0; i < N; i++)
            {
                float b = all-arc[i]-Size[0], u = Mathf.Clamp01((T-t0-b*lag)/len), e = down ? u*u : u*u*(3-2*u), way = b*Mathf.Lerp(reachTo, reachTo*.6f, back), rad = Size[at[i]];
                if (down) { float q = Mathf.Lerp(158, -3, e)*Mathf.Deg2Rad; G[i] = c+Vector3.up*(rad+.35f*Mathf.Clamp01(b))+(f*Mathf.Cos(q)+Vector3.up*Mathf.Sin(q))*way; }
                else { float q = s*Mathf.Lerp(128, -96, e)*Mathf.Deg2Rad; G[i] = c+(f*Mathf.Cos(q)+r*Mathf.Sin(q))*way+Vector3.up*(rad+Mathf.Clamp01(b*.8f)*(.78f+.18f*Mathf.Sin(b*2.6f-T*9))); }
            }
        }
        /// <summary>Around somebody: from the feet up, tighter with every pull.</summary>
        void Bound()
        {
            squeeze = Mathf.MoveTowards(squeeze, 0, Time.deltaTime*5); Vector3 c = binding.Center; float rad = binding.Radius*(1.12f-.22f*squeeze)+.1f, foot = c.y-Mathf.Max(.5f, binding.Radius)*1.1f, turn0 = Clock*5; float high = Mathf.Max(1, binding.Radius*2.1f);
            for (int i = 0; i < N; i++) { float a = all-arc[i], turn = turn0+a/Mathf.Max(.5f, rad+.1f); G[i] = new Vector3(c.x+Mathf.Cos(turn)*(rad+Size[at[i]]), foot+a/all*high+Size[at[i]], c.z+Mathf.Sin(turn)*(rad+Size[at[i]])); }
        }

        // ---- beads in the air
        void Cast(BeingAct a, Vector3 to, ITarget aim, float wait, int kind = 0)
        {
            int b = Spare(); if (b < 0) return; int i = System.Array.IndexOf(at, b); Vector3 p = P[i]; Vector3 d = (to-p).normalized;
            off[b] = new Off { On = true, P = p, V = d*(a.Beats > 1 ? 24 : 46)+(a.Beats > 1 ? (Vector3.up*(5+kind%3*2)+H.transform.right*(kind-2)*5) : Vector3.zero), Aim = aim, Wait = wait, Most = a.Beats, Act = a }; if (wait <= 0) Sfx.Play("bead_throw", p, .8f, Kit.R(.95f, 1.08f), 6); V[0] += d*9; knock = 1;
        }
        void Free(float dt)
        {
            moving = false;
            for (int b = 0; b < N; b++)
            {
                float want = off[b].On ? 0 : 1; if (room[b] != want) { room[b] = Mathf.MoveTowards(room[b], want, dt*6); moving = true; } if (!off[b].On) continue; moving = true; ref var o = ref off[b];
                if (o.Wait > 0) { o.Wait -= dt; if (o.Wait <= 0) Sfx.Play("bead_throw", o.P, .7f, Kit.R(1, 1.2f), 6, .03f); int s = System.Array.IndexOf(at, b); o.P = P[s]; Put(b, o, dt); continue; }
                o.T += dt; Vector3 was = o.P; int seat = System.Array.IndexOf(at, b);
                if (o.Back)
                {
                    Vector3 d = P[seat]-o.P; float m = d.magnitude, sp = 18+o.T*46; if (m < sp*dt+.25f || o.T > 1.6f) { o.On = false; o.Aim = o.Last = null; V[seat] += d.normalized*7; if (tails[b]) tails[b].emitting = false; Sfx.Play("bead_catch", P[seat], .55f, Kit.R(.9f, 1.15f), 4, .03f); continue; }
                    o.V = Vector3.Lerp(o.V, d/m*sp, 1-Mathf.Exp(-(7+o.T*14)*dt)); o.P += o.V*dt;
                }
                else if (o.Act == null) Swirl(ref o, b, dt);
                else
                {
                    if (o.Aim != null && o.Aim.Alive) { Vector3 d = (o.Aim.Center-o.P).normalized; float sp = Mathf.Lerp(o.V.magnitude, 40, 1-Mathf.Exp(-4*dt)); o.V = Vector3.Slerp(o.V.normalized, d, 1-Mathf.Exp(-(o.Most > 1 ? 5+o.T*20 : 7)*dt))*sp; }
                    o.P += o.V*dt; Fly(ref o, was, b); if (o.T > (o.Most > 1 ? 1.4f : .8f)) { o.Back = true; o.T = 0; }
                }
                Put(b, o, dt);
            }
        }
        void Fly(ref Off o, Vector3 was, int b)
        {
            Vector3 d = o.P-was; float m = d.magnitude; if (m < 1e-4f) return; d /= m; ITarget best = null; float at_ = m;
            foreach (var t in Combat.Targets) { if (!t.Alive || t.Side == 0 || t == o.Last) continue; Vector3 c = t.Center-was; float s = Mathf.Clamp(Vector3.Dot(c, d), 0, m); if ((c-d*s).sqrMagnitude < (t.Radius+.32f)*(t.Radius+.32f) && s <= at_) { best = t; at_ = s; } }
            if (best != null)
            {
                o.P = was+d*at_; o.Last = best; bool hit = Hurt(best, o.Act.Damage*Force, o.Act, d, Kind); if (hit) Extra(best, .7f); Sfx.Play("bead_knock", o.P, .9f, Kit.R(.9f, 1.15f), 7, .03f); Fx.Flare(o.P, 1, .1f, Fx.White, Light);
                if (++o.Hits < o.Most) { ITarget next = null; float near_ = 121; foreach (var t in Combat.Targets) { if (!t.Alive || t.Side != 1 || t == best) continue; float q = (t.Center-o.P).sqrMagnitude; if (q < near_) { near_ = q; next = t; } } if (next == null) next = best.Alive ? best : null; if (next == best) o.Last = null; o.Aim = next; o.V = Vector3.Reflect(o.V, -d)*.35f+Vector3.up*9; if (next != null) { o.T = .1f; return; } }
                o.Back = true; o.T = 0; o.V = -d*8+Vector3.up*7; return;
            }
            if (Physics.SphereCast(was, .12f, d, out var w, m, L.Sight, QueryTriggerInteraction.Ignore)) { o.P = w.point+w.normal*.15f; o.V = Vector3.Reflect(o.V, w.normal)*.3f; o.Back = true; o.T = 0; Sfx.Play("bead_click", o.P, .8f, Kit.R(.8f, 1.1f), 5); Fx.Hit(w.point, w.normal, Fx.On(w), 1.2f); }
        }
        void Put(int b, in Off o, float dt)
        {
            if (o.V.sqrMagnitude > 1) R[b] = Quaternion.AngleAxis(o.V.magnitude*70*dt, Vector3.Cross(Vector3.up, o.V).normalized)*R[b]; bead[b].SetPositionAndRotation(o.P, R[b]); bead[b].localScale = Vector3.one*Size[b];
            if (!tails[b]) tails[b] = Fx.Trail(bead[b], .2f, Size[b]*1.7f, Light, Fx.White); if (!tails[b].emitting && o.Wait <= 0 && !Hidden) { tails[b].Clear(); tails[b].startColor = Light; tails[b].emitting = true; }
        }

        // ---- the ultimate
        void Swirl(ref Off o, int b, float dt)
        {
            Vector3 c = H.Center+Vector3.up*.6f, to; float speed; bool end = Now != Def.Ultimate || T > 3.05f+b*.035f; if (end) { o.Back = true; o.T = 0; cordOn = Mathf.Min(N, cordOn+1); Sfx.Play("bead_thread", o.P, .6f, .8f+cordOn*.05f, 6, .02f); return; }
            if (near.Count > 0 && T > .45f) { var t = near[(b+beat)%near.Count]; to = t.Alive ? t.Center+Vector3.up*Mathf.Sin(T*7+b)*.4f : c; speed = 34; } else { float a = T*5+b*.483f, r = 3+b%4*1.3f; to = c+new Vector3(Mathf.Cos(a)*r, Mathf.Sin(T*3+b)*1.6f+.5f, Mathf.Sin(a)*r); speed = 24; }
            Vector3 d = to-o.P; o.V += d.normalized*speed*5.5f*dt; o.V = Vector3.ClampMagnitude(o.V*Mathf.Exp(-1.7f*dt), speed*1.15f); o.P += o.V*dt; if (floorAt < o.P.y-30) floorAt = Pos.y; if (o.P.y < Pos.y+Size[b]-1.5f) { o.V.y = Mathf.Abs(o.V.y); }
        }
        float floorAt;
        void Storm(BeingAct a, float dt)
        {
            if (T >= a.Hit && beat < a.Beats && T >= a.Hit+beat*a.Every)
            {
                beat++; Combat.Around(H.Center, a.Reach, 1, near); int n = 0; foreach (var t in near.ToArray()) { if (n++ >= 9) break; if (!Hurt(t, a.Damage*Force, a, (t.Center-H.Center).normalized, Kind, beat%4 == 0, .35f)) continue; if (beat%3 == n%3) Extra(t, .5f); if (n < 4) { Fx.Flare(t.Center+Random.insideUnitSphere*t.Radius, 1.2f, .09f, Fx.White, Light); Sfx.Play("bead_knock", t.Center, .7f, Kit.R(.8f, 1.25f), 8, .04f); } }
                Cam.Quake(H.Center, .10f, 18);
            }
            if (T >= a.Length-.12f && beat < 100)
            {
                beat = 100; cordOn = N; Combat.Around(H.Center, 7.5f, 1, near); foreach (var t in near.ToArray()) if (Hurt(t, a.Last*Force, a, (t.Center-H.Center).normalized, Kind, true, 2.2f)) Extra(t, 1);
                Sfx.Play("bead_crack", H.Center, 1, .6f, 14); Sfx.Play("bead_rise", H.Center, 1, .8f, 12); Fx.Ring(Pos, Vector3.up, .6f, 9, .6f, Light, Fx.White, .22f); Fx.Wave(H.Center, 5, .5f, Light, Fx.White); Fx.Warp(H.Center, 9, .5f, .1f); Cam.Quake(H.Center, .5f, 30); Game.HitStop(.07f);
            }
        }

        // ---- the wheel runs into somebody
        void Ram(float dt)
        {
            if ((ramRest -= dt) > 0) return; foreach (var t in Combat.Targets) { if (!t.Alive || t.Side == 0) continue; Vector3 d = Kit.Flat(t.Center-H.Center); if (d.magnitude > t.Radius+1.15f || Vector3.Dot(d.normalized, Forward_) < .35f || Mathf.Abs(t.Center.y-H.Center.y) > 1.8f+t.Radius) continue; ramRest = .4f; if (Hurt(t, 38*Force, ram, Forward_, Kind)) { Extra(t, .6f); (t as Foe)?.Pull(Forward_*5+Vector3.up*4); Sfx.Play("bead_knock", t.Center, 1, .75f, 8); Cam.Punch(.9f); } return; }
        }
        static readonly BeingAct ram = new BeingAct { Id = "ram", Stagger = 62, Push = 11, Heavy = true };

        public override void Moved(string what, float how = 0)
        {
            var dust = new Color(.8f, .75f, .67f, .45f);
            switch (what)
            {
                case "jump": Sfx.Play("bead_whip", Pos, .6f, 1.15f, 4); Fx.Emit(Puff.Dust, Pos, Vector3.up, .8f, 6, 2.4f, .4f, .6f, dust); for (int i = 0; i < N; i++) V[i] += Vector3.up*(6-i*.4f); break;
                case "again": Sfx.Play("bead_whip", Pos, .7f, 1.35f, 4); Fx.Ring(Pos+Vector3.up*.3f, Vector3.up, .3f, 1.5f, .3f, Light, Fx.White, .1f); wheel = 1; break;
                case "dash": Sfx.Play("bead_whip", Pos, .8f, .85f, 5); Fx.Emit(Puff.Dust, Pos, -Forward_+Vector3.up*.4f, .5f, 8, 4, .5f, .6f, dust); wheel = .8f; break;
                case "land": Sfx.Play("bead_land", Pos, Mathf.Clamp(how/16, .3f, 1), Mathf.Lerp(1.15f, .85f, how/25), 5); for (int i = 0; i < N; i++) V[i] += Random.insideUnitSphere*Mathf.Min(4, how*.25f); if (how > 13) Fx.Ring(Pos, Vector3.up, .3f, 2.4f, .35f, dust, Light, .1f); break;
                case "slam": Sfx.Play("bead_whip", H.Center, 1, .7f, 6); break;
                case "guard": Sfx.Play("bead_gather", H.Center, .7f, 1, 4); break;
                case "climb": Sfx.Play("bead_gather", H.Center, .7f, 1.15f, 4); break;
            }
        }
    }
}
