using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Technology: seekers, aegis and its EMP, drone, nano shell, sentry gun.</summary>
    public sealed partial class Powers
    {
        const float ShieldMax = 260, NanoMax = 140;
        float shield, shieldHp, shieldHit, nano, nanoHp, nanoHit;
        MeshRenderer dome, shell;
        Material domeMat, shellMat;
        Helper drone;
        readonly List<Helper> turrets = new List<Helper>();

        public float ShieldLeft => shield;
        /// <summary>Damage the nano shell can still take, 0 to 1.</summary>
        public float NanoLeft => nano > 0 ? nanoHp/NanoMax : 0;
        public bool DroneOut => drone;
        public int Turrets => turrets.Count;

        void InitTech()
        {
            dome = Fx.Surface(transform, Fx.Sphere, 17, Fx.Teal, Kit.Hex("#1A9C9A"), Vector4.zero, .4f);
            dome.transform.localPosition = Vector3.up;
            domeMat = dome.sharedMaterial;
            dome.enabled = false;
            shell = Fx.Surface(transform, Fx.Sphere, 17, Fx.Amber, Kit.Hex("#7A4A16"), Vector4.zero, .2f);
            shell.transform.localPosition = Vector3.up*.98f;
            shell.transform.localScale = new Vector3(.62f, 1.12f, .62f);
            shellMat = shell.sharedMaterial;
            shell.enabled = false;
        }
        void TickTech(float dt)
        {
            if (shield > 0) Dome(dt);
            if (nano > 0) Plates(dt);
            turrets.RemoveAll(t => !t);
        }

        /// <summary>Protection in front of health: nano shell first, then the dome.</summary>
        public bool Absorb(Hit h)
        {
            if (nano > 0)
            {
                nanoHp -= h.Damage;
                nanoHit = 1;
                Sfx.Play("hit_shield", hero.Center, .6f, 1.4f);
                Fx.Emit(Puff.Chip, hero.Center-h.Dir*.5f, -h.Dir, .6f, 5, 4, .05f, .7f, Color.white);
                if (h.From is Foe f) f.Take(new Hit { Damage = 14*hero.Power, Kind = Element.Shock, FromHero = true, Dir = -h.Dir, Point = f.Center, Stagger = 20 });
                if (nanoHp <= 0) EndNano();
                return true;
            }
            if (shield <= 0) return false;
            shieldHp -= h.Damage;
            shieldHit = 1;
            Sfx.Play("hit_shield", hero.Center, .7f);
            Fx.Ring(hero.Center-h.Dir*1.6f, -h.Dir, .1f, .9f, .3f, Fx.White, Fx.Teal);
            if (shieldHp <= 0) Emp();
            return true;
        }

        // ---- seekers
        void Missiles()
        {
            hero.Rig.Do("cast_one", 1, true);
            list.Clear();
            foreach (var t in Combat.Targets)
                if (t.Side == 1 && t.Alive && (t.Center-hero.Center).sqrMagnitude < 8100) list.Add(t);
            list.Sort((a, b) => Score(a).CompareTo(Score(b)));
            StartCoroutine(Salvo(Game.Profile.Has("salvo") ? 18 : 12, list.ToArray()));
        }
        float Score(ITarget t) => Vector3.Angle(Cam.Forward, t.Center-hero.Center)+(t.Center-hero.Center).magnitude*.4f;
        System.Collections.IEnumerator Salvo(int n, ITarget[] targets)
        {
            for (int i = 0; i < n; i++)
            {
                Vector3 side = hero.transform.right*(i%2 == 0 ? 1 : -1), back = hero.transform.forward;
                Vector3 p = hero.Rig.Chest.position+side*.25f-back*.1f+Vector3.up*.15f;
                Vector3 v = (side*Kit.R(.5f, 1.1f)+Vector3.up*Kit.R(.7f, 1.3f)-back*.2f).normalized*26+hero.Velocity*.5f;
                var b = Bolt.Shoot(p, v, PowerBook.Get("seekers").Damage*hero.Power, true, Fx.White, Fx.Amber, .26f, "weapons/missile");
                b.Blast = 2.3f;
                b.Turn = 420;
                b.Life = 4;
                b.OnHit = hero.Guns.Hit;
                if (targets.Length > 0) b.Aim = targets[i%Mathf.Min(targets.Length, 6)];
                else
                {
                    b.HasPoint = true;
                    b.AimPoint = hero.Guns.AimPoint+Random.insideUnitSphere*4;
                }
                Sfx.Play("missiles", p, .6f, 1, 8, .04f);
                Fx.Emit(Puff.Smoke, p, -v, .4f, 2, 3, .4f, .7f, new Color(.9f, .9f, .9f, .6f));
                yield return new WaitForSeconds(.05f);
            }
        }

        // ---- aegis
        void Shield()
        {
            shield = 7;
            shieldHp = ShieldMax;
            dome.enabled = true;
            dome.transform.localScale = Vector3.one*.2f;
            Sfx.Play("shield_up", hero.Center);
            hero.Rig.Do("parry", 1, true);
        }
        void Dome(float dt)
        {
            shield -= dt;
            shieldHit = Mathf.MoveTowards(shieldHit, 0, dt*2.5f);
            dome.transform.localScale = Kit.Damp(dome.transform.localScale, Vector3.one*1.75f, 12, dt);
            domeMat.SetVector("_P", new Vector4(0, shieldHit, (1-shieldHit)*2, 0));
            if (shield > 0) return;
            shield = 0;
            dome.enabled = false;
            Sfx.Play("shield_down", hero.Center, .7f);
        }
        void Emp()
        {
            shield = 0;
            dome.enabled = false;
            Vector3 c = hero.Center;
            Sfx.Play("emp", c, 1, 1, 16);
            Fx.Shell(c, 1, 11, .5f, Fx.Cyan, Fx.Teal);
            Fx.Warp(c, 18, .5f, .1f);
            Fx.Light(c, Fx.Cyan, 50, 26, .4f);
            for (int i = 0; i < 12; i++)
            {
                var d = Random.onUnitSphere;
                d.y *= .4f;
                Fx.Beam(c, c+d*Kit.R(5, 10), .4f, .2f, Fx.White, Fx.Cyan, true);
            }
            Combat.Blast(c, 11, (70+(ShieldMax-Mathf.Max(0, shieldHp))*.6f)*hero.Power, true, Element.Shock, 8, 200, hero.Guns.Hit);
        }

        // ---- nano shell
        void Nano()
        {
            nano = 12;
            nanoHp = NanoMax;
            shell.enabled = true;
            hero.Rig.Do("burst", 1.4f, true);
            Sfx.Play("servo", hero.Center, 1, .8f);
            Sfx.Play("shield_up", hero.Center, .5f, 1.4f);
            Fx.Emit(Puff.Chip, hero.Center, Vector3.up, 1, 26, 3, .06f, .8f, Color.white, .8f);
        }
        void Plates(float dt)
        {
            nano -= dt;
            nanoHit = Mathf.MoveTowards(nanoHit, 0, dt*3);
            hero.Heal(6*dt);
            shell.transform.Rotate(0, 40*dt, 0);
            shellMat.SetVector("_P", new Vector4(0, nanoHit, (1-nanoHit)*2, 0));
            if (nano <= 0) EndNano();
        }
        void EndNano()
        {
            nano = 0;
            shell.enabled = false;
            Sfx.Play("shield_down", hero.Center, .6f, 1.3f);
            Fx.Emit(Puff.Chip, hero.Center, Vector3.up, 1, 16, 4, .05f, .9f, Color.white, .4f);
        }

        // ---- helpers
        void Drone()
        {
            if (drone) Destroy(drone.gameObject);
            hero.Rig.Do("grapple_fire", 1.3f, true);
            drone = Helper.Make(hero, false, hero.Center+Vector3.up*1.2f, hero.transform.eulerAngles.y);
        }
        void Turret()
        {
            hero.Rig.Do("deploy", 1.2f);
            hero.Occupy(.6f);
            StartCoroutine(After(.34f, () =>
            {
                Vector3 p = hero.transform.position+hero.transform.forward*1.5f;
                if (Kit.Ground(p, out var g, 1.5f, 5)) p = g.point;
                while (turrets.Count >= 2)
                {
                    if (turrets[0]) Destroy(turrets[0].gameObject);
                    turrets.RemoveAt(0);
                }
                turrets.Add(Helper.Make(hero, true, p, hero.transform.eulerAngles.y));
            }));
        }
        void Dismiss()
        {
            if (drone) Destroy(drone.gameObject);
            foreach (var t in turrets) if (t) Destroy(t.gameObject);
            turrets.Clear();
        }
    }

    /// <summary>The hero's drone or sentry gun: picks targets, turns its head, fires. The sentry can be shot at.</summary>
    public sealed class Helper : MonoBehaviour, ITarget
    {
        Hero hero;
        NxModel m;
        Transform head, muzzle;
        PowerDef def;
        ITarget target;
        bool fixedGun;
        float life, health = 160, cool, look, born, side = 1;

        public int Side => 0;
        public bool Alive => this && fixedGun && health > 0;
        public Vector3 Center => transform.position+Vector3.up*(fixedGun ? .55f : 0);
        public float Radius => .4f;
        public int Surface => 2;

        public static Helper Make(Hero h, bool turret, Vector3 at, float yaw)
        {
            var o = new GameObject(turret ? "sentry" : "wasp") { layer = L.Hero }.AddComponent<Helper>();
            o.transform.SetPositionAndRotation(at, Quaternion.Euler(0, yaw, 0));
            o.hero = h;
            o.fixedGun = turret;
            o.def = PowerBook.Get(turret ? "turret" : "drone");
            bool more = Game.Profile.Has("t_swarm");
            o.life = (turret ? 20 : 16)*(more ? 1.5f : 1);
            o.m = Kit.Spawn(turret ? "weapons/drone_turret" : "creatures/cinder_hornet", o.transform);
            foreach (var c in o.m.GetComponentsInChildren<Collider>()) Destroy(c);
            o.m.Layer(L.Hero);
            o.m.Paint(Looks.Suit(0, 0));
            o.head = o.m.Node(turret ? "head" : "body");
            o.muzzle = o.m.Node("muzzle");
            if (turret) Combat.Targets.Add(o);
            Fx.Ring(at, Vector3.up, .2f, 1.6f, .4f, Fx.White, Fx.Teal);
            Sfx.Play("servo", at, 1, 1.2f);
            return o;
        }
        void OnDestroy() => Combat.Targets.Remove(this);

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0 || !hero) return;
            born += dt;
            life -= dt;
            float s = Kit.OutBack(born*3);
            m.transform.localScale = Vector3.one*(fixedGun ? .92f : .42f)*Mathf.Max(.05f, s);
            if (life <= 0 || health <= 0)
            {
                End();
                return;
            }
            if (target != null && !target.Alive) target = null;
            Search(dt);
            if (!fixedGun) Follow(dt);
            Vector3 d = target != null ? target.Center-Center : transform.forward;
            if (head) head.rotation = Kit.Damp(head.rotation, Quaternion.LookRotation(d), 12, dt);
            Shoot(dt, d);
        }
        void Search(float dt)
        {
            if ((look -= dt) > 0) return;
            look = .25f;
            if (hero.Lock != null && hero.Lock.Alive && Sees(hero.Lock)) target = hero.Lock;
            else target = Nearest();
        }
        ITarget Nearest()
        {
            ITarget best = null;
            float near = 1200;
            foreach (var t in Combat.Targets)
            {
                if (t.Side != 1 || !t.Alive || t is Foe f && !f.Awake) continue;
                float d = (t.Center-Center).sqrMagnitude;
                if (d >= near || !Sees(t)) continue;
                near = d;
                best = t;
            }
            return best;
        }
        bool Sees(ITarget t) => (t.Center-Center).sqrMagnitude < 1600 && !Physics.Linecast(Center+Vector3.up*.2f, t.Center, L.Sight, QueryTriggerInteraction.Ignore);
        void Follow(float dt)
        {
            if (Kit.Chance(dt*.3f)) side = -side;
            Vector3 want = hero.Center+hero.transform.right*1.3f*side+Vector3.up*(1+.12f*Mathf.Sin(born*3))-hero.transform.forward*.5f;
            transform.position = Vector3.MoveTowards(Kit.Damp(transform.position, want, 6, dt), want, 4*dt);
        }
        void Shoot(float dt, Vector3 d)
        {
            cool -= dt;
            if (target == null || !target.Alive || cool > 0) return;
            if (head && Vector3.Angle(head.forward, d) > 12) return;
            cool = (fixedGun ? .16f : .26f)*(Game.Profile.Has("t_swarm") ? .75f : 1);
            Vector3 p = muzzle ? muzzle.position : Center;
            var b = Bolt.Shoot(p, d.normalized*70, def.Damage*hero.Power, true, Fx.White, Fx.Teal, .1f);
            b.Kind = Element.Kinetic;
            b.OnHit = (t, crit) => hero.Charge(20);
            Fx.Flare(p, .35f, .06f, Fx.White, Fx.Teal);
            Sfx.Play("shot_gatling", p, .25f, 1.5f, 5, .04f);
        }
        public bool Take(Hit h)
        {
            health -= h.Damage;
            Sfx.Play("hit_metal", Center, .5f);
            return true;
        }
        void End()
        {
            Fx.Explode(Center, 1, Boom.Plasma, false);
            Sfx.Play("bot_death", Center, .5f, 1.3f);
            Destroy(gameObject);
        }
    }
}
