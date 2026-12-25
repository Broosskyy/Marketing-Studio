#if !NEXUS_SIM
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;

namespace Nexus
{
    /// <summary>Harrenmark as a film with sound: gate, market, suits, titan, island. One picture every thirtieth of a second, sound for exactly that time, played by the bot with the real controls.</summary>
    public sealed partial class Walkthrough
    {
        // Everything in here counts game time: a second of film takes several seconds of real time.
        IEnumerator Within(Func<bool> f, float max) { for (float t = 0; !f() && t < max; t += Time.deltaTime) yield return null; }
        static IEnumerator Span(float s) { yield return new WaitForSeconds(s); }
        /// <summary>Turns the camera like a hand does, not like a script.</summary>
        static void Glide(Vector3 way, float k) { if (way.sqrMagnitude > .001f && !Cam.Directing) Cam.Face(Vector3.Slerp(Cam.Forward, way.normalized, 1-Mathf.Exp(-k*Time.deltaTime))); }

        IEnumerator HarrenFilm()
        {
            var h = Game.Hero; var cuts = new List<(string name, int from, int to)>(); int at = 0;
            void Open() { held = false; at = pictured; }
            void Close(string n) { held = true; Controls.LetGo(); cuts.Add((n, at, pictured)); }
            Look.Drift = false; Look.Hour = 17.2f; Look.Refresh();
            h.Teleport(World.On("plaza_center")+new Vector3(-7, .1f, 0), 0); Cam.Face(new Vector3(7, 1.5f, 60)); yield return Wait(1.5f);
            held = true; rolling = true; var crew = StartCoroutine(FilmCrew()); yield return null;

            // 1: over the plaza, the gate wakes, through it, the valley
            Open(); Vector3 door = new Vector3(0, .12f, 84);
            for (float t = 0; t < 26 && !Harren.Crossing && !Harren.Inside; t += Time.deltaTime)
            {
                Vector3 d = door-h.transform.position; bool near = Kit.Flat(d).magnitude < 4.5f; Glide(d+Vector3.up*2.2f, 3);
                Controls.AutoMove = Cam.Directing || near ? Vector2.zero : Vector2.up; Controls.Keep("boost", !near && !Cam.Directing && Kit.Flat(d).magnitude > 18); if (near && !Cam.Directing && Use.Now != null && Mathf.Repeat(t, .5f) < .034f) Controls.Press("use"); yield return null;
            }
            Controls.LetGo(); yield return Within(() => Harren.Inside && !Harren.Crossing, 40); Check("the film crosses the gate", Harren.Inside); yield return Within(() => Cam.Directing, 3); yield return Within(() => !Cam.Directing, 11); yield return Span(1); Close("Through the gate into the valley");

            // 2: through the market while the day ends
            Vector2[] lane = { new Vector2(24, 300), new Vector2(26, 313), new Vector2(34, 319), new Vector2(42, 322), new Vector2(47, 322), new Vector2(54, 329), new Vector2(56.5f, 342) };
            Vector3 L(int i) => Harren.Out(lane[i].x, 7, lane[i].y); Look.Hour = 17.9f; Look.Refresh(); Vector3 s = L(0); if (Kit.Ground(s, out var g, 6, 14)) s = g.point; h.Teleport(s+Vector3.up*.1f, Angle(L(1)-L(0))); Cam.Face(L(1)-L(0)+Vector3.down*2); yield return Wait(2.5f);
            Open(); int leg = 1;
            for (float t = 0; t < 16 && leg < lane.Length; t += Time.deltaTime) { Vector3 d = Kit.Flat(L(leg)-h.transform.position); if (d.magnitude < 2.2f) { leg++; continue; } Glide(d.normalized+Vector3.down*.08f, 2.2f); Controls.AutoMove = Vector2.up*.62f; yield return null; }
            Close("Market day in Eichfurt");

            // 3: the line in the field, second wave
            Records.Set("hm_step", 5); h.Heal(9999); h.Teleport(Nexus.Battle.Place+Nexus.Battle.Facing*new Vector3(1, .2f, -1.6f), Nexus.Battle.Facing.eulerAngles.y); Cam.Face(Nexus.Battle.Facing*Vector3.forward); Look.Hour = 19.1f; Look.Refresh(); yield return Wait(2.5f);
            Controls.Press("use"); yield return Wait(1); var b = Nexus.Battle.I; Check("the film has its battle", b && b.Active); yield return Within(() => b.Suits.Count > 3, 14); yield return Span(1.2f);
            Open(); yield return Crossing(18, () => !b.Active); Close("The line against the empty suits");

            // 4: the titan
            Look.Hour = 18.3f; Look.Refresh(); h.Heal(9999); Records.Set("hm_step", 6); h.Teleport(Harren.On("bridge_a"), Harren.Yaw("bridge_a")); Cam.Face(Harren.At("bridge_mid")-Harren.At("bridge_a")); yield return Within(() => BridgeToll.Waiting, 10); yield return Within(() => !Cam.Directing, 12); yield return Wait(1);
            Open(); for (float t = 0; t < 9 && !BridgeToll.Now; t += Time.deltaTime) { Glide(Harren.At("bridge_mid")+Vector3.up*3-h.Center, 3); Controls.AutoMove = Vector2.up; Controls.Keep("boost", t > .6f); yield return null; }
            Controls.LetGo(); yield return Within(() => Cam.Directing, 2); yield return Within(() => !Cam.Directing, 12); Check("the film has its titan", BridgeToll.Now); var fight = StartCoroutine(TollFight(false)); yield return Span(14); StopCoroutine(fight); Close("The Bridge Toll");

            // 5: up to an island, with the valley underneath
            h.Heal(9999); h.Teleport(Harren.On("gate")+new Vector3(10, .2f, 30), 0); Look.Hour = 17.4f; Look.Refresh(); yield return Wait(2.5f); Vector3 isle = Harren.On("isle_2"), start = h.Center, view = isle+Kit.Flat(Harren.At("castle_yard")-isle).normalized*17+Vector3.up*6; Cam.Face(isle-start); yield return Wait(1);
            Open(); h.TakeOff(); yield return Span(.7f);
            for (float t = 0; t < 16; t += Time.deltaTime) { Vector3 d = view-h.Center; float far = Kit.Flat(d).magnitude; if (far < 5) break; Glide(d, 2.4f); Controls.AutoMove = Vector2.up*Mathf.Clamp(far/18, .3f, 1); Controls.Keep("boost", far > 42); if (!h.Flying && !h.Dead) h.TakeOff(); yield return null; }
            Controls.LetGo(); Vector3 out_ = Kit.Flat(Harren.At("castle_yard")-h.Center).normalized+Vector3.down*.12f; for (float t = 0; t < 4.5f; t += Time.deltaTime) { Glide(out_, 1.3f); yield return null; }
            Close("Up to an island"); Check("the film ends at the island", (h.transform.position-isle).magnitude < 32);

            rolling = false; yield return crew; held = false; var csv = new StringBuilder("scene;start_s;end_s\n"); foreach (var c in cuts) csv.AppendLine(FormattableString.Invariant($"{c.name};{c.from/30f:0.00};{c.to/30f:0.00}")); File.WriteAllText(Path.Combine(outDir, "film.csv"), csv.ToString());
            Check($"film with sound: {pictured} pictures, {pictured/30f:0} s", pictured > 1800 && pictured < 3600); Look.Drift = true;
        }
        /// <summary>One fight for the camera: guns at a distance, blade close by, guard when a sign is about to end.</summary>
        IEnumerator Crossing(float max, Func<bool> done)
        {
            var h = Game.Hero; float blow = 0, skill = 3; int k = 0; ITarget foe = null;
            for (float t = 0; t < max && !done(); t += Time.deltaTime)
            {
                if (foe == null || !foe.Alive) { foe = null; float best = 9e9f; foreach (var x in Combat.Targets) if (x.Side == 1 && x.Alive) { float d = (x.Center-h.Center).sqrMagnitude; if (d < best) { best = d; foe = x; } } }
                if (foe == null || h.Dead) { Controls.LetGo(); yield return null; continue; }
                Vector3 to = foe.Center-h.Center; float far = Kit.Flat(to).magnitude; bool guard = Guarding(h, out _); Glide(foe.Center-Cam.Position, 7); Controls.Keep("block", guard); Controls.Keep("fire", far > 7 && !guard); Controls.AutoMove = far > 2.2f ? Vector2.up : new Vector2(.3f, 0);
                if ((blow -= Time.deltaTime) < 0 && far < 3.4f && !guard) { blow = .42f; Controls.Press("melee"); } if ((skill -= Time.deltaTime) < 0 && far < 16) { skill = 5; Controls.Press("skill"+(1+k++%2)); } yield return null;
            }
            Controls.LetGo();
        }
    }
}
#else
namespace Nexus { public sealed partial class Walkthrough { static float Clock => UnityEngine.Time.unscaledDeltaTime; System.Collections.IEnumerator HarrenFilm() { yield break; } } }
#endif
