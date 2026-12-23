using System.Collections.Generic;
using Nexus.Net;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// A person, bot or creature of an online match. Knows nothing about the network: it is told a state in every frame and moves its
    /// model, weapon and effects accordingly. The own body and the others use the same class.
    /// </summary>
    public sealed class NetBody : MonoBehaviour
    {
        /// <summary>What a body shows in one frame.</summary>
        public struct State
        {
            public Vector3 Pos, Velocity;
            /// <summary>View direction in degrees, pitch upwards.</summary>
            public float Yaw, Pitch;
            public Nexus.Net.Look Flags;
            public int Gun;
            public bool Has(Nexus.Net.Look f) => (Flags & f) != 0;
        }

        public int Slot;
        public Mate Mate { get; private set; }
        public State Now;
        public float Height => Now.Has(Nexus.Net.Look.Sliding) ? Nexus.Net.Mover.Low : Tables.Kinds[(int)Mate.Kind].Height;
        public Vector3 Top => transform.position+Vector3.up*(Height+.35f);
        public Vector3 Center => transform.position+Vector3.up*Height*.6f;
        public Vector3 Muzzle => muzzle ? muzzle.position : Center;
        public bool Alive => alive;

        NxModel model, weapon;
        Rig rig;
        Transform frame, hold, hilt, muzzle, support;
        readonly Dictionary<int, NxModel> guns = new Dictionary<int, NxModel>();
        readonly List<Transform> legs = new List<Transform>();
        Transform trunk;
        readonly List<(Transform t, Quaternion rest, int side, int row)> wings = new List<(Transform, Quaternion, int, int)>();
        int gun = -1, combo;
        bool alive, grounded = true, reloading, faded;
        float face, stride, age, lift, flash, fell, stepNext, folded = 1;
        AudioSource thrust;

        public static NetBody Make(Transform parent, int slot, Mate m)
        {
            var b = Kit.Child(parent, "body_"+slot).gameObject.AddComponent<NetBody>();
            b.Slot = slot;
            b.Mate = m;
            if (m.Kind == Kind.Person) b.Person();
            else b.Creature();
            b.gameObject.SetActive(false);
            return b;
        }

        /// <summary>True when the model does not have to be built again for this entry of the roster.</summary>
        public bool Fits(Mate m) => m.Kind == Mate.Kind && m.Paint == Mate.Paint && m.Armor == Mate.Armor && m.Team == Mate.Team && m.Name == Mate.Name;
        public void Rename(Mate m) => Mate = m;

        // ---- models
        void Person()
        {
            string path = Catalog.Get(Mate.Armor)?.Model ?? "heroes/halcyon";
            if (Settings.Quality == 0 && Kit.Has(path+"_lo")) path += "_lo";
            int paint = (int)(Catalog.Get(Mate.Paint)?.A ?? 0);
            // Bots wear different colours, so that they can be told apart.
            if (Mate.Bot) paint = 1+Slot%5;
            // The rigid plates only follow the bones when the armour is put on somebody, the same way as in Suit. That somebody stays invisible.
            var wearer = Kit.Spawn("heroes/juno", transform);
            Strip(wearer);
            wearer.Show(false);
            rig = Rig.On(wearer);
            rig.Event += OnAnim;
            model = Kit.Spawn(path, transform, Looks.Suit(paint, 0));
            rig.Adopt(model);
            model.Own();
            model.Layer(L.Hero);
            Strip(model);
            Plates();
            frame = wearer.transform;
            rig.Play("idle_hero", 0);
            // Same grip as in the single player game, see Arsenal and Blade.
            Vector3 fd = new Vector3(.150f, -.200f, .026f).normalized;
            hold = Kit.Child(rig.HandR, "grip");
            hold.localRotation = Quaternion.LookRotation(fd, Vector3.forward);
            hold.localPosition = fd*.055f+new Vector3(-.018f, 0, .012f);
            hilt = Kit.Child(rig.HandR, "hilt");
            hilt.localRotation = Quaternion.LookRotation(Vector3.forward, -fd);
            hilt.localPosition = fd*.06f;
            thrust = Sfx.Loop("thruster_loop", transform, 5);
        }

        void Creature()
        {
            model = Kit.Spawn("creatures/"+(Mate.Kind == Kind.Skitter ? "px_skitter" : Mate.Kind == Kind.Lancer ? "px_lancer" : "px_brute"), transform);
            model.Own();
            model.Layer(L.Foe);
            Strip(model);
            float tall = model.Bounds.size.y;
            if (tall > .1f) model.transform.localScale = Vector3.one*(Tables.Kinds[(int)Mate.Kind].Height/tall);
            frame = model.transform;
            trunk = model.Node("body") ?? model.Node("torso");
            foreach (var n in model.nodes) if (n && n.name.StartsWith("leg_")) legs.Add(n);
            muzzle = model.Node("muzzle") ?? model.Node("head") ?? model.Node("mouth");
        }

        /// <summary>Finds the wing blades and puts away the shoulder weapons, which belong to abilities that do not exist online.</summary>
        void Plates()
        {
            foreach (var n in model.nodes)
            {
                int k = n ? n.name.IndexOf("__", System.StringComparison.Ordinal) : -1;
                if (k < 0) continue;
                string piece = n.name.Substring(k+2);
                if (piece.StartsWith("weapon")) n.localScale = Vector3.one*.001f;
                if (piece.StartsWith("wing")) wings.Add((n, n.localRotation, piece.EndsWith("_l") ? -1 : 1, piece[5]-'0'));
            }
        }

        /// <summary>Wings lie on the back while running and open in the air. Same angles as in Suit.</summary>
        void Wings(float dt)
        {
            bool open = Now.Has(Nexus.Net.Look.Hovering) || Now.Has(Nexus.Net.Look.Dashing);
            folded = Kit.Damp(folded, open ? 0 : grounded ? 1 : .7f, 9, dt);
            foreach (var (t, rest, side, row) in wings)
            {
                float f = folded*(1-row*.06f);
                t.localRotation = Quaternion.Euler(0, side*-38*f, side*-(46+row*17)*f)*rest;
                t.localScale = Vector3.one*Mathf.Lerp(1, .62f, folded);
            }
        }

        static void Strip(NxModel m)
        {
            foreach (var c in m.GetComponentsInChildren<Collider>()) Destroy(c);
        }

        void Take(int index)
        {
            if (gun == index || rig == null) return;
            gun = index;
            if (weapon) weapon.gameObject.SetActive(false);
            string id = index == Tables.Blade ? "tideblade" : index < Tables.Guns.Length ? Tables.Guns[index].Id : "lark";
            if (!guns.TryGetValue(index, out weapon))
            {
                weapon = Kit.Spawn(Catalog.Get(id).Model, index == Tables.Blade ? hilt : hold, Looks.Suit((int)(Catalog.Get(Mate.Paint)?.A ?? 0), 0));
                weapon.Layer(L.Hero);
                Strip(weapon);
                bool evo = id == "lark_evo" || id == "arclight" || id == "longshore";
                Transform far = weapon.Node("barrel_long"), near = weapon.Node("barrel_std");
                if (far) far.gameObject.SetActive(evo);
                if (near) near.gameObject.SetActive(!evo || !far);
                guns[index] = weapon;
            }
            weapon.gameObject.SetActive(true);
            muzzle = weapon.Node("barrel_long") && weapon.Node("barrel_long").gameObject.activeSelf && weapon.Node("muzzle_long") ? weapon.Node("muzzle_long") : weapon.Node("muzzle") ?? weapon.transform;
            support = weapon.Node("hand_l") ?? weapon.Node("pump");
        }

        string Hold() => gun == Tables.Blade ? "melee_ready" : gun >= 0 && gun < Tables.Guns.Length ? Catalog.Gun(Tables.Guns[gun].Id).Aim : "aim";

        // ---- every frame
        public void Show(in State s, float dt)
        {
            age += dt;
            bool was = alive;
            alive = s.Has(Nexus.Net.Look.Alive);
            Now = s;
            if (alive && !was) Appear();
            if (!alive && was) Fall();
            if (alive) transform.position = s.Pos;
            if (rig != null) Walk(s, dt);
            else Crawl(s, dt);
            Glow(dt);
            if (!alive)
            {
                fell += dt;
                if (fell > 1.6f && gameObject.activeSelf) gameObject.SetActive(false);
            }
        }

        public void Gone()
        {
            alive = false;
            if (gameObject.activeSelf) gameObject.SetActive(false);
        }

        void Appear()
        {
            gameObject.SetActive(true);
            fell = 0;
            transform.position = Now.Pos;
            face = Now.Yaw;
            if (rig != null)
            {
                rig.Cancel();
                rig.Play("idle_hero", 0);
                Fx.Ring(Now.Pos, Vector3.up, .2f, 1.8f, .5f, Fx.Teal, Fx.White, .2f);
                Fx.Emit(Puff.Glow, Now.Pos+Vector3.up, Vector3.up, .8f, 10, 2.5f, .3f, .6f, Fx.Teal, .5f);
                Sfx.Play("teleport", Now.Pos, .5f);
            }
            else
            {
                Fx.Emit(Puff.Pixel, Center, Vector3.up, .9f, 24, 5, .18f, .8f, Color.white, .6f);
                Sfx.Play("px_spawn", Now.Pos, .7f);
            }
        }

        void Fall()
        {
            fell = 0;
            if (rig != null)
            {
                rig.Hold(null);
                rig.AimWeight = 0;
                rig.LeftHandWeight = 0;
                rig.Do("death", 1.1f, false, .01f);
                Fx.Emit(Puff.Spark, Center, Vector3.up, .8f, 18, 7, .06f, .7f, Fx.Amber);
                Sfx.Play("suit_off", Center, .7f);
                return;
            }
            Fx.Explode(Center, Mate.Kind == Kind.Brute ? 3 : 1.3f, Boom.Pixel, Mate.Kind == Kind.Brute);
            Sfx.Play("px_death", Center);
            fell = 9;
        }

        void Walk(in State s, float dt)
        {
            Take(s.Gun);
            if (!alive)
            {
                rig.Tick(dt);
                if (thrust) thrust.volume = 0;
                return;
            }
            Vector3 flat = Kit.Flat(s.Velocity);
            float speed = flat.magnitude, move = speed > .4f ? Mathf.DeltaAngle(s.Yaw, Mathf.Atan2(flat.x, flat.z)*Mathf.Rad2Deg) : 0;
            // Legs follow the way, the chest turns back to the view. Walking backwards plays the backwards clip.
            bool back = Mathf.Abs(move) > 100;
            float turn = back ? Mathf.DeltaAngle(180, move) : move;
            face = Mathf.LerpAngle(face, s.Yaw+Mathf.Clamp(turn, -65, 65), 1-Mathf.Exp(-13*dt));
            frame.rotation = Quaternion.Euler(0, face, 0);
            bool ground = s.Has(Nexus.Net.Look.Grounded);
            if (ground && !grounded) Land(s);
            if (!ground && grounded && s.Velocity.y > 2) rig.Play("jump", .08f);
            grounded = ground;
            if (s.Has(Nexus.Net.Look.Dashing))
            {
                if (rig.Base != "dash")
                {
                    rig.Play("dash", .05f);
                    Sfx.Play("dash", s.Pos, .8f);
                    Fx.Emit(Puff.Glow, Center, -s.Velocity.normalized, .2f, 10, 6, .25f, .4f, Fx.Teal, .3f);
                }
            }
            else if (s.Has(Nexus.Net.Look.Sliding)) rig.Play("slide", .1f);
            else if (!ground) rig.Play(s.Has(Nexus.Net.Look.Hovering) ? "hover" : s.Velocity.y > 1 && rig.Base == "jump" ? "jump" : "fall", .18f);
            else if (speed < .4f) rig.Play("idle_hero", .18f);
            else rig.Move(speed, back);
            Steps(speed, ground, dt);
            Wings(dt);
            Arms(s, dt);
            bool jets = s.Has(Nexus.Net.Look.Hovering);
            if (thrust) thrust.volume = Mathf.MoveTowards(thrust.volume, jets ? .45f*Sfx.Effects : 0, dt*3);
            if (jets && Kit.Chance(dt*40)) Fx.Emit(Puff.Glow, transform.position+Vector3.up*.25f, Vector3.down, .15f, 1, 5, .22f, .3f, Fx.Teal, .18f);
        }

        void Land(in State s)
        {
            rig.Do("land", 1.3f);
            Sfx.Play("land_soft", s.Pos, .6f);
            Fx.Emit(Puff.Dust, s.Pos, Vector3.up, .8f, 5, 2, .5f, .7f, new Color(.8f, .75f, .67f, .4f), .3f);
        }

        /// <summary>Feet of people: the clip says when, the floor and the armour say how.</summary>
        void OnAnim(string e)
        {
            if (!e.StartsWith("step_") && !e.StartsWith("soft_") || !grounded || !alive || (Cam.Position-transform.position).sqrMagnitude > 900) return;
            Vector3 foot = (e[5] == 'r' ? rig.FootR : rig.FootL).position;
            Foley.Step(BodyPlans.Of(true, Mate.Armor).Voice, foot, Foley.Below(foot+Vector3.up*.2f), Kit.Flat(Now.Velocity).magnitude, Now.Has(Nexus.Net.Look.Sliding), .8f);
        }
        void Steps(float speed, bool ground, float dt)
        {
            if (rig != null || !ground || speed < 1) return;
            stepNext -= dt*speed;
            if (stepNext > 0) return;
            stepNext = 2.6f;
            Sfx.Play("step_pixel", transform.position, .35f);
        }

        void Arms(in State s, float dt)
        {
            bool busy = s.Has(Nexus.Net.Look.Reloading);
            if (busy && !reloading)
            {
                rig.Do("reload", 1, true);
                Sfx.Play("reload_out", Center, .6f);
            }
            if (!busy && reloading) Sfx.Play("reload_in", Center, .6f);
            reloading = busy;
            rig.Hold(Hold(), 1, .1f);
            rig.Aim = new Vector2(Mathf.DeltaAngle(face, s.Yaw), s.Pitch);
            rig.AimWeight = Kit.Damp(rig.AimWeight, 1, 14, dt);
            rig.LocalVelocity = frame.InverseTransformDirection(s.Velocity);
            rig.LeftHand = support;
            rig.LeftHandWeight = Kit.Damp(rig.LeftHandWeight, support && !busy && !rig.Acting && gun != Tables.Blade ? 1 : 0, 12, dt);
            rig.Tick(dt);
        }

        void Crawl(in State s, float dt)
        {
            if (!alive) return;
            float speed = Kit.Flat(s.Velocity).magnitude;
            face = Mathf.LerpAngle(face, s.Yaw, 1-Mathf.Exp(-9*dt));
            frame.rotation = Quaternion.Euler(0, face, 0);
            stride += dt*(3+speed*1.7f);
            // These creatures come from a game with few frames, so their steps are counted in twelfths of a second.
            float beat = Mathf.Floor(stride*2.4f)/2.4f, wide = Mathf.Clamp01(speed/3)*28;
            for (int i = 0; i < legs.Count; i++) legs[i].localRotation = Quaternion.Euler(Mathf.Sin(beat+(i%2)*Mathf.PI+i/2*1.9f)*wide, 0, 0);
            lift = Kit.Damp(lift, 0, 9, dt);
            if (trunk) trunk.localRotation = Quaternion.Euler(-lift*34, 0, Mathf.Sin(beat*.5f)*3);
        }

        void Glow(float dt)
        {
            flash = Mathf.MoveTowards(flash, 0, dt*5);
            float safe = Now.Has(Nexus.Net.Look.Safe) ? .5f+.2f*Mathf.Sin(age*9) : 0;
            Color c = NetPlay.Tint(Mate, Slot);
            model.State(new Vector4(1, flash, Mathf.Max(safe, rig != null ? .07f : 0), 0), c*2.2f);
        }

        // ---- single events
        public void Hurt() => flash = 1;

        public void Fade(bool on)
        {
            if (faded == on) return;
            faded = on;
            model.Show(!on);
            if (weapon) weapon.Show(!on);
        }

        public void Swing()
        {
            if (rig == null)
            {
                lift = 1;
                Sfx.Play("boss_bite", Center, .5f, 1.3f);
                return;
            }
            rig.Do("melee_"+(1+combo++%3), 1.35f, true);
            Sfx.Play("swing", Center, .8f);
            Vector3 d = Quaternion.Euler(-Now.Pitch, Now.Yaw, 0)*Vector3.forward, r = Vector3.Cross(Vector3.up, d);
            Fx.Beam(Center+d*1.1f-r*.9f, Center+d*1.6f+r*.9f+Vector3.up*.3f, .22f, .14f, Fx.White, Fx.Teal);
        }

        public void Recoil(WeaponDef d)
        {
            lift = .5f;
            if (rig != null) rig.Recoil(d.Kick*.5f);
        }

        public Transform Barrel => muzzle;
    }
}
