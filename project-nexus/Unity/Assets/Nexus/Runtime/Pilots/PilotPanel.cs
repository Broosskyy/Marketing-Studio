using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>Keys and the few lines of text of the pilots. The panel asks the body what it can do, it knows no kind of being.</summary>
    [DefaultExecutionOrder(-30)]
    public sealed class PilotPanel : MonoBehaviour
    {
        public PilotField Field; Canvas canvas; Text name_, about, hint, note; Image health, energy; readonly List<(Text name, Image rest, GameObject root)> slots = new List<(Text, Image, GameObject)>(); PilotBody shown; float noteT; int count = -1;
        /// <summary>The bot drives the bodies itself.</summary>
        public static bool Hands = true; public static bool Text = true;
        readonly Image[] glass = new Image[3];      // behind the name, the keys and the notes
        static readonly string[] keys = { "skill1", "skill2", "skill3", "skill4", "ultimate", "grenade", "heal", "melee" };

        void Start()
        {
            canvas = Ui.Canvas(transform, "Pilot", 12); var t = canvas.transform; for (int i = 0; i < 3; i++) glass[i] = Hud.Glass(t); name_ = Ui.Text(t, "", 44, Ui.Cream, TextAnchor.LowerLeft, true, true, true).At(0, 0, 60, 128, 700, 56, 0, 0); about = Ui.Text(t, "", 24, Ui.Muted, TextAnchor.LowerLeft, false, false, true).At(0, 0, 60, 98, 900, 30, 0, 0);
            Image Bar(float y, Color c) { Ui.Flat(t, new Color(.03f, .045f, .065f, .62f)).At(0, 0, 60, y, 420, 12, 0, 0); var f = Ui.Flat(t, c).At(0, 0, 60, y, 420, 12, 0, 0); return f; } health = Bar(80, Ui.Cream); energy = Bar(62, Ui.Teal);
            hint = Ui.Text(t, "", 22, Ui.Cream, TextAnchor.UpperRight, false, false, true).At(1, 1, -60, -44, 1200, 30, 1, 1); note = Ui.Text(t, "", 28, Ui.Amber, TextAnchor.LowerCenter, false, true, true).At(.5f, 0, 0, 170, 900, 40, .5f, 0);
        }
        void OnDestroy() { if (canvas) Destroy(canvas.gameObject); }
        void Rebuild(PilotBody b)
        {
            shown = b; count = b.Being.Abilities.Count; foreach (var s in slots) Destroy(s.root); slots.Clear(); name_.text = b.Being.Name; about.text = Loc.F("{0}, {1} m, {2} kg", Loc.T(b.Being.Is.Name), Loc.N(b.Height, "0.0#"), Loc.N(b.Mass, "0.#"));
            for (int i = 0; i < count && i < keys.Length; i++)
            {
                var d = Abilities.Get(b.Being.Abilities[i]); var o = Ui.Box(canvas.transform, "slot").At(1, 0, -60, 62+(Mathf.Min(count, keys.Length)-1-i)*46, 420, 40, 1, 0); Ui.Flat(o, new Color(.03f, .045f, .065f, .62f)).Fill(); var r = Ui.Flat(o, new Color(.95f, .92f, .86f, .14f)).Fill(); r.R().pivot = new Vector2(0, .5f); Ui.Text(o, KeyCaps.Short(keys[i]), 22, Ui.Amber, TextAnchor.MiddleRight, false, true).At(1, .5f, -12, 0, 110, 36, 1, .5f); var n = Ui.Text(o, d == null ? "" : d.Name, 24, Ui.Cream).At(0, .5f, 14, 0, 290, 36, 0, .5f); slots.Add((n, r, o.gameObject));
            }
            hint.text = Loc.F("{0} next being   {1} next pilot   {2} back to the city", KeyCaps.Label("use"), KeyCaps.Label("form"), KeyCaps.Label("suit"));
        }
        void Update()
        {
            var b = Field.Mine; canvas.enabled = Text && b && !Hud.Blocking; if (!b) return; Hud.Behind(glass[0], 1, name_, about); Hud.Behind(glass[1], 1, hint, null); Hud.Behind(glass[2], 1, note, null); if (shown != b || count != b.Being.Abilities.Count) Rebuild(b); Scale(health, b.Health/b.Max); Scale(energy, b.Energy/100); for (int i = 0; i < slots.Count; i++) { var d = Abilities.Get(b.Being.Abilities[i]); Scale(slots[i].rest, d == null || d.Rest <= 0 ? 0 : b.Caster.Resting(d.Id)/d.Rest); }
            if ((noteT -= Time.unscaledDeltaTime) < 0) note.text = ""; if (!Hands || Hud.Blocking || !b.Alive) return;
            Vector2 m = Controls.Move; Quaternion q = Quaternion.Euler(0, Cam.Yaw, 0); b.Want = q*new Vector3(m.x, 0, m.y); b.Run = Controls.Held("boost"); if (Controls.Down("jump")) b.Jump = true; b.Hold = Controls.Held("jump"); Look(b);
            if (Controls.Down("fire")) Try(b, "strike"); for (int i = 0; i < slots.Count; i++) { if (Controls.Down(keys[i])) Try(b, b.Being.Abilities[i]); if (Controls.Up(keys[i])) b.Caster.LetGo(); }
            if (Controls.Down("use")) Field.Next(); else if (Controls.Down("form")) PilotField.Enter(Field.Pilot == "a" ? "b" : Field.Pilot == "b" ? "e" : Field.Pilot == "e" ? "f" : Field.Pilot == "f" ? "g" : "a"); else if (Controls.Down("suit")) Field.Leave();
            if (Field.Guests) Guide(Field.Guests);
        }
        /// <summary>Pilot E: the same scene in another picture language and at another hour.</summary>
        void Guide(Gathering g)
        {
            if (Controls.Down("reload")) { int k = (g.Painted ? 2 : 0)+(g.Fired ? 1 : 0); k = (k+1)%4; g.Speak(k > 1, (k & 1) == 1); Say(Loc.T(k == 0 ? "Picture language A, as built" : k == 1 ? "A, beings of the grid as fired clay" : k == 2 ? "Picture language B, painted" : "B, beings of the grid as fired clay")); }
            if (Controls.Down("swap")) { Nexus.Look.Hour = Nexus.Look.Hour < 13 ? 16.6f : Nexus.Look.Hour < 17 ? 19.2f : Nexus.Look.Hour < 20 ? 23 : 12.5f; Nexus.Look.Set(Sky.Clear, true); Say(Loc.F("Time of day: {0}", Loc.T(Nexus.Look.Hour < 13 ? "Midday" : Nexus.Look.Hour < 17 ? "Afternoon" : Nexus.Look.Hour < 20 ? "Dusk" : "Night"))); }
            if (note.text == "" && Controls.Move == Vector2.zero) note.text = Loc.F("{0} picture language   {1} time of day", KeyCaps.Label("reload"), KeyCaps.Label("swap"));
        }
        void Say(string s) { note.text = s; noteT = 2.4f; }
        static void Scale(Image i, float k) { var s = i.transform.localScale; s.x = Mathf.Clamp01(k); i.transform.localScale = s; }
        /// <summary>What the view points at: an opponent close to the middle of the picture, otherwise a place.</summary>
        void Look(PilotBody b)
        {
            var v = Cam.View.transform; PilotBody best = null; float score = 11; foreach (var x in Field.Bodies_) { if (x.Side == b.Side || !x.Alive) continue; Vector3 to = x.Aimable(v.position)-v.position; float a = Vector3.Angle(v.forward, to)-Mathf.Atan2(x.Radius, to.magnitude)*Mathf.Rad2Deg; if (a < score) { score = a; best = x; } }
            b.Foe = best; if (best) { b.Aim = best.Aimable(b.Center); return; } float far = 26*Sizes.Reach(b.Height)+b.Height; int n = Physics.RaycastNonAlloc(v.position, v.forward, hits, far+20, L.Sight, QueryTriggerInteraction.Ignore); float d = far; for (int i = 0; i < n; i++) if (hits[i].distance < d && !hits[i].collider.transform.IsChildOf(b.transform) && !b.C.Equals(hits[i].collider)) d = hits[i].distance; b.Aim = v.position+v.forward*d;
        }
        readonly RaycastHit[] hits = new RaycastHit[12];
        static readonly string[] why = { "", "It is too late for that.", "One thing at a time.", "Not ready yet.", "Not enough energy.", "This body has no place for it.", "This body cannot do that.", "Needs ground under the feet.", "Only in the air.", "Nobody to aim at.", "Too far away.", "Something is in the way." };
        void Try(PilotBody b, string id) { var no = b.Cast(id); if (no != CastNo.None && no != CastNo.Busy) { note.text = Loc.T(why[(int)no]); noteT = 1.4f; } }
    }

    /// <summary>The two doors: the Atelier and the start option -nexus-pilot a|b|e|f|g.</summary>
    public sealed class PilotDoor : MonoBehaviour
    {
        string pilot;
        /// <summary>The bot that plays every entry of the Atelier once must not be carried off by one of them.</summary>
        public static bool Bot;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Ask()
        {
            var a = System.Environment.GetCommandLineArgs(); int i = System.Array.IndexOf(a, "-nexus-pilot"); if (i >= 0 && i+1 < a.Length) Open(a[i+1]);
        }
        public static void Open(string pilot) { var d = new GameObject("PilotDoor").AddComponent<PilotDoor>(); d.pilot = pilot; DontDestroyOnLoad(d.gameObject); }
        IEnumerator Start()
        {
            if (Showroom.Inside) { Hud.Close(); Showroom.I.Leave(); } while (Game.State != Mode.Play || !Game.Hero || Showroom.Inside || Cam.Directing || Controls.Locked) yield return null;
            yield return new WaitForSecondsRealtime(.8f); PilotField.Enter(pilot); Destroy(gameObject);
        }
        /// <summary>Entries of the Atelier.</summary>
        public static void List(List<Showroom.Entry> to, string tab)
        {
            foreach (var (id, name, info) in new[] { ("a", "Pilot: six beings", "One body for every kind of being"), ("b", "Pilot: three against one", "Fantasy, geometry and technology with the same rules"), ("e", "Pilot: one picture", "City, blocks and grown stone, and everybody in the same light"), ("f", "Pilot: six abilities", "Six families through one door"), ("g", "Pilot: sizes", "From thirty centimetres to thirty metres") }) { string p = id; to.Add(new Showroom.Entry { Tab = tab, Name = name, Info = info, Effect = true, Size = 9, Run = () => { if (!Game.Auto || Bot) Open(p); } }); }
        }
    }
}
