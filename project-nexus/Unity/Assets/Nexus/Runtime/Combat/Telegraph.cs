using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Shows and sounds the announcement of an attack. Every enemy goes through here, so that the same kind of attack always looks and sounds the same.
    /// Begin returns the seconds the enemy has to wait: the table in Core/Combat/Attacks.cs, a little longer when the hero cannot see it.
    /// Signs are pooled, follow the enemy and vanish with it. UI/Threats.cs draws the ones outside the picture at its edge.
    /// </summary>
    public sealed class Telegraph : MonoBehaviour
    {
        public sealed class Sign
        {
            public AttackDef Def;
            /// <summary>Who attacks: an enemy or a boss that is no Foe. Null for what is left behind.</summary>
            public Component By;
            public Transform At;
            public Vector3 Place, Dir;
            public float Age, Span, Size, Length;
            /// <summary>Was the enemy in the picture when it began?</summary>
            public bool Seen, Struck, Flat, Lane;
            /// <summary>Runs with the clock of the enemy, which cold slows down. A mark for something in the air does not.</summary>
            public bool Tied;
            /// <summary>Made in this frame: its time starts with the next one, like the clock of the enemy.</summary>
            internal bool New;
            /// <summary>Longest picture while it was shown. A stutter of the machine swallows part of any warning.</summary>
            internal float Hitch;
            internal Transform T;
            internal MeshRenderer R;
            /// <summary>Where the danger comes from.</summary>
            public Vector3 From => Flat && !By ? Place : Mid(By, Place);
        }
        static Vector3 Mid(Component c, Vector3 or) => !c ? or : c is ITarget t ? t.Center : c.transform.position;
        static float Tall(Component c) => c is Foe f ? f.Height : c is Mawgrid ? 7 : 1.5f;
        static float Wide(Component c) => c is ITarget t ? t.Radius : .5f;
        /// <summary>Still able to do what it announced?</summary>
        static bool Able(Component c) => c && (!(c is ITarget t) || t.Alive) && !(c is Foe f && f.Stunned && !f.Frozen);
        /// <summary>One announcement that ended in an attack, for the table of the test bot.</summary>
        public struct Record { public AttackDef Def; public float Waited, Planned, Hitch; public bool Seen; }

        public static readonly List<Sign> Live = new List<Sign>();
        public static readonly List<Record> Records = new List<Record>();
        /// <summary>Attacks that hurt without having been announced. Must stay empty.</summary>
        public static readonly List<string> Mute = new List<string>();
        static Telegraph me;
        static readonly int A = Shader.PropertyToID("_ColorA"), B = Shader.PropertyToID("_ColorB"), P = Shader.PropertyToID("_P");
        static readonly string[] cues = { "warn_melee", "warn_ranged", "warn_area", "warn_heavy", "warn_grab" };
        readonly Stack<Sign> free = new Stack<Sign>();
        MaterialPropertyBlock block;
        Material mat;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() { Live.Clear(); Records.Clear(); Mute.Clear(); me = null; }
        public static void Create(Transform root)
        {
            Live.Clear();
            me = Kit.Child(root, "Signs").gameObject.AddComponent<Telegraph>();
            me.block = new MaterialPropertyBlock();
            me.mat = Fx.Mat(26, Color.white, Color.white, Vector4.zero, .05f);
        }

        /// <summary>Colour of a kind. Follows the colour setting for weak colour vision; shape and sound differ anyway.</summary>
        public static Color Tone(Threat k) => k == Threat.Melee ? new Color(1, .98f, .92f) : k == Threat.Ranged ? Ui.Amber : k == Threat.Area ? Ui.Coral : k == Threat.Heavy ? Color.Lerp(Ui.Coral, Color.red, .35f) : new Color(.72f, .46f, 1);

        static bool InView(Vector3 p) => !Cam.View || Cam.OnScreen(p, out _);

        /// <summary>Announce an attack at the body of the enemy. Returns the seconds until it may hurt.</summary>
        public static float Begin(Component by, string id, Transform at = null, float span = -1)
        {
            var d = Attacks.Get(id);
            Vector3 mid = Mid(by, default);
            bool seen = InView(mid);
            float wait = span >= 0 ? span : Attacks.Wait(d, Settings.Difficulty, seen), tall = Tall(by);
            var s = Make(d, by, wait, seen);
            if (s != null)
            {
                s.At = at;
                s.Place = mid+Vector3.up*tall*.35f;
                s.Size = Mathf.Clamp(tall*.42f, .75f, 2.6f);
            }
            Cue(d, mid, 1);
            return wait;
        }
        /// <summary>Announce an area on the ground. The ring shows the true reach, the filling the time.</summary>
        public static float Mark(Component by, string id, Vector3 at, float radius = -1, float span = -1, bool sound = true, bool tied = false)
        {
            var d = Attacks.Get(id);
            bool seen = InView(Mid(by, at));
            float wait = span >= 0 ? span : Attacks.Wait(d, Settings.Difficulty, seen);
            if (Kit.Ground(at, out var g, 2, 12)) at = g.point;
            var s = Make(d, by, wait, seen);
            if (s != null)
            {
                s.Flat = true;
                s.Tied = tied;
                s.Place = at;
                s.Size = (radius > 0 ? radius : d.Radius)*2;
            }
            if (sound) Cue(d, at, 1);
            return wait;
        }
        /// <summary>Announce a lane that somebody will run down. The direction may still turn, see Aim.</summary>
        public static float Lane(Component by, string id, Vector3 dir, float length, float width, float span = -1)
        {
            var d = Attacks.Get(id);
            bool seen = InView(Mid(by, default));
            float wait = span >= 0 ? span : Attacks.Wait(d, Settings.Difficulty, seen);
            var s = Make(d, by, wait, seen);
            if (s != null)
            {
                s.Lane = true;
                s.Dir = dir;
                s.Length = length;
                s.Size = width;
            }
            return wait;
        }
        /// <summary>Turn the lane with the enemy until it has made up its mind.</summary>
        public static void Aim(Component by, Vector3 dir)
        {
            foreach (var s in Live) if (s.By == by && s.Lane) s.Dir = dir;
        }
        /// <summary>Move a mark on the ground while its place is not decided yet.</summary>
        public static void Shift(Component by, string id, Vector3 at)
        {
            foreach (var s in Live)
                if (s.By == by && s.Flat && s.Def.Id == id) s.Place = Kit.Ground(at, out var g, 2, 12) ? g.point : at;
        }
        /// <summary>Time of an event inside a clip, so that the sign ends exactly with the motion.</summary>
        public static float Moment(string clip, string what)
        {
            var c = AnimBank.Get(clip);
            if (c != null && c.events != null) foreach (var e in c.events) if (e.name == what) return e.t;
            return .4f;
        }
        /// <summary>Speed of a clip, held back where a faster one would come before anybody can answer.</summary>
        public static float Fair(string id, string clip, string what, float rate) => Mathf.Min(rate, Moment(clip, what)/(Attacks.Least(Attacks.Get(id))+.03f));     // two pictures to spare
        /// <summary>
        /// The attack is broken off. A ring for something that is in the air already stays, because that comes down all the same; air takes it away as well,
        /// for whoever takes the shells away.
        /// </summary>
        public static void Cancel(Component by, bool air = false)
        {
            for (int i = Live.Count-1; i >= 0; i--)
            {
                var s = Live[i];
                if (s.By == by && (air || !s.Flat || s.Tied || s.Lane)) me.Drop(i);
            }
        }
        /// <summary>The attack comes now. Keeps the record that the table of the test bot reads.</summary>
        public static void Strike(Component by, string id, Vector3? at = null)
        {
            // The oldest sign counts: an attack may show a star at the body first and its place on the ground later. Things that fall one after
            // the other belong to the nearest mark.
            Sign first = null;
            float best = 0;
            foreach (var s in Live)
            {
                if (s.By != by || s.Def.Id != id || s.Struck) continue;
                float off = at is Vector3 p ? Kit.Flat(s.Place-p).sqrMagnitude : 0;
                if (first == null || off < best) { first = s; best = off; }
                if (!s.Flat || !by) { s.Struck = true; if (!by) break; }
            }
            // A sign that ran out just before a late picture still was a warning. Its place decides, or the late shell takes the ring of the next one away.
            bool ended = last.By == by && last.Id == id && Time.time-last.End < .2f;
            if (first == null || ended && at is Vector3 q && Kit.Flat(last.Place-q).sqrMagnitude < best)
            {
                if (ended) { Note(new Record { Def = Attacks.Get(id), Waited = last.Age+Time.time-last.End, Planned = last.Span, Seen = last.Seen, Hitch = last.Hitch }); last.By = null; }
                else if (Game.Auto && Mute.Count < 60) Mute.Add(id);
                return;
            }
            first.Struck = true;
            Note(new Record { Def = first.Def, Waited = first.New ? 0 : first.Age+Time.deltaTime*(first.Tied && first.By is Foe f && f ? f.Tempo : 1), Planned = first.Span, Seen = first.Seen, Hitch = Mathf.Max(first.Hitch, Time.deltaTime) });
        }
        static (Component By, string Id, float End, float Age, float Span, float Hitch, bool Seen, Vector3 Place) last;
        static void Note(Record r) { if (Game.Auto && Records.Count < 4000) Records.Add(r); }

        static void Cue(AttackDef d, Vector3 at, float vol)
        {
            // Lower for heavy enemies: the size of the danger can be heard.
            float pitch = Mathf.Clamp(1.12f-d.Damage*.006f, .82f, 1.1f);
            Sfx.Play(cues[(int)d.Kind], at, vol, pitch, 11, .05f);
        }

        static Sign Make(AttackDef d, Component by, float span, bool seen)
        {
            if (!me) return null;
            if (Live.Count >= 40) me.Drop(0);
            var s = me.free.Count > 0 ? me.free.Pop() : me.New();
            s.Def = d;
            s.By = by;
            s.At = null;
            s.Age = 0;
            s.New = true;
            s.Hitch = Time.deltaTime;
            s.Span = Mathf.Max(.05f, span);
            s.Seen = seen;
            s.Struck = s.Flat = s.Lane = false;
            s.Tied = true;
            s.Length = 0;
            s.T.gameObject.SetActive(true);
            Live.Add(s);
            return s;
        }
        Sign New()
        {
            var t = Kit.Child(transform, "sign");
            t.gameObject.AddComponent<MeshFilter>().sharedMesh = Fx.Quad;
            var r = t.gameObject.AddComponent<MeshRenderer>();
            r.sharedMaterial = mat;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = false;
            return new Sign { T = t, R = r };
        }
        void Drop(int i)
        {
            var s = Live[i];
            s.T.gameObject.SetActive(false);
            s.By = null;
            s.At = null;
            free.Push(s);
            Live.RemoveAt(i);
        }

        void LateUpdate()
        {
            float dt = Time.deltaTime;
            var eye = Cam.View ? Cam.View.transform : null;
            for (int i = Live.Count-1; i >= 0; i--)
            {
                var s = Live[i];
                s.Hitch = Mathf.Max(s.Hitch, dt);
                if (s.New) s.New = false;       // a long frame would otherwise be counted here and not by the enemy
                else s.Age += dt*(s.Tied && s.By is Foe f && f ? f.Tempo : TimeField.Rate(s.From));
                // Ground marks outlive a fallen thrower, because something may still be on its way; signs at a body never do.
                bool gone = !s.Flat && !Able(s.By);
                if (gone || s.Age > s.Span+(s.Flat ? .09f : .12f))
                {
                    if (!gone && !s.Struck) last = (s.By, s.Def.Id, Time.time, s.Age, s.Span, s.Hitch, s.Seen, s.Place);
                    Drop(i);
                    continue;
                }
                Draw(s, eye);
            }
        }
        /// <summary>The hero stands between the camera and the enemy most of the time. A sign that would be behind the hero moves out beside the outline.</summary>
        static Vector3 Clear(Vector3 p, Transform eye, float r)
        {
            var h = Game.Hero;
            if (!h) return p;
            Vector3 a = eye.InverseTransformPoint(h.Center), b = eye.InverseTransformPoint(p);
            if (a.z < .5f || b.z < a.z) return p;
            float wide = .5f/a.z+r/b.z, off = b.x/b.z-a.x/a.z, up = b.y/b.z-a.y/a.z;
            if (Mathf.Abs(off) >= wide || Mathf.Abs(up) > 1.05f/a.z+r/b.z) return p;
            b.x = (a.x/a.z+(off < 0 ? -wide : wide))*b.z;
            return eye.TransformPoint(b);
        }
        void Draw(Sign s, Transform eye)
        {
            float k = Mathf.Clamp01(s.Age/s.Span), rim = .09f, near = 1;
            int kind = (int)s.Def.Kind;
            Color c = Tone(s.Def.Kind).linear;
            float bright = Access.Calm ? .9f : 1.5f;
            if (s.Lane)
            {
                Vector3 d = Kit.Flat(s.Dir).normalized, o = s.By.transform.position;
                if (d.sqrMagnitude < .5f) return;
                s.T.position = o+d*s.Length*.5f+Vector3.up*.12f;
                s.T.rotation = Quaternion.LookRotation(Vector3.down, Vector3.Cross(Vector3.up, d));
                s.T.localScale = new Vector3(s.Length, s.Size, 1);
                kind = 5;
                rim = s.Length/2.4f;
            }
            else if (s.Flat)
            {
                s.T.position = s.Place+Vector3.up*.09f;
                s.T.rotation = Quaternion.Euler(90, 0, 0);
                s.T.localScale = Vector3.one*s.Size;
                kind = 2;
                rim = Mathf.Clamp(.14f/s.Size, .012f, .06f)*2;
            }
            else
            {
                Vector3 p = s.At ? s.At.position : Mid(s.By, s.Place)+Vector3.up*Tall(s.By)*.35f;
                if (eye)
                {
                    Vector3 to = eye.position-p;
                    float far = to.magnitude;
                    // In front of the body, and never smaller than the eye can catch at a distance.
                    p += to/Mathf.Max(.1f, far)*Mathf.Min(Wide(s.By)+.25f, far*.4f);
                    // Close to the lens a sign would cover the one who strikes: it thins out there, the mark on the ground stays.
                    near = Mathf.Lerp(.28f, 1, Mathf.InverseLerp(2.2f, 6.5f, far));
                    s.T.position = Clear(p, eye, Mathf.Clamp(s.Size, far*.046f, far*.22f)*.4f);
                    s.T.rotation = eye.rotation;
                    s.T.localScale = Vector3.one*Mathf.Clamp(s.Size, far*.046f, far*.22f)*(1+.25f*Mathf.Max(0, .12f-s.Age)/.12f);
                }
            }
            block.Clear();
            Color a = c*bright;
            a.a = Mathf.Clamp01(s.Age*14)*Mathf.Clamp01((s.Span+.12f-s.Age)*9)*near;
            block.SetColor(A, a);
            block.SetColor(B, c*bright*.55f*near);
            block.SetVector(P, new Vector4(kind, k, rim, 0));
            s.R.SetPropertyBlock(block);
        }
    }
}
