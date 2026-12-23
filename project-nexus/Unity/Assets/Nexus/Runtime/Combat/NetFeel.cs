using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// The feel of blows in a match on a server. The server decides what hurts and only reports it; this turns the report into the same picture, sound,
    /// vibration and number as everywhere else. Nothing here changes the match, and the picture never holds, because all machines share one clock.
    /// </summary>
    public static class NetFeel
    {
        /// <summary>A body of the match, as far as the figures need it.</summary>
        sealed class Mark : ITarget
        {
            public NetBody Body;
            public int Side => 1;
            public bool Alive => Body && Body.Alive;
            public Vector3 Center => Body ? Body.Center : Vector3.zero;
            public float Radius => .55f;
            public int Surface => Body && Body.Mate.Kind != Nexus.Net.Kind.Person ? 1 : 2;
            public bool Take(Hit h) => false;
        }
        static readonly Mark[] marks = new Mark[64];

        /// <summary>Somebody was hit by the player of this machine.</summary>
        public static void Hit(NetBody b, NetBody own, float damage, bool head, bool kill)
        {
            if (!b) return;
            var m = marks[b.Slot & 63] ??= new Mark();
            m.Body = b;
            Vector3 from = own ? own.Center : Cam.Position, d = (b.Center-from).normalized;
            var blow = Impacts.Grade(new BlowFacts { Damage = damage, Max = 100, Kept = 1, Crit = head, Kill = kill });
            Vector3 p = b.Center-d*.45f+(head ? Vector3.up*.5f : Vector3.zero);
            Impact.Net(p, d, blow, m.Surface, true);
            Hud.Number(m, p, damage, blow);
        }
        /// <summary>The player of this machine was hit.</summary>
        public static void Hurt(NetBody own, float damage, float shield)
        {
            float k = Mathf.Clamp01(damage/35);
            Cam.Quake(Cam.Position, .08f+.12f*k, 5);
            Look.Hurt = Mathf.Min(1, Look.Hurt+.15f+.3f*k);
            Sfx.Ui(shield > 0 ? "hit_shield" : "hurt_suit", .4f+.3f*k);
            Controls.Rumble(.2f+.4f*k, .3f, .1f);
        }
    }
}
