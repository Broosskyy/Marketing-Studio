using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>What the bridge leaves behind: its small bell on the handle of a hammer. Every last blow of a chain rings and goes on through everybody nearby.</summary>
    public static class TollGavel
    {
        public const string Id = "tollgavel"; const float Reach = 7;
        static readonly List<ITarget> near = new List<ITarget>();

        /// <summary>Bell, straps and light on the head of the hammer. The head of the model lies at z .80.</summary>
        public static void Dress(NxModel m)
        {
            var f = new Forge();
            foreach (int s in new[] { -1, 1 })
            {
                f.Slot = 0; f.At(new Vector3(0, .05f, .80f), Quaternion.Euler(s > 0 ? 0 : 180, 0, 0)*Quaternion.Euler(0, 0, 0)).Turn(b => b < .12f ? new Vector2(Mathf.Lerp(.128f, .112f, b/.12f), -.235f+.22f*b) : b < .8f ? new Vector2(Mathf.Lerp(.112f, .06f, Mathf.Pow((b-.12f)/.68f, .62f)), -.235f+.22f*b) : new Vector2(Mathf.Lerp(.06f, .004f, Mathf.Pow((b-.8f)/.2f, 2)), -.235f+.22f*b), 28, 18);
                f.Slot = 1; f.At(new Vector3(0, .05f, .80f), Quaternion.Euler(s > 0 ? 0 : 180, 0, 0)).Turn(b => new Vector2(.036f*Mathf.Sin(b*Mathf.PI)+.001f, -.215f-.05f*b), 14, 8);
                for (int i = 0; i < 2; i++) f.At(new Vector3(0, .05f, .80f), Quaternion.Euler(s > 0 ? 0 : 180, 0, 0)).Turn(b => { float w = b*Mathf.PI*2; return new Vector2((i == 0 ? .121f : .083f)+.0045f*Mathf.Cos(w), (i == 0 ? -.205f : -.115f)+.0045f*Mathf.Sin(w)); }, 28, 8);
            }
            f.M = Matrix4x4.identity;
            var t = Garb.Fit(f.Make("bell", m.transform, Garb.Brass, BridgeToll.Glow)); f.Clear(); t.gameObject.layer = m.gameObject.layer;
        }
        public static void Ring(Hero h, Vector3 c, ITarget first, float dmg)
        {
            Sfx.Play("hm_bell", c, .55f, 1.7f, 40, .04f); Fx.Ring(c, Vector3.up, .4f, Reach, .55f, Fx.White, Fx.Amber, .10f); Fx.Emit(Puff.Glow, c, Vector3.up, .7f, 14, 4, .12f, .8f, Fx.Amber);
            Combat.Around(c, Reach, 1, near);
            foreach (var t in near) if (t != first) { Vector3 d = (t.Center-c).normalized; t.Take(new Hit { Damage = dmg*.35f, Kind = Element.Impact, Dir = d, Normal = -d, Point = t.Center-d*t.Radius*.8f, FromHero = true, Stagger = 60, Push = 6 }); }
        }
    }
}
