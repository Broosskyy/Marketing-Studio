using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Finds the moving nodes of a building by their names: door_*, lift_* and spin_*.</summary>
    public static class Movers
    {
        public static void Attach(NxModel model, Vector3 place)
        {
            foreach (var t in model.nodes)
            {
                if (!t) continue;
                if (t.name.StartsWith("door_")) t.gameObject.AddComponent<Door>().Name = t.name;
                else if (t.name.StartsWith("spin_")) t.gameObject.AddComponent<Spin>();
                else if (t.name.StartsWith("lift_") && !t.name.EndsWith("_top"))
                {
                    var top = model.Node(t.name+"_top");
                    if (top) t.gameObject.AddComponent<Lift>().Setup(top);
                }
            }
        }
    }

    /// <summary>
    /// Door leaf that swings away from whoever comes near. Missions can lock a door by its node name, also while its building is not loaded:
    /// Door.Lock("door_vault"), Door.Unlock("door_vault").
    /// </summary>
    public sealed class Door : MonoBehaviour
    {
        const float Reach = 2.9f, Swing = 100, Speed = 190;
        static readonly HashSet<string> locked = new HashSet<string>();
        static readonly List<Door> all = new List<Door>();
        public string Name;
        Quaternion rest;
        float open, want, look;
        Vector3 middle;
        Collider[] solid;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset()
        {
            locked.Clear();
            all.Clear();
        }

        public static void Lock(string name) => locked.Add(name);
        public static void Unlock(string name) => locked.Remove(name);
        public static bool Locked(string name) => locked.Contains(name);
        public static Door Find(string name) => all.Find(d => d && d.Name == name);
        public bool Open => open > 60 || open < -60;

        void Start()
        {
            all.Add(this);
            rest = transform.localRotation;
            solid = GetComponentsInChildren<Collider>();
            var r = GetComponentInChildren<Renderer>();
            middle = r ? transform.InverseTransformPoint(r.bounds.center) : Vector3.up;
        }

        void OnDestroy() => all.Remove(this);

        void Update()
        {
            look -= Time.deltaTime;
            if (look <= 0)
            {
                look = .12f;
                Decide();
            }
            if (Mathf.Approximately(open, want)) return;
            open = Mathf.MoveTowards(open, want, Speed*Time.deltaTime);
            transform.localRotation = rest*Quaternion.Euler(0, open, 0);
        }

        void Decide()
        {
            var h = Game.Hero;
            Vector3 mid = Middle();
            if (!h || (h.transform.position-mid).sqrMagnitude > 900) return;
            float near = Locked(Name) ? 99 : Kit.Flat(h.transform.position-mid).magnitude;
            if (Mathf.Abs(h.transform.position.y+1.1f-mid.y) > 2.4f) near = 99;
            bool was = want != 0;
            if (!was && near < Reach) want = Away(h.transform.position, mid);
            else if (was && near > Reach+1.6f) want = 0;
            if (was == (want != 0)) return;
            Sfx.Play("door_car", mid, .4f);
            foreach (var c in solid) c.enabled = want == 0;
        }

        /// <summary>Centre of the closed leaf, no matter how far it stands open.</summary>
        Vector3 Middle()
        {
            var parent = transform.parent ? transform.parent.rotation : Quaternion.identity;
            return transform.position+parent*rest*Vector3.Scale(middle, transform.lossyScale);
        }

        /// <summary>Opening angle whose free edge moves to the side opposite of the visitor.</summary>
        float Away(Vector3 from, Vector3 mid)
        {
            var parent = transform.parent ? transform.parent.rotation : Quaternion.identity;
            Vector3 arm = Kit.Flat(mid-transform.position);
            Vector3 turned = Quaternion.Euler(0, 30, 0)*arm;
            float side = Vector3.Dot(turned-arm, Kit.Flat(from-mid));
            return side < 0 ? Swing : -Swing;
        }
    }

    /// <summary>Lift platform between its place and the socket above. Goes when used, also calls from the other floor.</summary>
    public sealed class Lift : Mover
    {
        const float Speed = 3.4f;
        Vector3 low, high;
        bool up;
        float at;
        readonly List<Use> uses = new List<Use>();
        public bool Moving => at > 0 && at < 1;
        public bool Up => at >= 1;

        public void Setup(Transform top)
        {
            low = transform.localPosition;
            high = new Vector3(low.x, top.localPosition.y, low.z);
            var body = gameObject.AddComponent<Rigidbody>();
            body.isKinematic = true;
            var parent = transform.parent;
            uses.Add(Use.Add(Vector3.up, 1.9f, () => Loc.T(up ? "Lift: go down" : "Lift: go up"), Go, () => !Moving, transform));
            uses.Add(Use.Add(low+Vector3.up, 3.2f, () => Loc.T("Call the lift"), Go, () => !Moving && up, parent));
            uses.Add(Use.Add(high+Vector3.up, 3.2f, () => Loc.T("Call the lift"), Go, () => !Moving && !up, parent));
        }

        void OnDestroy()
        {
            foreach (var u in uses) u.Remove();
        }

        public void Go()
        {
            up = !up;
            Sfx.Play("platform_pad", transform.position, .5f, .7f);
        }

        void Update()
        {
            float want = up ? 1 : 0;
            if (at == want) return;
            float way = Mathf.Max(.1f, Mathf.Abs(high.y-low.y)*transform.lossyScale.y);
            at = Mathf.MoveTowards(at, want, Speed/way*Time.deltaTime);
            transform.localPosition = Vector3.Lerp(low, high, Mathf.SmoothStep(0, 1, at));
        }
    }

    /// <summary>Slowly turning show piece.</summary>
    public sealed class Spin : MonoBehaviour
    {
        void Update() => transform.Rotate(0, 14*Time.deltaTime, 0, Space.Self);
    }

    /// <summary>The metro: pavilions in three quarters share one platform hall, trains leave from there to the other two.</summary>
    public sealed class Travel : MonoBehaviour
    {
        static readonly (string id, string name)[] stops =
        {
            ("metro_station", "Station Square"),
            ("metro_core", "Concord Plaza"),
            ("metro_tech", "Observatory Quarter")
        };
        string from = "metro_core";

        public static void Create(Transform root)
        {
            if (!World.Has("metro_in")) return;
            var t = new GameObject("Metro").AddComponent<Travel>();
            t.transform.SetParent(root, false);
            t.Fill();
        }

        void Fill()
        {
            foreach (var s in stops)
            {
                string id = s.id;
                Use.Add(World.At(id)+Vector3.up, 3.2f, () => Loc.T("Metro: go down"), () => Down(id));
                Mark.Add(id, Loc.F("Metro: {0}", Loc.T(s.name)), "goal", World.At(id), new Color(.45f, .85f, .8f));
            }
            Use.Add(World.At("metro_in")+Vector3.up, 3, () => Loc.F("Stairs up to {0}", Loc.T(Title(from))), () => Leave(from));
            Use.Add(World.At("metro_out")+Vector3.up, 3, () => Loc.F("Stairs up to {0}", Loc.T(Title(from))), () => Leave(from));
            Vector3 c = World.At("metro_center")+Vector3.up;
            Use.Add(c+new Vector3(-2.5f, 0, -8), 3.2f, () => Loc.F("Train to {0}", Loc.T(Title(Other(1)))), () => Leave(Other(1)));
            Use.Add(c+new Vector3(-2.5f, 0, 8), 3.2f, () => Loc.F("Train to {0}", Loc.T(Title(Other(2)))), () => Leave(Other(2)));
        }

        static int Index(string id) => System.Array.FindIndex(stops, s => s.id == id);
        static string Title(string id) => stops[Index(id)].name;
        string Other(int step) => stops[(Index(from)+step)%stops.Length].id;

        void Down(string id)
        {
            from = id;
            Go("metro_in", 1.5f);
        }

        void Leave(string id) => Go(id, 1.2f);

        static void Go(string anchor, float ahead)
        {
            var h = Game.Hero;
            if (!h || h.Riding) return;
            Hud.Fade(() =>
            {
                Quaternion q = Quaternion.Euler(0, World.Yaw(anchor), 0);
                h.Teleport(World.On(anchor)+q*Vector3.forward*ahead+Vector3.up*.1f, World.Yaw(anchor));
                h.Safe = h.transform.position;
            });
        }
    }
}
