#if !NEXUS_SIM
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace Nexus
{
    /// <summary>
    /// Measuring parts for visibility: "views" (roofs, bridges, arenas, flight, atelier, person editor), "sight" (enemies at 5, 15 and 30 m against what is behind them)
    /// and "uhd" (single pictures in 3840 x 2160).
    /// </summary>
    public sealed partial class Walkthrough
    {
        // ---------------------------------------------------------------- one picture in numbers
        const float Black = 26, White = 250;
        struct Tone
        {
            /// <summary>Median, share of nearly black pixels in percent, bright end, hero, what surrounds the hero.</summary>
            public float Mid, Black, High, Hero, Round;
            /// <summary>Percent of blown out pixels that are not sky, percent of sky, median and nearly black share without the sky.</summary>
            public float Blown, Sky, Solid, SolidBlack;
            public const string Head = "median brightness 0-255;nearly black %;bright end p95;hero brightness;surround brightness;blown out without sky %;sky %;median without sky;nearly black without sky %";
            public string Row => string.Join(";", N(Mid), N(Black), N(High), N(Hero), N(Round), N(Blown), N(Sky), N(Solid), N(SolidBlack));
        }
        Tone tone;
        static float Grey(Color32 c) => c.r*.299f+c.g*.587f+c.b*.114f;

        /// <summary>Puts the second camera where the player's camera is.</summary>
        void Follow()
        {
            eye.transform.SetPositionAndRotation(Cam.View.transform.position, Cam.View.transform.rotation);
            eye.fieldOfView = Cam.View.fieldOfView;
        }

        /// <summary>Same view once more with a plain colour instead of the sky and no post processing: everything that keeps the colour is sky.</summary>
        IEnumerator Marked(int mask, List<bool> into)
        {
            var d = eye.GetComponent<UniversalAdditionalCameraData>();
            int layers = eye.cullingMask, wait = settle;
            eye.cullingMask = mask;
            eye.clearFlags = CameraClearFlags.SolidColor;
            eye.backgroundColor = new Color(1, 0, 1, 1);
            d.renderPostProcessing = false;
            d.antialiasing = AntialiasingMode.None;
            settle = 1;
            yield return Snap();
            into.Clear();
            foreach (var c in cell.GetPixels32()) into.Add(c.r > 235 && c.b > 235 && c.g < 40);
            settle = wait;
            d.antialiasing = AntialiasingMode.SubpixelMorphologicalAntiAliasing;
            d.renderPostProcessing = true;
            eye.clearFlags = CameraClearFlags.Skybox;
            eye.cullingMask = layers;
        }

        /// <summary>Takes the picture and measures it. The picture stays in the cell texture.</summary>
        IEnumerator Toned(bool hero = true)
        {
            var sky = new List<bool>();
            yield return Until(() => Look.MirrorReady, 4);
            yield return Marked(~(1 << 1), sky);
            yield return Snap();
            int w = cell.width, h = cell.height;
            var px = cell.GetPixels32();
            var all = new List<float>(px.Length);
            var solid = new List<float>(px.Length);
            float a = 0, b = 0;
            int na = 0, nb = 0, blown = 0;
            Vector3 v = eye.WorldToViewportPoint(Game.Hero.Center);
            for (int i = 0; i < px.Length; i++)
            {
                float g = Grey(px[i]);
                all.Add(g);
                if (!sky[i])
                {
                    solid.Add(g);
                    if (px[i].r >= White && px[i].g >= White && px[i].b >= White) blown++;
                }
                float dx = (i%w)/(float)w-v.x, dy = i/w/(float)h-v.y;
                if (!hero || Mathf.Abs(dy) >= .13f) continue;
                if (Mathf.Abs(dx) < .03f) { a += g; na++; }
                else if (Mathf.Abs(dx) < .12f && Mathf.Abs(dx) > .07f) { b += g; nb++; }
            }
            all.Sort();
            solid.Sort();
            float Share(List<float> l) => l.Count == 0 ? 0 : l.Count(x => x < Black)*100f/l.Count;
            tone = new Tone
            {
                Mid = all[all.Count/2], Black = Share(all), High = all[(int)(all.Count*.95f)], Hero = a/Mathf.Max(1, na), Round = b/Mathf.Max(1, nb),
                Blown = blown*100f/all.Count, Sky = 100-solid.Count*100f/all.Count, Solid = solid.Count > 0 ? solid[solid.Count/2] : all[all.Count/2], SolidBlack = Share(solid),
            };
        }

        // ---------------------------------------------------------------- places nobody had measured before 0.3
        static readonly string[] more =
        {
            "home_roof", "tea_roof", "customs_roof", "lab_roof", "station_roof", "dome_top", "post_roof", "start_roof", "station_gallery", "foundry_catwalk", "lab_upper", "customs_stairs", "home_desk", "arcade_door", "garage_door", "metro_in",
            "undercroft_valve_2", "undercroft_valve_3", "undercroft_mirror_1", "undercroft_mirror_4", "undercroft_door", "wild_camp", "ruin_ring", "gorge_shrine", "gorge_scar", "gorge_isle_1", "gorge_lookout", "boss_node_3", "rook_post", "blocks_safe",
        };
        /// <summary>Free cameras: where from, where to, seen from an anchor.</summary>
        static readonly (string name, string anchor, Vector3 from, Vector3 to)[] free =
        {
            ("under the avenue bridge", "boss_node_4", new Vector3(-22, -2.6f, 1), new Vector3(20, -1.5f, -1)),
            ("on the canal", "boss_node_4", new Vector3(-36, -1.2f, 3), new Vector3(20, 1, -1)),
            ("avenue, eye level", "boss_node_5", new Vector3(5, 1.7f, -30), new Vector3(0, 4, 60)),
            ("avenue, from above", "boss_node_5", new Vector3(12, 34, -50), new Vector3(0, 0, 40)),
            ("trees in the wild", "wild_camp", new Vector3(9, 2.4f, -14), new Vector3(-12, 3, 22)),
        };
        static readonly (string name, string anchor, float up, float pitch)[] flights =
        {
            ("flight over the plaza", "plaza_center", 60, 14), ("flight over the harbour", "harbour_center", 45, 12), ("flight over the old town", "oldtown_center", 50, 14), ("flight over the works", "works_center", 45, 12), ("flight in the gorge", "gorge_center", 45, 10),
        };
        /// <summary>Explosions in the picture are not the light of a place. Enemies that found the hero go before it is measured.</summary>
        IEnumerator Calm()
        {
            if (Foe.All.Count == 0 && Bolt.Live.Count == 0) yield break;
            Gone();
            yield return Wait(2.4f);
            Gone();
        }
        IEnumerator Views()
        {
            var h = Game.Hero;
            float[] hours = { 13, 17.4f, 22 };
            yield return Bright(World.On("plaza_center"), 12);
            Eye(480, 270, 60);
            settle = 6;
            var t = new StringBuilder("place;hour;"+Tone.Head+"\n");
            var sheet = new Sheet(hours.Length, more.Length+free.Length+flights.Length+5, 480, 270);
            int row = 0;
            IEnumerator Row(string name, Action stand, bool fight = false)
            {
                for (int x = 0; x < hours.Length; x++)
                {
                    Look.Hour = hours[x];
                    if (!fight) yield return Calm();
                    yield return Wait(1.1f);
                    yield return null;
                    stand();
                    yield return Toned();
                    sheet.Put(x, row, cell);
                    t.AppendLine(name+";"+N(hours[x])+";"+tone.Row);
                    views.Add((name, hours[x], tone));
                }
                row++;
            }
            foreach (string a in more)
            {
                h.Teleport(World.On(a)+Vector3.up*.1f, World.Yaw(a));
                yield return Wait(1.6f);
                yield return Until(() => World.I.Stream.Waiting == 0, 5);
                yield return Row(a, Follow);
            }
            foreach (var (name, a, from, to) in free)
            {
                h.Teleport(World.On(a)+Vector3.up*.1f, World.Yaw(a));
                yield return Wait(1.6f);
                yield return Until(() => World.I.Stream.Waiting == 0, 5);
                Vector3 o = World.At(a);
                yield return Row(name, () => { eye.fieldOfView = 60; Stand(o+from, o+to); });
            }
            foreach (var (name, a, up, pitch) in flights)
            {
                h.Teleport(World.On(a)+Vector3.up*up, World.Yaw(a));
                h.TakeOff();
                yield return Wait(1.6f);
                Cam.Pitch = pitch;
                yield return Until(() => World.I.Stream.Waiting == 0, 5);
                yield return Row(name, Follow);
            }
            // Arenas with their boss in them.
            Vector3 at = World.On("boss_spawn");
            yield return Place(at+Vector3.back*26, Vector3.forward);
            var maw = Mawgrid.Spawn(at, 180);
            yield return Until(() => maw && maw.transform.position.y < at.y+1, 12);
            yield return Wait(4);
            if (maw) maw.enabled = false;
            yield return Row("arena: Mawgrid", () => { eye.fieldOfView = 60; Stand(at+new Vector3(6, 2.4f, -34), at+Vector3.up*5); }, true);
            if (maw) Destroy(maw.gameObject);
            Hud.Boss(false);
            at = World.On("post_roof");
            float yaw = World.Yaw("post_roof");
            Vector3 d = Quaternion.Euler(0, yaw, 0)*Vector3.forward;
            yield return Place(at-d*9, d);
            var post = Postmaster.Spawn(at, yaw+180);
            yield return Wait(5);
            if (post) post.enabled = false;
            yield return Row("arena: Postmaster", () => { eye.fieldOfView = 60; Stand(at-d*12+Vector3.up*2.2f, (post ? post.Center : at)); }, true);
            if (post) Destroy(post.gameObject);
            Hud.Boss(false);
            yield return Wait(.5f);
            // Atelier and person editor do not know the hour, one picture each.
            IEnumerator Single(string name, int column)
            {
                yield return Wait(2.2f);
                Follow();
                yield return Toned(false);
                sheet.Put(column, row, cell);
                t.AppendLine(name+";-1;"+tone.Row);
                views.Add((name, -1, tone));
            }
            var S = Showroom.I;
            S.Enter();
            yield return Wait(2);
            int k = 0;
            foreach (var (what, light) in new[] { ("HALCYON exosuit", 0), ("HALCYON exosuit", 1), ("HALCYON exosuit", 2), ("Mawgrid", 0), ("Kestrel", 0), ("Arclight", 0) })
            {
                var e = S.Entries.Find(x => x.Name == what);
                if (e == null) continue;
                S.Light = light;
                S.Show(e);
                yield return Single("atelier: "+what+", "+Showroom.Lights[light], k%3);
                if (++k%3 == 0) row++;
            }
            S.Light = 0;
            Hud.Close();
            S.Leave();
            yield return Wait(2);
            S.Tailor();
            yield return Wait(2);
            yield return Single("person editor: whole", 0);
            S.Closeup(2);
            yield return Wait(3);   // the camera glides there
            yield return Single("person editor: face", 1);
            Hud.Close();
            S.Leave();
            yield return Wait(2);
            sheet.Save("views");
            Table("views", t);
            Game.God = false;
            Check($"{views.Count} further views were measured", views.Count > 100);
            Judge("views", views);
        }
        readonly List<(string name, float hour, Tone tone)> views = new List<(string, float, Tone)>();

        // ---------------------------------------------------------------- targets
        /// <summary>Views that are allowed to miss a target, each with its reason. The reason is written into the report and into the document.</summary>
        static readonly Dictionary<string, string> excused = new Dictionary<string, string>();
        static readonly HashSet<string> indoors = new HashSet<string>
        {
            "garage_inside", "arcade_cab_1", "shop_counter", "home_inside", "tea_inside", "customs_office", "customs_vault", "station_inside", "station_platform", "lab_inside", "foundry_inside", "dome_inside", "metro_center",
            "undercroft_start", "undercroft_valve_1", "undercroft_mirror_2", "undercroft_engine", "station_gallery", "foundry_catwalk", "lab_upper", "customs_stairs", "home_desk", "metro_in", "undercroft_valve_2", "undercroft_valve_3", "undercroft_mirror_1", "undercroft_mirror_4",
        };
        const float NeedOut = 40, NeedIn = 45, MostBlack = 35, MostBlown = 2;

        /// <summary>One check per target: median outside and inside, nearly black share, blown out share.</summary>
        void Judge(string what, List<(string name, float hour, Tone tone)> list)
        {
            void Rule(string rule, Func<(string name, float hour, Tone tone), bool> good, Func<Tone, float> value)
            {
                var bad = list.Where(v => !good(v)).ToList();
                var left = bad.Where(v => !excused.ContainsKey(v.name)).ToList();
                string S(IEnumerable<(string name, float hour, Tone tone)> l) => string.Join(", ", l.Select(v => $"{v.name} {N(v.hour)}h {N(value(v.tone))}"));
                Check($"{what}: {rule}, {list.Count-bad.Count} of {list.Count} views"+(bad.Count > left.Count ? $"; allowed: {S(bad.Except(left))}" : "")+(left.Count > 0 ? $"; missed: {S(left)}" : ""), left.Count == 0);
            }
            Rule($"median at least {NeedOut} outside and {NeedIn} inside", v => v.tone.Mid >= (indoors.Contains(v.name) ? NeedIn : NeedOut), t => t.Mid);
            Rule($"at most {MostBlack} % nearly black", v => v.tone.Black <= MostBlack, t => t.Black);
            Rule($"at most {MostBlown} % blown out", v => v.tone.Blown <= MostBlown, t => t.Blown);
        }

        // ---------------------------------------------------------------- figures against what is behind them
        static readonly string[] fronts = { "plaza_center", "oldtown_center", "blocks_center", "harbour_center", "customs_yard", "works_center", "tech_center", "wild_start", "gorge_start", "gorge_camp", "post_roof", "station_inside", "foundry_inside", "dome_inside", "metro_center", "undercroft_start" };
        IEnumerator Sight()
        {
            float[] hours = { 13, 17.4f, 22 }, far = { 5, 15, 30 };
            yield return Bright(World.On("plaza_center"), 12);
            Eye(960, 540, 60);
            settle = 6;
            Game.Profile.Unequip(Slot.Pet);     // the moth flies through the picture and hides the enemy or its background
            // -nexus-lift 0 measures without the extra light at night, 1 is the game
            string[] a = Environment.GetCommandLineArgs();
            int o = Array.IndexOf(a, "-nexus-lift");
            Ambience.Lift = o >= 0 && o+1 < a.Length ? float.Parse(a[o+1], System.Globalization.CultureInfo.InvariantCulture) : 1;
            var t = new StringBuilder("place;hour;distance m;pixels;figure brightness;surround brightness;difference;colour difference (Lab);figure nearly black %;outline that stands out %\n");
            var sheet = new Sheet(hours.Length*far.Length, fronts.Length, 240, 270);
            var small = new Texture2D(240, 270, TextureFormat.RGB24, false);
            int n = 0, weak = 0, flat = 0;
            var worst = new List<string>();
            for (int y = 0; y < fronts.Length; y++)
            {
                Vector3 at = World.On(fronts[y]), d = Quaternion.Euler(0, World.Yaw(fronts[y]), 0)*Vector3.forward;
                Gone();
                yield return Place(at, d);
                yield return Until(() => World.I.Stream.Waiting == 0, 5);
                for (int k = 0; k < far.Length; k++)
                {
                    // Slightly to the right, so that the hero does not hide the enemy.
                    Vector3 side = Quaternion.Euler(0, 90, 0)*d, p = at+d*far[k]+side*(1.2f+far[k]*.14f);
                    if (!Kit.Ground(p, out var g, 6, 14) || Physics.Linecast(at+Vector3.up*1.9f, g.point+Vector3.up*1.2f, L.Sight, QueryTriggerInteraction.Ignore)) continue;
                    var foe = Foe.Spawn<Trooper>(g.point, World.Yaw(fronts[y])+205);
                    yield return Wait(.5f);
                    foe.enabled = false;
                    var parts = foe.GetComponentsInChildren<Renderer>();
                    for (int x = 0; x < hours.Length; x++)
                    {
                        Look.Hour = hours[x];
                        yield return Wait(1);
                        Follow();
                        var bare = new List<bool>();
                        var was = parts.Select(r => r ? r.gameObject.layer : 0).ToArray();
                        foreach (var r in parts) if (r) r.gameObject.layer = 31;
                        yield return Marked(1 << 31, bare);
                        for (int i = 0; i < parts.Length; i++) if (parts[i]) parts[i].gameObject.layer = was[i];
                        yield return Snap();
                        var px = cell.GetPixels32();
                        Contrast(px, bare, cell.width, cell.height, out int count, out float figure, out float round, out float lab, out float dark, out Vector2Int mid);
                        Cut(px, cell.width, cell.height, mid, Mathf.Clamp((int)(900/far[k]), 40, 180), small);
                        sheet.Put(x*far.Length+k, y, small);
                        if (count < 60) continue;
                        n++;
                        float gap = Mathf.Abs(figure-round);
                        float edge = Outline(px, bare, cell.width, cell.height);
                        t.AppendLine(string.Join(";", fronts[y], N(hours[x]), N(far[k]), count.ToString(), N(figure), N(round), N(figure-round), N(lab), N(dark), N(edge)));
                        if (gap < 20 && lab < 14) flat++;
                        if (gap >= 20 || lab >= 14 || edge >= 60) continue;
                        weak++;
                        worst.Add($"{fronts[y]} {N(hours[x])}h {far[k]:0} m {N(figure)}/{N(round)} outline {N(edge)} %");
                    }
                    if (foe) Destroy(foe.gameObject);
                    yield return null;
                }
            }
            sheet.Save("sight");
            Table("sight", t);
            Gone();
            Game.God = false;
            Check($"enemies stand out from what is behind them (difference 20 in brightness or 14 in colour, on average or along 60 % of the outline) in {n-weak} of {n} views, on average alone in {n-flat}"+(weak > 0 ? "; weak: "+string.Join(", ", worst) : ""), n > 60 && weak <= n*.1f);
        }
        /// <summary>
        /// Share of the outline where the figure differs from what is right behind it. The average of a whole figure says little: a dark body with a lit edge
        /// has the same average as the wall behind it and is still seen at once. Same limits as for the average.
        /// </summary>
        static float Outline(Color32[] px, List<bool> bare, int w, int h)
        {
            int all = 0, seen = 0;
            for (int y = 2; y < h-2; y++)
                for (int x = 2; x < w-2; x++)
                {
                    int i = x+y*w;
                    if (bare[i] || !bare[i-1] && !bare[i+1] && !bare[i-w] && !bare[i+w]) continue;
                    Vector3 a = default, b = default;
                    float ga = 0, gb = 0;
                    int na = 0, nb = 0;
                    for (int v = -2; v <= 2; v++)
                        for (int u = -2; u <= 2; u++)
                        {
                            int k = i+u+v*w;
                            if (bare[k]) { b += Lab(px[k]); gb += Grey(px[k]); nb++; }
                            else if (Mathf.Abs(u) <= 1 && Mathf.Abs(v) <= 1) { a += Lab(px[k]); ga += Grey(px[k]); na++; }
                        }
                    all++;
                    if (Mathf.Abs(ga/na-gb/nb) >= 20 || (a/na-b/nb).magnitude >= 14) seen++;
                }
            return seen*100f/Mathf.Max(1, all);
        }
        static void Contrast(Color32[] px, List<bool> bare, int w, int h, out int count, out float figure, out float round, out float lab, out float dark, out Vector2Int mid)
        {
            count = 0;
            int nr = 0, x0 = w, x1 = 0, y0 = h, y1 = 0, black = 0;
            Vector3 a = default, b = default;
            figure = round = 0;
            for (int i = 0; i < px.Length; i++)
                if (!bare[i])
                {
                    int x = i%w, y = i/w;
                    x0 = Mathf.Min(x0, x); x1 = Mathf.Max(x1, x); y0 = Mathf.Min(y0, y); y1 = Mathf.Max(y1, y);
                    count++;
                    float g = Grey(px[i]);
                    figure += g;
                    if (g < Black) black++;
                    a += Lab(px[i]);
                }
            mid = new Vector2Int((x0+x1)/2, (y0+y1)/2);
            int pad = Mathf.Max(3, (y1-y0)/6);
            for (int y = Mathf.Max(0, y0-pad); y <= Mathf.Min(h-1, y1+pad); y++)
                for (int x = Mathf.Max(0, x0-pad); x <= Mathf.Min(w-1, x1+pad); x++)
                    if (bare[x+y*w]) { round += Grey(px[x+y*w]); b += Lab(px[x+y*w]); nr++; }
            figure /= Mathf.Max(1, count);
            round /= Mathf.Max(1, nr);
            dark = black*100f/Mathf.Max(1, count);
            lab = (a/Mathf.Max(1, count)-b/Mathf.Max(1, nr)).magnitude;
        }
        static Vector3 Lab(Color32 c)
        {
            Color l = ((Color)c).linear;
            float F(float t) => t > .008856f ? Mathf.Pow(t, 1/3f) : 7.787f*t+16/116f;
            float x = F((l.r*.4124f+l.g*.3576f+l.b*.1805f)/.9505f), y = F(l.r*.2126f+l.g*.7152f+l.b*.0722f), z = F((l.r*.0193f+l.g*.1192f+l.b*.9505f)/1.089f);
            return new Vector3(116*y-16, 500*(x-y), 200*(y-z));
        }
        /// <summary>A part of the picture around a point, enlarged without smoothing.</summary>
        static void Cut(Color32[] px, int w, int h, Vector2Int mid, int half, Texture2D into)
        {
            var o = new Color32[into.width*into.height];
            for (int y = 0; y < into.height; y++)
                for (int x = 0; x < into.width; x++)
                {
                    int sx = mid.x+(int)((x/(float)into.width-.5f)*half*2*into.width/into.height), sy = mid.y+(int)((y/(float)into.height-.5f)*half*2);
                    o[x+y*into.width] = px[Mathf.Clamp(sx, 0, w-1)+Mathf.Clamp(sy, 0, h-1)*w];
                }
            into.SetPixels32(o);
        }

        // ---------------------------------------------------------------- large pictures
        /// <summary>Single pictures in 4K, drawn by the pipeline in that size. -nexus-views place@hour,place@hour chooses others.</summary>
        IEnumerator Uhd()
        {
            var h = Game.Hero;
            string list = Argument("-nexus-views"), size = Argument("-nexus-size");
            if (string.IsNullOrEmpty(list)) list = "plaza_center@13,plaza_center@22,oldtown_center@17.4,oldtown_center@22,gorge_start@13,gorge_start@22,home_street@22,foundry_inside@22,station_inside@22,dome_inside@22,lab_inside@13,undercroft_start@13";
            yield return Bright(World.On("plaza_center"), 12);
            int high = int.TryParse(size, out int s) ? s : 2160;
            Eye(high*16/9, high, 60);
            settle = 8;
            int n = 0;
            foreach (string v in list.Split(','))
            {
                string a = v.Split('@')[0];
                Look.Hour = float.Parse(v.Split('@')[1], System.Globalization.CultureInfo.InvariantCulture);
                h.Teleport(World.On(a)+Vector3.up*.1f, World.Yaw(a));
                yield return Wait(1.8f);
                yield return Until(() => World.I.Stream.Waiting == 0, 6);
                yield return Wait(.6f);
                yield return Until(() => Look.MirrorReady, 4);
                Follow();
                yield return Snap();
                File.WriteAllBytes(Path.Combine(outDir, $"uhd_{a}_{v.Split('@')[1].Replace('.', '_')}.jpg"), cell.EncodeToJPG(93));
                n++;
            }
            Game.God = false;
            Check($"{n} pictures of {cell.width} x {cell.height} were taken", n > 0);
        }
    }
}
#endif
