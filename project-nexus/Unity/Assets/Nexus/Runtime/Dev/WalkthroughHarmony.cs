#if !NEXUS_SIM
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Nexus
{
    /// <summary>
    /// Part "pilote": the shared scene of beings and places of different kinds. Whether it looks good is for people to decide, the part makes the pictures for that.
    /// What it can measure is whether everybody stands in the same light and can be told from the background, at four hours and in both picture languages.
    /// </summary>
    public sealed partial class Walkthrough
    {
        static readonly (string name, float hour)[] hours = { ("midday", 12.5f), ("afternoon", 16.6f), ("dusk", 19.2f), ("night", 23) };
        static readonly (string name, Vector3 from, Vector3 to, float fov)[] harmony =
        {
            ("wide", new Vector3(0, 3.1f, -14.5f), new Vector3(0, 1.9f, 4), 58), ("left", new Vector3(-5.4f, 1.7f, -7.6f), new Vector3(-8.2f, 1.2f, 3), 46), ("middle", new Vector3(.2f, 1.5f, -8), new Vector3(.1f, 1.6f, 3), 46), ("right", new Vector3(5.2f, 1.8f, -7.6f), new Vector3(7.6f, 1.6f, 4), 48),
        };
        IEnumerator PilotE()
        {
            yield return OpenPilot("e"); PilotPanel.Text = false; var G = PF.Guests; Check("the shared scene stands", G && G.Guests.Count >= 12); if (!G) yield break;
            foreach (var s in G.Placed) log.AppendLine($"  {s.name}: {N(s.size.x)} x {N(s.size.y)} x {N(s.size.z)} m at ({N(s.at.x)}, {N(s.at.z)})"); int styles = G.Guests.Select(g => g.Style).Distinct().Count(); Check($"beings of at least seven kinds of picture stand in one scene ({G.Guests.Count} in {styles})", styles >= 7);
            var frames = new List<float>(); foreach (var v in harmony) { View_(v.from, v.to, v.fov); yield return Pass(.4f); for (int i = 0; i < 60; i++) { frames.Add(Time.unscaledDeltaTime*1000); yield return null; } } frames.Sort(); Value($"frame time in the scene, median {N(frames[frames.Count/2])} ms, p95 {N(frames[frames.Count*95/100])} ms at {Screen.width} x {Screen.height}");

            // Pictures: every view in both languages, the wide one at every hour.
            foreach (var (tag, painted, fired) in new[] { ("A", false, false), ("A_fired", false, true), ("B", true, true) })
            {
                G.Speak(painted, fired); foreach (var h in hours) { Look.Hour = h.hour; Look.Set(Sky.Clear, true); yield return Pass(1.2f); View_(harmony[0].from, harmony[0].to, harmony[0].fov); yield return Pass(.5f); yield return Shot($"wide_{tag}_{h.name}"); if (h.name != "afternoon") continue; for (int i = 1; i < harmony.Length; i++) { View_(harmony[i].from, harmony[i].to, harmony[i].fov); yield return Pass(.4f); yield return Shot($"{harmony[i].name}_{tag}"); } }
            }
            // Measuring. The world stands still, so that two pictures differ in one figure only.
            var rows = new List<string> { "language;hour;who;style;pixels;brightness;surround;difference (Lab);share that can be told apart %;outline that can be told apart %;against the grey card" }; var lost = new List<string>(); int all = 0, weak = 0, looseAll = 0, looseWeak = 0; var own = new Dictionary<string, Dictionary<string, float>>(); Eye(960, 540, harmony[0].fov); settle = 2; float was = Time.timeScale;
            var card = GameObject.CreatePrimitive(PrimitiveType.Sphere).transform; Destroy(card.GetComponent<Collider>()); card.SetParent(PF.transform, false); card.localScale = Vector3.one*.5f; card.GetComponent<Renderer>().sharedMaterial = PilotMats.Of("card", "#8F8F8F", null, 1, 0, .2f);
            foreach (var (tag, painted, fired) in new[] { ("A", false, false), ("A_fired", false, true), ("B", true, true) })
            {
                G.Speak(painted, fired);
                foreach (var h in hours)
                {
                    Look.Hour = h.hour; Look.Set(Sky.Clear, true); yield return Pass(1.5f); Time.timeScale = 0; int seen = 0;
                    foreach (var g in G.Guests)
                    {
                        var b = Gathering.Size(g.Find()); Vector3 to = b.center, dir = Kit.Flat(PF.transform.position+new Vector3(b.center.x > PF.transform.position.x ? 1 : -1, 0, -14)-to).normalized; float far = Mathf.Max(2.2f, b.extents.magnitude*3.2f);
                        card.position = to+Vector3.Cross(Vector3.up, dir)*(b.extents.x+.6f); eye.fieldOfView = 34; Stand(to+dir*far+Vector3.up*far*.12f, to); yield return Snap(); var with = cell.GetPixels32(); var parts = g.Find().Where(r => r && r.enabled && !(r is ParticleSystemRenderer)).ToList(); var cast = parts.Select(r => r.shadowCastingMode).ToList(); var layer = parts.Select(r => r.gameObject.layer).ToList(); var cardAt = Sample(with, card.position);
                        foreach (var r in parts) r.shadowCastingMode = ShadowCastingMode.ShadowsOnly; yield return Snap(); var bare = cell.GetPixels32(); for (int i = 0; i < parts.Count; i++) parts[i].shadowCastingMode = cast[i];
                        // The outline comes from a picture of the figure alone. Two pictures of the whole scene also differ where nothing of the figure is, by the shade it takes from its surroundings and by noise.
                        var off = new List<bool>(with.Length); foreach (var r in parts) r.gameObject.layer = 31; yield return Marked(1 << 31, off); for (int i = 0; i < parts.Count; i++) parts[i].gameObject.layer = layer[i];
                        int told = 0; for (int i = 0; i < with.Length; i++) if (!off[i] && (Lab(with[i])-Lab(bare[i])).magnitude > 12) told++; float edge = Outline(with, off, cell.width, cell.height);
                        Contrast(with, off, cell.width, cell.height, out int n, out float figure, out float round, out float lab, out _, out _); float share = told*100f/Mathf.Max(1, n), against = Linear(figure)/Mathf.Max(.0005f, Linear(cardAt)); rows.Add(string.Join(";", tag, h.name, g.Name, g.Style, n.ToString(), N(figure, "0"), N(round, "0"), N(lab, "0.0"), N(share, "0"), N(edge, "0"), N(against)));
                        bool loose = g.Style == "abstract" || g.Style == "elemental", good = n > 400 && (lab >= 14 || Mathf.Abs(figure-round) >= 20 || edge >= 60); if (loose) { looseAll++; if (!good) looseWeak++; } else { all++; if (!good) weak++; } if (good) seen++; else lost.Add($"{g.Name} {tag} {h.name} (difference {lab:0.0}, brightness {figure:0} on {round:0}, outline {edge:0} %, {n} pixels)");
                        string key = tag+" "+g.Name; if (!own.TryGetValue(key, out var o)) own[key] = o = new Dictionary<string, float>(); o[h.name] = against;
                    }
                    Time.timeScale = was; Value($"{tag} {h.name}: {seen} of {G.Guests.Count} stand out from what is behind them");
                }
            }
            Time.timeScale = was; Destroy(card.gameObject); File.WriteAllLines(Path.Combine(outDir, "harmony.csv"), rows); foreach (var l in lost) log.AppendLine("  hard to see: "+l);
            // Whoever is far brighter against the grey card at night than by day brings light of their own.
            float Glow(string key) => own[key]["night"]/Mathf.Max(.05f, own[key]["midday"]); var bright = new Dictionary<string, List<string>>(); foreach (var tag in new[] { "A", "A_fired", "B" }) { bright[tag] = G.Guests.Where(g => Glow(tag+" "+g.Name) > 3).Select(g => $"{g.Name} {Glow(tag+" "+g.Name):0.0}").ToList(); Value($"{tag}: brighter than the light of the place at night: {(bright[tag].Count == 0 ? "nobody" : string.Join(", ", bright[tag]))}"); }
            Value($"swarm and water, without a firm outline: hard to see in {looseWeak} of {looseAll} views. They need a core or an edge of their own"); Check($"at most one in ten views of a firm body is hard to see ({weak} of {all})", weak <= all/10); Check("fired beings of the grid stand in the light of the place", !G.Guests.Where(g => g.Style == "pixel").Any(g => Glow("A_fired "+g.Name) > 3)); G.Speak(false, false); PilotPanel.Text = true; yield return ClosePilot();
        }
        static float Linear(float v) => Mathf.GammaToLinearSpace(Mathf.Clamp01(v/255));
        /// <summary>Mean brightness of a small square around a place in the picture.</summary>
        float Sample(Color32[] px, Vector3 at) { var v = eye.WorldToViewportPoint(at); int x = (int)(v.x*cell.width), y = (int)(v.y*cell.height), n = 0; float s = 0; for (int b = -4; b <= 4; b++) for (int a = -4; a <= 4; a++) { int i = x+a, k = y+b; if (i < 0 || k < 0 || i >= cell.width || k >= cell.height) continue; s += Grey(px[i+k*cell.width]); n++; } return n == 0 ? 128 : s/n; }
    }
}
#endif
