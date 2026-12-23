#if !NEXUS_SIM
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace Nexus
{
    /// <summary>Measuring part "grips": every weapon on every body.</summary>
    public sealed partial class Walkthrough
    {
        // ---------------------------------------------------------------- weapons
        IEnumerator Grips()
        {
            var h = Game.Hero;
            Vector3 at = World.On("plaza_center")+new Vector3(0, 0, 34);
            yield return Bright(at, 12);
            Eye(400, 400, 30);
            var t = new StringBuilder("body;weapon;pose;gun turned in the hand deg;palm to grip mm;fingers to grip mm;left wrist to support mm;left palm to support mm;left wrist bend deg;right wrist bend deg;muzzle off target deg;eye to sight line mm\n");
            string[] guns = { "vesper", "lark", "lark_evo", "sirocco", "gravel", "longshore", "helix", "arclight", "triad" };
            foreach (var (name, form, armour) in wearers)
            {
                yield return Dress(form, armour);
                foreach (var g in guns)
                    for (int f = 0; f < (g == "triad" ? 3 : 1); f++)
                    {
                        if (f == 0)
                        {
                            Game.Profile.Add(g, 1, true);
                            Game.Profile.Equip(g, 1);
                            yield return Wait(.25f);
                            h.Guns.Swap(0);
                        }
                        yield return Hold_(name, f == 0 ? g : g+"_"+(f+1), at, f, t);
                    }
                foreach (var m in new[] { "tideblade", "twinfangs", "gavel", "bulwark" }) yield return Swing_(name, m, at);
            }
            Table("grips", t);
            yield return Armed(at);
            Game.God = false;
            Check("every weapon was held by every body", true);
        }

        static readonly string[] poses = { "aim", "aim_up", "aim_down", "ready", "walk", "run", "aim_side", "reload_a", "reload_b", "jump", "hover_aim", "fly" };
        IEnumerator Hold_(string body, string gun, Vector3 at, int morph, StringBuilder t)
        {
            var h = Game.Hero;
            var s = new Sheet(poses.Length, 2, 400, 400);
            yield return Place(at, Vector3.forward);
            if (morph > 0)
            {
                Controls.Press("form");
                yield return Wait(.9f);
            }
            for (int i = 0; i < poses.Length; i++)
            {
                string p = poses[i];
                Controls.LetGo();
                if (h.Flying && p != "fly") { h.Teleport(at, 0); yield return Wait(.2f); }
                Cam.Yaw = 0;
                Cam.Pitch = p == "aim_up" ? -40 : p == "aim_down" ? 35 : 2;
                if (p.Contains("aim")) Controls.Keep("aim", true);
                switch (p)
                {
                    case "ready": Controls.Keep("aim", true); yield return Wait(.3f); Controls.LetGo(); yield return Wait(.7f); break;
                    case "walk": Controls.AutoMove = Vector2.up*.35f; yield return Wait(.8f); break;
                    case "run": Controls.AutoMove = Vector2.up*(body == "juno" ? 1 : .9f); yield return Wait(.8f); break;
                    case "aim_side": Controls.AutoMove = Vector2.right; yield return Wait(.8f); break;
                    case "reload_a":
                        yield return Place(at, Vector3.forward);
                        Controls.Press("fire");
                        yield return Wait(.5f);
                        Controls.Press("reload");
                        yield return Wait(Mathf.Min(.45f, h.Guns.Def.Reload*.3f));
                        break;
                    case "reload_b": yield return Wait(h.Guns.Def.Reload*.35f); break;
                    case "jump": yield return Wait(h.Guns.Def.Reload*.6f); Controls.Press("jump"); yield return Wait(.3f); break;
                    case "hover_aim": if (h.Armored) h.TakeOff(); yield return Wait(.9f); break;
                    case "fly": if (h.Armored) Controls.AutoMove = Vector2.up; yield return Wait(.5f); break;
                    default: yield return Wait(.8f); break;
                }
                for (int side = 0; side < 2; side++)
                {
                    yield return null;
                    var hand = h.Rig.HandR;
                    Vector3 c = (hand.position+h.Rig.HandL.position)*.5f+Vector3.up*.03f;
                    if (p == "fly" || p == "jump") c = h.Rig.Chest.position;
                    float far = p == "fly" || p == "jump" ? 4.2f : 2.1f;
                    Stand(c+(side == 0 ? h.transform.right*far+h.transform.forward*far*.35f : -h.transform.right*far+h.transform.forward*far*.45f)+Vector3.up*.25f, c);
                    if (side == 0) Measure(body, gun, p, t);
                    yield return Snap();
                    s.Put(i, side, cell);
                }
            }
            Controls.LetGo();
            s.Save($"grip_{body}_{gun}");
            h.Teleport(at, 0);
        }

        static Vector3 OnLine(Vector3 p, Vector3 a, Vector3 dir) => a+dir*Vector3.Dot(p-a, dir);
        void Measure(string body, string gun, string pose, StringBuilder t)
        {
            var h = Game.Hero;
            var r = h.Rig;
            var hold = r.HandR.Find("grip");
            NxModel m = null;
            if (hold) foreach (Transform c in hold) if (c.gameObject.activeSelf && c.GetComponent<NxModel>()) m = c.GetComponent<NxModel>();
            if (!m) { t.AppendLine($"{body};{gun};{pose};no weapon in the hand"); return; }
            var own = r.GetComponent<NxModel>();
            // The pistol grips of all guns run from (0, 48, 6) down to (0, -62, -24) mm in the model.
            Vector3 top = m.transform.TransformPoint(0, .048f, .006f), low = m.transform.TransformPoint(0, -.062f, -.024f), axis = (low-top).normalized;
            Transform fr = own.Bone("f2a_r"), fb = own.Bone("f2b_r"), fl = own.Bone("f2a_l");
            Vector3 palm = fr ? (r.HandR.position+fr.position)*.5f : r.HandR.position, near = Vector3.Lerp(top, low, Mathf.Clamp01(Vector3.Dot(palm-top, axis)/(low-top).magnitude));
            string mm(float v) => (v*1000).ToString("0");
            var support = h.Guns.Support;
            Vector3 palmL = fl ? (r.HandL.position+fl.position)*.5f : r.HandL.position;
            float Bend(Transform fore, Transform hand, Transform finger) => finger ? Vector3.Angle(hand.position-fore.position, finger.position-hand.position) : 0;
            var mz = m.Node("muzzle_long") && m.Node("muzzle_long").gameObject.activeInHierarchy ? m.Node("muzzle_long") : m.Node("muzzle");
            var sight = m.Node("sight");
            var ey = own.Bone("eye_r");
            t.AppendLine(string.Join(";", body, gun, pose, N(Quaternion.Angle(m.transform.rotation, hold.rotation)), mm((palm-near).magnitude), fb ? mm((fb.position-OnLine(fb.position, top, axis)).magnitude) : "",
                support ? mm((r.HandL.position-support.position).magnitude) : "", support ? mm((palmL-support.position).magnitude) : "", N(Bend(r.ForeL, r.HandL, fl)), N(Bend(r.ForeR, r.HandR, fr)),
                mz ? N(Vector3.Angle(m.transform.forward, h.Guns.AimPoint-mz.position)) : "", sight && ey ? mm((ey.position-OnLine(ey.position, sight.position, m.transform.forward)).magnitude) : ""));
        }

        IEnumerator Swing_(string body, string blade, Vector3 at)
        {
            var h = Game.Hero;
            Game.Profile.Add(blade, 1, true);
            Game.Profile.Equip(blade);
            yield return Wait(.3f);
            var s = new Sheet(12, 2, 400, 400);
            for (int side = 0; side < 2; side++)
            {
                yield return Place(at, Vector3.forward);
                Cam.Yaw = 0;
                for (int i = 0; i < 12; i++)
                {
                    if (i == 0) Controls.Press("melee");
                    if (i == 5) Controls.Press("melee");
                    if (i == 9) { yield return Wait(.6f); Controls.Keep("block", true); yield return Wait(.45f); }
                    if (i == 10) { Controls.LetGo(); Controls.Press("melee"); yield return Wait(.9f); }
                    if (i == 11) { Controls.AutoMove = Vector2.up; yield return Wait(.6f); }
                    yield return i == 0 ? null : new WaitForSeconds(.085f);
                    Vector3 c = h.Rig.Chest.position;
                    Stand(c+h.transform.forward*2.6f+h.transform.right*(side == 0 ? 3 : -3)+Vector3.up*.4f, c);
                    yield return Snap();
                    s.Put(i, side, cell);
                }
                Controls.LetGo();
                yield return Wait(.6f);
            }
            s.Save($"melee_{body}_{blade}");
        }

        /// <summary>The armed enemies, calm and in the fight.</summary>
        IEnumerator Armed(Vector3 at)
        {
            var s = new Sheet(8, 2, 400, 400);
            int x = 0;
            foreach (Role r in System.Enum.GetValues(typeof(Role)))
            {
                Gone();
                yield return Place(at, Vector3.forward);
                var q = Squad.Spawn(at+Vector3.forward*13, 180, null, r);
                var m = q.Members[0];
                m.Health = m.Max = 9000;
                for (int k = 0; k < 2; k++)
                {
                    if (k == 1) { m.Awake = true; yield return Until(() => m.TakesAim, 8); }
                    else yield return Wait(.6f);
                    for (int side = 0; side < 2; side++)
                    {
                        yield return null;
                        if (!m) break;
                        Vector3 c = m.transform.position+Vector3.up*1.25f;
                        Stand(c+m.transform.right*(side == 0 ? 2.6f : -2.6f)+m.transform.forward*1.2f+Vector3.up*.2f, c);
                        yield return Snap();
                        s.Put(x, side, cell);
                    }
                    x++;
                }
            }
            Gone();
            s.Save("grip_enemies");
        }
    }
}
#endif
