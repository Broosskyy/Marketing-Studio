using System.Collections.Generic;
using UnityEngine;
using V3 = Nexus.Net.V3;

namespace Nexus
{
    /// <summary>
    /// One body for every kind of being: a capsule whose size, speeds, steps and mass come from its BodyPlan, whose abilities come from the Being and whose look is a
    /// Figure. Player, opponent and bystander only differ in who fills Want and calls Cast. Nothing in here asks what kind of being it is, only what it Can.
    /// </summary>
    [DefaultExecutionOrder(-10)]
    public sealed class PilotBody : MonoBehaviour, IActor, ITarget
    {
        public PilotField Field { get; private set; }
        public Being Being { get; private set; }
        public BodyPlan Plan { get; private set; }
        public Figure Figure { get; private set; }
        public Caster Caster { get; private set; }
        public CharacterController C { get; private set; }

        // ---- wishes
        public Vector3 Want; public bool Run, Jump, Hold; public Vector3 Aim; public PilotBody Foe; public bool Calm;
        public float Yaw;

        // ---- state
        public Vector3 V; public float Health, Max = 400, Shield, Energy = 100; public bool Grounded { get; private set; } public bool Climbing { get; private set; } public bool Low { get; private set; }
        public PilotBody On { get; private set; }
        public float Weight { get; private set; } = 1; float weightT, shieldT; readonly float[] ail = new float[4], ailPower = new float[4];
        public float Held => ail[(int)Ailment.Hold]; public bool Bound => Held > 0 && ailPower[(int)Ailment.Hold] >= Ailments.Full; public float Slowed => ail[(int)Ailment.Slow]; public float Open => ail[(int)Ailment.Open] > 0 ? ailPower[(int)Ailment.Open] : 0; public float Armour => 0;
        public float LastHit = -99; float air, squash; Transform ride; Vector3 rideAt; Quaternion rideWas; Vector3 wall, wallN = Vector3.back; float wallT = -9; bool wantsUp;
        /// <summary>Numbers for the measurements: fastest speed, highest climb, times the ground was lost while riding.</summary>
        public float Fastest; public int Slips, Anchored;

        public void Begin(PilotField f, Being b, int key, int side, float yaw)
        {
            Field = f; Being = b; Plan = b.Plan; Key = key; Side = side; Yaw = yaw; Health = Max; gameObject.layer = L.Foe; transform.rotation = Quaternion.Euler(0, yaw, 0);
            C = gameObject.AddComponent<CharacterController>(); Fit(1);
            Caster = new Caster(this, f.Board); Figure = Figure.For(this); Figure.Build(); Combat.Targets.Add(this); Aim = Centre_+transform.forward*10;
        }
        void OnDestroy() { Combat.Targets.Remove(this); Figure?.Drop(); }
        /// <summary>The capsule for a share of the full height. Skin and step follow the size, a fixed value of either is what stops small and large bodies in Unity.</summary>
        void Fit(float share)
        {
            float h = Plan.Height*share, r = Mathf.Min(Plan.Radius, h*.5f); C.radius = r; C.height = h; C.center = Vector3.up*(h*.5f+Mathf.Max(.002f, r*.06f)); C.skinWidth = Mathf.Max(.003f, r*.06f); C.minMoveDistance = 0; C.stepOffset = Mathf.Min(Sizes.Step(Plan.Height), h*.9f); C.slopeLimit = Sizes.Slope(Plan.Height); squash = share;
        }

        // ---- for the rules
        public int Key { get; private set; } public int Side { get; private set; } public bool Alive => this && Health > 0;
        public float Height => Plan.Height; public float Radius => Plan.Radius; public float Mass => Plan.Mass; public Stuff Stuff => Being.Is.Stuff; public Can Can => Being.Is.Can; public float Power => 1;
        Vector3 Centre_ => transform.position+Vector3.up*Plan.Height*.5f; public Vector3 Center => Centre_; public int Surface => 2;
        V3 IActor.Feet => PilotField.N(transform.position); V3 IActor.Centre => PilotField.N(Centre_); V3 IActor.View => PilotField.N((Aim-Centre_).normalized);
        bool IActor.Grounded => Grounded; public IReadOnlyList<BodySocket> Sockets => Nexus.Sockets.Of(Plan);
        public float Pool(string id) => Energy;
        public void Pay(string id, float amount) => Energy = Mathf.Clamp(Energy-amount, 0, 100);
        public float Hurt(in Harm h)
        {
            float a = h.Amount; if (Shield > 0) { float s = Mathf.Min(Shield, a); Shield -= s; a -= s; }
            float before = Health; Health = Mathf.Max(0, Health-a); LastHit = Time.time; Vector3 way = PilotField.U(h.Way); if (way.sqrMagnitude < .01f) way = -transform.forward;
            Figure.Hit(PilotField.U(h.At), way.normalized, Mathf.Clamp(h.Amount/60, .15f, 2)); if (h.Amount > 60*Sizes.Time(Height)) Caster.Break();
            if (Health <= 0 && before > 0) { Figure.Fall(way); Caster.Drop(); C.enabled = false; }
            return before-Health;
        }
        public void Mend(float amount) => Health = Mathf.Min(Max, Health+amount);
        public void Guard(float amount, float seconds) { Shield = Mathf.Max(Shield, amount); shieldT = Mathf.Max(shieldT, seconds); }
        public void Shove(V3 change) { V += PilotField.U(change); if (change.Y > 1) { Grounded = false; Leave(); } }
        public void Weigh(float share, float seconds) { Weight = share; weightT = Mathf.Max(weightT, seconds); if (share < .5f && Grounded && !Heavy) V.y = Mathf.Max(V.y, .8f); }
        bool Heavy => Mass > 20000;
        public void Ail(Ailment a, float strength, float seconds) { int i = (int)a; ail[i] = Mathf.Max(ail[i], seconds); ailPower[i] = Mathf.Max(ailPower[i], strength); }
        public void Place(V3 feet) { C.enabled = false; transform.position = PilotField.U(feet)+Vector3.up*.02f; C.enabled = Alive; V = Vector3.zero; Leave(); }
        /// <summary>The old rules can hurt it too: weapons and blasts of the game know it as an ITarget.</summary>
        public bool Take(Hit h) { if (!Alive) return false; Hurt(new Harm { Amount = Damage.Of(h.Damage, 1, Toughness.Of(Stuff, h.Kind), h.Zone == HitZone.Head || h.Zone == HitZone.Weak ? 1.5f : 1, Armour, Open), Kind = h.Kind, At = PilotField.N(h.Point), Way = PilotField.N(h.Dir) }); return true; }

        public void Restore() { Health = Max; Energy = 100; Shield = 0; for (int i = 0; i < ail.Length; i++) ail[i] = ailPower[i] = 0; Weight = 1; weightT = 0; V = Vector3.zero; C.enabled = true; Figure.Rise(); }
        public void Put(Vector3 at, float yaw) { C.enabled = false; transform.position = at; Yaw = yaw; transform.rotation = Quaternion.Euler(0, yaw, 0); C.enabled = Alive; V = Vector3.zero; Leave(); Physics.SyncTransforms(); Figure.Snap(); }

        // ---- abilities
        public void AimAt(PilotBody b) { Foe = b; Aim = b.Aimable(Centre_); }
        /// <summary>The nearest point of the body that somebody of another size would aim at: a giant is hit where one looks and not at its navel.</summary>
        public Vector3 Aimable(Vector3 from) { float y = Mathf.Clamp(from.y, transform.position.y+Mathf.Min(Radius, Height*.5f), transform.position.y+Height*.85f); return new Vector3(transform.position.x, Mathf.Lerp(y, Centre_.y, Height < 4 ? 1 : 0), transform.position.z); }
        public CastAim Aiming(AbilityDef d, PilotBody foe)
        {
            Vector3 p = foe ? d.Aim == Targeting.Point ? foe.transform.position : foe.Aimable(Centre_) : Aim; if (!foe && d.Aim == Targeting.Point) p = PilotField.U(((ICastWorld)Field).Floor(PilotField.N(p)));
            return new CastAim { Point = PilotField.N(p), Way = PilotField.N((p-Centre_).normalized), Target = foe ? foe.Key : 0 };
        }
        public CastNo Cast(string id) { var d = Abilities.Get(id); if (d == null) return CastNo.NotAble; if (Bound) return CastNo.Busy; return Caster.Cast(d, Aiming(d, Foe && Foe.Alive ? Foe : null)); }

        // ---- motion
        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0) return; if (!Alive) { Figure.Tick(dt); return; }
            for (int i = 0; i < ail.Length; i++) if (ail[i] > 0 && (ail[i] -= dt) <= 0) ailPower[i] = 0;
            if (weightT > 0 && (weightT -= dt) <= 0) Weight = 1; if (shieldT > 0 && (shieldT -= dt) <= 0) Shield = 0; if (Caster.Now == null) Energy = Mathf.Min(100, Energy+14*dt);
            if (ail[(int)Ailment.Burn] > 0) Health = Mathf.Max(1, Health-ailPower[(int)Ailment.Burn]*dt);
            Riding(); Walk(dt); Figure.Tick(dt); Jump = false; Fastest = Mathf.Max(Fastest, Kit.Flat(V).magnitude);
        }
        /// <summary>Now everybody has moved, the carrier too. Without this a rider whose turn comes before the giant's is one picture behind: 15 centimetres at 60 pictures a second, a metre and a half in a long one.</summary>
        void LateUpdate() { if (Alive && Time.deltaTime > 0) Riding(); }
        /// <summary>Whoever stands on a giant moves with it. The place is kept in the space of the limb, so it also turns and swings along.</summary>
        void Riding()
        {
            if (!ride) return; Vector3 to = ride.TransformPoint(rideAt), d = to-transform.position; if (d.sqrMagnitude > 1e-8f && d.magnitude < Height*4+4)
            {
                // Carried, not walked: the limb is in its new place already, so a move with collisions would run into it.
                bool on = C.enabled; C.enabled = false; transform.position = to; C.enabled = on;
            }
            float turn = Mathf.DeltaAngle(rideWas.eulerAngles.y, ride.rotation.eulerAngles.y); if (Mathf.Abs(turn) < 40) Yaw += turn; rideWas = ride.rotation;
        }
        /// <summary>The body a collider belongs to, by the walker or by a limb. Null for the ground.</summary>
        public static PilotBody Of(Collider c) { var b = c.GetComponentInParent<PilotBody>(); if (b) return b; var l = c.GetComponentInParent<LimbOf>(); return l ? l.Of : null; }
        void Leave() { ride = null; On = null; }
        void Step(Transform t, PilotBody b) { if (ride != t) { ride = t; rideWas = t.rotation; } On = b; }

        void Walk(float dt)
        {
            var m = Plan.Move; bool free = Held <= 0; float slow = Slowed > 0 ? 1-ailPower[(int)Ailment.Slow] : 1; Vector3 wish = free && !Calm ? Vector3.ClampMagnitude(Kit.Flat(Want), 1) : Vector3.zero;
            float share = Caster.Moving; Vector3 goal = wish*(Run ? m.Sprint : m.Run)*slow*share; bool flies = (Can & Can.Fly) != 0;
            // How quickly a body follows its wish is part of its character: see Figure.Grip.
            float grip = Grounded || flies ? Figure.Grip : Figure.Grip*.35f; Vector3 flat = Kit.Flat(V); flat = Vector3.MoveTowards(flat, goal, (goal.sqrMagnitude > .01f ? grip : grip*1.2f)*Mathf.Max(2, m.Run)*dt); V.x = flat.x; V.z = flat.z;
            // Turning: towards the aim while casting, towards the way otherwise.
            Vector3 face = Caster.Now != null || Foe && Foe.Alive && !Run ? Kit.Flat(Aim-Centre_) : goal; if (face.sqrMagnitude > .01f && free) Yaw = Mathf.MoveTowardsAngle(Yaw, Mathf.Atan2(face.x, face.z)*Mathf.Rad2Deg, Figure.Turn*dt/Mathf.Max(.6f, Sizes.Time(Height))); transform.rotation = Quaternion.Euler(0, Yaw, 0);
            bool jump = Jump && free && !Calm;

            // Low places: whoever can squeeze becomes as flat as the gap when the way is open below.
            if ((Can & Can.Squeeze) != 0)
            {
                bool wantLow = false; if (wish.sqrMagnitude > .1f || Low) { Vector3 dir = wish.sqrMagnitude > .1f ? wish.normalized : transform.forward; float r = Mathf.Min(Radius, Height*.12f); Vector3 f = transform.position; float ahead = Radius*2.2f; wantLow = Hits(f+Vector3.up*Height*.8f, Radius*.7f, dir, ahead) && !Hits(f+Vector3.up*(r*1.6f+C.stepOffset*.35f), r, dir, ahead) || Low && Physics.CheckCapsule(f+Vector3.up*Height*.4f, f+Vector3.up*(Height-Radius*.8f), Radius*.8f, L.Solid, QueryTriggerInteraction.Ignore); }
                Low = wantLow; float s = Mathf.MoveTowards(squash, Low ? .3f : 1, dt*4); if (s != squash) Fit(s);
            }

            // Walls: whoever can climb goes up as long as it presses against one.
            Climbing = false;
            if ((Can & Can.Climb) != 0 && wish.sqrMagnitude > .2f && Time.time-wallT < .12f && Vector3.Dot(wish.normalized, -wall) > .35f) 
            {
                // Along the wall as it leans and only lightly against it: pressed on with full speed, a body gets stuck under every overhang.
                Climbing = true; wantsUp = true; float up = m.Run*.62f*slow; Vector3 side = Vector3.Cross(Vector3.up, wall); V = Vector3.ProjectOnPlane(Vector3.up, wallN).normalized*Mathf.Max(up, V.y > up*2 ? V.y : 0)+side*(Vector3.Dot(wish, side)*m.Run*.5f)-wallN*m.Run*.22f;
            }
            else if (wantsUp && !Grounded && wish.sqrMagnitude > .2f && Time.time-wallT < .4f) { V += wish*m.Run*dt*6; }
            if (Grounded) wantsUp = false;

            if (flies)
            {
                // Flying bodies float at the height they were left at and sink slowly to a hand above the ground.
                float up = Hold && free ? m.Run*.8f : 0, over = 9; if (Physics.Raycast(transform.position+Vector3.up*.3f, Vector3.down, out var g, 9, L.Solid, QueryTriggerInteraction.Ignore)) over = g.distance-.3f; Grounded = over < .5f; if (up == 0) up = over > .3f ? -Mathf.Min(2.2f, over) : Mathf.Min(1.5f, (.25f-over)*4);
                V.y = Mathf.MoveTowards(V.y, up*Mathf.Max(.1f, Weight), 22*dt); C.Move(V*dt); return;
            }
            if (jump && (Grounded || Time.time-air < .12f)) { V.y = m.Jump*Mathf.Sqrt(Mathf.Max(.3f, Weight)); Grounded = false; Leave(); air = -9; Figure.Leap(); }
            float gravity = m.Gravity*Weight; if ((Can & Can.Glide) != 0 && Hold && V.y < 0) { gravity *= .25f; V.y = Mathf.Max(V.y, -2.4f); } if (Climbing) gravity = 0;
            if (Grounded && V.y < 0) V.y = -Mathf.Max(.5f, Kit.Flat(V).magnitude*.6f); V.y -= gravity*dt; if (Weight < .3f) V.y = Mathf.Clamp(V.y, -3, 1.6f);
            float fall = V.y; bool was = Grounded; Vector3 before = transform.position; touched = null; var hit = C.Move(V*dt); Grounded = (hit & CollisionFlags.Below) != 0;
            if (Grounded) { air = Time.time; if (!was && fall < -3) { Figure.Land(-fall); if (Height > 5) Quake(Mathf.Clamp01(-fall/14)); } if (V.y < 0) V.y = 0; } if ((hit & CollisionFlags.Above) != 0 && V.y > 0) V.y = 0;
            if (Grounded && touched)
            {
                var b = Of(touched);
                if (b && b != this)
                {
                    // Whoever stands still keeps its place on the limb. Measured anew after every step of gravity it would creep down a slope.
                    bool still = ride == touched.transform && wish == Vector3.zero && Kit.Flat(V).sqrMagnitude < .01f && footing > Mathf.Cos(C.slopeLimit*Mathf.Deg2Rad) && (ride.TransformPoint(rideAt)-transform.position).sqrMagnitude < Radius*Radius;
                    Step(touched.transform, b); if (!still) { rideAt = ride.InverseTransformPoint(transform.position); Anchored++; }
                }
                else Leave();
            }
            else if (ride) { if (Climbing || !Grounded && Time.time-air < .15f && fall <= 0) rideAt = ride.InverseTransformPoint(transform.position); else { if (was && !jump) Slips++; Leave(); } }
            // What a wall takes away is gone, otherwise a body keeps pushing with a speed it does not have.
            if (!Climbing) { Vector3 real = (transform.position-before)/dt; if (Kit.Flat(real).sqrMagnitude < Kit.Flat(V).sqrMagnitude*.25f && (hit & CollisionFlags.Sides) != 0) { V.x = Mathf.Lerp(V.x, real.x, .5f); V.z = Mathf.Lerp(V.z, real.z, .5f); } }
            if (transform.position.y < Field.transform.position.y-30) Put(Field.transform.position+Vector3.up*2, Yaw);
        }
        bool Hits(Vector3 from, float r, Vector3 dir, float far) => Physics.SphereCast(from-dir*r, r, dir, out _, far+r, L.Solid, QueryTriggerInteraction.Ignore);
        Collider touched; float footing;
        void OnControllerColliderHit(ControllerColliderHit h)
        {
            if (h.normal.y > .35f) { touched = h.collider; footing = h.normal.y; } else if (Mathf.Abs(h.normal.y) < .45f) { wall = Kit.Flat(h.normal).normalized; wallN = h.normal; wallT = Time.time; if (!Grounded && (Can & Can.Climb) != 0) { var b = Of(h.collider); if (b && b != this) { Step(h.collider.transform, b); rideAt = ride.InverseTransformPoint(transform.position); } } }
            var body = h.collider.attachedRigidbody; if (body && !body.isKinematic && h.moveDirection.y > -.3f) { float k = Mathf.Min(1, Mass/Mathf.Max(.1f, body.mass)); body.AddForceAtPosition(Kit.Flat(h.moveDirection)*Mathf.Min(6, V.magnitude)*k*body.mass*.4f, h.point, ForceMode.Impulse); }
        }
        public void Nudge(Vector3 d) { if (!C.enabled) return; C.Move(d); if (ride) rideAt = ride.InverseTransformPoint(transform.position); }
        public void Quake(float k) { Field.Eye.Shake(transform.position, k*Mathf.Min(1, Height/30), Height*3); }

        /// <summary>A foot of this body comes down. Whoever is under it has seen it coming for a while and is pushed out, hurt only by a fast one, see Sizes.Trample.</summary>
        public int Stamp(Vector3 at, float radius, float falling, float shadow)
        {
            int n = 0; foreach (var b in Field.Bodies_)
            {
                if (b == this || !b.Alive || b.On == this) continue; Vector3 d = Kit.Flat(b.transform.position-at); if (d.magnitude > radius+b.Radius || Mathf.Abs(b.transform.position.y-at.y) > Height*.2f || Sizes.Meet(Height, b.Height) == Meeting.Peers || b.Height > Height) continue;
                float share = Sizes.Trample(Height, b.Height, falling, shadow); if (share > 0) { b.Hurt(new Harm { Amount = share*b.Max, Kind = Element.Impact, At = PilotField.N(b.transform.position), Way = PilotField.N(d.normalized), By = Key }); n++; }
                Vector3 dir = d.sqrMagnitude > .001f ? d.normalized : transform.right; b.C.enabled = false; b.transform.position = new Vector3(at.x, b.transform.position.y, at.z)+dir*(radius+b.Radius*1.5f); b.C.enabled = b.Alive; b.V += dir*3+Vector3.up*3; Trampled++;
            }
            return n;
        }
        public int Trampled;
    }
}
