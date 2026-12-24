using UnityEngine;

namespace Nexus
{
    /// <summary>Presenter for the machine in the arcade hall. Draws the game state into a small texture that is also shown on the cabinet screen.</summary>
    public sealed class Arcade : MonoBehaviour
    {
        public static Arcade I; const int C = 8, W = Lamplighter.W*C, H = Lamplighter.H*C+16; Texture2D tex; Color32[] px; Lamplighter game; public bool Playing; int begun; MeshRenderer screen; float t, over, demo; Vector2 back; float yaw; Material mat; public Texture Screen => tex; public Lamplighter Now => game; int last; static readonly Color32 ink = new Color32(18, 14, 40, 255), wall = new Color32(70, 58, 150, 255), edge = new Color32(120, 110, 230, 255), amber = new Color32(255, 190, 70, 255), dim = new Color32(110, 90, 80, 255), teal = new Color32(90, 240, 210, 255), white = new Color32(250, 246, 235, 255), black = new Color32(8, 6, 20, 255), coral = new Color32(255, 96, 70, 255);
        public static void Create(Transform root)
        {
            I = new GameObject("Arcade").AddComponent<Arcade>(); I.transform.SetParent(root, false); I.tex = new Texture2D(W, H, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp }; I.px = new Color32[W*H]; I.game = new Lamplighter(3); I.mat = Kit.Make(new Kit.MatDef { name = "screen", shader = "surface", color = new[] { 0f, 0, 0 }, smoothness = .8f }); Vector3 cab = World.At("arcade_cab_1"); foreach (var m in World.Named) if (m.name.StartsWith("arcade_cabinet")) { var s = m.Node("screen"); if (!s) continue; float d = (m.transform.position-cab).magnitude; var r = s.GetComponent<MeshRenderer>(); if (d < 2.5f && !I.screen) { I.screen = r; I.cabinet = m.transform; } }
            if (I.screen) { var sh = Kit.Sh("Fx"); I.quad = Fx.Mat(10, Color.white*1.6f, Color.white, Vector4.one); I.screen.sharedMaterial = I.Emissive(); } Use.Add(cab+Vector3.up, 2.2f, "Play LAMPLIGHTER (10 credits)", I.Begin, () => !I.Playing); Mark.Add("arcade", "Lamplight Arcade", "pad", World.At("arcade_door"), new Color(1, .75f, .3f));
        }
        static Shader Unlit() { var s = Shader.Find("Universal Render Pipeline/Unlit"); return s ? s : Kit.Sh("Surface"); }
        Transform cabinet; Material quad; Material Emissive() { var m = new Material(Unlit()); m.mainTexture = tex; if (m.HasProperty("_BaseMap")) m.SetTexture("_BaseMap", tex); if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", Color.white*1.5f); return m; }
        void Begin() { if (!Game.Profile.Spend(10)) { Hud.Note("10 credits per game"); Sfx.Ui("ui_error"); return; } Start_(); }
        public void Start_() { Playing = true; begun = Time.frameCount; over = 0; game = new Lamplighter(Random.Range(0, 9999)); Controls.Locked = true; Sfx.Song("arcade_loop"); Sfx.Ui("arc_level"); last = 0; if (cabinet) { Cam.Orbit = true; Cam.OrbitAt = cabinet.TransformPoint(0, 1.39f, .14f); Cam.OrbitDist = 1.05f; Cam.OrbitYaw = cabinet.eulerAngles.y+180; Cam.OrbitPitch = 9; Game.Hero.Fade(true); } Hud.Arcade(true); }
        public void Quit() { if (!Playing) return; if (FreePlay.Now == FreePlay.Kind.Arcade) { Playing = false; FreePlay.End(); return; } Playing = false; Controls.Locked = false; Cam.Orbit = false; Game.Hero.Fade(false); Hud.Arcade(false); Game.Music(); }
        void Update()
        {
            float dt = Time.deltaTime; bool near = Game.Hero && (Game.Hero.transform.position-transform.position-World.At("arcade_cab_1")).sqrMagnitude < 900; if (!Playing && !near) return; if (Playing)
            {
                // Read through the lock: opening and closing it in every frame would drop what fingers hold. The press that started the game must not end it.
                Controls.Pilot(out _, out Vector2 m, out _, out _, out _); bool leave = Time.frameCount > begun+1 && (Controls.Raw("pause") || Controls.Raw("use")); if (leave) { Quit(); return; } if (!game.Over && !game.Won) { game.Steer(m.x, -m.y); game.Tick(dt); } else { over += dt; if (over > .1f && last == 0) { last = 1; End(); } if (over > 2.6f) Quit(); }
            }
            else { demo += dt; if (game.Over || game.Won) game = new Lamplighter(Random.Range(0, 99)); if (demo > .4f) { demo = 0; float a = Random.value*6.28f; game.Steer(Mathf.Cos(a), Mathf.Sin(a)); } game.Tick(dt); game.Sound = null; }
            if (game.Sound != null) { Sfx.Ui(game.Sound); game.Sound = null; } t += dt; if (Time.frameCount%2 == 0) Draw();
        }
        void End() { bool win = game.Won; Game.Profile.Beat("arcade", game.Score, false); int pay = game.Score/40+(win ? 150 : 0); Game.Profile.Earn(pay); Game.Profile.Learn(20+(win ? 80 : 0)); bool first = win && Game.Profile.Add("trophy_arcade"); Sfx.Ui(win ? "arc_win" : "arc_lose"); Hud.Banner(win ? "THE LAMPS BURN" : "LIGHTS OUT", Loc.F(first ? "Score {0}  ·  +{1} credits  ·  Lamplighter Token" : "Score {0}  ·  +{1} credits", game.Score, pay)); if (win) Game.Report("arcade"); }

        // ---- drawing, origin bottom left
        void P(int x, int y, Color32 c) { if (x >= 0 && y >= 0 && x < W && y < H) px[y*W+x] = c; } void Box(int x, int y, int w, int h, Color32 c) { for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) P(x+i, y+j, c); }
        void Sprite(int x, int y, string rows, Color32 a, Color32 b, bool flip = false) { var r = rows.Split('/'); for (int j = 0; j < r.Length; j++) for (int i = 0; i < r[j].Length; i++) { char c = r[j][flip ? r[j].Length-1-i : i]; if (c == '#') P(x+i, y+r.Length-1-j, a); else if (c == 'o') P(x+i, y+r.Length-1-j, b); } }
        static readonly string[] font = { "111101101101111", "010110010010111", "111001111100111", "111001111001111", "101101111001001", "111100111001111", "111100111101111", "111001001001001", "111101111101111", "111101111001111" };
        void Number(int x, int y, int n, Color32 c) { foreach (char d in n.ToString()) { var f = font[d-'0']; for (int i = 0; i < 15; i++) if (f[i] == '1') P(x+i%3, y+4-i/3, c); x += 4; } }
        void Draw()
        {
            for (int i = 0; i < px.Length; i++) px[i] = black; int oy = 0; for (int y = 0; y < Lamplighter.H; y++) for (int x = 0; x < Lamplighter.W; x++) { int sx = x*C, sy = oy+(Lamplighter.H-1-y)*C; switch (game.Map[x, y]) { case Lamplighter.Tile.Wall: Box(sx, sy, C, C, wall); if (y+1 >= Lamplighter.H || game.Map[x, y+1] != Lamplighter.Tile.Wall) Box(sx, sy, C, 1, edge); if (y == 0 || game.Map[x, y-1] != Lamplighter.Tile.Wall) Box(sx, sy+C-1, C, 1, edge); if ((x+y)%2 == 0) P(sx+3, sy+4, ink); break; case Lamplighter.Tile.Lamp: Sprite(sx+2, sy+1, ".##./#oo#/#oo#/.##./.##.", dim, ink); break; case Lamplighter.Tile.Lit: float f = .75f+.25f*Mathf.Sin(t*9+x*3+y); Sprite(sx+2, sy+1, ".##./#oo#/#oo#/.##./.##.", amber, new Color32(255, 240, (byte)(140*f), 255)); P(sx+1, sy+4, dim); P(sx+6, sy+4, dim); break; case Lamplighter.Tile.Flare: if ((int)(t*5)%2 == 0) Box(sx+1, sy+1, 6, 6, teal); Box(sx+2, sy+2, 4, 4, white); break; } }
            foreach (var s in game.Shades) { int x = Mathf.RoundToInt(s.Px*C), y = oy+Mathf.RoundToInt((Lamplighter.H-1-s.Py)*C); bool scared = game.Flare > 0; Color32 c = s.Home ? dim : scared ? ((int)(t*8)%2 == 0 && game.Flare < 2 ? white : teal) : new[] { coral, new Color32(255, 80, 200, 255), new Color32(130, 220, 80, 255), new Color32(110, 160, 255, 255) }[s.Kind%4]; Sprite(x, y, "..####../.######./#oo##oo#/#oo##oo#/########/########/##.##.##/#..##..#", c, white); }
            { var k = game.Keeper; int x = Mathf.RoundToInt(k.Px*C), y = oy+Mathf.RoundToInt((Lamplighter.H-1-k.Py)*C); bool step = (int)(t*9)%2 == 0; Sprite(x, y, step ? "..###.../.#####../..ooo..#/.#####.#/#.###.##/..###..#/.##.##../.#...#.." : "..###.../.#####../..ooo..#/.#####.#/#.###.##/..###..#/..###.../..#.#...", white, amber, k.Dx < 0); }
            Box(0, H-16, W, 16, ink); Number(4, H-11, game.Score, white); Number(W/2-4, H-11, game.Level, teal); for (int i = 0; i < game.Lives; i++) Sprite(W-10-i*9, H-12, ".##./####/####/.##./.##.", amber, amber); if (game.Over || game.Won) for (int i = 0; i < px.Length; i += (int)(t*30)%3+3) px[i] = game.Won ? amber : coral; tex.SetPixels32(px); tex.Apply(false);
        }
    }
}
