using UnityEngine;

namespace Nexus
{
    public enum Elite { None, Plated, Charged, Mending, Swift, Volatile }

    /// <summary>Elite modifiers. Any enemy can carry one: a mark on the ground, a name, one extra rule and better loot.</summary>
    public abstract partial class Foe
    {
        public Elite Kind { get; private set; }
        /// <summary>Extra plate health of a Plated enemy, 0 to 1.</summary>
        public float Plate => plateMax > 0 ? Mathf.Clamp01(plate/plateMax) : 0;
        protected float Bulk => Kind == Elite.None ? 1 : 1.14f;

        float plate, plateMax, eliteT, novaT = -1;
        Transform mark;

        /// <summary>Turn this enemy into an elite. Call it right after Spawn.</summary>
        public Foe Elevate(Elite kind)
        {
            if (kind == Elite.None || Kind != Elite.None) return this;
            Kind = kind;
            Max *= 1.7f;
            Health = Max;
            if (kind == Elite.Plated) plate = plateMax = Max*.6f;
            if (kind == Elite.Swift) Pace *= 1.4f;
            Name = Loc.F(Prefix(kind), Loc.T(Name));
            M.transform.localScale = Vector3.one*Bulk;
            Color c = Tone(kind);
            var r = Fx.Surface(transform, Fx.Quad, 4, c, c*.6f, new Vector4(.14f, 0, 0, 0), .2f);
            mark = r.transform;
            mark.localPosition = Vector3.up*(Flier ? -.3f : .08f);
            mark.localRotation = Quaternion.Euler(90, 0, 0);
            mark.localScale = Vector3.one*(Size*3.4f+.8f);
            return this;
        }
        public static Elite AnyElite() => (Elite)UnityEngine.Random.Range(1, 6);
        static string Prefix(Elite e) => e == Elite.Plated ? "Plated {0}" : e == Elite.Charged ? "Charged {0}" : e == Elite.Mending ? "Mending {0}" : e == Elite.Swift ? "Swift {0}" : "Volatile {0}";
        static Color Tone(Elite e) => e == Elite.Plated ? Fx.White : e == Elite.Charged ? Fx.Cyan : e == Elite.Mending ? Fx.Lime : e == Elite.Swift ? Fx.Violet : Fx.Coral;

        void EliteTick(float dt)
        {
            if (Kind == Elite.None) return;
            if (mark) mark.Rotate(0, 0, 70*dt, Space.Self);
            eliteT += dt;
            if (!Awake || aim == null) return;
            if (Kind == Elite.Charged) Nova(dt);
            if (Kind == Elite.Mending && eliteT > 2.5f) Mend();
        }

        /// <summary>A ring of lightning with a one second warning. The ring goes along with its owner; whoever stops the owner stops it.</summary>
        void Nova(float dt)
        {
            if (novaT < 0)
            {
                if (eliteT < 4.5f || Far > 9 || Stunned) return;
                eliteT = 0;
                novaT = Telegraph.Mark(this, "elite.nova", transform.position, tied: true);
                return;
            }
            if (Stunned)
            {
                novaT = -1;
                return;
            }
            Telegraph.Shift(this, "elite.nova", transform.position);
            if ((novaT -= dt) > 0) return;
            novaT = -1;
            Telegraph.Strike(this, "elite.nova");
            Fx.Ring(transform.position+Vector3.up*.2f, Vector3.up, .5f, 5.5f, .4f, Fx.White, Fx.Cyan, .2f);
            for (int i = 0; i < 6; i++) Fx.Beam(Center, Center+Quaternion.Euler(0, i*60, 0)*Vector3.forward*5, .3f, .2f, Fx.White, Fx.Cyan, true);
            Sfx.Play("chain", Center, .9f);
            if (Game.Hero.Grounded) Strike(transform.position+Vector3.up, "elite.nova");
        }

        void Mend()
        {
            eliteT = 0;
            foreach (var f in All)
            {
                if (f == this || !f.Alive || f.Health >= f.Max || (f.Center-Center).sqrMagnitude > 200) continue;
                f.Health = Mathf.Min(f.Max, f.Health+f.Max*.14f);
                Fx.Beam(Center, f.Center, .1f, .4f, Fx.Lime, Fx.Teal);
            }
        }

        /// <summary>Plates stop everything but shock and heavy blows from reaching the body.</summary>
        void EliteGuard(ref Hit h)
        {
            if (plate <= 0) return;
            bool cracks = h.Heavy || h.Kind == Element.Shock || h.Kind == Element.Blast || h.Kind == Element.Impact;
            plate -= h.Damage*(cracks ? 1.6f : .8f);
            h.Guard(.15f);
            h.Stagger *= .2f;
            if (plate > 0) return;
            h.Broken = true;
            Halt(1.6f);
            Fx.Shell(Center, Size, Size*2.4f, .3f, Fx.White, Fx.Amber);
            Fx.Emit(Puff.Chip, Center, Vector3.up, .9f, 22, 8, .14f, 1.4f, Color.white, Size*.5f);
            Hud.Note(Loc.T("Plates broken"));
        }

        void EliteEnd()
        {
            if (Kind == Elite.Volatile) Fuse.Light(transform.position+Vector3.up*.6f);
        }
    }

    /// <summary>What a volatile enemy leaves behind: a glowing rest that goes off after a moment. Before, it went off with the last blow, and nobody could answer that.</summary>
    public sealed class Fuse : MonoBehaviour
    {
        float left, tick;
        public static void Light(Vector3 p)
        {
            var f = new GameObject("fuse").AddComponent<Fuse>();
            f.transform.position = p;
            f.left = Telegraph.Mark(null, "elite.burst", p);
        }
        void Update()
        {
            float dt = Time.deltaTime*TimeField.Rate(transform.position);
            Vector3 p = transform.position;
            if ((tick -= dt) <= 0)
            {
                tick = .05f+left*.12f;
                Fx.Emit(Puff.Spark, p, Vector3.up, .8f, 4, 5, .05f, .4f, Fx.Coral);
                Fx.Light(p, Fx.Coral, 9, 7, .08f);
            }
            if ((left -= dt) > 0) return;
            var d = Attacks.Get("elite.burst");
            Telegraph.Strike(null, "elite.burst");
            Fx.Explode(p, d.Radius, Boom.Fire);
            Combat.Blast(p, d.Radius, d.Damage*Settings.EnemyDamage, false, Element.Blast, d.Push, attack: d);
            Combat.Blast(p, d.Radius, 60, true);
            Destroy(gameObject);
        }
    }
}
