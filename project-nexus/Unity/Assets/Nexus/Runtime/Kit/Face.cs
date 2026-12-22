using System;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Face of a V2 person: blinking, small eye movements, looking at things, expressions and mouth shapes while speaking.
    /// Works on the blend shapes written by Art/people.py. Without them (V1 models) it stays silent and costs nothing.
    /// Speak(seconds) and Mood(name) are also reachable by SendMessage.
    /// </summary>
    public sealed class Face : MonoBehaviour
    {
        static readonly string[] Mouths = { "ah", "ee", "oh", "oo", "mm" };
        static readonly Dictionary<string, (string, float)[]> Moods = new Dictionary<string, (string, float)[]>
        {
            ["calm"] = new (string, float)[0],
            ["happy"] = new[] { ("smile", .75f), ("squint", .25f), ("brow_up", .15f) },
            ["amused"] = new[] { ("smirk", .8f), ("brow_up", .2f) },
            ["sad"] = new[] { ("brow_sad", .8f), ("frown", .5f) },
            ["angry"] = new[] { ("brow_down", .9f), ("sneer", .35f), ("squint", .3f) },
            ["focused"] = new[] { ("brow_down", .4f), ("squint", .35f) },
            ["surprised"] = new[] { ("brow_up", .9f), ("wide", .8f), ("open", .25f) },
            ["afraid"] = new[] { ("brow_sad", .8f), ("wide", .7f), ("open", .15f) },
            ["pain"] = new[] { ("brow_down", .8f), ("sneer", .7f), ("squint", .8f), ("ee", .4f) },
        };
        sealed class Shape { public string Name; public float Now, Want, Sent = -1; public readonly List<(SkinnedMeshRenderer r, int i)> At = new List<(SkinnedMeshRenderer, int)>(); }
        readonly Dictionary<string, Shape> shapes = new Dictionary<string, Shape>(); Shape[] all; Transform eyeR, eyeL, head; Quaternion restR, restL;
        float blink = 1, blinkT = -1, speak, next, mouthOpen, moodTime, moodWeight; string mood = "calm", mouth; Vector2 gaze, jitter; float jitterNext; Vector3? look; Transform lookAt; float lookTime;
        public bool Speaking => speak > 0; public string Feeling => mood; public int Count => shapes.Count;
        /// <summary>Largest distance to the camera at which the face is still animated.</summary>
        public static float Reach = 26;

        /// <summary>Adds a face when the model has one. Returns null otherwise.</summary>
        public static Face On(NxModel m)
        {
            Face f = null;
            foreach (var p in m.parts)
            {
                var s = p.renderer as SkinnedMeshRenderer; if (!s || !s.sharedMesh || s.sharedMesh.blendShapeCount == 0) continue;
                if (!f) f = m.gameObject.GetComponent<Face>() ?? m.gameObject.AddComponent<Face>();
                for (int i = 0; i < s.sharedMesh.blendShapeCount; i++) { string n = s.sharedMesh.GetBlendShapeName(i); if (n.StartsWith("s_")) continue; if (!f.shapes.TryGetValue(n, out var h)) f.shapes.Add(n, h = new Shape { Name = n }); h.At.Add((s, i)); }
            }
            if (!f) return null; f.all = new Shape[f.shapes.Count]; f.shapes.Values.CopyTo(f.all, 0); f.eyeR = m.Bone("eye_r"); f.eyeL = m.Bone("eye_l"); f.head = m.Bone("head"); if (f.eyeR) f.restR = f.eyeR.localRotation; if (f.eyeL) f.restL = f.eyeL.localRotation; f.blink = Kit.R(.4f, 4f); return f;
        }

        /// <summary>Move the mouth for this many seconds.</summary>
        public void Speak(float seconds) { speak = Mathf.Max(speak, seconds); next = 0; }
        public void Quiet() { speak = 0; }
        /// <summary>calm, happy, amused, sad, angry, focused, surprised, afraid, pain. Falls back to calm after the time, 0 keeps it.</summary>
        public void Feel(string name, float seconds = 0) { mood = Moods.ContainsKey(name ?? "") ? name : "calm"; moodTime = seconds > 0 ? seconds : float.MaxValue; }
        public void Mood(string name) => Feel(name, 4);
        /// <summary>Follow something with the eyes, null ends it.</summary>
        public void Watch(Transform t, float seconds = 3) { lookAt = t; look = null; lookTime = t ? seconds : 0; }
        public void Glance(Vector3 point, float seconds = 1.2f) { look = point; lookAt = null; lookTime = seconds; }
        public void Blink() { if (blinkT < 0) blinkT = 0; }
        public float Get(string shape) => shapes.TryGetValue(shape, out var s) ? s.Now : 0;

        void Want(string n, float v) { if (shapes.TryGetValue(n, out var s)) s.Want = Mathf.Max(s.Want, v); }

        void LateUpdate()
        {
            float dt = Time.deltaTime; if (dt <= 0) return; speak = Mathf.Max(0, speak-dt); moodTime -= dt; lookTime -= dt; if (moodTime <= 0) mood = "calm";
            var cam = Camera.main; if (cam && (cam.transform.position-transform.position).sqrMagnitude > Reach*Reach) return;
            foreach (var s in all) s.Want = 0;
            foreach (var (n, v) in Moods[mood]) Want(n, v*(speak > 0 ? .65f : 1));

            // Blink: closes in .06 s, opens in .13 s, sometimes twice.
            blink -= dt; if (blink <= 0 && blinkT < 0) { blinkT = 0; blink = Kit.Chance(.14f) ? .28f : Kit.R(2.2f, 5.8f); }
            float lid = 0; if (blinkT >= 0) { blinkT += dt; lid = blinkT < .06f ? blinkT/.06f : 1-(blinkT-.06f)/.13f; if (blinkT > .19f) { blinkT = -1; lid = 0; } }

            // Speech: a new mouth shape every syllable part, closed lips now and then.
            if (speak > 0) { next -= dt; if (next <= 0) { next = Kit.R(.07f, .15f); mouth = Kit.Chance(.22f) ? "mm" : Kit.Pick(Mouths); mouthOpen = mouth == "mm" ? .8f : Kit.R(.35f, .85f)*Mathf.Clamp01(speak*4); } Want(mouth, mouthOpen); if (mouth != "mm") Want("open", mouthOpen*.35f); if (Kit.Chance(dt*.8f)) Feel(mood, moodTime < 1e6f ? moodTime : 0); }

            foreach (var s in all)
            {
                bool lips = Array.IndexOf(Mouths, s.Name) >= 0 || s.Name == "open"; s.Now = s.Name == "blink" ? Mathf.Max(lid, 0) : Kit.Damp(s.Now, s.Want, lips ? 24 : 9, dt);
                float v = Mathf.Round(Mathf.Clamp01(s.Now)*200)*.5f; if (v == s.Sent) continue; s.Sent = v; foreach (var (r, i) in s.At) if (r) r.SetBlendShapeWeight(i, v);
            }
            Eyes(dt);
        }

        void Eyes(float dt)
        {
            if (!eyeR || !eyeL || !head) return; Vector2 want = Vector2.zero;
            if (lookTime > 0 && (lookAt || look.HasValue))
            {
                Vector3 d = transform.InverseTransformDirection((lookAt ? lookAt.position : look.Value)-(eyeR.position+eyeL.position)*.5f); Vector3 f = transform.InverseTransformDirection(head.rotation*Vector3.forward);
                float yaw = Mathf.DeltaAngle(Mathf.Atan2(f.x, f.z)*Mathf.Rad2Deg, Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg), pitch = (Mathf.Atan2(d.y, new Vector2(d.x, d.z).magnitude)-Mathf.Atan2(f.y, new Vector2(f.x, f.z).magnitude))*Mathf.Rad2Deg; if (Mathf.Abs(yaw) < 75) want = new Vector2(Mathf.Clamp(yaw, -28, 28), Mathf.Clamp(pitch, -18, 16));
            }
            jitterNext -= dt; if (jitterNext <= 0) { jitterNext = Kit.R(.5f, 2.4f); jitter = new Vector2(Kit.R(-3.2f, 3.2f), Kit.R(-1.6f, 1.6f)); if (want == Vector2.zero && Kit.Chance(.3f)) jitter *= 3; }
            gaze = Vector2.Lerp(gaze, want+jitter, 1-Mathf.Exp(-34*dt)); var q = Quaternion.Euler(-gaze.y, gaze.x, 0); eyeR.localRotation = restR*q; eyeL.localRotation = restL*q;
        }
    }

    /// <summary>Four fingers and a thumb with two joints each, driven by the single finger and thumb turn of the hero clips.</summary>
    public sealed class Fingers
    {
        static readonly string[] Names = { "f1", "f2", "f3", "f4" };
        readonly Transform[] a = new Transform[10], b = new Transform[10]; readonly Quaternion[] ra = new Quaternion[10], rb = new Quaternion[10]; Vector3 curl = Vector3.right; readonly Vector3[] axis = new Vector3[2];
        /// <summary>Extra closing 0..1 per hand (right, left), for grips and fists.</summary>
        public float GripR, GripL;

        public static Fingers On(NxModel m)
        {
            if (!m.Bone("f1a_r")) return null; var f = new Fingers();
            for (int h = 0; h < 2; h++) { string s = h == 0 ? "_r" : "_l"; for (int i = 0; i < 5; i++) { string n = i < 4 ? Names[i] : "th"; int k = h*5+i; f.a[k] = m.Bone(n+"a"+s); f.b[k] = m.Bone(n+"b"+s); if (f.a[k]) f.ra[k] = f.a[k].localRotation; if (f.b[k]) f.rb[k] = f.b[k].localRotation; } }
            return f;
        }
        public void Tick(Quaternion fingR, Quaternion thumbR, Quaternion fingL, Quaternion thumbL) { Hand(0, fingR, thumbR, GripR); Hand(1, fingL, thumbL, GripL); }
        void Hand(int h, Quaternion fing, Quaternion thumb, float grip)
        {
            fing.ToAngleAxis(out float ang, out Vector3 ax); if (ang > 180) { ang = 360-ang; ax = -ax; }
            if (ang > 4 && ax.sqrMagnitude > .5f) axis[h] = ax; else if (axis[h] == Vector3.zero) axis[h] = ax.sqrMagnitude > .5f && ang > .5f ? ax : curl; ang = Mathf.Max(ang, grip*72);
            for (int i = 0; i < 4; i++)
            {
                int k = h*5+i; float open = 1-Mathf.Clamp01(ang/70), rest = (5+i*3.5f)*open;      // relaxed fingers curl more towards the little finger
                if (a[k]) a[k].localRotation = Quaternion.AngleAxis(ang*(.92f+.03f*i)+rest, axis[h])*ra[k]; if (b[k]) b[k].localRotation = Quaternion.AngleAxis(ang*1.05f+rest*1.6f, axis[h])*rb[k];
            }
            if (a[h*5+4]) a[h*5+4].localRotation = thumb*ra[h*5+4]; if (b[h*5+4]) b[h*5+4].localRotation = Quaternion.Slerp(Quaternion.identity, thumb, .7f)*rb[h*5+4];
        }
    }
}
