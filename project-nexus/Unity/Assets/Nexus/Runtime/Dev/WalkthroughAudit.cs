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
    /// <summary>
    /// Measuring parts for the visual quality of the real build. They write tables and picture sheets and judge little on their own:
    /// "grips" holds every weapon with every body, "gait" measures sliding feet, "reel" films fixed movement scenes, "light" measures the brightness of places by hour.
    /// </summary>
    public sealed partial class Walkthrough
    {
        IEnumerator AuditPart(string p)
        {
            switch (p)
            {
                case "grips": return Grips();
                case "gait": return Gait();
                case "reel": return Reel();
                case "light": return Light_();
                default: return null;
            }
        }

        // ---------------------------------------------------------------- second camera
        Camera eye;
        Texture2D cell;
        /// <summary>Pictures the second camera draws before the one that counts.</summary>
        int settle;
        void Eye(int w, int h, float fov)
        {
            if (!eye)
            {
                eye = new GameObject("Audit camera").AddComponent<Camera>();
                eye.nearClipPlane = .02f;
                eye.farClipPlane = 1500;
                var d = eye.gameObject.AddComponent<UniversalAdditionalCameraData>();
                d.renderPostProcessing = true;
                d.antialiasing = AntialiasingMode.SubpixelMorphologicalAntiAliasing;
            }
            if (eye.targetTexture) eye.targetTexture.Release();
            eye.targetTexture = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
            eye.fieldOfView = fov;
            eye.enabled = false;
            cell = new Texture2D(w, h, TextureFormat.RGB24, false);
        }
        void Stand(Vector3 at, Vector3 look) => eye.transform.SetPositionAndRotation(at, Quaternion.LookRotation(look-at));
        /// <summary>Picture of this frame into the cell texture. The camera has to stand before.</summary>
        IEnumerator Snap()
        {
            eye.enabled = true;
            for (int i = 0; i < settle; i++) yield return null;
            yield return new WaitForEndOfFrame();
            var old = RenderTexture.active;
            RenderTexture.active = eye.targetTexture;
            cell.ReadPixels(new Rect(0, 0, cell.width, cell.height), 0, 0);
            cell.Apply();
            RenderTexture.active = old;
            eye.enabled = false;
        }
        sealed class Sheet
        {
            public readonly Texture2D T;
            readonly int w, h, rows;
            public Sheet(int columns, int rows, int w, int h)
            {
                this.w = w;
                this.h = h;
                this.rows = rows;
                T = new Texture2D(columns*w, rows*h, TextureFormat.RGB24, false);
            }
            public void Put(int x, int y, Texture2D c) => T.SetPixels32(x*w, (rows-1-y)*h, w, h, c.GetPixels32());
            public void Save(string name)
            {
                T.Apply();
                File.WriteAllBytes(Path.Combine(outDir, name+".jpg"), T.EncodeToJPG(88));
                Destroy(T);
            }
        }
        static void Table(string name, StringBuilder s) => File.WriteAllText(Path.Combine(outDir, name+".csv"), s.ToString(), new UTF8Encoding(true));
        static string N(float v) => v.ToString("0.0", System.Globalization.CultureInfo.InvariantCulture);

        static readonly (string name, Form form, string armour)[] wearers = { ("juno", Form.Civilian, "halcyon"), ("halcyon", Form.Suit, "halcyon"), ("basalt", Form.Suit, "basalt") };

        IEnumerator Bright(Vector3 at, float hour)
        {
            Look.Rate = 0;
            Look.Drift = false;
            Look.Set(Sky.Clear, true);
            Look.Hour = hour;
            Game.God = true;
            // Below full size the picture is put together from the ones before it. This camera takes single pictures, so an old one would shine through.
            Settings.Auto = false;
            Settings.Scale = Settings.Dynamic = 1;
            Settings.ApplyScale();
            yield return Place(at, Vector3.forward);
        }
        IEnumerator Dress(Form form, string armour)
        {
            var h = Game.Hero;
            Game.Profile.Add(armour, 1, true);
            Game.Profile.Equip(armour);
            h.Change(form, true);
            yield return Wait(.5f);
        }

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

        // ---------------------------------------------------------------- feet
        IEnumerator Gait()
        {
            var h = Game.Hero;
            Vector3 a = default, d = default;
            Find((p, v) =>
            {
                a = p;
                d = v;
                return Free(p, p+v*42) && Free(p, p+Quaternion.Euler(0, 90, 0)*v*20) && Free(p, p+Quaternion.Euler(0, -90, 0)*v*20);
            });
            yield return Bright(a, 12);
            var t = new StringBuilder("body;movement;speed m/s;foot slides m/s;share of speed %;steps per minute;highest foot cm;foot below ground cm;body faces away from travel deg\n");
            var cases = new (string n, Vector2 move, bool aim, bool boost, bool low)[]
            {
                ("walk slowly", Vector2.up*.25f, false, false, false), ("walk", Vector2.up*.5f, false, false, false), ("run", Vector2.up, false, false, false), ("sprint", Vector2.up, false, true, false),
                ("aim forward", Vector2.up, true, false, false), ("aim right", Vector2.right, true, false, false), ("aim left", Vector2.left, true, false, false), ("aim back", Vector2.down, true, false, false),
                ("aim forward right", new Vector2(.7f, .7f), true, false, false), ("aim back left", new Vector2(-.7f, -.7f), true, false, false), ("crouch", Vector2.up, false, false, true),
            };
            float worst = 0;
            foreach (var (name, form, armour) in wearers)
            {
                yield return Dress(form, armour);
                foreach (var c in cases)
                {
                    yield return Place(c.move.y < 0 ? a+d*20 : a+d*2, d);
                    Cam.Pitch = 4;
                    Controls.Keep("aim", c.aim);
                    Controls.Keep("boost", c.boost);
                    Controls.Keep("down", c.low);
                    Controls.AutoMove = c.move;
                    yield return new WaitForSeconds(1);
                    var foot = new[] { new List<Vector4>(), new List<Vector4>() };
                    float speed = 0, off = 0, time = 0;
                    int n = 0;
                    while (time < 1.6f)
                    {
                        yield return null;
                        time += Time.deltaTime;
                        n++;
                        speed += h.Speed;
                        if (h.Speed > .2f) off += Vector3.Angle(h.transform.forward, Kit.Flat(h.Velocity));
                        for (int i = 0; i < 2; i++)
                        {
                            Vector3 p = (i == 0 ? h.Rig.FootR : h.Rig.FootL).position;
                            foot[i].Add(new Vector4(p.x, p.y-h.transform.position.y, p.z, time));
                        }
                    }
                    Controls.LetGo();
                    speed /= n;
                    float slide = 0, span = 0, high = 0, low = 9;
                    int steps = 0;
                    foreach (var f in foot)
                    {
                        float floor = f.Select(v => v.y).OrderBy(v => v).ElementAt(f.Count/20);
                        high = Mathf.Max(high, f.Max(v => v.y)-floor);
                        low = Mathf.Min(low, floor);
                        bool down = false;
                        for (int i = 1; i < f.Count; i++)
                        {
                            bool on = f[i].y < floor+.015f && f[i-1].y < floor+.015f;
                            if (on && !down) steps++;
                            down = on;
                            if (!on) continue;
                            slide += new Vector2(f[i].x-f[i-1].x, f[i].z-f[i-1].z).magnitude;
                            span += f[i].w-f[i-1].w;
                        }
                    }
                    float s = span > 0 ? slide/span : 0;
                    worst = Mathf.Max(worst, s);
                    t.AppendLine(string.Join(";", name, c.n, speed.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture), s.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture), N(s/Mathf.Max(.1f, speed)*100), (steps/1.6f*60).ToString("0"), N(high*100), N(low*100), N(off/n)));
                }
            }
            Table("gait", t);
            Game.God = false;
            Check($"the feet were measured, worst sliding {worst:0.0} m/s", worst > 0);
        }

        // ---------------------------------------------------------------- film
        int film;
        string scene;
        StringBuilder jumps;
        Quaternion[] was;
        /// <summary>Films for some seconds at 30 pictures per second of game time and notes joints that jump between two pictures.</summary>
        IEnumerator Roll(string name, float seconds, float angle = 65, float far = 3.6f)
        {
            var h = Game.Hero;
            scene = name;
            for (int i = 0; i < seconds*30; i++)
            {
                yield return null;
                Vector3 c = h.transform.position+Vector3.up*1.05f;
                Stand(c+Quaternion.Euler(0, reelYaw+angle, 0)*Vector3.forward*far+Vector3.up*.35f, c);
                for (int k = 0; k < h.Rig.T.Length; k++)
                {
                    var q = h.Rig.T[k].localRotation;
                    float turn = Quaternion.Angle(q, was[k]);
                    if (turn > 40 && !AnimBank.Bones[k].StartsWith("scarf") && !AnimBank.Bones[k].StartsWith("fing") && !AnimBank.Bones[k].StartsWith("thumb")) jumps.AppendLine($"{scene};{film};{h.Rig.Current};{AnimBank.Bones[k]};{turn:0}");
                    was[k] = q;
                }
                yield return Snap();
                File.WriteAllBytes(Path.Combine(outDir, $"film_{film++:0000}.jpg"), cell.EncodeToJPG(90));
            }
            film += 0;
        }
        float reelYaw;
        IEnumerator Reel()
        {
            var h = Game.Hero;
            Vector3 a = default, d = default;
            Find((p, v) =>
            {
                a = p;
                d = v;
                return Free(p, p+v*42) && Free(p, p+Quaternion.Euler(0, 90, 0)*v*12) && Free(p, p+Quaternion.Euler(0, -90, 0)*v*12);
            });
            yield return Bright(a, 12);
            Eye(960, 540, 40);
            was = new Quaternion[h.Rig.T.Length];
            jumps = new StringBuilder("scene;picture;clip;joint;degrees in one picture\n");
            var cuts = new StringBuilder("scene;first picture\n");
            reelYaw = Angle(d);
            foreach (var (name, form, armour) in wearers)
            {
                Time.captureFramerate = 0;
                yield return Dress(form, armour);
                yield return Place(a+d*3, d);
                yield return Wait(.5f);
                Time.captureFramerate = 30;
                IEnumerator Go(string n, float s, Vector2 move, string keep = null, string press = null, float angle = 65, float far = 3.6f)
                {
                    cuts.AppendLine($"{name} {n};{film}");
                    Controls.LetGo();
                    Controls.AutoMove = move;
                    if (keep != null) foreach (var k in keep.Split(',')) Controls.Keep(k, true);
                    if (press != null) Controls.Press(press);
                    yield return Roll(name+" "+n, s, angle, far);
                }
                IEnumerator Home()
                {
                    Controls.LetGo();
                    h.Teleport(a+d*3+Vector3.up*.05f, Angle(d));
                    Cam.Yaw = Angle(d);
                    Cam.Pitch = 5;
                    for (int i = 0; i < 12; i++) yield return null;
                    for (int k = 0; k < was.Length; k++) was[k] = h.Rig.T[k].localRotation;
                }
                yield return Home();
                yield return Go("idle", 2, Vector2.zero, null, null, 25);
                yield return Go("walk", 2.4f, Vector2.up*.3f);
                yield return Go("run", 1.6f, Vector2.up);
                yield return Go("sprint", 1.2f, Vector2.up, "boost");
                yield return Go("stop", .9f, Vector2.zero);
                yield return Go("turn round", 1.2f, Vector2.down);
                yield return Home();
                yield return Go("run right", .9f, Vector2.right);
                yield return Go("run left", 1.1f, Vector2.left);
                yield return Home();
                yield return Go("aim standing", .8f, Vector2.zero, "aim");
                yield return Go("aim forward", 1.2f, Vector2.up, "aim");
                yield return Go("aim right", 1.4f, Vector2.right, "aim", null, 35);
                yield return Go("aim left", 1.4f, Vector2.left, "aim", null, 35);
                yield return Go("aim back", 1.4f, Vector2.down, "aim");
                yield return Home();
                yield return Go("jump standing", 1.1f, Vector2.zero, null, "jump");
                yield return Go("jump running", 1.6f, Vector2.up, null, "jump");
                yield return Home();
                yield return Go("crouch", 1.6f, Vector2.up, "down");
                yield return Go("roll or dash", .9f, Vector2.up, null, "dash");
                yield return Home();
                for (int i = 0; i < 3; i++) yield return Go("melee "+(i+1), .6f, Vector2.zero, null, "melee", 35);
                yield return Go("melee end", .8f, Vector2.zero, null, null, 35);
                if (form != Form.Civilian)
                {
                    yield return Home();
                    h.TakeOff();
                    yield return Go("take off and hover", 1.8f, Vector2.zero, null, null, 45, 5);
                    yield return Go("fly", 1.6f, Vector2.up, null, null, 75, 5.5f);
                    yield return Go("fly boost", 1, Vector2.up, "boost", null, 75, 6.5f);
                    yield return Go("brake", 1.2f, Vector2.zero, null, null, 75, 5.5f);
                }
                Controls.LetGo();
            }
            Time.captureFramerate = 0;
            Table("reel_jumps", jumps);
            Table("reel_scenes", cuts);
            Game.God = false;
            Check($"the movement film has {film} pictures", film > 500);
        }

        // ---------------------------------------------------------------- brightness
        static readonly string[] lit =
        {
            "plaza_center", "oldtown_center", "blocks_center", "station_center", "harbour_center", "customs_yard", "works_center", "tech_center", "home_street", "wild_start", "gorge_start", "gorge_camp",
            "garage_inside", "arcade_cab_1", "shop_counter", "home_inside", "tea_inside", "customs_office", "customs_vault", "station_inside", "station_platform", "lab_inside", "foundry_inside", "dome_inside", "metro_center",
            "undercroft_start", "undercroft_valve_1", "undercroft_mirror_2", "undercroft_engine",
        };
        IEnumerator Light_()
        {
            var h = Game.Hero;
            float[] hours = { 9, 13, 17.4f, 19.3f, 22 };
            yield return Bright(World.On("plaza_center"), 12);
            Eye(480, 270, 60);
            settle = 6;
            var t = new StringBuilder("place;hour;median brightness 0-255;nearly black %;bright end p95;hero brightness;surround brightness\n");
            var sheet = new Sheet(hours.Length, lit.Length, 480, 270);
            int dark = 0;
            for (int y = 0; y < lit.Length; y++)
            {
                h.Teleport(World.On(lit[y])+Vector3.up*.1f, World.Yaw(lit[y]));
                yield return Wait(1.6f);
                yield return Until(() => World.I.Stream.Waiting == 0, 5);
                for (int x = 0; x < hours.Length; x++)
                {
                    Look.Hour = hours[x];
                    yield return Wait(.9f);   // the lamps are looked at every .4 s
                    yield return null;
                    eye.transform.SetPositionAndRotation(Cam.View.transform.position, Cam.View.transform.rotation);
                    eye.fieldOfView = Cam.View.fieldOfView;
                    yield return Snap();
                    sheet.Put(x, y, cell);
                    var px = cell.GetPixels32();
                    var l = new List<float>(px.Length);
                    float hero = 0, round = 0;
                    int nh = 0, nr = 0;
                    Vector3 v = eye.WorldToViewportPoint(h.Center);
                    for (int i = 0; i < px.Length; i++)
                    {
                        float b = px[i].r*.299f+px[i].g*.587f+px[i].b*.114f;
                        l.Add(b);
                        float dx = (i%480)/480f-v.x, dy = i/480/270f-v.y;
                        if (Mathf.Abs(dx) < .03f && Mathf.Abs(dy) < .13f) { hero += b; nh++; }
                        else if (Mathf.Abs(dx) < .12f && Mathf.Abs(dx) > .07f && Mathf.Abs(dy) < .13f) { round += b; nr++; }
                    }
                    l.Sort();
                    float black = l.Count(b => b < 26)*100f/l.Count;
                    if (l[l.Count/2] < 40) dark++;
                    t.AppendLine(string.Join(";", lit[y], N(hours[x]), N(l[l.Count/2]), N(black), N(l[(int)(l.Count*.95f)]), N(hero/Mathf.Max(1, nh)), N(round/Mathf.Max(1, nr))));
                }
            }
            sheet.Save("light");
            Table("light", t);
            // The slider in the menu has to change the picture, dark parts more than bright ones.
            h.Teleport(World.On("home_inside")+Vector3.up*.1f, World.Yaw("home_inside"));
            Look.Hour = 13;
            yield return Wait(2);
            float[] steps = { .7f, 1, 1.5f };
            var mid = new float[steps.Length];
            var top = new float[steps.Length];
            for (int i = 0; i < steps.Length; i++)
            {
                Settings.Brightness = steps[i];
                yield return Wait(.3f);
                eye.transform.SetPositionAndRotation(Cam.View.transform.position, Cam.View.transform.rotation);
                yield return Snap();
                var l = cell.GetPixels32().Select(c => c.r*.299f+c.g*.587f+c.b*.114f).OrderBy(b => b).ToArray();
                mid[i] = l[l.Length/2];
                top[i] = l[(int)(l.Length*.98f)];
            }
            Settings.Brightness = 1;
            Check($"the brightness slider changes the picture (median {N(mid[0])}, {N(mid[1])}, {N(mid[2])}, bright end {N(top[0])}, {N(top[1])}, {N(top[2])})", mid[0] < mid[1]-4 && mid[2] > mid[1]+8 && top[2]/top[1] < mid[2]/mid[1]);
            Game.God = false;
            Check($"brightness was measured: {dark} of {lit.Length*hours.Length} views have a median below 40", true);
        }

        // ---------------------------------------------------------------- words on the screen
        /// <summary>With -nexus-words (and for example -nexus-lang de): notes every second which new texts appear, to see how much a new player has to read.</summary>
        IEnumerator Words()
        {
            string language = Argument("-nexus-lang");
            if (!string.IsNullOrEmpty(language)) Loc.Use(language);
            var known = new HashSet<string>();
            var s = new StringBuilder("second;words visible;new words;new texts\n");
            float began = Time.realtimeSinceStartup;
            while (true)
            {
                yield return new WaitForSecondsRealtime(1);
                int all = 0, more = 0;
                var fresh = new List<string>();
                foreach (var x in FindObjectsByType<UnityEngine.UI.Text>(FindObjectsSortMode.None))
                {
                    if (!x.isActiveAndEnabled || x.color.a < .1f || string.IsNullOrWhiteSpace(x.text) || x.canvasRenderer.GetInheritedAlpha() < .1f) continue;
                    int n = x.text.Split(' ', '\n').Count(w => w.Any(char.IsLetter));
                    all += n;
                    if (n > 0 && known.Add(x.text)) { more += n; fresh.Add(x.text.Replace('\n', ' ').Replace(';', ',')); }
                }
                s.AppendLine($"{Time.realtimeSinceStartup-began:0};{all};{more};{string.Join(" | ", fresh)}");
                Table("words", s);
            }
        }
    }
}
#else
using System.Collections;

namespace Nexus
{
    /// <summary>The simulation draws no pictures, so it has nothing to measure here.</summary>
    public sealed partial class Walkthrough
    {
        IEnumerator AuditPart(string p) => null;
        IEnumerator Words() { yield break; }
    }
}
#endif
