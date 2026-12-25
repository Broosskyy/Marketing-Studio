using System.Collections;
using System.Linq;
using UnityEngine;

namespace Nexus
{
    /// <summary>Harrenmark, first part: the gate, the crossing, walking, saving, dying, travelling and coming back.</summary>
    public sealed partial class Walkthrough
    {
        IEnumerator HarrenPart(string p) => p == "harrenviews" ? HarrenViews() : p == "harrenway" ? HarrenWay() : p == "harren" ? HarrenPlay() : p == "harrenboss" ? HarrenBoss() : p == "harrenlook" ? HarrenLook() : p == "harrenline" ? HarrenLine() : p == "harrenwonder" ? HarrenWonder() : p == "harrenfilm" ? HarrenFilm() : p == "harrenisles" ? HarrenIsles() : p == "harrenfolk" ? HarrenFolkPart() : p == "harrenfoes" ? HarrenFoes() : null;

        /// <summary>To the plaza, up to the gate, and over with the use key.</summary>
        IEnumerator CrossOver()
        {
            var h = Game.Hero;
            h.Teleport(World.On("plaza_center")+new Vector3(0, 0, 14), 0);
            yield return Wait(1);
            Vector3 door = new Vector3(0, .12f, 84);
            float t = 0;
            while (Kit.Flat(h.transform.position-door).magnitude > 4.5f && t < 40) { t += Time.unscaledDeltaTime; if (!Controls.Locked) { Aim(door+Vector3.up*1.5f); Controls.AutoMove = Vector2.up; } else Controls.LetGo(); if (Cam.Directing && t > 6) Controls.Press("jump"); yield return null; }
            Controls.LetGo();
            yield return Wait(.4f);
            Check("the gate can be used after the opening", Use.Now != null && Use.Now.Label().Contains("Harrenmark"));
            Controls.Press("use");
            yield return Until(() => Harren.Inside, 45);
            Check("the hero is in Harrenmark", Harren.Inside);
        }

        IEnumerator HarrenWay()
        {
            var h = Game.Hero;
            h.Teleport(World.On("plaza_center")+new Vector3(-9, 0, 16), 0); yield return Wait(.5f); Cam.Face(new Vector3(9, 2.5f, 23)); yield return Wait(.6f); yield return Shot("gate_plaza");
            yield return Until(() => Cam.Directing, 6); yield return Wait(2.4f); yield return Shot("gate_wakes"); yield return Until(() => !Cam.Directing, 8);
            yield return CrossOver();
            yield return Until(() => Cam.Directing, 6); yield return Wait(2.5f); yield return Shot("valley_1"); yield return Wait(3.2f); yield return Shot("valley_2"); yield return Wait(3); yield return Shot("valley_3");
            yield return Until(() => !Cam.Directing, 12); yield return Wait(2.5f); yield return Shot("arrival");
            Log($"loading: longest frame {Harren.I.LoadWorst:0} ms, crossing: longest frame {Harren.I.CrossWorst:0} ms");
            Check("the crossing has no long freeze", Harren.I.CrossWorst < 400);
            Check("the hero stands on the ground", h.Grounded);
            yield return WalkTo(Harren.On("post_station"), 6, 20); yield return Shot("post_station");
            Check("the place has a name", World.Place(h.transform.position) == Loc.T("The Old Post Station"));
            Hud.Open("map", null); yield return Wait(1.2f); yield return Shot("map"); Hud.Close(); yield return Wait(.4f);
            // down the hill on foot, all the way to the bridge
            float began = Time.realtimeSinceStartup; yield return WalkAlong(Harren.On("bridge_mid"), 100); yield return Shot("bridge"); Check($"the bridge can be reached on foot ({Time.realtimeSinceStartup-began:0} s)", (h.transform.position-Harren.On("bridge_mid")).magnitude < 12);
            yield return WalkAlong(Harren.On("market"), 100); yield return Shot("market"); Check("the market can be reached on foot", (h.transform.position-Harren.On("market")).magnitude < 14);
            Check("the town is on the map now", Harren.Known("market"));
            // flight
            h.TakeOff(); yield return Wait(.3f); yield return Fly(Harren.At("castle_yard")+Vector3.up*34, 12, 30); yield return Shot("castle_air"); Check("flying works over there", h.Flying);
            // river
            h.Change(Form.Civilian, true); Vector3 dry = Harren.On("bridge_a"); h.Teleport(dry, 0); h.Safe = dry; yield return Wait(1.4f); h.Teleport(Harren.At("bridge_mid")+new Vector3(-26, -2, 0), 0); yield return Wait(1.2f); Check("the river gives the hero back", h.transform.position.y > HarrenPlan.Water); h.Change(Form.Suit, true);
            // death
            Vector3 safe = h.Safe; h.Take(new Hit { Damage = 99999, Dir = Vector3.forward, Point = h.Center }); yield return Wait(.5f); Check("the hero can fall", h.Dead); yield return Until(() => !h.Dead, 8); Check("and stands up again in Harrenmark", Harren.Inside && !h.Dead);
            // save, leave to the title and come back
            Game.Save(); Check("the save knows where one is", Records_("hm_inside") == 1);
            yield return Wait(.5f); h.Teleport(World.On("plaza_center")+Vector3.forward*30, 180); yield return Wait(1); Check("the water of the city is back", World.Water == World.Sea && !Harren.Inside);
            Records_("hm_inside", 1); Game.Continue(); yield return Until(() => Harren.Inside, 40); yield return Until(() => !Harren.Crossing, 10); yield return Wait(1); Check("a save made over there begins over there", Harren.Inside); yield return Shot("continued");
            // back
            h.Teleport(Harren.On("gate")+Quaternion.Euler(0, Harren.Yaw("gate"), 0)*Vector3.forward*2.5f, Harren.Yaw("gate")+180); yield return Wait(.6f); Check("the gate back can be used", Use.Now != null && Use.Now.Label().StartsWith("Back")); Controls.Press("use"); yield return Until(() => !Harren.Inside && !Harren.Crossing, 20); yield return Wait(1.5f); Check("back on the plaza", !Harren.Inside && Kit.Flat(h.transform.position-new Vector3(0, 0, 84)).magnitude < 12); yield return Shot("plaza_again");
        }
        static int Records_(string k) => (int)Game.Profile.Record(k);
        static void Records_(string k, int v) { foreach (var r in Game.Profile.Data.records) if (r.k == k) r.v = v; }
        void Log(string s) { log.AppendLine("      "+s); Debug.Log("[walk] "+s); }

        /// <summary>On foot in a straight line, with a jump where something is in the way.</summary>
        IEnumerator WalkTo(Vector3 to, float near, float max, bool run = true)
        {
            var h = Game.Hero; float t = 0, stuck = 0; Vector3 last = h.transform.position;
            while (Kit.Flat(h.transform.position-to).magnitude > near && t < max)
            {
                float dt = Clock; t += dt; Vector3 d = Kit.Flat(to-h.transform.position); Cam.Yaw = Angle(d); Cam.Pitch = 10;
                stuck = Kit.Flat(h.transform.position-last).magnitude < 1.2f*dt ? stuck+dt : Mathf.Max(0, stuck-dt); last = h.transform.position;
                Controls.AutoMove = stuck > .8f ? new Vector2(Mathf.Sin(t*2) > 0 ? .8f : -.8f, .7f) : Vector2.up; Controls.Keep("boost", run && d.magnitude > 8); if (stuck > .5f && Mathf.Repeat(t, .7f) < dt) Controls.Press("jump"); yield return null;
            }
            Controls.LetGo();
        }
        /// <summary>On foot along the way from the post station to the market, as somebody who follows the path does.</summary>
        IEnumerator WalkAlong(Vector3 goal, float max)
        {
            if (World.Path("hm_road_hill") != null) { yield return Roadwise(goal, max); yield break; }
            var h = Game.Hero; var w = HarrenPlan.Way; float began = Time.realtimeSinceStartup;
            Vector3 P(int i) { Vector3 p = Harren.Out(w[i*2], 0, w[i*2+1]); p.y = goal.y; return p; }
            int n = w.Length/2, from = 0, to = 0; float a = 9e9f, b = 9e9f;
            for (int i = 0; i < n; i++) { float d = Kit.Flat(P(i)-h.transform.position).magnitude, e = Kit.Flat(P(i)-goal).magnitude; if (d < a) { a = d; from = i; } if (e < b) { b = e; to = i; } }
            int step = to >= from ? 1 : -1;
            for (int i = from; i != to; i += step) yield return WalkTo(P(i+step), 4, 20);
            yield return WalkTo(goal, 3, Mathf.Max(5, max-(Time.realtimeSinceStartup-began)));
        }
        /// <summary>Pictures of every place at noon, in the evening and at night.</summary>
        IEnumerator HarrenLook()
        {
            var h = Game.Hero; Game.Profile.Raise("hm_gate"); Game.Profile.Raise("hm_seen"); Harren.I.Direct("post_station"); yield return Until(() => Harren.Inside && !Harren.Crossing, 40); Look.Drift = false;
            foreach (var (hour, name) in new[] { (12.5f, "noon"), (18.9f, "evening"), (22.5f, "night") })
            {
                Look.Hour = hour; Look.Refresh();
                foreach (var a in new[] { "post_station", "bridge_a", "market", "smithy", "church", "castle_gate", "oath_stone_1", "forest_glade", "moor", "academy_ruin" })
                {
                    if (!Harren.Has(a)) continue; if (name != "noon" && a != "post_station" && a != "market" && a != "bridge_a" && a != "castle_gate" && a != "moor") continue;
                    Vector3 p = Harren.On(a); h.Teleport(p+Quaternion.Euler(0, Harren.Yaw(a), 0)*Vector3.forward*2.5f, Harren.Yaw(a)+180); yield return Wait(2.2f); yield return Shot(a+"_"+name);
                }
            }
            Look.Drift = true;
        }
    }
}
