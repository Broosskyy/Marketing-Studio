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
        /// <summary>Targets of the audit: degrees and millimetres.</summary>
        const float MostTilt = 8, MostPalm = 15, MostButt = 25, MostWrist = 35, MostDeep = 10, MostMuzzle = 1, MostLeft = 20;
        static readonly string[] motions = { "ready", "walk", "run", "sprint", "crouch", "jump", "dodge", "aim", "aim_up", "aim_down", "aim_side", "shot", "reload_10", "reload_20", "reload_35", "reload_50", "reload_60", "reload_78", "hover", "hover_aim", "fly", "change" };
        /// <summary>Every gun on every body in every motion, with a verdict per line of the table. Pictures come from the part "holds".</summary>
        IEnumerator Grips()
        {
            var h = Game.Hero;
            Vector3 at = World.On("plaza_center")+new Vector3(0, 0, 34);
            yield return Bright(at, 12);
            Eye(400, 400, 30);
            var t = new StringBuilder("verdict;"+Head_);
            string[] all = Picked("pose", string.Join(",", motions));
            foreach (var (name, form, armour) in wearers)
            {
                if (!Picked("body", "juno,halcyon,basalt").Contains(name)) continue;
                yield return Dress(form, armour);
                foreach (var g in Picked("gun", string.Join(",", guns)))
                {
                    if (blades.Contains(g)) continue;
                    yield return Hand_(g, at);
                    var bad = new List<string>();
                    foreach (var p in all)
                    {
                        if (form == Form.Civilian && (p.StartsWith("hover") || p == "fly")) continue;
                        if (h.Form != form) { h.Change(form, true); yield return Wait(.4f); }
                        yield return Strike_(p, at);
                        string why = Judge(t, name, g, p);
                        if (why != "") bad.Add($"{p}: {why}");
                    }
                    Controls.LetGo();
                    Check($"{g} sits right on {name} in {all.Length} motions"+(bad.Count > 0 ? "   "+string.Join(" | ", bad) : ""), bad.Count == 0);
                }
            }
            Table("grips", t);
            Game.God = false;
        }

        /// <summary>One measurement with its verdict. What a motion does not ask for (the butt while carrying the gun low, the left hand on its way to the pouch) is not judged.</summary>
        string Judge(StringBuilder t, string body, string gun, string pose)
        {
            var line = new StringBuilder();
            var r = Note(line, body, gun, pose);
            var bad = new List<string>();
            void Most(string what, float v, float most) { if (v > most) bad.Add($"{what} {N(v)}"); }
            bool stowed = pose == "fly" || pose == "change";
            if (r.Held == stowed && pose != "change") bad.Add(stowed ? "still in the hand" : "not in the hand");
            if (r.Held)
            {
                Most("turned in the hand", r.Tilt, MostTilt);
                Most("right palm", r.PalmR, MostPalm);
                Most("right wrist", r.WristR, MostWrist);
                if (r.Two) { Most("left palm", r.PalmL, MostLeft); Most("left wrist", r.WristL, MostWrist); }
                if (r.Aiming) Most("butt", r.Butt, MostButt);
                if (r.Aiming && pose != "shot") Most("muzzle", r.Muzzle, MostMuzzle);
                Deep(out float deep, out string where);
                Most("in the body at "+where, deep, MostDeep);
            }
            t.Append((bad.Count == 0 ? "ok" : string.Join(", ", bad))+";"+line);
            return string.Join(", ", bad);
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
