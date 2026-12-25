using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Who lives in Harrenmark. People with a name stand where their day puts them and change the place only when nobody looks. Everybody else is a small crowd
    /// on the lines called walk_, made of the bodies of the city in the clothes of this country.
    /// </summary>
    public sealed partial class Harren
    {
        sealed class Soul { public HarrenFolk.Person P; public Actor A; public HarrenFolk.Stay S; public bool Out; }
        readonly List<Soul> souls = new List<Soul>();
        readonly List<Actor> talking = new List<Actor>(2);
        Crowd crowd;
        float soulNext, sceneNext = 14;
        int soulTurn;

        public static Actor Person(string id) { if (I) foreach (var s in I.souls) if (s.P.Id == id) return s.A; return null; }

        // ---------------------------------------------------------------- clothes
        static NxModel Dressed(string who, Transform parent)
        {
            var p = HarrenFolk.Get(who);
            if (p == null) return null;
            var look = new PersonLook { name = who, body = p.Body, hair = p.Hair, wear = p.Wear, skin = p.Skin, hairColour = p.HairColour, eyes = p.Eyes, height = Mathf.Clamp(p.Height, .94f, 1.06f) };
            // The same name always gets the same face.
            var r = new System.Random(who.Length*131+who[0]*7+who[1]); foreach (var s in PersonLook.Sliders) look.Slider(s.Id, (float)((r.NextDouble()+r.NextDouble())-1)*.75f);
            var m = Persona.Spawn(look, parent);
            Wear(m, p.Garb);
            if (p.Height < .94f) m.transform.localScale = Vector3.one*p.Height;
            return m;
        }
        /// <summary>Puts pieces on: one word per piece, the colour behind the colon.</summary>
        public static void Wear(NxModel m, string garb)
        {
            foreach (var word in garb.Split(' '))
            {
                int k = word.IndexOf(':'); string w = k < 0 ? word : word.Substring(0, k); var c = Garb.Cloth(k < 0 ? 0 : word[k+1]-'0');
                switch (w)
                {
                    case "robe": Garb.Robe(m, c); break;
                    case "skirt": Garb.Robe(m, c, .7f, false); break;
                    case "cape": Garb.Cape(m, c, .75f); break;
                    case "cloak": Garb.Cape(m, c, .9f); break;
                    case "hood": Garb.Hood(m, c); break;
                    case "hooddown": case "collar": Garb.Hood(m, c, false); break;
                    case "apron": Garb.Apron(m, c); break;
                    case "leather": Garb.Apron(m, Garb.Leather); break;
                    case "tabard": Garb.Tabard(m, c, Garb.Cloth(2)); break;
                    case "belt": Garb.Belt(m); break;
                    case "bag": Garb.Bag(m); break;
                    case "hat": Garb.Hat(m, 0, c); break;
                    case "straw": Garb.Hat(m, 1, c); break;
                    case "cap": Garb.Hat(m, 2, c); break;
                    case "pointed": Garb.Hat(m, 3, c); break;
                    case "kettle": Garb.Kettle(m); break;
                }
            }
        }
        /// <summary>Clothes for those without a name. Eight sets on eight bodies, turned against each other, so that a street never repeats itself.</summary>
        static readonly string[] sets = { "robe:1 belt hooddown:4", "tabard:3 cap:4", "robe:4 apron:7", "robe:5 cape:5 hat:0", "robe:0 hood:4 belt", "robe:1 apron:7 straw:0", "robe:3 straw:1 belt", "cloak:6 hood:6", "robe:2 belt", "tabard:1 hat:2 cape:4", "skirt:5 collar:7 belt" };
        public static NxModel Neighbour(int i, Transform parent) => Villager(i, parent);
        static readonly Color[] linens = { new Color(.80f, .74f, .62f), new Color(.52f, .42f, .30f), new Color(.36f, .44f, .52f), new Color(.62f, .50f, .28f), new Color(.44f, .30f, .26f) };
        static NxModel Villager(int i, Transform parent)
        {
            var m = Kit.Spawn("heroes/citizen_"+(char)('a'+i%8), parent);
            Persona.Recolour(m, i+40);
            // What the city wears in neon is linen and wool here.
            var linen = linens[i%linens.Length]; foreach (var c in m.Mine) if (c && c.HasProperty("_ColorA") && (c.name.Contains("_top") || c.name.Contains("_coat") || c.name.Contains("_jacket"))) { c.SetColor("_ColorA", linen); c.SetColor("_ColorB", linen*.8f); }
            Wear(m, sets[(i*5+i/8)%sets.Length]);
            return m;
        }

        /// <summary>One of everybody for the test pictures: villagers, then two suits with nobody inside.</summary>
        public static NxModel Sample(int i, Transform parent)
        {
            if (i < 9) return Villager(i, parent);
            var m = Kit.Spawn("heroes/base_m1", parent); Bare(m); Garb.Armour(m, Garb.Old, Garb.Brass, Ember, i == 10);
            Garb.Arm("sword", m.Bone("hand_r"), true); Garb.Arm("kite", m.Bone("fore_l"), true); return m;
        }
        /// <summary>Nothing of the body is left to see, only its bones move.</summary>
        public static void Bare(NxModel m) { foreach (var p in m.parts) if (p.renderer) p.renderer.enabled = false; }
        /// <summary>What glows inside the armour.</summary>
        public static Material Ember => PilotMats.Of("hm_ember", "#A79BFF", null, 1, 0, .2f, null, 0, 0, "surface", "#6E5CFF", 6);

        // ---------------------------------------------------------------- who is there
        void Settle()
        {
            Cast.Foreign = Dressed;
            var home = Kit.Child(transform, "people");
            crowd = new Crowd(home, new Crowd.Folk { Walk = "hm_walk", Spots = spots, Budget = new[] { 6, 10, 16, 22, 28 }, Make = Villager, Names = HarrenFolk.Names, Lines = HarrenFolk.Lines, Trade = HarrenFolk.Trade });
            StartCoroutine(Named(home));
        }
        IEnumerator Named(Transform home)
        {
            // One body per breath. The first one of each kind reads its model from the disk.
            foreach (var p in HarrenFolk.All)
            {
                var a = Actor.Make(p.Id, Out(0, -40, 0), 0, home);
                var s = new Soul { P = p, A = a };
                souls.Add(s);
                Use.Add(Vector3.up, 2.4f, () => Loc.F("Talk to {0}", p.Id), () => Speak(s), () => s.Out && Inside && !Conversation.Active && !Life.Panic && !BridgeToll.Now, a.transform);
                a.gameObject.SetActive(false);
                yield return null; yield return null;
            }
        }
        static Vector3 Where(HarrenFolk.Stay s) => At(s.Anchor)+Quaternion.Euler(0, Yaw(s.Anchor), 0)*new Vector3(s.X, 0, s.Z);
        void Move(Soul s, HarrenFolk.Stay to)
        {
            Vector3 p = Where(to);
            if (!Kit.Ground(p, out var g, 3, 12)) return;
            s.S = to; s.Out = true;
            s.A.Pose = to.Pose == "talk" || to.Pose == "cheer" || to.Pose == "cast_one" ? "idle" : to.Pose;
            s.A.transform.SetPositionAndRotation(g.point, Quaternion.Euler(0, Yaw(to.Anchor)+to.Yaw, 0));
            if (!s.A.gameObject.activeSelf) s.A.gameObject.SetActive(true);
        }
        static bool Seen(Vector3 p) { Vector3 d = p+Vector3.up-Cam.Position; float m = d.magnitude; return m < 9 || m < 90 && Vector3.Dot(d, Cam.Forward) > m*.45f; }

        /// <summary>One person is looked after at a time.</summary>
        void Souls(Hero h, float dt)
        {
            crowd.Tick(dt, Cam.Position, h);
            if (souls.Count == 0 || (soulNext -= dt) > 0) return;
            soulNext = .08f;
            var s = souls[soulTurn++%souls.Count];
            var want = HarrenFolk.At(s.P, Look.Hour);
            if (Forced(s.P.Id) is HarrenFolk.Stay f) want = f;
            float d = (Where(want)-h.transform.position).magnitude, now = s.Out ? (s.A.transform.position-h.transform.position).magnitude : 999;
            if (s.Out && now > 150) { s.Out = false; s.A.gameObject.SetActive(false); }
            if (Conversation.Active || s.A.Walking) return;
            if (!s.Out) { if (d < 130) Move(s, want); return; }
            if (s.S != want && !Seen(s.A.transform.position) && !Seen(Where(want))) { if (d < 130) Move(s, want); else { s.Out = false; s.A.gameObject.SetActive(false); } }
            // Something to do for the hands.
            if (s.Out && s.S.Pose != s.A.Pose && now < 60 && !s.A.Rig.Acting && Kit.Chance(.16f)) s.A.Act(s.S.Pose, 3);
        }
        static readonly HarrenFolk.Stay yard = new HarrenFolk.Stay(0, "castle_yard", 1.8f, 2.6f, 200, "idle"), table = new HarrenFolk.Stay(0, "market", -1.6f, 3.4f, 160, "idle"), gatePost = new HarrenFolk.Stay(0, "castle_gate", 1.8f, 7.5f, 10, "guard"), door = new HarrenFolk.Stay(0, "mill", 1.2f, 1.4f, 20, "idle");
        /// <summary>Whoever the thread needs waits where the marker says, at any hour.</summary>
        HarrenFolk.Stay Forced(string who)
        {
            var s = HarrenThread.At(Step);
            if (s == null) return null;
            if (who == "Ruprecht") return s.Id == "stone" ? yard : s.Id == "captain" ? gatePost : null;
            if (who == "Edda") return s.Id == "edda" || s.Id == "home" ? table : null;
            return who == "Wendel" && s.Id == "mill" ? door : null;
        }

        // ---------------------------------------------------------------- talking
        void Speak(Soul s)
        {
            string id = s.P.Id, low = id.ToLowerInvariant(), due = HarrenThread.Talk(Step, id);
            bool met = Director.C.Deed("hm_met_"+low);
            // Edda is met with the letter in hand; everybody else introduces themselves first.
            var talk = HarrenTalks.Get(due ?? (met ? low+"_more" : low+"_meet"));
            talking.Clear(); talking.Add(s.A);
            Conversation.Play(talk, talking, () =>
            {
                Game.Report("talk");
                if (!met) { Director.C.Do("hm_met_"+low); Hud.Banner(id.ToUpperInvariant(), s.P.Job); }
                if (due != null) Report(due == "toll_stone" ? "talk_stone" : due == "toll_end" ? "talk_home" : "talk_"+low, 1);
                if (id == "Mika" && met) Game.Profile.Raise("hm_rhyme");
            });
        }

        // ---------------------------------------------------------------- small scenes between two of them
        string[] scene; int sceneAt; float sceneT;
        void Scenes(Hero h, float dt)
        {
            if (scene != null)
            {
                if (Conversation.Active || Life.Panic) { scene = null; return; }
                if ((sceneT -= dt) > 0) return;
                if (sceneAt >= scene.Length) { scene = null; sceneNext = Kit.R(35, 70); return; }
                var a = Person(scene[sceneAt]); string text = Loc.T(scene[sceneAt+1]);
                sceneT = Reading.Seconds(text); sceneAt += 2;
                if (!a || (a.transform.position-h.transform.position).sqrMagnitude > 500) { scene = null; return; }
                var other = Person(sceneAt < scene.Length ? scene[sceneAt] : scene[sceneAt-4]);
                if (other) { a.Look(other.transform.position); other.Look(a.transform.position); }
                a.Act("talk", sceneT); Hud.Say(a.Who, text, sceneT);
                return;
            }
            if ((sceneNext -= dt) > 0) return;
            sceneNext = 3;
            if (Conversation.Active || Radio.Busy || Cam.Directing || Danger(h.transform.position, 25)) return;
            int from = UnityEngine.Random.Range(0, HarrenFolk.Scenes.Length);
            for (int i = 0; i < HarrenFolk.Scenes.Length; i++)
            {
                var s = HarrenFolk.Scenes[(from+i)%HarrenFolk.Scenes.Length]; var a = Find(s[0]); var b = Find(s[2]);
                if (a == null || b == null || !a.Out || !b.Out || (a.A.transform.position-b.A.transform.position).sqrMagnitude > 100 || (a.A.transform.position-h.transform.position).sqrMagnitude > 196) continue;
                scene = s; sceneAt = 0; sceneT = 0; return;
            }
        }
        /// <summary>Is anybody close who wants to fight?</summary>
        static bool Danger(Vector3 p, float r) { foreach (var f in Foe.All) if (f && f.Alive && (f.transform.position-p).sqrMagnitude < r*r) return true; return false; }
        Soul Find(string id) { foreach (var s in souls) if (s.P.Id == id) return s; return null; }
    }
}
