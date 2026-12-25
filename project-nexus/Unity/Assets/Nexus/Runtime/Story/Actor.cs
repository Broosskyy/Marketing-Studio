using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Who looks like what. Once the characters have their own models this is the only place to change.</summary>
    public static class Cast
    {
        sealed class Look
        {
            public string Model;
            public string From, To;
            public float Size = 1;
        }
        static readonly Dictionary<string, Look> looks = new Dictionary<string, Look>
        {
            ["Ondra"] = new Look { Model = "citizen_b" },
            ["Teo"] = new Look { Model = "citizen_d", From = "cloth_cream", To = "cloth_teal", Size = .98f },
            ["Rook"] = new Look { Model = "citizen_c", From = "cloth_cream", To = "cloth_dark", Size = 1.04f },
            ["Vane"] = new Look { Model = "citizen_b", From = "cloth_ochre", To = "cloth_dark", Size = 1.06f },
            ["Clerk"] = new Look { Model = "citizen_d" },
            ["Marisol"] = new Look { Model = "citizen_a", From = "cloth_teal", To = "cloth_ochre" },
            ["Dov"] = new Look { Model = "citizen_d", From = "cloth_cream", To = "cloth_dark" },
            ["Pim"] = new Look { Model = "citizen_b", From = "cloth_ochre", To = "cloth_cream", Size = .96f },
            ["Child"] = new Look { Model = "citizen_a", Size = .74f },
            ["Tomo"] = new Look { Model = "citizen_d", Size = .76f },
            ["Basri"] = new Look { Model = "citizen_b", From = "cloth_ochre", To = "fabric_teal", Size = 1.03f },
            ["Wim"] = new Look { Model = "citizen_d", From = "cloth_cream", To = "leather" },
            ["Haas"] = new Look { Model = "citizen_b", From = "cloth_ochre", To = "leather", Size = .95f },
            ["Nela"] = new Look { Model = "citizen_c", Size = .95f },
            ["Greta"] = new Look { Model = "citizen_a", Size = .95f },
            ["Neighbour"] = new Look { Model = "citizen_c", From = "cloth_jacket", To = "cloth_teal" },
        };
        static readonly Dictionary<string, string> names = new Dictionary<string, string>
        {
            ["Clerk"] = "Clerk", ["Baker"] = "Baker", ["Child"] = "Child", ["Retiree"] = "Retiree", ["Student"] = "Student",
            ["Tourist"] = "Tourist", ["Neighbour"] = "Neighbour", ["Citizen"] = "Citizen", ["Nine"] = "Unit Nine", ["Haas"] = "Mr. Haas",
        };
        public static string Name(string who) => names.TryGetValue(who, out var n) ? Loc.T(n) : who;

        /// <summary>People of another country bring their own bodies. Null for somebody who is not from there.</summary>
        public static Func<string, Transform, NxModel> Foreign;
        public static NxModel Spawn(string who, Transform parent)
        {
            var guest = Foreign?.Invoke(who, parent);
            if (guest) return guest;
            if (who == "Nine")
            {
                var d = Kit.Spawn("creatures/cinder_hornet", parent);
                foreach (var c in d.GetComponentsInChildren<Collider>()) UnityEngine.Object.Destroy(c);
                return d;
            }
            string own = "heroes/"+who.ToLowerInvariant();
            looks.TryGetValue(who, out var l);
            if (Kit.Has(own)) return Kit.Spawn(own, parent);
            int n = 0;
            foreach (char c in who) n += c;
            string model = "heroes/"+(l?.Model ?? "citizen_"+"abcd"[n%4]);
            var m = Kit.Spawn(model, parent, s => l?.From != null && s == l.From ? Kit.Mat(l.To) : null);
            m.transform.localScale = Vector3.one*(l?.Size ?? 1);
            return m;
        }
    }

    /// <summary>A person of the story: stands, talks, looks at someone and walks along points.</summary>
    public sealed class Actor : MonoBehaviour
    {
        public string Who;
        public Rig Rig { get; private set; }
        public NxModel M { get; private set; }
        public float Speed = 2.4f;
        /// <summary>Pose while standing.</summary>
        public string Pose = "idle";
        readonly Queue<Vector3> way = new Queue<Vector3>();
        Action arrived;
        Vector3? look;
        float skip;
        float fallback = 1.62f;

        public static Actor Make(string who, Vector3 p, float yaw, Transform parent)
        {
            var go = new GameObject(who);
            go.transform.SetParent(parent, false);
            go.transform.SetPositionAndRotation(p, Quaternion.Euler(0, yaw, 0));
            var a = go.AddComponent<Actor>();
            a.Who = who;
            a.M = Cast.Spawn(who, go.transform);
            if (who == "Nine") a.M.transform.localPosition = Vector3.up*1.5f;
            else
            {
                a.Rig = Rig.On(a.M, who == "Juno" ? Gaits.Get("light") : Gaits.Get(who == "Vane" ? "mage" : "human").Vary(who.Length*31+who[0]));
                a.Rig.Play("idle", 0);
                a.Rig.Tick(.01f);
            }
            return a;
        }

        public bool Walking => way.Count > 0;
        public Vector3 Head => Rig && Rig.HeadBone ? Rig.HeadBone.position+Vector3.up*.08f : transform.position+Vector3.up*fallback;
        public void Look(Vector3 p) => look = p;
        public void Act(string clip, float seconds)
        {
            if (Rig) Rig.Do(clip);
            talk = clip == "talk" ? seconds : 0;
        }
        float talk;
        public void Quiet()
        {
            talk = 0;
            look = null;
        }
        /// <summary>Walk along the points, then call back.</summary>
        public void Walk(IEnumerable<Vector3> points, float speed, Action then = null)
        {
            way.Clear();
            foreach (var p in points) way.Enqueue(p);
            Speed = speed;
            arrived = then;
            look = null;
        }
        public void Walk(Vector3 p, float speed, Action then = null) => Walk(new[] { p }, speed, then);
        public void Halt()
        {
            way.Clear();
            arrived = null;
        }

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0) return;
            Vector3 p = transform.position;
            float v = 0;
            Vector3 face = look.HasValue ? Kit.Flat(look.Value-p) : Vector3.zero;
            if (way.Count > 0)
            {
                Vector3 d = Kit.Flat(way.Peek()-p);
                float step = Speed*dt;
                if (d.magnitude <= step+.08f)
                {
                    p = new Vector3(way.Peek().x, p.y, way.Peek().z);
                    way.Dequeue();
                    if (way.Count == 0)
                    {
                        transform.position = p;
                        var a = arrived;
                        arrived = null;
                        a?.Invoke();
                    }
                }
                else
                {
                    p += d.normalized*step;
                    v = Speed;
                    face = d;
                }
                if (Kit.Ground(p, out var g, 1.9f, 5)) p.y = Mathf.MoveTowards(p.y, g.point.y, dt*9);
                transform.position = p;
            }
            if (face.sqrMagnitude > .01f) transform.rotation = Kit.Damp(transform.rotation, Quaternion.LookRotation(face), 7, dt);
            talk -= dt;
            if (!Rig)
            {
                float busy = talk > 0 ? 9 : 2;
                M.transform.localPosition = Vector3.up*(1.5f+.07f*Mathf.Sin(Time.time*busy));
                return;
            }
            if (talk > 1 && !Rig.Acting) Rig.Do("talk");
            float far = (p-Cam.Position).sqrMagnitude;
            skip += dt;
            if (far > 1600 && skip < .06f || far > 14400) return;
            if (v > .1f) Rig.Move(v);
            else Rig.Play(Pose, .3f);
            Rig.Tick(skip);
            skip = 0;
        }
    }
}
