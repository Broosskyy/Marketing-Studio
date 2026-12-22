using System.Collections.Generic;
using Nexus.Net;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Tracers, muzzle flashes, flying bolts and impacts of an online match. Only a picture: whether something was hit decides the server.
    /// </summary>
    public sealed class NetShots : MonoBehaviour
    {
        sealed class Bolt_
        {
            public Transform T;
            public Vector3 V;
            public float Left;
            public Color Color;
        }

        readonly List<Bolt_> flying = new List<Bolt_>();
        readonly Stack<Bolt_> spare = new Stack<Bolt_>();
        NetPlay play;

        public static NetShots Make(NetPlay p)
        {
            var s = Kit.Child(p.transform, "shots").gameObject.AddComponent<NetShots>();
            s.play = p;
            return s;
        }

        /// <summary>One shot of a body, with all its pellets. The direction list is empty for others, whose spread is invented.</summary>
        public void Fire(NetBody b, int gun, Vector3 eye, Vector3 aim, System.Func<int, Vector3> pellet)
        {
            if (gun >= Tables.Guns.Length) return;
            var g = Tables.Guns[gun];
            var d = Catalog.Gun(g.Id);
            bool plasma = g.Speed > 0 || d.Mode == FireMode.Charge;
            Color c = plasma ? Fx.Teal : Fx.Amber;
            Vector3 from = b.Muzzle;
            Fx.Muzzle(b.Barrel, c, .35f+d.Kick*.16f);
            Sfx.Play(d.Sound, from, .85f, 1, 9, .01f);
            b.Recoil(d);
            for (int i = 0; i < g.Pellets; i++)
            {
                Vector3 v = pellet != null ? pellet(i) : (aim+Random.insideUnitSphere*g.Spread).normalized;
                Vector3 end = Trace(b, eye, v, g.Range, out var normal, out bool wall);
                if (g.Speed > 0)
                {
                    Launch(from, end, g.Speed, c);
                    continue;
                }
                if (i%3 == 0) Tracer(from, end, d, c);
                if (wall && i%2 == 0) Fx.Impact(end, normal, 0, 0, false);
            }
        }

        static void Tracer(Vector3 from, Vector3 end, WeaponDef d, Color c)
        {
            if (d.Mode == FireMode.Charge)
            {
                Fx.Beam(from, end, .5f, .45f, Fx.White*2, Fx.Teal);
                Fx.Beam(from, end, .9f, .28f, Fx.White, Fx.Violet, true);
                return;
            }
            Fx.Beam(from+(end-from).normalized*.4f, end, d.Pellets > 1 ? .025f : .045f, .08f, c*1.4f, c*.6f);
        }

        Vector3 Trace(NetBody self, Vector3 eye, Vector3 v, float range, out Vector3 normal, out bool wall)
        {
            V3 o = ArenaSet.Q(eye), d = new V3(v.x, v.y, v.z);
            wall = play.Set.Data.Ray(o, d, range, out float t, out V3 n);
            normal = new Vector3(n.X, n.Y, n.Z);
            if (!wall) t = range;
            foreach (var b in play.Bodies)
            {
                if (b == null || b == self || !b.Alive) continue;
                if (!Match.Body(o, d, ArenaSet.Q(b.transform.position), Tables.Kinds[(int)b.Mate.Kind].Radius, b.Height, out float k, out _) || k > t) continue;
                t = k;
                wall = false;
            }
            return eye+v*t;
        }

        void Launch(Vector3 from, Vector3 to, float speed, Color c)
        {
            Bolt_ b = spare.Count > 0 ? spare.Pop() : null;
            if (b == null)
            {
                b = new Bolt_ { T = Kit.Child(transform, "bolt") };
                Fx.Surface(b.T, Fx.Quad, 0, Fx.White*2, Fx.Teal, Vector4.zero, .1f).transform.localScale = Vector3.one*.75f;
                var trail = Fx.Trail(Kit.Child(b.T, "trail"), .16f, .22f, Fx.White, Fx.Teal);
                trail.minVertexDistance = .3f;
            }
            b.T.gameObject.SetActive(true);
            b.T.position = from;
            b.V = (to-from).normalized*speed;
            b.Left = (to-from).magnitude/speed;
            b.Color = c;
            flying.Add(b);
        }

        void Update()
        {
            for (int i = flying.Count-1; i >= 0; i--)
            {
                var b = flying[i];
                b.Left -= Time.deltaTime;
                b.T.position += b.V*Time.deltaTime;
                if (Cam.View) b.T.rotation = Cam.View.transform.rotation;
                if (b.Left <= 0) Drop(i);
            }
        }

        void Drop(int i)
        {
            flying[i].T.gameObject.SetActive(false);
            spare.Push(flying[i]);
            flying.RemoveAt(i);
        }

        /// <summary>The server reported an explosion. The bolt that caused it disappears.</summary>
        public void Blast(Vector3 at, float radius)
        {
            for (int i = flying.Count-1; i >= 0; i--) if ((flying[i].T.position-at).sqrMagnitude < 36) Drop(i);
            Fx.Explode(at, radius*.7f, Boom.Plasma);
        }
    }
}
