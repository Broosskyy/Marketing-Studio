#if !NEXUS_SIM
using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering;

namespace Nexus
{
    /// <summary>
    /// Part "holds": close pictures of chosen weapons, bodies and poses from fixed sides with the figure frozen in between, for looking and not for judging.
    /// -nexus-hold "body=juno,basalt;gun=lark,gavel;pose=aim,ready;see=right,left,front,hand,support" picks, without it everything is shown.
    /// </summary>
    public sealed partial class Walkthrough
    {
        static string[] Picked(string key, string all)
        {
            var a = Environment.GetCommandLineArgs();
            int i = Array.IndexOf(a, "-nexus-hold");
            if (i >= 0 && i+1 < a.Length) foreach (var p in a[i+1].Split(';')) if (p.StartsWith(key+"=")) return p.Substring(key.Length+1).Split(',');
            return all.Split(',');
        }
        static readonly string[] guns = { "vesper", "lark", "lark_evo", "sirocco", "gravel", "longshore", "helix", "arclight", "triad", "triad_2", "triad_3" }, blades = { "tideblade", "twinfangs", "gavel", "bulwark" };

        IEnumerator Holds()
        {
            Vector3 at = World.On("plaza_center")+new Vector3(0, 0, 34);
            yield return Bright(at, 12);
            Eye(420, 420, 26);
            settle = 1;                                       // the first picture after a jump of the camera is blurred
            RenderPipelineManager.beginCameraRendering += Whole;
            var t = new StringBuilder(Head_);
            var askew = new List<string>();
            var around = new List<string>();
            string[] sees = Picked("see", "right,left,front,hand,support"), all = Picked("pose", "aim,ready,run,sprint,reload_22,reload_60,reload_80"), edged = Picked("pose", "carried,drawn,swing_10,swing_22,swing_36,block,run");
            if (Picked("body", "enemies").Contains("enemies")) yield return Armed(at, sees, t);
            foreach (var (name, form, armour) in wearers)
            {
                if (!Picked("body", "juno,halcyon,basalt").Contains(name)) continue;
                yield return Dress(form, armour);
                foreach (var g in Picked("gun", string.Join(",", guns.Concat(blades))))
                {
                    if (all[0] == "melee") { yield return Swing_(name, g, at); continue; }
                    yield return Hand_(g, at);
                    var poses = blades.Contains(g) ? edged : all;
                    var s = new Sheet(poses.Length, sees.Length, 420, 420);
                    for (int i = 0; i < poses.Length; i++)
                    {
                        yield return Strike_(poses[i], at);
                        Freeze(true);
                        Note(t, name, g, poses[i]);
                        float off = Game.Hero.Rig.Grip.Askew(out string which);
                        if (off > 12) askew.Add($"{name} {g} {poses[i]}: {which} {N(off)}");
                        // a hand that holds on behind the back is on the handle by the numbers and still wrong
                        var rig = Game.Hero.Rig;
                        if (rig.Grip.TwoHanded && !Game.Hero.Blade.Swinging) { float behind = -rig.Chest.InverseTransformPoint(rig.HandL.position).z*rig.Chest.lossyScale.z*1000; if (behind > 0) around.Add($"{name} {g} {poses[i]}: {N(behind)}"); }
                        for (int k = 0; k < sees.Length; k++)
                        {
                            See(sees[k]);
                            yield return Snap();
                            s.Put(i, k, cell);
                        }
                        Freeze(false);
                    }
                    Controls.LetGo();
                    s.Save($"hold_{name}_{g}");
                }
            }
            RenderPipelineManager.beginCameraRendering -= Whole;
            settle = 0;
            Check("what hangs on the back lies flat on it"+(askew.Count > 0 ? "   "+string.Join(" | ", askew) : ""), askew.Count == 0);
            Check("the second hand never reaches around the back"+(around.Count > 0 ? "   "+string.Join(" | ", around) : ""), around.Count == 0);
            Table("holds", t);
            Game.God = false;
        }

        /// <summary>The armed enemies: calm, in the fight and right after a shot.</summary>
        IEnumerator Armed(Vector3 at, string[] sees, StringBuilder t)
        {
            foreach (Role role in Enum.GetValues(typeof(Role)))
            {
                Gone();
                yield return Place(at, Vector3.forward);
                var m = Squad.Spawn(at+Vector3.forward*13, 180, null, role).Members[0];
                m.Health = m.Max = 90000;
                var s = new Sheet(3, sees.Length, 420, 420);
                for (int i = 0; i < 3 && m; i++)
                {
                    if (i == 0) yield return Wait(1);
                    else { m.Awake = true; yield return Until(() => m.TakesAim, 8); yield return Wait(i == 1 ? .25f : .6f); }
                    var r = m.GetComponentInChildren<Rig>();
                    m.enabled = false;
                    Note(t, r, i > 0 && m.TakesAim ? Game.Hero.Center : (Vector3?)null, role.ToString(), r.Grip.Main?.D.Id ?? "none", i == 0 ? "calm" : i == 1 ? "aim" : "fight");
                    for (int k = 0; k < sees.Length; k++)
                    {
                        See(r, sees[k]);
                        yield return Snap();
                        s.Put(i, k, cell);
                    }
                    m.enabled = true;
                }
                s.Save("hold_enemy_"+role);
            }
            Gone();
        }

        static void Freeze(bool on) => Game.Hero.enabled = !on;
        /// <summary>Looking through a scope hides the hero from the player's camera. The one beside them shall see everything.</summary>
        void Whole(ScriptableRenderContext c, Camera cam) { if (cam == eye && Game.Hero) Game.Hero.Fade(false); }
        /// <summary>Put a weapon into the first place and into the hand.</summary>
        IEnumerator Hand_(string g, Vector3 at)
        {
            var h = Game.Hero;
            yield return Place(at, Vector3.forward);
            if (blades.Contains(g))
            {
                Game.Profile.Add(g, 1, true);
                Game.Profile.Equip(g);
                yield return Wait(.3f);
                yield break;
            }
            int form = g.StartsWith("triad_") ? g[6]-'0' : 1;
            string id = form > 1 ? "triad" : g;
            if (h.Guns.ItemId != id || form == 1)
            {
                Game.Profile.Add(id, 1, true);
                Game.Profile.Equip(id, 1);
                yield return Wait(.25f);
            }
            h.Guns.Swap(0);
            yield return Wait(.3f);
            if (form > 1)
            {
                Controls.Press("form");
                yield return Wait(1.3f);
            }
        }

        /// <summary>Bring the hero into a pose by playing: aim, aim_up, aim_down, aim_side, ready, walk, run, sprint, crouch, jump, dodge, shot, reload_NN (percent), hover, hover_aim, fly, stowed, draw_NN (hundredths), change, look_a, look_b, swing_NN, block.</summary>
        IEnumerator Strike_(string p, Vector3 at)
        {
            var h = Game.Hero;
            Controls.LetGo();
            if (h.Flying && !p.StartsWith("hover") && p != "fly") { h.Teleport(at, 0); yield return Wait(.3f); }
            // room to run: straight ahead the edge of the fountain comes after a dozen metres, and climbing it is another motion
            if (p == "run" || p == "sprint") yield return Place(at-Vector3.forward*7, Vector3.forward);
            else if ((h.transform.position-at).sqrMagnitude > 16 && p != "fly" && !p.StartsWith("hover")) yield return Place(at, Vector3.forward);
            Cam.Yaw = 0;
            Cam.Pitch = p == "aim_up" ? -40 : p == "aim_down" ? 35 : 2;
            int cut = p.LastIndexOf('_');
            float part = cut > 0 && float.TryParse(p.Substring(cut+1), out float v) ? v/100 : 0;
            string kind = part > 0 ? p.Substring(0, cut) : p;
            switch (kind)
            {
                case "aim": case "aim_up": case "aim_down": Controls.Keep("aim", true); yield return Wait(.9f); break;
                case "aim_side": Controls.Keep("aim", true); Controls.AutoMove = Vector2.right; yield return Wait(.8f); break;
                case "ready": Controls.Keep("aim", true); yield return Wait(.3f); Controls.LetGo(); yield return Wait(1.1f); break;
                case "walk": Draw_(); yield return Wait(.3f); Controls.AutoMove = Vector2.up*.35f; yield return Wait(.8f); break;
                case "run": Draw_(); yield return Wait(.3f); Controls.AutoMove = Vector2.up; yield return Wait(.8f); break;
                case "sprint": Draw_(); yield return Wait(.3f); Controls.AutoMove = Vector2.up; Controls.Keep("boost", true); yield return Wait(.9f); break;
                case "crouch": Draw_(); Controls.Press("crouch"); yield return Wait(.7f); break;
                case "jump": Draw_(); yield return Wait(.3f); Controls.Press("jump"); yield return Wait(.3f); break;
                case "dodge": Draw_(); yield return Wait(.3f); Controls.AutoMove = Vector2.right; Controls.Press("dash"); yield return Wait(.14f); break;
                case "shot": Controls.Keep("aim", true); yield return Wait(.7f); Controls.Press("fire"); yield return null; yield return null; yield return Wait(.05f); break;
                case "reload":
                    // a real shot first: with a full magazine the same key only looks at the weapon
                    Draw_();
                    yield return Wait(.3f);
                    if (h.Guns.Reloading) { h.Guns.Holster(); yield return Wait(.5f); Draw_(); yield return Wait(.5f); }
                    Controls.Keep("fire", true);
                    yield return Wait(h.Guns.Def.Mode == FireMode.Charge ? h.Guns.Def.Charge+.25f : .1f);
                    Controls.LetGo();
                    yield return Until(() => h.Guns.Ammo < h.Guns.Def.Mag, 1);
                    yield return Wait(.45f);
                    if (!h.Guns.Reloading) Controls.Press("reload");
                    yield return Until(() => h.Guns.Reloading && h.Guns.ReloadProgress >= part, 3);
                    break;
                case "hover": if (h.Armored && !h.Flying) h.TakeOff(); Draw_(); yield return Wait(1); break;
                case "hover_aim": if (h.Armored && !h.Flying) h.TakeOff(); Controls.Keep("aim", true); yield return Wait(1); break;
                case "fly": if (h.Armored && !h.Flying) h.TakeOff(); Controls.AutoMove = Vector2.up; yield return Wait(1.2f); break;
                case "stowed": h.Guns.Holster(); yield return Wait(.8f); break;
                case "draw": h.Guns.Holster(); yield return Wait(.8f); Draw_(); yield return Wait(part); break;
                case "change": Draw_(); yield return Wait(.3f); h.Change(h.Armored ? Form.Civilian : Form.Suit, false); yield return Wait(.7f); break;
                case "look_a": h.Guns.Holster(); yield return Wait(.3f); Controls.Press("inspect"); yield return Wait(1.0f); break;
                case "look_b": h.Guns.Holster(); yield return Wait(.3f); Controls.Press("inspect"); yield return Wait(2.2f); break;
                case "carried": h.Guns.Draw(); yield return Wait(.9f); break;
                case "drawn": Controls.Press("melee"); yield return Until(() => h.Blade.Swinging, 1); yield return Until(() => !h.Blade.Swinging, 2); yield return Wait(.25f); break;
                case "swing": yield return Until(() => !h.Blade.Swinging, 2); yield return Wait(.9f); Controls.Press("melee"); yield return null; yield return null; yield return Wait(part); break;
                case "guard": case "block": Controls.Keep("block", true); yield return Wait(.6f); break;
                default: yield return Wait(.5f); break;
            }
        }
        /// <summary>Into the hand, and the time after which it is put away starts anew.</summary>
        static void Draw_() => Game.Hero.Guns.Draw();

        void See(string side) => See(Game.Hero.Rig, side);
        void See(Rig r, string side)
        {
            Transform b = r.transform;
            Vector3 f = b.forward, s = b.right, u = b.up, c = r.Chest.position+u*.05f+f*.12f;
            var m = r.Grip.Main;
            Vector3 hand = r.HandR.position, support = r.HandL.position;
            Vector3 w = m != null && m.M ? m.M.transform.forward : f;
            switch (side)
            {
                case "left": Stand(c-s*2.9f+f*.35f+u*.25f, c); break;
                case "front": Stand(c+f*2.7f+s*.9f+u*.30f, c); break;
                case "back": Stand(c-f*2.8f+s*.9f+u*.45f, c-f*.1f); break;
                case "top": Stand(c+u*2.7f+f*.02f, c); break;
                case "hand": Stand(hand+w*.02f+s*.62f+u*.10f-f*.10f, hand+w*.05f); break;
                case "hand2": Stand(hand+w*.02f-s*.55f+u*.12f+f*.35f, hand+w*.05f); break;
                case "support": Stand(support-s*.66f+u*.02f+f*.18f, support+w*.02f); break;
                case "support2": Stand(support+s*.45f-u*.35f+f*.35f, support+w*.02f); break;
                case "face": Stand(r.HeadBone.position+f*.8f+s*.75f+u*.1f, r.HeadBone.position-u*.05f+f*.1f); break;
                case "stock": Stand(r.Grip.Pocket+s*.75f+f*.25f+u*.22f, r.Grip.Pocket); break;
                default: Stand(c+s*2.9f+f*.35f+u*.25f, c); break;
            }
        }

        const string Head_ = "body;weapon;pose;weapon turned in the hand deg;right palm mm;left palm mm;left hand at;butt to pocket mm;right wrist deg;left wrist deg;muzzle off target deg;eye to sight line mm;deepest in the body mm;where;hand off its arm mm;wrist wrung deg\n";
        /// <summary>One line of the table from the bones as they stand.</summary>
        Grip.Reading Note(StringBuilder t, string body, string gun, string pose) { var h = Game.Hero; bool on = h.Aiming || h.Guns.Firing; return Note(t, h.Rig, on ? h.Guns.AimPoint : (Vector3?)null, body, gun, pose); }
        Grip.Reading Note(StringBuilder t, Rig rig, Vector3? target, string body, string gun, string pose)
        {
            var r = rig.Grip.Read(target);
            Deep(rig, out float deep, out string where);
            t.AppendLine(string.Join(";", body, gun, pose, r.Held ? N(r.Tilt) : "carried", N(r.PalmR), r.Two ? N(r.PalmL) : "", r.Step, r.Aiming ? N(r.Butt) : "", N(r.WristR), r.Two ? N(r.WristL) : "", target.HasValue ? N(r.Muzzle) : "", r.Aiming ? N(r.Eye) : "", N(deep), where, N(r.Torn), N(r.Twist)));
            return r;
        }

        // ---- how deep the weapon stands in the body
        readonly Dictionary<Vector3Int, List<(Vector3 p, Vector3 n)>> skin = new Dictionary<Vector3Int, List<(Vector3, Vector3)>>();
        /// <summary>Points of the weapon in hand against the surface of the figure as it is drawn now. The hands themselves are left out, they are meant to touch.</summary>
        void Deep(Rig rig, out float deep, out string where)
        {
            const float Cell = .03f;
            deep = 0;
            where = "";
            var main = rig.Grip.Main;
            if (main == null || !main.M || !main.M.gameObject.activeInHierarchy) return;
            skin.Clear();
            Vector3Int Key(Vector3 p) => new Vector3Int(Mathf.FloorToInt(p.x/Cell), Mathf.FloorToInt(p.y/Cell), Mathf.FloorToInt(p.z/Cell));
            void Add(Vector3 p, Vector3 n) { var k = Key(p); if (!skin.TryGetValue(k, out var l)) skin[k] = l = new List<(Vector3, Vector3)>(); l.Add((p, n)); }
            var bake = new Mesh();
            Vector3 a = rig.HandR.position, b = rig.HandL.position;
            foreach (var r in rig.GetComponentsInChildren<Renderer>())
            {
                if (!r.enabled || r.GetComponentInParent<NxModel>() is NxModel own && Weapon_(rig, own) || r.name.Contains("lod") || r is TrailRenderer || r is LineRenderer || r is ParticleSystemRenderer) continue;
                Mesh mesh;
                if (r is SkinnedMeshRenderer s) { if (!s.sharedMesh || s.name.StartsWith("layer")) continue; s.BakeMesh(bake, true); mesh = bake; }
                else { var f = r.GetComponent<MeshFilter>(); if (!f || !f.sharedMesh || !f.sharedMesh.isReadable) continue; mesh = f.sharedMesh; }
                var v = mesh.vertices;
                var n = mesh.normals;
                if (n.Length != v.Length) continue;
                var m = r.transform.localToWorldMatrix;
                for (int i = 0; i < v.Length; i++)
                {
                    Vector3 p = m.MultiplyPoint3x4(v[i]);
                    if ((p-a).sqrMagnitude < .0225f || (p-b).sqrMagnitude < .0225f) continue;
                    Add(p, m.MultiplyVector(n[i]).normalized);
                }
            }
            Destroy(bake);
            foreach (var r in main.M.GetComponentsInChildren<MeshRenderer>())
            {
                var f = r.GetComponent<MeshFilter>();
                if (!r.enabled || !f || !f.sharedMesh || !f.sharedMesh.isReadable || r.name.Contains("lod")) continue;
                var v = f.sharedMesh.vertices;
                var m = r.transform.localToWorldMatrix;
                for (int i = 0; i < v.Length; i += 3)
                {
                    Vector3 p = m.MultiplyPoint3x4(v[i]);
                    var k = Key(p);
                    float best = Cell*Cell*1.5f, side = 0;
                    int behind = 0;
                    for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++)
                        if (skin.TryGetValue(k+new Vector3Int(x, y, z), out var l)) foreach (var q in l) { Vector3 d = p-q.p; float e = d.sqrMagnitude; if (e < best) { best = e; side = Vector3.Dot(d, q.n); behind = side < 0 ? 1 : 0; } }
                    if (behind == 0 || -side*1000 <= deep) continue;
                    deep = -side*1000;
                    Vector3 o = rig.Chest.InverseTransformPoint(p);
                    where = $"{r.name} at {o.x*100:0} {o.y*100:0} {o.z*100:0} cm from the chest";
                }
            }
        }
        static bool Weapon_(Rig rig, NxModel m) { foreach (var i in rig.Grip.Items) if (i.M == m) return true; return false; }
    }
}
#endif
