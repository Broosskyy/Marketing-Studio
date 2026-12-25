using System;
using UnityEngine;

namespace Nexus
{
    /// <summary>Things made for Harrenmark by hand: camps with tents and a fire, chests that remember that they were opened.</summary>
    public sealed partial class Harren
    {
        static Material Wood => PilotMats.Of("hm_wood", "#6A4A30", "wood", .6f, 0, .22f, "#94704B", .5f);
        static Material Rock => PilotMats.Of("hm_stone", "#8A8478", "limestone", .6f, 0, .2f, "#B5AE9F", .5f);
        // First what lies right under the point: from high above one would find the bridge and not the place under it.
        Vector3 Floor(Vector3 p) => Kit.Ground(p, out var g, 1.2f, 2.5f) || Kit.Ground(p, out g, 6, 14) ? g.point : p;

        /// <summary>What makes a camp out of tents: a fire that burns and somebody's washing.</summary>
        void Camp(string anchor, int n)
        {
            Vector3 c = On(anchor); var q = Quaternion.Euler(0, Yaw(anchor), 0); var home = Kit.Child(root, "camp_"+(n+1)); home.position = c; var f = new Forge();
            // Tents, logs and the stones of the fire belong to the country; the flame and the washing are ours.
            var fire = Kit.Child(home, "fire"); fire.position = Floor(c+q*new Vector3(0, 0, 4)); fire.gameObject.AddComponent<Hearth>();
            // The washing line: a camp of people, not of monsters.
            Vector3 u = Floor(c+q*new Vector3(-2.6f, 0, -7)), v = Floor(c+q*new Vector3(2.4f, 0, -7.6f)); f.Slot = 1; Garb.Pipe(f, new[] { u-home.position, u-home.position+Vector3.up*1.9f }, k => .04f, 7, 2); Garb.Pipe(f, new[] { v-home.position, v-home.position+Vector3.up*1.9f }, k => .04f, 7, 2); Garb.Pipe(f, new[] { u-home.position+Vector3.up*1.85f, (u+v)*.5f-home.position+Vector3.up*1.68f, v-home.position+Vector3.up*1.85f }, k => .008f, 5, 8);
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
