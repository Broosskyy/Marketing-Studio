#if !NEXUS_SIM
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering;
using Nexus.Net;

namespace Nexus
{
    /// <summary>Part "hands": the others who use the same grips. The Postmaster through his strikes, and an online player with every gun, both frozen for each picture and measured like the hero.</summary>
    public sealed partial class Walkthrough
    {
        IEnumerator HandsPart()
        {
            Vector3 at = World.On("plaza_center")+new Vector3(0, 0, 34);
            yield return Bright(at, 12);
            Eye(420, 420, 30);
            settle = 1;
            var t = new StringBuilder(Head_);
            yield return Others(at, t);
            yield return Hammer(at, t);
            settle = 0;
            Table("hands", t);
            Game.God = false;
        }

        IEnumerator Others(Vector3 at, StringBuilder t)
        {
            var poses = new (string name, Nexus.Net.Look flags, Vector3 v, float pitch)[]
            {
                ("stand", Nexus.Net.Look.Grounded, Vector3.zero, 0), ("run", Nexus.Net.Look.Grounded, new Vector3(0, 0, 7), 0), ("strafe", Nexus.Net.Look.Grounded, new Vector3(5, 0, 0), 0),
                ("up", Nexus.Net.Look.Grounded, Vector3.zero, 30), ("hover", Nexus.Net.Look.Hovering, new Vector3(0, 0, 4), -15), ("reload", Nexus.Net.Look.Grounded|Nexus.Net.Look.Reloading, Vector3.zero, 0),
            };
            Vector3 p = at+new Vector3(-6, 0, 6);
            if (Kit.Ground(p, out var g, 4, 8)) p = g.point;
            var bad = new List<string>();
            int count = 0;
            foreach (var armour in new[] { "halcyon", "basalt" })
            {
                var body = NetBody.Make(null, 1, new Mate { Slot = 1, Name = "Test", Armor = armour, Kind = Kind.Person });
                var s = new Sheet(poses.Length, Tables.Guns.Length+1, 420, 420);
                for (int gun = 0; gun <= Tables.Guns.Length; gun++)
                    for (int i = 0; i < poses.Length; i++)
                    {
                        var state = new NetBody.State { Pos = p, Yaw = 0, Pitch = poses[i].pitch, Velocity = poses[i].v, Flags = poses[i].flags|Nexus.Net.Look.Alive, Gun = gun == Tables.Guns.Length ? Tables.Blade : gun };
                        for (float f = 0; f < (i == 0 ? 1.2f : .75f); f += Time.deltaTime) { body.Show(state, Time.deltaTime); yield return null; }
                        var rig = body.GetComponentInChildren<Rig>();
                        string name = gun == Tables.Guns.Length ? "tideblade" : Tables.Guns[gun].Id;
                        var r = Note(t, rig, null, "online "+armour, name, poses[i].name);
                        count++;
                        if (rig.Grip.Loose() is string loose && loose != "") bad.Add($"{armour} {name} {poses[i].name}: magazine of {loose} left behind");
                        if (gun < Tables.Guns.Length && (r.Tilt > MostTilt || r.PalmR > MostPalm || r.WristR > MostWrist+5 || r.Two && r.PalmL > MostLeft || r.Torn > MostTorn || r.Twist > MostTwist)) bad.Add($"{armour} {name} {poses[i].name}: tilt {N(r.Tilt)} palm {N(r.PalmR)}/{N(r.PalmL)} wrist {N(r.WristR)}");
                        See(rig, "right");
                        yield return Snap();
                        s.Put(i, gun, cell);
                    }
                s.Save("hold_online_"+armour);
                Destroy(body.gameObject);
            }
            Check($"online players hold their weapons like the hero ({count} poses)"+(bad.Count > 0 ? "   "+string.Join(" | ", bad) : ""), bad.Count == 0);
        }

        IEnumerator Hammer(Vector3 at, StringBuilder t)
        {
            string[] clips = { "boss_idle", "boss_stamp", "boss_sweep", "boss_lunge" };
            float[] when = { .15f, .35f, .5f, .7f };
            yield return Place(at, Vector3.forward);
            var b = Postmaster.Spawn(at+Vector3.forward*9, 180);
            var s = new Sheet(when.Length*2, clips.Length, 420, 420);
            var got = new HashSet<int>();
            var h = Game.Hero;
            for (float time = 0; time < 75 && b && got.Count < clips.Length*when.Length; time += Time.deltaTime)
            {
                b.Health = b.Max;
                yield return null;
                if (time < 6) continue;
                var r = b.GetComponentInChildren<Rig>();
                string now = r.Current;
                int k = System.Array.IndexOf(clips, now);
                if (k < 0) continue;
                float u = r.ActTime_01;
                for (int i = 0; i < when.Length; i++)
                {
                    if (got.Contains(k*10+i) || u < when[i] || u > when[i]+.12f) continue;
                    got.Add(k*10+i);
                    b.enabled = false;
                    h.enabled = false;
                    Note(t, r, null, "Postmaster", "gavel", now+" "+when[i].ToString("0.00", System.Globalization.CultureInfo.InvariantCulture));
                    Vector3 c = r.Chest.position;
                    foreach (int side in new[] { 0, 1 })
                    {
                        Stand(c+b.transform.forward*(side == 0 ? 3.4f : 4.6f)+b.transform.right*(side == 0 ? 3.6f : .6f)+Vector3.up*.6f, c+Vector3.up*.1f);
                        yield return Snap();
                        s.Put(i*2+side, k, cell);
                    }
                    b.enabled = true;
                    h.enabled = true;
                    break;
                }
                // Every distance asks for another strike.
                if (time%14 < .02f) h.Teleport(b.transform.position+b.transform.forward*(time%28 < 14 ? 3 : 11), 0);
            }
            s.Save("hold_postmaster");
            Check($"the Postmaster was seen in {got.Count} of {clips.Length*when.Length} moments of his strikes", got.Count >= 10);
            if (b) b.Take(new Hit { Damage = 999999, Dir = Vector3.up });
            yield return Wait(1);
            Clear();
        }
    }
}
#endif
