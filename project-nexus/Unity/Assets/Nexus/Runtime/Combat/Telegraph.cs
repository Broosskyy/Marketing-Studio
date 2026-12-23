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
            public Foe By;
            public Transform At;
            public Vector3 Place, Dir;
            public float Age, Span, Size, Length;
            /// <summary>Was the enemy in the picture when it began?</summary>
            public bool Seen, Struck, Flat, Lane;
            internal Transform T;
            internal MeshRenderer R;
            /// <summary>Where the danger comes from.</summary>
            public Vector3 From => By ? By.Center : Place;
        }
        /// <summary>One announcement that ended in an attack, for the table of the test bot.</summary>
        public struct Record { public AttackDef Def; public float Waited, Planned; public bool Seen; }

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
        public static float Begin(Foe by, string id, Transform at = null, float span = -1)
        {
            var d = Attacks.Get(id);
            bool seen = InView(by.Center);
            float wait = span >= 0 ? span : Attacks.Wait(d, Settings.Difficulty, seen);
            var s = Make(d, by, wait, seen);
            if (s != null)
            {
                s.At = at;
                s.Place = by.Center+Vector3.up*by.Height*.35f;
                s.Size = Mathf.Clamp(by.Height*.42f, .75f, 2.6f);
            }
            Cue(d, by.Center, 1);
            return wait;
        }
        /// <summary>Announce an area on the ground. The ring shows the true reach, the filling the time.</summary>
        public static float Mark(Foe by, string id, Vector3 at, float radius = -1, float span = -1, bool sound = true)
        {
            var d = Attacks.Get(id);
            bool seen = InView(by ? by.Center : at);
            float wait = span >= 0 ? span : Attacks.Wait(d, Settings.Difficulty, seen);
            if (Kit.Ground(at, out var g, 2, 12)) at = g.point;
            var s = Make(d, by, wait, seen);
            if (s != null)
            {
                s.Flat = true;
                s.Place = at;
                s.Size = (radius > 0 ? radius : d.Radius)*2;
            }
            if (sound) Cue(d, at, 1);
            return wait;
        }
        /// <summary>Announce a lane that somebody will run down. The direction may still turn, see Aim.</summary>
        public static float Lane(Foe by, string id, Vector3 dir, float length, float width, float span = -1)
        {
            var d = Attacks.Get(id);
            bool seen = InView(by.Center);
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
        public static void Aim(Foe by, Vector3 dir)
        {
            foreach (var s in Live) if (s.By == by && s.Lane) s.Dir = dir;
        }
        /// <summary>The enemy was stopped: the sign goes, nothing will come.</summary>
        public static void Cancel(Foe by)
        {
            for (int i = Live.Count-1; i >= 0; i--) if (Live[i].By == by) me.Drop(i);
        }
        /// <summary>The attack comes now. Keeps the record that the table of the test bot reads.</summary>
        public static void Strike(Foe by, string id)
        {
            for (int i = Live.Count-1; i >= 0; i--)
            {
                var s = Live[i];
                if (s.By != by || s.Def.Id != id || s.Struck) continue;
                s.Struck = true;
                Note(new Record { Def = s.Def, Waited = s.Age, Planned = s.Span, Seen = s.Seen });
                return;
            }
            if (Game.Auto && Mute.Count < 60) Mute.Add(id);
        }
        static void Note(Record r) { if (Game.Auto && Records.Count < 4000) Records.Add(r); }

        static void Cue(AttackDef d, Vector3 at, float vol)
        {
            // Lower for heavy enemies: the size of the danger can be heard.
            float pitch = Mathf.Clamp(1.12f-d.Damage*.006f, .82f, 1.1f);
            Sfx.Play(cues[(int)d.Kind], at, vol, pitch, 11, .05f);
        }

        static Sign Make(AttackDef d, Foe by, float span, bool seen)
        {
            if (!me) return null;
            if (Live.Count >= 40) me.Drop(0);
            var s = me.free.Count > 0 ? me.free.Pop() : me.New();
            s.Def = d;
            s.By = by;
            s.At = null;
            s.Age = 0;
            s.Span = Mathf.Max(.05f, span);
            s.Seen = seen;
            s.Struck = s.Flat = s.Lane = false;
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
                s.Age += dt;
                // Ground marks outlive a fallen thrower only when something is still on its way; signs at a body never do.
                bool gone = !s.Flat && (!s.By || !s.By.Alive || s.By.Stunned);
                if (gone || s.Age > s.Span+(s.Flat ? .06f : .12f)) { Drop(i); continue; }
                Draw(s, eye);
            }
        }
        void Draw(Sign s, Transform eye)
        {
            float k = Mathf.Clamp01(s.Age/s.Span), rim = .09f;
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
                Vector3 p = s.At ? s.At.position : s.By.Center+Vector3.up*s.By.Height*.35f;
                if (eye)
                {
                    Vector3 to = eye.position-p;
                    float far = to.magnitude;
                    // In front of the body, and never smaller than the eye can catch at a distance.
                    p += to/Mathf.Max(.1f, far)*Mathf.Min(s.By.Radius+.25f, far*.4f);
                    s.T.position = p;
                    s.T.rotation = eye.rotation;
                    s.T.localScale = Vector3.one*Mathf.Clamp(s.Size, far*.035f, far*.22f)*(1+.25f*Mathf.Max(0, .12f-s.Age)/.12f);
                }
                if (kind == 2) kind = 1;
            }
            block.Clear();
            Color a = c*bright;
            a.a = Mathf.Clamp01(s.Age*14)*Mathf.Clamp01((s.Span+.12f-s.Age)*9);
            block.SetColor(A, a);
            block.SetColor(B, c*bright*.55f);
            block.SetVector(P, new Vector4(kind, k, rim, 0));
            s.R.SetPropertyBlock(block);
        }
    }
}
