using System;
using UnityEngine;

namespace Nexus
{
    /// <summary>Things made for Harrenmark by hand: camps with tents and a fire, chests that remember that they were opened.</summary>
    public sealed partial class Harren
    {
        static Material Wood => PilotMats.Of("hm_wood", "#6A4A30", "wood", .6f, 0, .22f, "#94704B", .5f);
        static Material Rock => PilotMats.Of("hm_stone", "#8A8478", "limestone", .6f, 0, .2f, "#B5AE9F", .5f);
        Vector3 Floor(Vector3 p) => Kit.Ground(p, out var g, 6, 14) ? g.point : p;

        /// <summary>Tents, a fire with a pot, logs to sit on and somebody's washing.</summary>
        void Camp(string anchor, int n)
        {
            Vector3 c = On(anchor); var q = Quaternion.Euler(0, Yaw(anchor), 0); var home = Kit.Child(root, "camp_"+(n+1)); home.position = c; var f = new Forge();
            for (int i = 0; i < 2+(n == 2 ? 1 : 0); i++)
            {
                float turn = 125+i*(n == 2 ? 55 : 75); Vector3 p = Floor(c+q*Quaternion.Euler(0, turn, 0)*Vector3.forward*8.2f); var face = Quaternion.LookRotation(Kit.Flat(c-p)); float w = 1.55f, h = 2.05f, l = 1.9f;
                // Two slack sheets over a ridge pole, open in front.
                foreach (int s in new[] { -1, 1 }) { int e = s; f.Skin((a, b) => { float sag = .16f*Mathf.Sin(a*Mathf.PI)*Mathf.Sin(b*Mathf.PI); return new Vector3(e*(w*b-sag*.7f), Mathf.Lerp(h-.06f*Mathf.Sin(a*Mathf.PI), .02f, b)-sag*.5f, Mathf.Lerp(-l, l, a)); }, 10, 8, null, true); }
                f.Skin((a, b) => new Vector3((a-.5f)*2*w*b, Mathf.Lerp(h, .02f, b), -l+.05f+.1f*Mathf.Sin(b*Mathf.PI)), 8, 6, null, true); f.Slot = 1; foreach (int s in new[] { -1, 1 }) foreach (int z in new[] { -1, 1 }) Garb.Pipe(f, new[] { new Vector3(.95f*s*w, 0, z*l*.98f), new Vector3(0, h, z*l*.98f), new Vector3(-.14f*s, h+.28f, z*l*.98f) }, k => .032f, 7, 8); Garb.Pipe(f, new[] { new Vector3(0, h, -l-.15f), new Vector3(0, h-.05f, 0), new Vector3(0, h, l+.2f) }, k => .034f, 7, 8);
                f.Slot = 2; f.At(new Vector3(-.4f, .10f, -.3f)).Solid(Forge.Block(new Vector3(.42f, .09f, .95f)), .06f); f.M = Matrix4x4.identity; f.Slot = 0;
                var t = Garb.Fit(f.Make("tent", home, Garb.Cloth(n == 0 ? 7 : n == 1 ? 3 : 0), Wood, Garb.Cloth(4))); f.Clear(); t.SetPositionAndRotation(p, face); var box = t.gameObject.AddComponent<BoxCollider>(); box.center = new Vector3(0, .8f, -l); box.size = new Vector3(2.4f, 1.6f, .2f);
            }
            for (int i = 0; i < 9; i++) f.At(new Vector3(Mathf.Sin(i*.698f)*.62f, .06f, Mathf.Cos(i*.698f)*.62f), Quaternion.Euler(i*31, i*57, 0)).Solid(Forge.Stone(new System.Random(n*20+i), new Vector3(.15f, .11f, .13f)), .012f); f.Slot = 1; f.M = Matrix4x4.identity; for (int i = 0; i < 5; i++) { float a = i*1.257f; Garb.Pipe(f, new[] { new Vector3(Mathf.Sin(a)*.44f, .05f, Mathf.Cos(a)*.44f), new Vector3(Mathf.Sin(a)*.1f, .34f, Mathf.Cos(a)*.1f) }, k => .045f, 7, 4); }
            for (int i = 0; i < 3; i++) { float a = i*2.094f+.4f; Garb.Pipe(f, new[] { new Vector3(Mathf.Sin(a)*.8f, 0, Mathf.Cos(a)*.8f), new Vector3(0, 1.55f, 0), new Vector3(-Mathf.Sin(a)*.09f, 1.75f, -Mathf.Cos(a)*.09f) }, k => .026f, 6, 6); } f.Slot = 2; f.At(new Vector3(0, .72f, 0)).Turn(b => new Vector2(b < .7f ? .25f*Mathf.Sin((b/.7f*.62f+.02f)*Mathf.PI*.8f)+.02f : .25f, -.16f+.32f*b), 18, 10); f.M = Matrix4x4.identity; Garb.Pipe(f, new[] { new Vector3(0, .9f, 0), new Vector3(0, 1.55f, 0) }, k => .008f, 5, 3);
            var fire = Garb.Fit(f.Make("fire", home, Rock, Wood, Garb.Iron)); f.Clear(); fire.position = Floor(c); fire.gameObject.AddComponent<Hearth>();
            for (int i = 0; i < 3; i++) { float a = 35+i*115; Vector3 p = Floor(c+q*Quaternion.Euler(0, a, 0)*Vector3.forward*2.5f); f.Solid(Forge.Column(10, .23f, .20f, -.85f, .85f), .03f); var log = Garb.Fit(f.Make("log", home, Wood)); f.Clear(); log.SetPositionAndRotation(p+Vector3.up*.2f, Quaternion.LookRotation(Kit.Flat(c-p))*Quaternion.Euler(0, 0, 90)); var box = log.gameObject.AddComponent<BoxCollider>(); box.size = new Vector3(.4f, 1.7f, .4f); }
            // The washing line: a camp of people, not of monsters.
            Vector3 u = Floor(c+q*new Vector3(-7, 0, 2)), v = Floor(c+q*new Vector3(-5.2f, 0, 6)); f.Slot = 1; Garb.Pipe(f, new[] { u-home.position, u-home.position+Vector3.up*1.9f }, k => .04f, 7, 2); Garb.Pipe(f, new[] { v-home.position, v-home.position+Vector3.up*1.9f }, k => .04f, 7, 2); Garb.Pipe(f, new[] { u-home.position+Vector3.up*1.85f, (u+v)*.5f-home.position+Vector3.up*1.68f, v-home.position+Vector3.up*1.85f }, k => .008f, 5, 8);
            f.Slot = 0; Vector3 d = (v-u)/5; for (int i = 0; i < 3; i++) { Vector3 a0 = u-home.position+d*(1+i)+Vector3.up*(1.76f-.04f*(i%2)); float wide = .28f+.08f*i; Vector3 along = d.normalized; f.Skin((a, b) => a0+along*((a-.5f)*2*wide)+Vector3.down*(b*(.5f+.13f*wide))+Vector3.Cross(along, Vector3.up)*(.05f*Mathf.Sin(a*9)*b), 8, 5, null, true); } Garb.Fit(f.Make("washing", home, Garb.Cloth(7), Wood));
            Mark.Add("hm_"+anchor, Loc.T("Robber camp"), "skull", c, new Color(1, .5f, .32f), () => Inside && !Game.Profile.Flag("hm_"+anchor) && Game.Hero && (Game.Hero.transform.position-c).sqrMagnitude < 200*200);
            if (Game.Profile.Flag("hm_camp_"+(n+1))) Chest(c+q*new Vector3(0, 0, -4.6f), Yaw(anchor), "hm_loot_camp_"+(n+1), 2);
        }

        /// <summary>A chest that opens once. Power 1 to 3 decides what is in it.</summary>
        public Transform Chest(Vector3 p, float yaw, string flag, int power, Action opened = null)
        {
            if (Game.Profile.Flag(flag)) return null;
            p = Floor(p); var m = Kit.Spawn("creatures/chest", p, Quaternion.Euler(0, yaw, 0), root); Use use = null; Fx.Emit(Puff.Glow, p+Vector3.up*.5f, Vector3.up, .8f, 14, 1.6f, .14f, 1.2f, Fx.Amber);
            use = Use.Add(p+Vector3.up*.6f, 2.4f, "Open the chest", () =>
            {
                if (!Game.Profile.Raise(flag)) return; Use.All.Remove(use); Sfx.Play("chest_open", p, .9f); Fx.Emit(Puff.Glow, p+Vector3.up*.6f, Vector3.up, .6f, 34, 4, .16f, 1.4f, Fx.Amber); Fx.Light(p+Vector3.up, Fx.Amber, 18, 8, .7f);
                Pickup.Drop("credits", 90*power, p+Vector3.up*.8f); foreach (var d in Loot.Roll(Game.Rng, Mathf.Min(3, power+1), false)) Pickup.Drop(d.Id, d.N, p+Vector3.up*.9f); opened?.Invoke(); if (m) Destroy(m.gameObject, 1.2f); Game.Save();
            }, () => Inside);
            return m.transform;
        }
    }

    /// <summary>A fire that only burns while somebody is near enough to see it.</summary>
    public sealed class Hearth : MonoBehaviour
    {
        Light glow; float t;
        void Update()
        {
            float d = (Cam.Position-transform.position).sqrMagnitude; if (d > 14400) { if (glow && glow.enabled) glow.enabled = false; return; }
            if (!glow) { glow = Kit.Child(transform, "glow", new Vector3(0, .8f, 0)).gameObject.AddComponent<Light>(); glow.color = new Color(1, .58f, .26f); glow.range = 11; glow.shadows = LightShadows.None; }
            glow.enabled = Settings.Quality > 0; t += Time.deltaTime; glow.intensity = 3.2f+.9f*Mathf.PerlinNoise(t*5, 0); if ((puff -= Time.deltaTime) > 0) return; puff = .05f;
            Vector3 p = transform.position+new Vector3(Kit.R(-.2f, .2f), .18f, Kit.R(-.2f, .2f)); Fx.Emit(Puff.Fire, p, Vector3.up, .15f, 1, 1.3f, .42f, .6f, Color.white); if (Kit.Chance(.12f)) Fx.Emit(Puff.Spark, p, Vector3.up, .4f, 1, 2.2f, .03f, 1.4f, Fx.Amber); if (Kit.Chance(.2f)) Fx.Emit(Puff.Smoke, p+Vector3.up*.9f, Vector3.up, .1f, 1, 1.4f, .6f, 2.6f, new Color(.55f, .52f, .5f, .22f));
        }
        float puff;
    }
}
