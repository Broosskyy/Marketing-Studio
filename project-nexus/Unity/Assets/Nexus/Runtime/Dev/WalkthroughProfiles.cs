#if !NEXUS_SIM
using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Nexus
{
    /// <summary>
    /// "fields": every field of the seven quality profiles must change something that can be measured in the running game.
    /// "zones": walking through doors changes the light softly, the lens does not pump. "moods": the light presets for regions that do not exist yet.
    /// </summary>
    public sealed partial class Walkthrough
    {
        /// <summary>Names of a profile, nothing to measure.</summary>
        static readonly HashSet<string> labels = new HashSet<string> { "Key", "Name" };

        static T Lens<T>() where T : VolumeComponent
        {
            foreach (var v in FindObjectsByType<Volume>(FindObjectsSortMode.None)) if (v.isGlobal && v.profile && v.profile.TryGet<T>(out var c)) return c;
            return null;
        }
        static object Hidden(object o, string field)
        {
            var f = o.GetType().GetField(field, BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public);
            return f != null ? f.GetValue(o) : null;
        }

        /// <summary>What the game really does with a field, read from the engine and not from the profile.</summary>
        Dictionary<string, Func<float>> Measures()
        {
            UniversalRenderPipelineAsset A() => (UniversalRenderPipelineAsset)GraphicsSettings.currentRenderPipeline;
            Vector4 G(string n) => Shader.GetGlobalVector(n);
            var probe = FindFirstObjectByType<ReflectionProbe>(FindObjectsInactive.Include);
            var sun = RenderSettings.sun;
            Vector3 at = Game.Hero.transform.position;
            return new Dictionary<string, Func<float>>
            {
                ["Tier"] = () => G("_NxQuality").y+(Lens<Bloom>().highQualityFiltering.value ? 1 : 0)+G("_NxQuality").z,
                ["Megapixels"] = () => Profiles.ScaleFor(Profiles.Now, 3840, 2160),
                ["MinScale"] = () => Profiles.ScaleFor(Profiles.Now, 15360, 8640),
                ["Upscaler"] = () => (int)A().upscalingFilter,
                ["Smoothing"] = () => (int)Cam.View.GetUniversalAdditionalCameraData().antialiasing,
                ["Msaa"] = () => A().msaaSampleCount,
                ["MipLimit"] = () => QualitySettings.globalTextureMipmapLimit,
                ["Lod"] = () => QualitySettings.lodBias,
                ["ShadowDistance"] = () => A().shadowDistance,
                ["Cascades"] = () => A().shadowCascadeCount,
                ["ShadowSize"] = () => A().mainLightShadowmapResolution,
                ["SoftShadow"] = () => sun.shadows == LightShadows.Hard ? 0 : Convert.ToSingle(Hidden(A(), "m_SoftShadowQuality") ?? -1),
                ["ContactShadow"] = () => G("_NxContact").x,
                ["ContactSteps"] = () => G("_NxContact").z,
                ["LampShadows"] = () => World.I.Lights.Shaded,
                ["ShadowMinSize"] = () => World.I.Stream.Tally().smallest+CityTuner.Casters,   // streamed things and the fixed city: the setting works on both
                ["Occlusion"] = () => Hidden(A(), "m_RendererDataList") is ScriptableRendererData[] l && l.Length > 0 && l[0] ? l[0].rendererFeatures.Count(f => f && f.isActive) : -1,
                ["ShaftSteps"] = () => G("_NxShafts").y,
                ["ProbeSize"] = () => probe.enabled ? probe.resolution : 0,
                ["ProbeEvery"] = () => probe.enabled ? Look.MirrorPause : 0,
                ["Lamps"] = () => World.I.Lights.Lit,
                ["Flashes"] = () => { for (int i = 0; i < 24; i++) Fx.Light(at+Vector3.up*(2+i*.1f), Color.white, 6, 2, 1); return FindObjectsByType<Light>(FindObjectsSortMode.None).Count(x => x.enabled && x.name == "flash"); },
                ["Particles"] = () => { int was = Fx.Particles; Fx.Emit(Puff.Dust, at+Vector3.up*3, Vector3.up, .5f, 100, 1, .1f, 1, Color.white); return Fx.Particles-was; },
                ["ParticleLimit"] = () => { for (int i = 0; i < 120; i++) Fx.Emit(Puff.Dust, at+Vector3.up*3, Vector3.up, .5f, 400, 1, .1f, 1, Color.white); return Fx.Particles; },
                ["Surfaces"] = () => { for (int i = 0; i < 400; i++) Fx.Scorch(at+new Vector3(i%20*.2f, 0, i/20*.2f), Vector3.up, .1f, Color.white, 2); return Fx.Surfaces; },
                ["Vegetation"] = () => World.I.Stream.Tally().hidden,
                ["Grass"] = () => Meadow.Built,
                ["GrassFar"] = () => Meadow.Reach,
                ["Mirror"] = () => Weather.MirrorSteps,
                ["Clouds"] = () => Shader.GetGlobalTexture("_NxDomeNew") is Texture t && t ? t.width : 0,
                ["Dither"] = () => G("_NxDither").x,
                ["Refraction"] = () => G("_NxQuality").x+(A().supportsCameraOpaqueTexture ? 1 : 0),
                ["Blur"] = () => Lens<MotionBlur>().active ? 1 : 0,
                ["Bokeh"] = () => { Look.Portrait(4); bool on = Lens<DepthOfField>().mode.value == DepthOfFieldMode.Bokeh; Look.Portrait(0); return on ? 1 : 0; },
                ["Lens"] = () => Lens<ChromaticAberration>().active ? 1 : 0,
            };
        }

        IEnumerator Fields()
        {
            int was = Settings.Level;
            string[] places = { "oldtown_center@22", "plaza_center@13", "foundry_inside@22" };
            yield return Bright(World.On("oldtown_center"), 22);
            Eye(480, 270, 60);
            settle = 8;
            var fields = typeof(QualityProfile).GetFields(BindingFlags.Instance | BindingFlags.Public).Where(f => !labels.Contains(f.Name)).ToArray();
            var probes = Measures();
            int n = Profiles.All.Length;
            var seen = new Dictionary<string, float[]>();
            foreach (var f in fields) seen[f.Name] = new float[n];
            var sheet = new Sheet(n, places.Length, 480, 270);
            for (int i = 0; i < n; i++)
            {
                Settings.Level = i;
                Settings.Dynamic = 1;
                Settings.Apply();
                Game.Hero.Teleport(World.On("oldtown_center")+Vector3.up*.1f, World.Yaw("oldtown_center"));
                Look.Hour = 22;
                yield return Wait(3.5f);   // the city fits itself to the level over some frames
                for (int f = 0; f < 60; f++) yield return null;   // and lamps fade by frames when those are slow
                foreach (var f in fields) if (probes.TryGetValue(f.Name, out var g)) seen[f.Name][i] = g();
                // More lamps than any level gives shadows to hang close together only here.
                Game.Hero.Teleport(World.On("arcade_door")+Vector3.up*.1f, World.Yaw("arcade_door"));
                yield return Wait(2.5f);
                for (int f = 0; f < 60; f++) yield return null;
                seen["LampShadows"][i] = probes["LampShadows"]();
                for (int k = 0; k < places.Length; k++)
                {
                    string a = places[k].Split('@')[0];
                    Look.Hour = float.Parse(places[k].Split('@')[1]);
                    Game.Hero.Teleport(World.On(a)+Vector3.up*.1f, World.Yaw(a));
                    yield return Wait(1.6f);
                    Follow();
                    yield return Snap();
                    sheet.Put(i, k, cell);
                }
            }
            Settings.Level = was;
            Settings.Apply();
            sheet.Save("profiles");
            var t = new StringBuilder("field;"+string.Join(";", Profiles.All.Select(p => p.Name+" (profile);"+p.Name+" (measured)"))+"\n");
            var unknown = new List<string>();
            var dead = new List<string>();
            foreach (var f in fields)
            {
                if (!probes.ContainsKey(f.Name)) { unknown.Add(f.Name); continue; }
                var v = seen[f.Name];
                t.AppendLine(f.Name+";"+string.Join(";", Enumerable.Range(0, n).Select(i => f.GetValue(Profiles.All[i])+";"+v[i].ToString("0.###", System.Globalization.CultureInfo.InvariantCulture))));
                for (int i = 1; i < n; i++)
                    if (!Equals(f.GetValue(Profiles.All[i]), f.GetValue(Profiles.All[i-1])) && Mathf.Abs(v[i]-v[i-1]) < 1e-3f) dead.Add($"{f.Name} {Profiles.All[i-1].Name}/{Profiles.All[i].Name} ({v[i]:0.##})");
            }
            Table("profiles", t);
            Check($"every field of the profiles has a measurement"+(unknown.Count > 0 ? ", missing: "+string.Join(", ", unknown) : $" ({fields.Length} fields)"), unknown.Count == 0);
            Check("wherever two neighbouring profiles differ, the game measurably differs"+(dead.Count > 0 ? "; without effect: "+string.Join(", ", dead) : ""), dead.Count == 0);
            for (int i = 1; i < n; i++)
            {
                int k = i;
                var d = fields.Where(f => probes.ContainsKey(f.Name) && Mathf.Abs(seen[f.Name][k]-seen[f.Name][k-1]) > 1e-3f).Select(f => f.Name).ToList();
                Check($"{Profiles.All[i-1].Name} and {Profiles.All[i].Name} differ in {d.Count} measured fields", d.Count >= 5);
            }
            Game.God = false;
        }

        // ---------------------------------------------------------------- doors
        /// <summary>From outside to inside, both anchors on the same floor.</summary>
        static readonly (string from, string to)[] doors = { ("tea_door", "tea_inside"), ("station_door", "station_inside"), ("lab_door", "lab_inside"), ("foundry_door", "foundry_inside"), ("garage_door", "garage_inside"), ("arcade_door", "arcade_cab_1"), ("customs_door", "customs_office") };
        IEnumerator Zones()
        {
            yield return Bright(World.On("plaza_center"), 13);
            Eye(160, 90, 60);
            settle = 1;
            var lost = Ambience.Table.rooms.Where(r => Ambience.Rooms.All(x => x.Def != r)).Select(r => r.name).ToList();
            Check($"{Ambience.Rooms.Count} rooms with their own light stand in the world"+(lost.Count > 0 ? ", without a building: "+string.Join(", ", lost) : ""), lost.Count == 0);
            var bare = indoors.Where(a => World.Has(a) && Ambience.At(World.At(a)+Vector3.up*1.4f) == null).ToList();
            Check($"{indoors.Count} places inside lie in a room with its own light"+(bare.Count > 0 ? ", not covered: "+string.Join(", ", bare) : ""), bare.Count == 0);
            var t = new StringBuilder("door;hour;frame;metres;exposure;own part of the lens;inside;lamps\n");
            foreach (float hour in new[] { 13f, 22f })
                foreach (var (from, to) in doors)
                {
                    if (!World.Has(from) || !World.Has(to)) { t.AppendLine("no anchor "+from+" or "+to); continue; }
                    Vector3 a = World.On(from), b = World.On(to), d = Kit.Flat(b-a);
                    a -= d.normalized*7;
                    Look.Hour = hour;
                    Game.Hero.Teleport(a+Vector3.up*.1f, Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg);
                    yield return Wait(2.5f);
                    // The camera is carried at walking speed, doors and people do not stop it.
                    Cam.Free = true;
                    Cam.Face(d);
                    float way = d.magnitude+7, last = Lens<ColorAdjustments>().postExposure.value, step = 0, slow = 0, lamps = 0;
                    float first = last;
                    Vector3 up = Vector3.up*1.7f, dir = d.normalized;
                    int frame = 0;
                    for (float s = 0; s < way+4; s += Time.unscaledDeltaTime*4)
                    {
                        Vector3 p = Vector3.Lerp(a, a+dir*way, Mathf.Min(1, s/way))+up;
                        Cam.View.transform.SetPositionAndRotation(p, Quaternion.LookRotation(dir));
                        yield return null;
                        float e = Lens<ColorAdjustments>().postExposure.value, dt = Mathf.Max(Time.unscaledDeltaTime, 1/120f);
                        step = Mathf.Max(step, Mathf.Abs(e-last)/dt);
                        slow = Mathf.Max(slow, Time.unscaledDeltaTime);
                        lamps = World.I.Lights.Step > lamps ? World.I.Lights.Step : lamps;
                        last = e;
                        if (frame++%6 == 0) t.AppendLine(string.Join(";", to, N(hour), frame.ToString(), s.ToString("0.0", System.Globalization.CultureInfo.InvariantCulture), e.ToString("0.000", System.Globalization.CultureInfo.InvariantCulture), Look.Auto.ToString("0.000", System.Globalization.CultureInfo.InvariantCulture), Ambience.Here.Inside.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture), World.I.Lights.Lit.ToString()));
                    }
                    string room = Ambience.In != null ? Ambience.In.Def.name : "none";
                    // Standing still: the lens may finish its way, but must not go back and forth.
                    int turns = 0;
                    float before = Look.Auto, sign = 0;
                    for (float s = 0; s < 6; s += Time.unscaledDeltaTime)
                    {
                        yield return null;
                        float m = Look.Auto-before;
                        before = Look.Auto;
                        if (Mathf.Abs(m) < 1e-4f) continue;
                        if (sign != 0 && Mathf.Sign(m) != sign) turns++;
                        sign = Mathf.Sign(m);
                    }
                    Cam.Free = false;
                    Check($"{from} to {to} at {N(hour)} h: room {room}, exposure {first:0.00} to {last:0.00}, fastest change {step:0.0} stops per second, lamps change by at most {lamps*100:0} % per frame, lens turned {turns} times while standing, longest frame {slow*1000:0} ms",
                        room != "none" && step < 1.6f && lamps < .25f && turns <= 1);
                }
            Table("zones", t);
            Game.God = false;
        }

        // ---------------------------------------------------------------- moods of regions that do not exist yet
        IEnumerator Moods()
        {
            string[] places = { "wild_start", "plaza_center", "gorge_lookout" };
            var presets = Ambience.Table.moods.Where(m => m.sky != null && m.sky.power > 0).Select(m => m.name).ToArray();
            yield return Bright(World.On("plaza_center"), 12);
            Eye(480, 270, 60);
            settle = 8;
            var t = new StringBuilder("preset;place;"+Tone.Head+"\n");
            var sheet = new Sheet(places.Length, presets.Length, 480, 270);
            var mean = new Vector3[presets.Length];
            var bad = new List<string>();
            for (int k = 0; k < places.Length; k++)
            {
                Look.Preset = "";
                Game.Hero.Teleport(World.On(places[k])+Vector3.up*.1f, World.Yaw(places[k]));
                yield return Wait(1.6f);
                yield return Until(() => World.I.Stream.Waiting == 0, 5);
                for (int i = 0; i < presets.Length; i++)
                {
                    Look.Preset = presets[i];
                    yield return Wait(1.6f);
                    Follow();
                    yield return Toned();
                    sheet.Put(k, i, cell);
                    t.AppendLine(presets[i]+";"+places[k]+";"+tone.Row);
                    foreach (var c in cell.GetPixels32()) mean[i] += Lab(c)/(cell.width*cell.height*(float)places.Length);
                    if (tone.Mid < NeedOut || tone.Black > MostBlack || tone.Blown > MostBlown) bad.Add($"{presets[i]} {places[k]} median {N(tone.Mid)} black {N(tone.Black)} blown {N(tone.Blown)}");
                }
            }
            Look.Preset = "";
            sheet.Save("moods");
            Table("moods", t);
            float least = 999;
            string pair = "";
            for (int i = 0; i < presets.Length; i++)
                for (int k = 0; k < i; k++)
                {
                    float d = (mean[i]-mean[k]).magnitude;
                    if (d >= least) continue;
                    least = d;
                    pair = presets[i]+" and "+presets[k];
                }
            Check($"{presets.Length} light presets are readable on {places.Length} places"+(bad.Count > 0 ? "; missed: "+string.Join(", ", bad) : ""), presets.Length >= 7 && bad.Count == 0);
            Check($"the presets look different, closest are {pair} with a colour distance of {least:0.0}", least > 6);
            Game.God = false;
        }
    }
}
#endif
