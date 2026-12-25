using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// The oath knight: a woman in plate with a crest, a long cape of real cloth, a tall shield and a wide sword with a river of light in it. Her skeleton is the one of
    /// all people, so she walks, climbs and falls like them, only heavier. The sign on her chest shows her life, the blade how much light it carries.
    /// </summary>
    public sealed partial class KnightGuise : Guise
    {
        const float Tall = 1.07f;
        Transform root; NxModel person, armour, sword, shield; Rig rig; Grip hands; Drapery cape, cape2, tabard; Ribbon arc; Light lamp; Transform tip, hilt; readonly Vector3[] capeAt = new Vector3[13], capeRest = new Vector3[26], tabAt = new Vector3[3], tabRest = new Vector3[3];
        readonly List<(Material M, int Kind)> skins = new List<(Material, int)>(); readonly List<Material> lights = new List<Material>(); Material blade, band; float bear, air, guardUp, lightK = 1, came = 1, swordCame = 1, shieldCame = 1, stagger, idleT; bool wasFirm = true, clothes = true; Vector3 local; public Rig Rig => rig;
        static readonly Color Gold = new Color(3.4f, 2.05f, .62f), Pale = new Color(3.2f, 2.7f, 1.8f), Sore = new Color(3, .55f, .18f);

        static Material Of(string slot)
        {
            switch (slot.Replace("oath_", ""))
            {
                case "steel": return PilotMats.Of("oath_steel", "#C9D2DE", "brushed", .5f, 1, .74f, "#FFFFFF", .9f, .6f, "armor");
                case "dark": return PilotMats.Of("oath_dark", "#2B3550", "brushed", .5f, .9f, .70f, "#8FA3C8", 1, .7f, "armor");
                case "red": return PilotMats.Of("oath_red", "#8E1519", "paint", .8f, .15f, .78f, "#D9A24A", 1, .8f, "armor");
                case "brass": return PilotMats.Of("oath_gold", "#F0B848", "brushed", .4f, 1, .78f, "#FFF0B8", 1, .5f, "armor");
                case "blade": return PilotMats.Of("oath_blade", "#DCE6F2", "brushed", .6f, 1, .86f, "#FFFFFF", 1, .6f, "armor");
                case "leather": return PilotMats.Of("oath_leather", "#3A271B", "leather", .5f, 0, .36f, "#7A5A40", .7f);
                case "cord": return PilotMats.Of("oath_cord", "#D9A02E", "weave", .1f, .3f, .4f);
                case "plume": return PilotMats.Of("oath_plume", "#B01A20", null, 1, 0, .28f, "#E8584A", .5f);
                case "glow": return PilotMats.Of("oath_glow", "#FFD98A", null, 1, 0, .6f, null, 0, 0, "surface", "#FFB43A", 3.2f);
                case "mail": { var m = BeingMats.Of("mail", .55f, .9f, 0, 1.3f, "#AEB6C2"); m.SetVector(Kit.SurfaceId, new Vector4(.9f, .55f, 1.3f, 7.5f)); return m; }      // rings of eight millimetres
            }
            return PilotMats.Iron;
        }
        /// <summary>The order in which matter arrives: mail, then the dark plates, steel, enamel, gold and at last light.</summary>
        static int Order(string n) => n.Contains("mail") || n.Contains("leather") ? 0 : n.Contains("dark") ? 1 : n.Contains("steel") ? 2 : n.Contains("red") || n.Contains("cord") || n.Contains("plume") ? 3 : n.Contains("gold") ? 4 : 5;

        protected override void Build()
        {
            root = Kit.Child(Space, "knight"); root.localScale = Vector3.one*Tall; root.SetPositionAndRotation(Pos, Me.rotation);
            person = Persona.Spawn(new PersonLook { body = "base_f2", hair = "none", skin = 3, eyes = 4 }, root); foreach (var t in person.nodes) if (t && (t.name.StartsWith("body") || t.name.StartsWith("wear_"))) t.gameObject.SetActive(false);
            armour = Kit.Spawn("beings/oathknight", root, Of); armour.Own(); foreach (var m in armour.Mine) { skins.Add((m, Order(m.name))); if (m.name.Contains("glow")) lights.Add(m); } foreach (var m in person.Mine) if (m && m.HasProperty(Kit.StateId)) skins.Add((m, 0));
            rig = Rig.On(person, Gaits.Get("knight")); hands = rig.Arm(person, Fits.Of("base_f2")); rig.Adopt(armour);
            sword = Kit.Spawn("beings/oath_sword", root, Of); sword.Own(); shield = Kit.Spawn("beings/oath_shield", root, Of); shield.Own(); foreach (var m in sword.Mine) if (m.name.Contains("glow")) blade = m; foreach (var m in shield.Mine) if (m.name.Contains("glow")) lights.Add(m);
            foreach (var g in new[] { sword, shield }) foreach (var c in g.GetComponentsInChildren<Collider>()) Object.Destroy(c);
            var s = hands.Add(sword, Grips.Get("tideblade")); s.Want = true; s.Out = 1; var p = hands.Add(shield, Grips.Get("bulwark"), true); p.Want = true; p.Out = 1; hands.OneHand = true; hilt = Kit.Child(sword.transform, "hilt", new Vector3(0, 0, .10f)); tip = Kit.Child(sword.transform, "tip", new Vector3(0, 0, 1.22f));

            // Cloth hangs from places on the bones, taken while she still stands in the pose she was made in.
            Vector3 Rest(Transform bone, float x, float y, float z) => bone.InverseTransformPoint(root.TransformPoint(new Vector3(x, y, z)));
            // Two halves, gathered into folds at the shoulders and open in the middle: back plates, sign and legs stay in sight.
            for (int i = 0; i < 26; i++) { float x = i < 13 ? Mathf.Lerp(.085f, .225f, i/12f) : Mathf.Lerp(-.225f, -.085f, (i-13)/12f), a = x/.235f, fold = (i%13%4) switch { 1 => 1, 3 => -1, _ => 0 }; capeRest[i] = Rest(rig.Chest, x, 1.478f+.018f*(1-a*a), -.200f+.080f*a*a+fold*.020f); } for (int i = 0; i < 3; i++) tabRest[i] = Rest(rig.Hips, (1-i)*.075f, 1.035f, .262f);
            Transform B(string n) => rig.Joint(n) ? rig.Joint(n) : rig.Hips; Drapery.Bone Cap(Transform a, Vector3 x, Transform b, Vector3 y, float r) => new Drapery.Bone { A = a, B = b, At = a.InverseTransformPoint(root.TransformPoint(x)), To = b.InverseTransformPoint(root.TransformPoint(y)), R = r*Tall };
            Vector3 J(string n) => root.InverseTransformPoint(B(n).position); string[] q = { "r", "l" }; var body = new List<Drapery.Bone>(); foreach (var k in q) { float sx = k == "r" ? 1 : -1; body.Add(Cap(rig.Chest, new Vector3(sx*.085f, 1.40f, -.02f), rig.Hips, new Vector3(sx*.095f, .93f, -.03f), .185f)); body.Add(Cap(B("thigh_"+k), J("thigh_"+k), B("shin_"+k), J("shin_"+k), .125f)); body.Add(Cap(B("shin_"+k), J("shin_"+k), B("foot_"+k), J("foot_"+k), .105f)); body.Add(Cap(B("arm_"+k), J("arm_"+k)+new Vector3(sx*.02f, .02f, 0), B("fore_"+k), J("fore_"+k), .115f)); }
            var glow = Mine(Of("oath_glow")); lights.Add(glow); Drapery Half(string name) => new Drapery(Space, name, 13, 17, .195f*Tall, .40f, 1.13f*Tall, 1, body.ToArray(), Mine(BeingMats.Of("cape", .24f, 0, 0, 1)), Mine(PilotMats.Of("oath_lining", "#7A1218", "fabric", .25f, 0, .22f)), null, null, .013f) { Fold = .84f }; cape = Half("cape_r"); cape2 = Half("cape_l");
            tabard = new Drapery(Space, "tabard", 6, 11, .16f, .23f, .66f*Tall, 1, new[] { body[1], body[5], body[2], body[6] }, Mine(BeingMats.Of("tabard", .3f, 0, 0, 1)), Mine(PilotMats.Of("oath_lining", "#7A1218", "fabric", .25f, 0, .22f)), glow, Sign(.5f, .42f, .85f, .34f), .0048f);
            band = Mine(new Material(Kit.Sh("Aura"))); band.SetFloat("_Mode", 3); band.SetFloat("_Cull", 0); band.SetFloat("_Sharp", 2.6f); band.SetColor("_Dark", new Color(0, 0, 0, .25f)); band.renderQueue = 3010; arc = new Ribbon(Space, band);
            lamp = Kit.Child(Space, "lamp").gameObject.AddComponent<Light>(); lamp.type = LightType.Point; lamp.range = 4.5f; lamp.color = new Color(1, .74f, .36f); lamp.shadows = LightShadows.None; lamp.intensity = 0;
            if (Live) foreach (var m in new[] { person, armour, sword, shield }) m.Layer(L.Hero); rig.Play("idle_knight", 0); Visible(!Hidden); Matter(Stage ? 1 : 0);
        }
        /// <summary>The sign of the oath in the coordinates of a cloth: three rings that hold each other.</summary>
        static Vector2[][] Sign(float cx, float cy, float wide, float high)
        {
            var o = new Vector2[3][]; for (int s = 0; s < 3; s++) { o[s] = new Vector2[27]; float a = s*Mathf.PI*2/3; for (int i = 0; i < 27; i++) { float t = i*Mathf.PI*2/26; o[s][i] = new Vector2(cx+.36f*(.56f*Mathf.Sin(a)+.84f*Mathf.Sin(t))*wide, cy-.30f*(.56f*Mathf.Cos(a)+.84f*Mathf.Cos(t))*high); } }
            return o;
        }

        // ---- every frame
        protected override void Move(float dt)
        {
            root.SetPositionAndRotation(Pos, Me.rotation); if (dt > 0) { Body_(Mathf.Min(dt, .05f)); Promise(dt); } Farther = K < 1 ? -1.5f*Mathf.Sin(Mathf.Clamp01(K*1.15f)*Mathf.PI) : 0; if (K < 1) Change(dt); else if (came < 1 || swordCame < 1 || shieldCame < 1) { came = swordCame = shieldCame = 1; Matter(1); }
            rig.Tick(dt); if (guardUp > .02f) { var w = Quaternion.LookRotation(hands.Facing, Vector3.up); shield.transform.rotation = Quaternion.Slerp(shield.transform.rotation, w, guardUp*.92f); shield.transform.position += Vector3.down*(.30f*guardUp)+hands.Facing*(.05f*guardUp); }
            Bear(dt); for (int i = 0; i < 3; i++) tabAt[i] = rig.Hips.TransformPoint(tabRest[i]); float floor = Pos.y+.02f; bool near = !Live || (Cam.Position-Pos).sqrMagnitude < 2500;
            if (clothes && near && dt > 0) { float gale = Mathf.MoveTowards(cape.Gale, 1+3*(K < 1 ? 1 : 0)+(Firm ? 0 : .8f)+.10f*Fast, dt*6); cape2.Lift = cape.Lift; for (int h = 0; h < 2; h++) { var d = h == 0 ? cape : cape2; d.Gale = gale; d.Aside = root.right*(h == 0 ? 2.4f : -2.4f); for (int i = 0; i < 13; i++) capeAt[i] = rig.Chest.TransformPoint(capeRest[h*13+i]); d.Tick(dt, capeAt, floor, Vector3.down*.96f-root.forward*.28f); } tabard.Tick(dt, tabAt, floor, Vector3.down); }
            Shine(dt); bool cuts = On && Now != null && cutting; band.SetColor("_A", Color.Lerp(new Color(1.5f, 1.35f, 1.1f), Gold*1.25f, .35f+.65f*Charge)); band.SetColor("_B", Color.Lerp(new Color(1.2f, 1.3f, 1.5f), Pale*1.4f, Charge)); arc.Tick(hilt.position, tip.position, cuts, dt);
        }
        bool cutting; float carry; Transform upper;
        /// <summary>Between blows the sword stands up and out beside the shoulder, so that its light is part of her outline from every side. While running it lies further back.</summary>
        void Bear(float dt)
        {
            carry = Mathf.MoveTowards(carry, Now == null && rig.Act == null && !Guarding && !ramming && circle <= 0 && K >= 1 && Weak < .3f ? 1 : 0, dt*(Now == null ? 3.5f : 12)); if (carry <= 0) return; if (!upper) upper = rig.Joint("arm_r"); var hand = rig.HandR; if (!upper || !hand) return;
            float k = Kit.Ease(carry), run = Mathf.InverseLerp(1, 8, Fast); var t = sword.transform; Vector3 at = hand.InverseTransformPoint(t.position); var turn = Quaternion.Inverse(hand.rotation)*t.rotation; upper.rotation = Quaternion.AngleAxis(15*k, root.forward)*upper.rotation;
            Vector3 way = (root.right*.52f+Vector3.up*Mathf.Lerp(.84f, .50f, run)-root.forward*Mathf.Lerp(.16f, .62f, run)).normalized; hand.rotation = Quaternion.Slerp(Quaternion.identity, Quaternion.FromToRotation(hand.rotation*turn*Vector3.forward, way), k)*hand.rotation; t.SetPositionAndRotation(hand.TransformPoint(at), hand.rotation*turn);
            // light runs up the blade
            if (!Hidden && Live && Random.value < dt*7) Fx.Emit(Puff.Spark, hilt.position, t.forward, 0, 1, 3.4f, .05f, .34f, Pale, 0);
        }
        void Body_(float dt)
        {
            Vector3 v = Kit.Flat(Vel); local = Quaternion.Inverse(Me.rotation)*v; float sp = v.magnitude; bool firm = Firm; stagger = Mathf.MoveTowards(stagger, 0, dt); rig.LocalVelocity = local; rig.Feet = firm;
            guardUp = Mathf.MoveTowards(guardUp, Guarding || ramming ? 1 : 0, dt*(Guarding ? 9 : 5)); hands.Guard = guardUp; hands.Facing = Me.forward; rig.Speed = 1;
            rig.LeanForward = Kit.Damp(rig.LeanForward, firm ? Mathf.Clamp(local.z*.9f, -4, 9) : 0, 6, dt); rig.Lean = Kit.Damp(rig.Lean, 0, 5, dt); rig.AimWeight = 0; idleT = sp < .3f && Now == null ? idleT+dt : 0;
            if (K < 1 && On) { rig.Hold(null); rig.Play("boss_kneel", .12f); return; }
            rig.Hold(Guarding && Now == null ? "shield_hold" : null, 1, .1f);
            if (firm)
            {
                if (!wasFirm) { float hard = Mathf.Clamp01(-air/16); if (hard > .3f && Now == null) rig.Do("land_heavy", 1.25f); cape.Lift = Mathf.Max(cape.Lift, hard); } if (sp > .3f) rig.Go(local, Guarding); else rig.Play(Guarding ? "shield_hold" : circle > 0 ? "melee_ready" : Weak > .3f ? "wary" : "idle_knight", .28f); air = 0;
            }
            else { float vy = Live ? H.Velocity.y : 0; air = vy; if (vy > 2.6f) rig.Play(sp > 4 ? "air_leap" : "air_up", .16f); else if (vy > -4) rig.Play("air_top", .28f); else rig.Play(vy < -19 ? "fall" : "air_down", .3f); }
            wasFirm = firm;
        }
        /// <summary>The light in the sign is her life, the light in the blade is what blows and parries have put into it.</summary>
        void Shine(float dt)
        {
            float beat = Weak > 0 ? .45f+.55f*Mathf.Abs(Mathf.Sin(Clock*(3+4*Weak))) : .9f+.1f*Mathf.Sin(Clock*1.7f); float ready = Live && H.Ult >= 1 ? .5f+.3f*Mathf.Sin(Clock*4) : 0; lightK = Kit.Damp(lightK, 1, 4, dt); Color c = Color.Lerp(Gold, Sore, Weak)*beat*(.30f+.40f*(lightK-1)+.35f*Charge+.6f*ready)*Mathf.Clamp01(came*3-2); foreach (var m in lights) m.SetColor(Kit.EmissionId, c);
            float hot = Charge*Charge; if (blade) blade.SetColor(Kit.EmissionId, Color.Lerp(Gold*(.62f+.18f*Mathf.Sin(Clock*2.2f)), Pale*2.4f, hot)*(Charge >= 1 ? .85f+.25f*Mathf.Sin(Clock*9) : 1)*swordCame); lamp.transform.position = Vector3.Lerp(hilt.position, tip.position, .5f); lamp.intensity = Hidden ? 0 : (1.1f*hot+.7f*(lightK-1))*3*swordCame; lamp.enabled = lamp.intensity > .02f;
            if (Charge >= 1 && !Hidden && K >= 1 && Random.value < dt*22) Fx.Emit(Puff.Spark, Vector3.Lerp(hilt.position, tip.position, Random.value), Vector3.up, .6f, 1, 1.4f, .035f, .5f, Gold);
        }

        // ---- becoming and leaving
        /// <summary>Every kind of matter has its own moment. State.x dissolves it, the edge of the dissolve glows gold.</summary>
        void Matter(float k)
        {
            came = k; foreach (var (m, o) in skins) { float a = o*.145f, x = Mathf.Clamp01((k-a)/.24f); m.SetVector(Kit.StateId, new Vector4(x >= 1 ? 1 : x, 0, 0, 0)); m.SetColor(Kit.RevealId, Gold); }
            sword.State(new Vector4(swordCame, 0, 0, 0), Gold); shield.State(new Vector4(shieldCame, 0, 0, 0), Gold); bool show = !Hidden && k > .5f; clothes = show; if (cape.Skin.enabled != show) { cape.Skin.enabled = cape2.Skin.enabled = show; cape.Clear(); cape2.Clear(); } if (tabard.Skin.enabled != show) { tabard.Skin.enabled = show; tabard.Clear(); }
        }
        Transform seal; Material sealSkin;
        void Seal(float power, float size, float turn)
        {
            if (!seal) { sealSkin = Mine(new Material(Kit.Sh("Aura"))); sealSkin.SetFloat("_Mode", 4); sealSkin.SetFloat("_Cull", 0); sealSkin.SetColor("_A", Gold*1.5f); sealSkin.SetColor("_B", new Color(1.5f, .72f, .16f)); sealSkin.SetColor("_Dark", new Color(0, 0, 0, .45f)); sealSkin.renderQueue = 2980; seal = Kit.Child(Space, "seal"); seal.gameObject.AddComponent<MeshFilter>().sharedMesh = OrbitGuise.Flat(64); var r = seal.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = sealSkin; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; }
            seal.gameObject.SetActive(power > .001f && !Hidden); if (power <= .001f) return; Vector3 n = Vector3.up, p = Pos; if (Live && Kit.Ground(Pos+Vector3.up*.4f, out var g, .2f, 3)) { p = g.point; n = g.normal; } seal.SetPositionAndRotation(p+n*.035f, Quaternion.FromToRotation(Vector3.up, n)); seal.localScale = Vector3.one*size; sealSkin.SetFloat("_Power", power); sealSkin.SetFloat("_Turn", turn);
        }
        const float In0 = .40f/1.80f, In1 = 1.25f/1.80f;
        void Change(float dt)
        {
            float p = K;
            if (!Leaving)
            {
                float g = Mathf.InverseLerp(0, In0, p), plates = Mathf.InverseLerp(In0, In1, p), arms = Mathf.InverseLerp(In1, 1, p); swordCame = Mathf.Clamp01((arms-.30f)*3); shieldCame = Mathf.Clamp01((arms-.06f)*3.5f); Matter(p < In0 ? 0 : Mathf.Max(.02f, plates)); Seal(p > .97f ? 0 : p < In1 ? g : 1-arms, 2.3f+.5f*g+1.4f*arms, p*2.4f);
                // gathering: light is drawn in along the ground and up to the heart
                if (p < In0 && dt > 0) { for (int i = 0; i < 2; i++) { float a = Random.value*6.283f; Vector3 o = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)), from = Pos+o*Kit.R(1.6f, 2.6f)+Vector3.up*Kit.R(.05f, 1.2f); Fx.Emit(Puff.Spark, from, (Pos+Vector3.up*1.2f-from).normalized, .05f, 1, 6.5f, .05f, .32f, Gold); } }
                else if (plates < 1 && dt > 0 && Random.value < dt*70) { float a = Random.value*6.283f; Fx.Emit(Puff.Spark, Pos+new Vector3(Mathf.Cos(a)*.5f, Mathf.Lerp(.1f, 1.8f, plates), Mathf.Sin(a)*.5f), Vector3.up, .4f, 1, 2.6f, .045f, .45f, Gold); }
            }
            else { float u = Kit.Ease(p*1.7f); swordCame = shieldCame = 1-u; Matter(1-u); Seal(0, 1, 0); }
        }
        int locks;
        public override void Mark(string name)
        {
            Vector3 c = Pos+Vector3.up*1.15f;
            switch (name)
            {
                case "gather": locks = 0; Sfx.Play("oath_gather", Mid, 1, 1, 12); Fx.Flare(c, 1.4f, .4f, Gold*.6f, Fx.White); break;
                case "burst": Sfx.Play("oath_burst", Mid, 1, 1, 18); Fx.Shell(c, .3f, 3.4f, .4f, Gold*.8f, Fx.White); Fx.Flare(c, 5.5f, .3f, Gold, Fx.White); Fx.Light(c, new Color(1, .8f, .45f), 9, 13, .5f); Fx.Beam(Pos, Pos+Vector3.up*9, .9f, .45f, Gold*.8f, Fx.White); Fx.Shock(Pos, 3.4f, .45f, Gold*.7f); if (Live) { Cam.Quake(Mid, .22f, 20); Cam.Punch(1); } rig.Cancel(); break;
                case "lock": { Vector3[] at = { new Vector3(0, .5f, .15f), new Vector3(0, 1.15f, .25f), new Vector3(.32f, 1.5f, 0), new Vector3(-.32f, 1.5f, 0) }; Vector3 q = root.TransformPoint(at[locks%4]); locks++; Sfx.Play("oath_lock", q, .9f, .9f+.05f*locks, 9); Fx.Flare(q, 1.5f, .12f, Gold, Fx.White); Fx.Emit(Puff.Spark, q, root.forward+Vector3.up*.5f, .9f, 9, 5, .045f, .35f, Gold); break; }
                case "seal": Sfx.Play("oath_seal", Mid, 1, 1, 14); Fx.Flare(root.TransformPoint(new Vector3(0, 1.36f, .3f)), 2.4f, .25f, Gold, Fx.White); lightK = 3; break;
                case "shield": Sfx.Play("oath_lock", shield.transform.position, 1, .72f, 10); Fx.Flare(shield.transform.position, 2.2f, .18f, Gold, Fx.White); Fx.Emit(Puff.Spark, shield.transform.position, root.forward, .9f, 12, 5, .05f, .4f, Gold); break;
                case "sword": Sfx.Play("oath_draw", Mid, 1, 1, 12); rig.Do("ultimate_release", 1.25f, false, .3f); Charge = 1; break;
                case "done":
                    if (Leaving) { Sfx.Play("oath_lock", Mid, .5f, .6f); break; } K = 1; Sfx.Play("oath_wave", Mid, 1, 1, 16); Fx.Wave(Pos+Vector3.up*.15f, 6.5f, .6f, Gold*.6f, Fx.White); Fx.Shock(Pos, 6.5f, .7f, Gold*.8f); Fx.Smoke(Pos, 1.1f, new Color(.75f, .7f, .62f, .5f), 7, 1.4f); Fx.Emit(Puff.Spark, Pos+Vector3.up*.2f, Vector3.up, 1, 26, 8, .06f, .6f, Gold, 1.2f); cape.Lift = 1; if (Live) Cam.Quake(Mid, .3f, 24); lightK = 2.6f; break;
                case "open": Sfx.Play("oath_open", Mid, 1, 1, 12); Fx.Flare(c, 2.6f, .25f, Gold, Fx.White); Fx.Emit(Puff.Spark, c, Vector3.up, 1, 20, 5, .05f, .6f, Gold, .4f); break;
            }
        }

        // ---- being hit, going down
        public override bool Parrying => Guarding && GuardT < .20f;
        public override float Through(in Hit h, bool front) => ramming && front ? 0 : Guarding ? front ? .12f : 1 : circle > 0 ? .5f : 1;
        public override void Parried(in Hit h)
        {
            Charge = 1; lightK = 3.5f; Vector3 p = shield.transform.position+Me.forward*.25f; Sfx.Play("oath_parry", p, 1, 1, 20); Fx.Parry(p, Me.forward); Fx.Emit(Puff.Spark, p, Me.forward, .8f, 24, 10, .06f, .45f, Gold); Fx.Ring(p, Me.forward, .3f, 2.4f, .3f, Gold, Fx.White, .12f); rig.Do("parry", 1.2f, true); Game.HitStop(.08f); Cam.Punch(1);
            foreach (var s in Skills) s.Left = Mathf.Max(0, s.Left-2); (h.From as Foe)?.Parried();
        }
        public override void Struck(in Hit h, float share)
        {
            base.Struck(h, share); Vector3 p = h.Point.sqrMagnitude > .1f ? h.Point : Mid; if (Guarding) { p = shield.transform.position+Me.forward*.15f; Sfx.Play("oath_block", p, .9f, Kit.R(.94f, 1.06f), 9, .05f); Fx.Clank(p, -h.Dir, h.Dir, 1.2f); rig.Do("block_hit", 1.3f, true); return; }
            Sfx.Play("oath_hit", p, .9f, Kit.R(.93f, 1.07f), 8, .05f); Fx.Clank(p, -h.Dir, h.Dir, .8f+share*2); rig.Jolt(h.Dir, 1+share*8); cape.Lift = Mathf.Max(cape.Lift, .3f); if (h.Heavy && Now == null && stagger <= 0) { stagger = .8f; rig.Do("hit", 1.1f, !Firm); }
        }
        public override void Down()
        {
            base.Down(); circle = 0; Close(); Sfx.Play("oath_fall", Mid, 1, 1, 14); rig.Do("death", 1, false, 99); Fx.Emit(Puff.Spark, Mid, Vector3.up, 1, 20, 5, .05f, .7f, Gold); lightK = 0; Charge = 0;
        }
        public override void Moved(string what, float how = 0)
        {
            switch (what)
            {
                case "jump": rig.Play(Fast > 4 ? "air_leap" : "air_up", .08f); Sfx.Play("oath_rustle", Mid, .7f, .9f, 6); break;
                case "dash": Sfx.Play("oath_dash", Mid, .9f, 1, 8); rig.Do("shield_bash", 1.9f, true); cape.Lift = Mathf.Max(cape.Lift, .25f); Fx.Smoke(Pos, .5f, new Color(.7f, .66f, .6f, .4f), 3, .7f); break;
                case "land": if (how > 9) { Fx.Smoke(Pos, .7f, new Color(.7f, .66f, .6f, .45f), 4, .9f); Cam.Quake(Mid, .12f, 8); } break;
                case "guard": Sfx.Play("oath_lock", Mid, .5f, 1.2f, 6); break;
            }
        }
        protected override void Lit(Vector4 s) { foreach (var (m, _) in skins) if (m.name.IndexOf("glow") < 0) m.SetVector(Kit.StateId, s); shield.State(s); }
        protected override void Visible(bool on)
        {
            foreach (var m in new[] { person, armour, sword, shield }) if (m) m.Show(on); if (cape != null) { cape.Skin.enabled = cape2.Skin.enabled = on && came > .5f; tabard.Skin.enabled = on && came > .5f; clothes = cape.Skin.enabled; if (!on) { cape.Clear(); cape2.Clear(); tabard.Clear(); } } if (lamp) lamp.enabled = false; if (seal && !on) seal.gameObject.SetActive(false);
        }
        public override void Drop() { circle = 0; Close(); cape?.Drop(); cape2?.Drop(); tabard?.Drop(); arc?.Drop(); base.Drop(); }
    }
}
