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
            yield return Cost(at);
            settle = 0;
            AllKnown();
            Table("hands", t);
            Game.God = false;
        }

        /// <summary>What holding costs: the solver alone, many times in a row on the standing hero, time and memory.</summary>
        IEnumerator Cost(Vector3 at)
        {
            const int Times = 2000;
            var h = Game.Hero;
            var says = new List<string>();
            float worst = 0;
            long most = 0;
            foreach (var (g, pose) in new[] { ("lark", "ready"), ("lark", "aim"), ("gravel", "aim"), ("gavel", "block"), ("twinfangs", "drawn") })
            {
                yield return Hand_(g, at);
                yield return Strike_(pose, at);
                Freeze(true);
                yield return null;
                for (int i = 0; i < 50; i++) h.Rig.Grip.Solve(1/60f);
                long before = System.GC.GetTotalMemory(true);
                var w = System.Diagnostics.Stopwatch.StartNew();
                for (int i = 0; i < Times; i++) h.Rig.Grip.Solve(1/60f);
                float each = (float)w.Elapsed.TotalMilliseconds*1000/Times;
                long made = System.GC.GetTotalMemory(false)-before;
                worst = Mathf.Max(worst, each);
                most = System.Math.Max(most, made);
                says.Add($"{g} {pose} {each:0} us, {made/1024} KB");
                Freeze(false);
                Controls.LetGo();
                yield return Wait(.3f);
            }
            Check($"holding costs at most {worst:0} us a frame and leaves no garbage ({string.Join(" | ", says)}; memory over {Times} runs)", worst < 150 && most < 64*1024);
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
                        Known(rig, armour, "online "+name+" "+poses[i].name);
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

        /// <summary>His strikes one by one, each stopped at fixed moments. He does not think meanwhile, so that every moment comes.</summary>
        IEnumerator Hammer(Vector3 at, StringBuilder t)
        {
            string[] clips = { "boss_idle", "boss_stamp", "boss_sweep", "boss_lunge" };
            float[] when = { .15f, .35f, .5f, .7f };
            yield return Place(at-Vector3.forward*9, Vector3.forward);
            var b = Postmaster.Spawn(at+Vector3.forward*9, 180);
            yield return Wait(6);
            // not in the middle of the white flash of a hit, it would stand still with him
            yield return Until(() => Time.time-b.LastHit > .5f, 6);
            b.enabled = false;
            var r = b.GetComponentInChildren<Rig>();
            var s = new Sheet(when.Length*2, clips.Length, 420, 420);
            var bad = new List<string>();
            for (int k = 0; k < clips.Length; k++)
            {
                if (k == 0) { r.Cancel(); r.Play(clips[k], .1f); } else r.Do(clips[k]);
                for (int i = 0; i < when.Length; i++)
                {
                    for (float w = 0; w < 4 && (r.ActTime_01 < when[i] || r.ActTime_01 > when[i]+.2f); w += Time.deltaTime) { r.Tick(Time.deltaTime); yield return null; }
                    string moment = clips[k]+" "+when[i].ToString("0.00", System.Globalization.CultureInfo.InvariantCulture);
                    var m = Note(t, r, null, "Postmaster", "gavel", moment);
                    if (m.PalmR > MostPalm || r.Grip.TwoHanded && m.PalmL > MostLeft || m.Torn > MostTorn) bad.Add($"{moment}: palms {N(m.PalmR)}/{N(m.PalmL)}");
                    Vector3 c = r.Chest.position;
                    for (int side = 0; side < 2; side++)
                    {
                        Stand(c+b.transform.forward*(side == 0 ? 3.4f : 4.4f)+b.transform.right*(side == 0 ? 3.6f : -1.8f)+Vector3.up*.6f, c+Vector3.up*.1f);
                        yield return Snap();
                        s.Put(i*2+side, k, cell);
                    }
                }
                for (float w = 0; w < 2 && r.ActionTime >= 0; w += Time.deltaTime) { r.Tick(Time.deltaTime); yield return null; }
            }
            s.Save("hold_postmaster");
            Check($"the Postmaster keeps both hands on his hammer in {clips.Length*when.Length} moments of his strikes"+(bad.Count > 0 ? "   "+string.Join(" | ", bad) : ""), bad.Count == 0);
            b.enabled = true;
            b.Take(new Hit { Damage = 999999, Dir = Vector3.up });
            yield return Wait(1);
            Clear();
        }
    }
}
#endif
