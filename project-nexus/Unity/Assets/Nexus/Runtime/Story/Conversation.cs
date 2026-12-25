using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>
    /// A staged conversation: camera on the speaker, subtitles, answers with keys, pad or touch. One line can be skipped with jump or interact, the whole talk with pause.
    /// The UI area may draw the answers itself: switch <see cref="Panel"/> off and use <see cref="Asking"/>, <see cref="Left"/>, <see cref="Mark"/> and <see cref="Pick"/>.
    /// </summary>
    [DefaultExecutionOrder(150)]
    public sealed class Conversation : MonoBehaviour
    {
        public static Conversation I;
        /// <summary>Draw the built-in answer panel.</summary>
        public static bool Panel = true;
        public static bool Active => I && I.runner != null;
        public static Question Asking { get; private set; }
        /// <summary>Remaining time for a timed answer, 1 to 0. Always 1 without a limit.</summary>
        public static float Left { get; private set; } = 1;
        public static int Mark { get; private set; }
        /// <summary>Id of the talk that is on, for tests.</summary>
        public static string Id { get; private set; }

        TalkRunner runner;
        List<Actor> cast;
        Action after;
        Line line;
        float t, need;
        int count;
        bool rush;
        string lastOther;
        float side = 1;
        AudioSource voice;
        ChoicePanel panel;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset()
        {
            I = null;
            Asking = null;
        }

        public static void Create(Transform root)
        {
            I = new GameObject("Conversation").AddComponent<Conversation>();
            I.transform.SetParent(root, false);
            I.voice = I.gameObject.AddComponent<AudioSource>();
            I.voice.playOnAwake = false;
            I.panel = ChoicePanel.Make(I.transform);
            Asking = null;
        }

        public static void Play(Talk talk, List<Actor> cast, Action then)
        {
            if (talk == null)
            {
                Debug.LogError("Nexus: missing talk");
                then?.Invoke();
                return;
            }
            Cancel();
            Radio.Silence();
            I.runner = new TalkRunner(talk, Director.C);
            Id = talk.Id;
            I.cast = cast;
            I.after = then;
            I.count = 0;
            I.rush = false;
            I.lastOther = null;
            I.side = Kit.Chance(.5f) ? 1 : -1;
            foreach (var a in cast) if (a.Who != "Juno") { I.lastOther = a.Who; break; }
            I.Stand();
            I.Next();
        }

        /// <summary>Breaks off without calling back.</summary>
        public static void Cancel()
        {
            if (!Active) return;
            I.runner = null;
            I.after = null;
            I.End();
        }

        /// <summary>Juno lands and turns to whoever is closest.</summary>
        void Stand()
        {
            var h = Game.Hero;
            if (Vehicle.Now) Vehicle.Now.Exit();
            Actor near = null;
            foreach (var a in cast) if (a && (!near || (a.transform.position-h.transform.position).sqrMagnitude < (near.transform.position-h.transform.position).sqrMagnitude)) near = a;
            if (!near)
            {
                if (h.Flying && Kit.Ground(h.transform.position, out var g, 1, 200)) h.Teleport(g.point+Vector3.up*.05f, h.transform.eulerAngles.y);
                return;
            }
            Vector3 d = Kit.Flat(h.transform.position-near.transform.position);
            Vector3 dir = d.sqrMagnitude > .04f ? d.normalized : near.transform.forward;
            Vector3 p = near.transform.position+dir*Mathf.Clamp(d.magnitude, 1.5f, 2.3f);
            if (Kit.Ground(p, out var hit, 1.6f, 4)) p = hit.point;
            float yaw = Mathf.Atan2(-dir.x, -dir.z)*Mathf.Rad2Deg;
            h.Guns.Holster();
            h.Teleport(p+Vector3.up*.05f, yaw);
            foreach (var a in cast) if (a) a.Look(h.transform.position);
        }

        Transform Body(string who)
        {
            if (who == "Juno" || who == "Halcyon") return Game.Hero.transform;
            foreach (var a in cast) if (a && a.Who == who) return a.transform;
            return null;
        }
        Vector3 Head(string who)
        {
            if (who == "Juno" || who == "Halcyon") return Game.Hero.Rig.HeadBone.position+Vector3.up*.08f;
            foreach (var a in cast) if (a && a.Who == who) return a.Head;
            return Game.Hero.Rig.HeadBone.position;
        }

        void Next()
        {
            line = runner.Next();
            if (line == null)
            {
                var a = after;
                runner = null;
                after = null;
                End();
                a?.Invoke();
                return;
            }
            t = 0;
            Left = 1;
            if (line.Ask != null)
            {
                rush = false;
                Asking = line.Ask;
                Mark = 0;
                need = line.Ask.Seconds;
                voice.Stop();
                panel.Show(line.Ask);
                Film("Juno", Framing.Close, 999);
                return;
            }
            string who = line.Who;
            string text = Loc.T(line.Text);
            need = Reading.Seconds(text);
            var clip = Resources.Load<AudioClip>("Voice/"+Loc.Language+"/"+line.Voice);
            if (clip)
            {
                need = Mathf.Max(need*.6f, clip.length+.25f);
                voice.clip = clip;
                voice.volume = Sfx.Effects;
                voice.Play();
            }
            if (rush) need = .02f;
            Hud.Say(Cast.Name(who), text, need+.3f);
            var body = Body(who);
            if (!rush && body && who != "Halcyon") Speak(body, who, need);
            Film(body ? who : lastOther ?? "Juno", line.Frame, need+.1f);
            if (body && who != "Juno" && who != "Halcyon") lastOther = who;
            count++;
        }

        void Speak(Transform body, string who, float seconds)
        {
            if (who == "Juno") Game.Hero.Rig.Do(line.Act ?? "talk", 1, true);
            else body.GetComponent<Actor>().Act(line.Act ?? "talk", seconds);
            body.gameObject.SendMessage("Speak", seconds, SendMessageOptions.DontRequireReceiver);
        }

        /// <summary>Camera position for a speaker. The camera never changes the side of the two people within a talk.</summary>
        void Film(string who, Framing f, float seconds)
        {
            Vector3 s = Head(who);
            string partner = who == "Juno" || who == "Halcyon" ? lastOther : "Juno";
            Transform sb = Body(who) ? Body(who) : Game.Hero.transform;
            bool two = partner != null && Body(partner);
            Vector3 o = two ? Head(partner) : s+sb.forward*2;
            Vector3 d = Kit.Flat(o-s);
            d = d.sqrMagnitude > .01f ? d.normalized : sb.forward;
            Vector3 right = Vector3.Cross(Vector3.up, d)*side*(who == "Juno" || who == "Halcyon" ? -1 : 1);
            if (f == Framing.Auto) f = !two || count%3 == 2 ? Framing.Close : Framing.Over;
            if (f == Framing.Over && !two) f = Framing.Close;
            var shot = new Cam.Shot { Time = seconds };
            if (f == Framing.Wide)
            {
                Vector3 mid = (s+o)*.5f;
                shot.A = mid+right*4.6f+Vector3.up*.5f-d*.8f;
                shot.B = mid+right*4.0f+Vector3.up*.35f-d*.3f;
                shot.LookA = shot.LookB = mid-Vector3.up*.25f;
                shot.FovA = shot.FovB = 42;
            }
            else if (f == Framing.Over)
            {
                shot.A = o+d*.95f+right*.52f+Vector3.up*.12f;
                shot.B = o+d*.85f+right*.48f+Vector3.up*.10f;
                shot.LookA = shot.LookB = s-Vector3.up*.06f;
                shot.FovA = 34;
                shot.FovB = 32;
            }
            else
            {
                shot.A = s+d*1.35f+right*.55f-Vector3.up*.02f;
                shot.B = s+d*1.2f+right*.48f;
                shot.LookA = shot.LookB = s-Vector3.up*.04f;
                shot.FovA = 33;
                shot.FovB = 30;
            }
            // A wall right behind the camera would push it into the face. Then the other shoulder is the better one.
            if (Room(shot.LookA, shot.A) < .8f)
            {
                Vector3 n = right.normalized, a = shot.A-n*2*Vector3.Dot(shot.A-shot.LookA, n), b = shot.B-n*2*Vector3.Dot(shot.B-shot.LookB, n);
                if (Room(shot.LookA, a) > Room(shot.LookA, shot.A)) { shot.A = a; shot.B = b; }
            }
            shot.A = Clear(shot.LookA, shot.A);
            shot.B = Clear(shot.LookB, shot.B);
            // Never closer than an arm to a head: in a narrow place both are seen from further away, from the side that has the most room.
            if (Mathf.Min(Mathf.Min((shot.A-s).magnitude, (shot.B-s).magnitude), Mathf.Min((shot.A-o).magnitude, (shot.B-o).magnitude)) < .9f)
            {
                Vector3 mid = (s+o)*.5f, best = shot.A; float far = 0;
                for (int i = 0; i < 6; i++)
                {
                    Vector3 to = Clear(mid, mid+Quaternion.AngleAxis(new[] { 0, 180, 40, -40, 140, -140 }[i], Vector3.up)*right.normalized*3.6f+Vector3.up*(i < 2 ? .4f : .7f));
                    float m = Mathf.Min((to-s).magnitude, (to-o).magnitude);
                    if (m > far+.15f) { far = m; best = to; }
                }
                shot.A = best;
                shot.B = Vector3.Lerp(best, mid, .06f);
                shot.LookA = shot.LookB = Vector3.Lerp(mid, s, .35f)-Vector3.up*.12f;
                shot.FovA = 44;
                shot.FovB = 42;
            }
            Face = s;
            Cam.Direct(null, shot);
        }
        /// <summary>Head of whoever speaks. Lamps right beside it are turned down meanwhile.</summary>
        public static Vector3 Face { get; private set; }
        /// <summary>Share of the way to the camera that is free.</summary>
        static float Room(Vector3 from, Vector3 to) => (Clear(from, to)-from).magnitude/Mathf.Max(.01f, (to-from).magnitude);
        static Vector3 Clear(Vector3 from, Vector3 to)
        {
            Vector3 d = to-from;
            float m = d.magnitude;
            return Physics.SphereCast(from, .15f, d/m, out var h, m, L.Sight, QueryTriggerInteraction.Ignore) ? from+d/m*Mathf.Max(.5f, h.distance-.05f) : to;
        }

        void Update()
        {
            if (runner == null) return;
            float dt = Time.deltaTime;
            t += dt;
            foreach (var a in cast) if (a) a.Look(Game.Hero.transform.position);
            if (Asking != null)
            {
                Answering();
                return;
            }
            if (Controls.Raw("pause")) rush = true;
            bool skip = !Cam.Directing || Controls.Raw("use") || Controls.Raw("fire") || rush;
            if (!skip && t < need) return;
            voice.Stop();
            Next();
        }

        void Answering()
        {
            var q = Asking;
            if (!Cam.Directing) Film("Juno", Framing.Close, 999);
            Left = q.Seconds > 0 ? Mathf.Clamp01(1-t/q.Seconds) : 1;
            int n = q.Options.Length;
            for (int i = 0; i < n; i++)
            {
                if (!Controls.Raw("skill"+(i+1))) continue;
                Pick(i);
                return;
            }
            if (Controls.Raw("suit") || Controls.Raw("swap")) Mark = (Mark+1)%n;
            if (Controls.Raw("form")) Mark = (Mark+n-1)%n;
            if (t > .35f && (Controls.Raw("use") || Controls.Raw("jump")))
            {
                Pick(Mark);
                return;
            }
            if (q.Seconds > 0 && t >= q.Seconds) Pick(Array.FindIndex(q.Options, o => o.Id == q.Default));
        }

        public static void Pick(int i)
        {
            var q = Asking;
            if (q == null || i < 0 || i >= q.Options.Length) return;
            Asking = null;
            I.panel.Hide();
            Sfx.Ui("ui_click");
            I.runner.Answer(q, q.Options[i].Id);
            var o = q.Options[i];
            string text = Loc.T(o.Text);
            I.t = 0;
            I.need = Reading.Seconds(text);
            I.line = new Line { Who = "Juno", Text = o.Text };
            Hud.Say("Juno", text, I.need+.3f);
            I.Speak(Game.Hero.transform, "Juno", I.need);
            I.Film("Juno", Framing.Close, I.need+.1f);
        }

        void End()
        {
            Asking = null;
            panel.Hide();
            voice.Stop();
            Hud.Say("", "", 0);
            Game.Hero.Rig.Cancel();
            foreach (var a in cast) if (a) a.Quiet();
            Cam.Skip();
            Id = null;
        }
    }

    /// <summary>Two or three answers above the subtitles.</summary>
    public sealed class ChoicePanel : MonoBehaviour
    {
        readonly List<Ui.Btn> rows = new List<Ui.Btn>();
        RectTransform box;
        Image bar, back;
        Text title;

        public static ChoicePanel Make(Transform root)
        {
            var c = Ui.Canvas(root, "answers", 30);
            var p = c.gameObject.AddComponent<ChoicePanel>();
            // On a phone an answer is as high as a finger needs.
            float high = Device.Small ? 98 : 78;
            p.box = Ui.Box(c.transform, "answers").At(.5f, 0, 0, Device.Small ? 24 : 130, 1060, high*3+66, .5f, 0);
            p.back = Hud.Glass(p.box);
            p.title = Ui.Text(p.box, "", 26, Ui.Amber, TextAnchor.LowerCenter, true, true, true).At(.5f, 1, 0, 8, 1000, 34, .5f, 0);
            var back = Ui.Flat(p.box, new Color(1, 1, 1, .16f)).At(.5f, 1, 0, -2, 1040, 4, .5f, 1);
            p.bar = Ui.Flat(back.transform, Ui.Amber).Fill();
            p.bar.R().pivot = new Vector2(.5f, .5f);
            for (int i = 0; i < 3; i++)
            {
                int k = i;
                var b = Ui.Button(p.box, "", () => Conversation.Pick(k), null, 27);
                b.Bg.At(.5f, 1, 0, -16-i*(high+10), 1040, high, .5f, 1);
                b.Label.Wrap();
                p.rows.Add(b);
            }
            p.box.gameObject.SetActive(false);
            return p;
        }
        public void Show(Question q)
        {
            if (!Conversation.Panel) return;
            box.gameObject.SetActive(true);
            title.text = "JUNO";
            bar.transform.parent.gameObject.SetActive(q.Seconds > 0);
            for (int i = 0; i < rows.Count; i++)
            {
                bool on = i < q.Options.Length;
                rows[i].B.gameObject.SetActive(on);
                if (on) rows[i].Label.text = (TouchPad.On ? "" : KeyCaps.Short("skill"+(i+1))+"    ")+Loc.T(q.Options[i].Text);
            }
        }
        public void Hide() => box.gameObject.SetActive(false);
        void Update()
        {
            if (!box.gameObject.activeSelf) return;
            bar.transform.localScale = new Vector3(Conversation.Left, 1, 1);
            Hud.Behind(back, 1, title, null);
            bar.color = Conversation.Left < .3f ? Ui.Coral : Ui.Amber;
            for (int i = 0; i < rows.Count; i++) rows[i].Mark(i == Conversation.Mark);
        }
    }

    /// <summary>Voices in Juno's ear: lines one after the other while the game goes on.</summary>
    public sealed class Radio : MonoBehaviour
    {
        static Radio me;
        readonly Queue<(Talk talk, Action then)> waiting = new Queue<(Talk, Action)>();
        TalkRunner now;
        Action then;
        float t;
        public static bool Busy => me && me.now != null;

        public static void Create(Transform root)
        {
            me = new GameObject("Radio").AddComponent<Radio>();
            me.transform.SetParent(root, false);
        }
        public static void Play(Talk talk, Action then = null)
        {
            if (talk == null) Debug.LogError("Nexus: missing radio talk");
            else me.waiting.Enqueue((talk, then));
        }
        public static void Silence()
        {
            if (!me) return;
            me.waiting.Clear();
            me.now = null;
            me.then = null;
        }
        void Update()
        {
            if (Conversation.Active) return;
            t -= Time.deltaTime;
            if (t > 0) return;
            if (now == null)
            {
                if (waiting.Count == 0) return;
                var w = waiting.Dequeue();
                now = new TalkRunner(w.talk, Director.C);
                then = w.then;
            }
            var l = now.Next();
            while (l != null && l.Ask != null) l = now.Next();
            if (l == null)
            {
                var a = then;
                now = null;
                then = null;
                a?.Invoke();
                return;
            }
            string s = Loc.T(l.Text);
            t = Reading.Seconds(s);
            Hud.Say(Cast.Name(l.Who), s, t+.2f);
            if (l.Who == "Juno") Game.Hero.gameObject.SendMessage("Speak", t, SendMessageOptions.DontRequireReceiver);
        }
    }
}
