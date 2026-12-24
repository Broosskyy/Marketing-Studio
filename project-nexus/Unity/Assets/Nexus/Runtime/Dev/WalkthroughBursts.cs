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
    /// <summary>
    /// Part bursts: every kind of explosion at the same place in front of the same camera, compared by outline alone. The pictures are turned into black and
    /// white first (changed or not), so another colour does not count as another form. The first version runs along as the measure.
    /// </summary>
    public sealed partial class Walkthrough
    {
        const int BW = 320, BH = 180;
        static readonly int[] moments = { 2, 6, 12, 20, 32, 56 };

        sealed class Burst
        {
            public string Name;
            public readonly List<bool[]> Mask = new List<bool[]>();
            /// <summary>Share of the picture that changed, and that is burnt out, at each moment.</summary>
            public readonly List<float> Share = new List<float>(), White = new List<float>();
        }

        IEnumerator BurstPart()
        {
            var h = Game.Hero;
            Game.God = true;
            Game.Profile.Unequip(Slot.Pet);
            Gone();
            Vector3 at = World.On("plaza_center")+new Vector3(0, 0, 34);
            if (Kit.Ground(at, out var g, 4, 8)) at = g.point;
            yield return Place(at-Vector3.forward*30, Vector3.back);
            float shake = Settings.Shake;
            Settings.Shake = 0;
            var canvases = FindObjectsByType<Canvas>(FindObjectsSortMode.None).Where(c => c.enabled).ToList();
            var full = new RenderTexture(Screen.width, Screen.height, 0, RenderTextureFormat.ARGB32);
            var small = new RenderTexture(BW, BH, 0, RenderTextureFormat.ARGB32);
            var tex = new Texture2D(BW, BH, TextureFormat.RGB24, false);
            Color32[] Look_()
            {
                ScreenCapture.CaptureScreenshotIntoRenderTexture(full);
                Graphics.Blit(full, small);
                var old = RenderTexture.active;
                RenderTexture.active = small;
                tex.ReadPixels(new Rect(0, 0, BW, BH), 0, 0, false);
                tex.Apply(false);
                RenderTexture.active = old;
                return tex.GetPixels32();
            }
            // Out of the same capture: a second one in the same frame comes out black.
            var large = new Texture2D(Screen.width, Screen.height, TextureFormat.RGB24, false);
            var turned = new RenderTexture(Screen.width, Screen.height, 0, RenderTextureFormat.ARGB32);
            void Save(string name)
            {
                bool down = SystemInfo.graphicsUVStartsAtTop;
                Graphics.Blit(full, turned, new Vector2(1, down ? -1 : 1), new Vector2(0, down ? 1 : 0));
                var old = RenderTexture.active;
                RenderTexture.active = turned;
                large.ReadPixels(new Rect(0, 0, large.width, large.height), 0, 0, false);
                large.Apply(false);
                RenderTexture.active = old;
                File.WriteAllBytes(Path.Combine(outDir, name+".jpg"), large.EncodeToJPG(88));
            }
            static bool[] Changed(Color32[] a, Color32[] b)
            {
                var m = new bool[a.Length];
                for (int i = 0; i < m.Length; i++) m[i] = Mathf.Max(Mathf.Abs(a[i].r-b[i].r), Mathf.Abs(a[i].g-b[i].g), Mathf.Abs(a[i].b-b[i].b)) > 26;
                return m;
            }
            static float Overlap(bool[] a, bool[] b)
            {
                int both = 0, any = 0;
                for (int i = 0; i < a.Length; i++) { if (a[i] && b[i]) both++; if (a[i] || b[i]) any++; }
                return any == 0 ? 1 : both/(float)any;
            }
            // Mean over the moments in which the form is what one sees: .10 to .33 s.
            static float Alike(Burst a, Burst b) => Enumerable.Range(1, 3).Average(i => Overlap(a.Mask[i], b.Mask[i]));

            var all = new List<Burst>();
            float noise = 0;
            IEnumerator One(string name, Action run)
            {
                Vector3 eye = at+new Vector3(0, 2.6f, -12), look = at+new Vector3(0, 1.7f, 0);
                Cam.Direct(null, new Cam.Shot { A = eye, B = eye, LookA = look, LookB = look, Time = 5, FovA = 50, FovB = 50 });
                yield return Wait(.6f);
                foreach (var c in canvases) if (c) c.enabled = false;
                Time.captureFramerate = 60;
                yield return null;
                yield return new WaitForEndOfFrame();
                var before = Look_();
                for (int i = 0; i < 12; i++) yield return null;
                yield return new WaitForEndOfFrame();
                noise = Mathf.Max(noise, Changed(before, Look_()).Count(x => x)/(float)(BW*BH));       // people and trees move, too
                yield return null;
                run();
                var b = new Burst { Name = name };
                for (int f = 1; f <= moments[moments.Length-1]; f++)
                {
                    yield return new WaitForEndOfFrame();
                    int k = Array.IndexOf(moments, f);
                    if (k >= 0)
                    {
                        var now = Look_();
                        b.Mask.Add(Changed(before, now));
                        b.Share.Add(b.Mask[k].Count(x => x)/(float)(BW*BH));
                        b.White.Add(now.Count(x => x.r > 246 && x.g > 246 && x.b > 246)/(float)(BW*BH));
                        Save($"burst_{name}_{k}");
                    }
                    yield return null;
                }
                all.Add(b);
                Time.captureFramerate = 0;
                foreach (var c in canvases) if (c) c.enabled = true;
                yield return Until(() => !Cam.Directing, 8);
                yield return Wait(1.5f);
            }
            var firsts = new[] { Boom.Fire, Boom.Plasma, Boom.Pixel, Boom.Gold, Boom.Void };
            foreach (var s in firsts) yield return One("first_"+s.ToString().ToLowerInvariant(), () => Fx.Classic(at+Vector3.up*.8f, 2.6f, s, false));
            foreach (Boom s in Enum.GetValues(typeof(Boom))) yield return One(s.ToString().ToLowerInvariant(), () => Fx.Explode(at+Vector3.up*.8f, 2.6f, s, false));
            yield return One("wave", () => Fx.Wave(at+Vector3.up, 5, .45f, Fx.White, Fx.Amber));

            var table = new StringBuilder("a;b;overlap\n");
            (float most, float mean, string who) Pairs(List<Burst> l)
            {
                float most = 0, sum = 0;
                int n = 0;
                string who = "";
                for (int i = 0; i < l.Count; i++)
                    for (int j = i+1; j < l.Count; j++)
                    {
                        float o = Alike(l[i], l[j]);
                        table.AppendLine($"{l[i].Name};{l[j].Name};{Num(o)}");
                        sum += o;
                        n++;
                        if (o > most) { most = o; who = l[i].Name+" and "+l[j].Name; }
                    }
                return (most, sum/n, who);
            }
            var was = Pairs(all.Where(b => b.Name.StartsWith("first_")).ToList());
            var now_ = Pairs(all.Where(b => !b.Name.StartsWith("first_") && b.Name != "wave").ToList());
            table.AppendLine("name;"+string.Join(";", moments.Select(m => $"share {m/60f:0.00} s"))+";"+string.Join(";", moments.Select(m => $"white {m/60f:0.00} s")));
            foreach (var b in all) table.AppendLine(b.Name+";"+string.Join(";", b.Share.Select(x => Num(x, "0.000")))+";"+string.Join(";", b.White.Select(x => Num(x, "0.000"))));
            File.WriteAllText(Path.Combine(outDir, "bursts.csv"), table.ToString());
            log.AppendLine($"  outline shared by two kinds: first version {was.mean:P0} on average, {was.most:P0} at most ({was.who}); now {now_.mean:P0} and {now_.most:P0} ({now_.who}); movement of the street {noise:P1}");
            Check($"explosions differ in outline, not only in colour (two share {now_.mean:P0} on average, {now_.most:P0} at most: {now_.who})", now_.mean < .40f && now_.most < .60f);
            Check($"the measure finds the first version too much alike ({was.mean:P0} on average, {was.most:P0} at most)", was.most >= .60f);
            var news = all.Where(b => !b.Name.StartsWith("first_")).ToList();
            var bright = news.OrderByDescending(b => b.White.Skip(4).Max()).First();
            Check($"half a second after an explosion nothing is burnt out ({bright.Name}: {bright.White.Skip(4).Max():P1} of the picture)", bright.White.Skip(4).Max() < .02f);
            var wide = news.OrderByDescending(b => b.Share.Max()).First();
            Check($"an explosion of 2.6 m at 12 m leaves the picture readable ({wide.Name}: {wide.Share.Max():P0} at most)", wide.Share.Max() < .40f);

            // The same without ground, and with the kinds of damage of the rules.
            foreach (Element e in Enum.GetValues(typeof(Element))) Fx.Explode(at+Vector3.up*14, 2, e, false);
            yield return Wait(.2f);
            Check($"every element has an explosion in the air, too ({Fx.Surfaces} surfaces, budget {Profiles.Now.Surfaces})", Fx.Surfaces > 0 && Fx.Surfaces <= Profiles.Now.Surfaces);
            Fx.Clear();
            yield return null;
            int rest = Fx.Surfaces;
            foreach (Boom s in Enum.GetValues(typeof(Boom))) Fx.Explode(at+Vector3.up*20, 2, s, false);
            Fx.Crystals(at, Vector3.up, 1.5f, 9, 1);
            Fx.Wave(at+Vector3.up*20, 5, .5f, Fx.White, Fx.Amber);
            yield return Wait(4);
            Check($"nothing of it is left over ({Fx.Surfaces} surfaces, {rest} before)", Fx.Surfaces <= rest);
            // ---- the dome of the hero at night: whoever stands in it still sees who comes
            float hour = Look.Hour;
            Look.Hour = 22;
            h.Change(Form.Suit, true);
            yield return Place(at, Vector3.forward);
            Dummy<Lancer>(at+Vector3.forward*6, 9000);
            yield return Wait(2.5f);
            int slot = Array.FindIndex(h.Powers.Skills, x => x.Id == "aegis");
            Color32[] dark = null, lit = null;
            IEnumerator Night(string name, Action<Color32[]> to)
            {
                foreach (var c in canvases) if (c) c.enabled = false;
                yield return null;
                yield return new WaitForEndOfFrame();
                to(Look_());
                Save("aegis_"+name);
                foreach (var c in canvases) if (c) c.enabled = true;
            }
            yield return Night("before", x => dark = x);
            if (slot >= 0)
            {
                h.Energy = h.MaxEnergy;
                h.Powers.Skills[slot].Left = 0;
                Controls.Keep("skill"+(slot+1), true);
                yield return null;
                yield return null;
                Controls.LetGo();
                yield return Wait(1.6f);
            }
            bool dome = h.Powers.ShieldLeft > 0;
            yield return Night("after", x => lit = x);
            float more = 0;
            int seen = 0;
            for (int y = BH/5; y < BH*4/5; y++)
                for (int x = BW*35/100; x < BW*65/100; x++)
                {
                    Color32 p = dark[y*BW+x], q = lit[y*BW+x];
                    more += Mathf.Max(q.r, q.g, q.b)-Mathf.Max(p.r, p.g, p.b);
                    seen++;
                }
            more /= seen;
            Check($"the dome does not hide hero and enemy at night (slot {slot}, dome {dome}, the middle of the picture gets {more:0} of 255 brighter)", dome && more < 36);
            Look.Hour = hour;
            Gone();
            Settings.Shake = shake;
            full.Release();
            small.Release();
            turned.Release();
            Destroy(tex);
            Destroy(large);
            Game.God = false;
        }
    }
}
#endif
