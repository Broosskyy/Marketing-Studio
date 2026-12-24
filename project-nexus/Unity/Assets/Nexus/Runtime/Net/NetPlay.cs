using System;
using System.IO;
using Nexus.Net;
using UnityEngine;
using Event = Nexus.Net.Event;

namespace Nexus
{
    /// <summary>
    /// The online game inside Unity. Owns the network client, a server when this computer is the host, the arena, the bodies and the
    /// camera while it is active. The single player world keeps standing still behind it and its save file is never touched.
    /// Other areas use: NetPlay.Open(), NetPlay.Active, NetPlay.Supported.
    /// </summary>
    [DefaultExecutionOrder(250)]
    public sealed class NetPlay : MonoBehaviour
    {
#if UNITY_WEBGL && !UNITY_EDITOR
        /// <summary>Browsers do not let games open UDP sockets or threads.</summary>
        public const bool Supported = false;
#else
        public const bool Supported = true;
#endif
        public enum Kind_ { None, Practice, Host, Join }

        public static NetPlay I { get; private set; }
        public static bool Active => I;
        public Client Net { get; private set; }
        public ServerThread Host { get; private set; }
        public ArenaSet Set { get; private set; }
        public readonly NetBody[] Bodies = new NetBody[Match.Max];
        public NetBody Own => Net?.Room != null && Net.Room.You < Match.Max ? Bodies[Net.Room.You] : null;
        public Kind_ Mode { get; private set; }
        public string Problem { get; private set; }
        /// <summary>Result of the latest match, until the next one starts.</summary>
        public Event? Result { get; private set; }
        /// <summary>Replaces the input devices, for automatic tests.</summary>
        public Func<Cmd> Pilot;
        /// <summary>Changes the settings of the own server before it starts, for automatic tests.</summary>
        public static Action<ServerConfig> Tune;
        public float Yaw, Pitch;
        public OnlineScreens Screens { get; private set; }
        public NetHud Hud_ { get; private set; }
        public OnlineBook Book { get; private set; }

        readonly System.Diagnostics.Stopwatch clock = System.Diagnostics.Stopwatch.StartNew();
        readonly byte[] shots = new byte[Match.Max], swings = new byte[Match.Max];
        NetShots effects;
        Keys pressed;
        int slot, room = -1;
        /// <summary>Weapon slot in the hand.</summary>
        public int Hand => slot;
        string practice;
        float kick, kickV, dist = 3.5f, block = 9, fov = 68, orbit;
        Vector3 pivot, aimPoint;
        int killer = -1;
        bool background;

        public double Now => clock.Elapsed.TotalSeconds;
        public bool InMatch => Net != null && Net.Line == LineState.Online && Net.Room != null && Net.Room.Playing && Set;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset()
        {
            I = null;
            Tune = null;
        }

        // ---- start and end
        /// <summary>Leaves the title menu and shows the online screens.</summary>
        public static void Open(string want = null)
        {
            if (I || Game.State != Nexus.Mode.Menu) return;
            var p = new GameObject("NetPlay").AddComponent<NetPlay>();
            p.transform.SetParent(Game.I.transform, false);
            I = p;
            p.Book = OnlineBook.Load();
            p.effects = NetShots.Make(p);
            p.Hud_ = NetHud.Make(p);
            p.Screens = OnlineScreens.Make(p);
            p.Screens.Choose(want);
            if (Game.Hero) Game.Hero.gameObject.SetActive(false);
            // Others keep playing when this window is not the active one.
            p.background = Application.runInBackground;
            Application.runInBackground = true;
        }

        /// <summary>Back to the title menu.</summary>
        public static void Close()
        {
            if (!I) return;
            var p = I;
            p.Disconnect();
            I = null;
            Destroy(p.gameObject);
            if (Game.Hero) Game.Hero.gameObject.SetActive(true);
            Application.runInBackground = p.background;
            Controls.Locked = false;
            Look.Focus = 0;
            Time.timeScale = 1;
            Cursor.lockState = CursorLockMode.None;
            Cursor.visible = true;
            Sfx.Song("menu_loop");
            Hud.Open("title", null);
        }

        void OnDestroy()
        {
            Disconnect();
            if (I == this) I = null;
        }

        public void Practice() => StartHost(Kind_.Practice);
        public void HostHere() => StartHost(Kind_.Host);

        void StartHost(Kind_ kind)
        {
            if (!Supported) return;
            Forget();
            Mode = kind;
            bool local = kind == Kind_.Practice;
            string folder = Path.Combine(Application.persistentDataPath, local ? Game.Auto ? "practice_auto_"+Walkthrough.Tag : "practice" : "server");
            if (local)
            {
                practice = folder;
                Clean();
            }
            var c = new ServerConfig { Port = local ? 0 : OnlineBook.Port, Local = local, Rewards = !local, Folder = folder, Name = local ? Loc.T("Practice") : Book.Name, KeyBits = local ? 1024 : 2048, LobbySeconds = local ? 3 : 10, MaxPeople = 32 };
            Tune?.Invoke(c);
            Host = new ServerThread(c, s => Debug.Log("[server] "+s));
        }

        /// <summary>Practice leaves nothing behind.</summary>
        void Clean()
        {
            if (practice == null) return;
            try
            {
                if (Directory.Exists(practice)) Directory.Delete(practice, true);
            }
            catch (IOException e)
            {
                Debug.LogWarning("Nexus: practice folder stays ("+e.Message+")");
            }
        }

        public void Join(string address)
        {
            if (!Supported) return;
            Disconnect();
            Mode = Kind_.Join;
            OnlineBook.Split(address, out string host, out int port);
            Dial(host, port, Book.For(address));
        }

        void Dial(string host, int port, OnlineBook.Entry e)
        {
            Net = new Client(new ClientConfig { Host = host, Port = port, Name = Book.Name, AccountId = e?.account, Secret = string.IsNullOrEmpty(e?.secret) ? null : e.secret, KnownKey = string.IsNullOrEmpty(e?.key) ? null : e.key }) { Input = Think, Acted = Acted };
            entry = e;
            Problem = null;
            Net.Connect(Now);
        }

        OnlineBook.Entry entry;

        public void Disconnect()
        {
            Net?.Quit(Now);
            Net?.Dispose();
            Net = null;
            entry = null;
            Host?.Dispose();
            Host = null;
            Clean();
            practice = null;
            Mode = Kind_.None;
            Result = null;
            Strike();
        }

        /// <summary>Back to the choice of the server after a failed connection.</summary>
        public void Forget()
        {
            Disconnect();
            Problem = null;
        }

        // ---- every frame
        /// <summary>Called first thing in Game.Update. True when the single player game has nothing to do in this frame.</summary>
        public static bool Frame()
        {
            if (!I) return false;
            Controls.Frame();
            Controls.RumbleTick();
            Time.timeScale = 1;
            I.Step(Time.unscaledDeltaTime);
            return true;
        }

        void Step(float dt)
        {
            Meet();
            bool play = InMatch && !Screens.Open;
            Cursor.lockState = play ? CursorLockMode.Locked : CursorLockMode.None;
            Cursor.visible = !play;
            Controls.Locked = !play;
            if (play) Steer(dt);
            if (Net == null) return;
            Net.Update(Now);
            foreach (var e in Net.Events) On(e);
            Net.Events.Clear();
            if (Net == null) return;
            if (Net.Line == LineState.Failed && Problem == null) Problem = Net.Error;
            Stage();
            Actors(dt);
            Hud_.Tick(dt);
        }

        /// <summary>Waits for the own server and then joins it like any other.</summary>
        void Meet()
        {
            if (Host == null || Net != null) return;
            if (Host.Error != null)
            {
                Problem = Host.Error;
                Host.Dispose();
                Host = null;
                return;
            }
            if (!Host.Ready) return;
            string address = "127.0.0.1:"+Host.Server.Port;
            Dial("127.0.0.1", Host.Server.Port, Mode == Kind_.Practice ? null : Book.For(address));
        }

        void On(Event e)
        {
            Hud_.On(e);
            Screens.On(e);
            switch (e.Type)
            {
                case Down.Welcome:
                    Remember();
                    break;
                case Down.Result:
                    Result = e;
                    Sfx.Ui(e.Flag2 ? "stinger_victory" : "ui_objective");
                    break;
                case Down.Room:
                    if (e.Flag && Net.Room.Playing) Result = null;
                    break;
                case Down.Hurt:
                    if (Own) Own.Hurt();
                    NetFeel.Hurt(Own, e.N, Net.Shield);
                    break;
                case Down.Hit:
                    if (e.A < Match.Max && Bodies[e.A])
                    {
                        Bodies[e.A].Hurt();
                        NetFeel.Hit(Bodies[e.A], Own, e.N, e.Flag, e.Flag2);
                    }
                    Sfx.Ui(e.Flag2 ? "kill_confirm" : e.Flag ? "hit_crit" : "hit_confirm", .4f);
                    break;
                case Down.Kill:
                    if (Net.Room != null && e.A == Net.Room.You) killer = e.B;
                    break;
                case Down.Blast:
                    if (Set) effects.Blast(ArenaSet.P(e.At), e.R);
                    break;
            }
        }

        void Remember()
        {
            if (entry == null) return;
            entry.key = Net.Fingerprint;
            if (Net.NewSecret != null)
            {
                entry.account = Net.AccountId;
                entry.secret = Net.NewSecret;
            }
            Book.Save();
        }

        // ---- arena and bodies
        void Stage()
        {
            int want = Net.Room == null ? -1 : Net.Room.Arena;
            if (want == room) return;
            Strike();
            room = want;
            if (want < 0) return;
            Set = ArenaSet.Make(transform, Arenas.Get(want));
            Sfx.Song("combat_base", "combat_top");
            Sfx.Intensity(.5f);
        }

        /// <summary>Removes arena and bodies.</summary>
        void Strike()
        {
            for (int i = 0; i < Bodies.Length; i++) Remove(i);
            if (Set) Destroy(Set.gameObject);
            if (room >= 0) Sfx.Song("menu_loop");
            Set = null;
            room = -1;
        }

        void Remove(int i)
        {
            if (Bodies[i]) Destroy(Bodies[i].gameObject);
            Bodies[i] = null;
        }

        void Actors(float dt)
        {
            if (!Set) return;
            int you = Net.Room.You;
            for (int i = 0; i < Bodies.Length; i++)
            {
                var m = Net.Room.Playing ? Net.Mates[i] : null;
                var b = Bodies[i];
                if (b && (m == null || !b.Fits(m))) Remove(i);
                if (m == null) continue;
                if (!Bodies[i])
                {
                    Bodies[i] = NetBody.Make(transform, i, m);
                    shots[i] = swings[i] = 255;
                }
                b = Bodies[i];
                b.Rename(m);
                if (!Net.Sample(i, out Ent e, out V3 p, out V3 v, out float yaw, out float pitch))
                {
                    b.Gone();
                    shots[i] = 255;
                    continue;
                }
                if (i == you && Net.Alive) Mine(b, e, dt);
                else Other(b, e, p, v, yaw, pitch, dt);
            }
            for (int z = 0; z < Set.Data.Zones.Count; z++) Set.Paint(z, ZoneColor(z));
        }

        void Mine(NetBody b, in Ent e, float dt)
        {
            ref Pawn me = ref Net.Me;
            V3 at = V3.Lerp(Net.Previous, me.Pos, Net.Fraction)+Net.Smooth;
            var f = Nexus.Net.Look.Alive | e.Flags & Nexus.Net.Look.Safe;
            if (me.Grounded) f |= Nexus.Net.Look.Grounded;
            if (me.Sliding) f |= Nexus.Net.Look.Sliding;
            if (me.DashTime > 0) f |= Nexus.Net.Look.Dashing;
            if (me.Reload > 0) f |= Nexus.Net.Look.Reloading;
            if (!me.Grounded && (me.Held & Keys.Jump) != 0 && me.Vel.Y > 0 && me.Fuel < Net.Rules.HoverFuel) f |= Nexus.Net.Look.Hovering;
            b.Show(new NetBody.State { Pos = ArenaSet.P(at), Velocity = new Vector3(me.Vel.X, me.Vel.Y, me.Vel.Z), Yaw = me.Yaw*360f/65536, Pitch = me.Pitch*90f/32000, Flags = f, Gun = me.Gun }, dt);
            shots[b.Slot] = e.Shots;
            swings[b.Slot] = e.Swings;
        }

        void Other(NetBody b, in Ent e, V3 p, V3 v, float yaw, float pitch, float dt)
        {
            int i = b.Slot;
            b.Show(new NetBody.State { Pos = ArenaSet.P(p), Velocity = new Vector3(v.X, v.Y, v.Z), Yaw = yaw*Mathf.Rad2Deg, Pitch = pitch*Mathf.Rad2Deg, Flags = e.Flags, Gun = e.Gun }, dt);
            if (shots[i] == 255)
            {
                shots[i] = e.Shots;
                swings[i] = e.Swings;
                return;
            }
            int n = (e.Shots-shots[i])&15;
            shots[i] = e.Shots;
            V3 d = V3.Aim(yaw, pitch);
            for (int k = 0; k < Mathf.Min(n, 2) && b.Alive; k++) effects.Fire(b, e.Gun, b.transform.position+Vector3.up*(b.Height*.86f), new Vector3(d.X, d.Y, d.Z), null);
            if (swings[i] != e.Swings && b.Alive) b.Swing();
            swings[i] = e.Swings;
        }

        /// <summary>Colour of a person as seen by the one who plays here: teal for friends, coral for opponents.</summary>
        public static Color Tint(Mate m, int slot)
        {
            var n = I ? I.Net : null;
            if (n?.Room == null) return Ui.Cream;
            if (slot == n.Room.You) return Ui.Teal;
            if (m.Kind != Kind.Person) return new Color(1, .25f, .6f);
            return n.Mode.Teams != 0 && n.Self != null && n.Self.Team == m.Team ? Ui.Teal : Ui.Coral;
        }

        Color ZoneColor(int z)
        {
            int o = Net.Board.Owner(z);
            Color c = o < 0 ? Ui.Cream*.5f : Net.Self != null && o == Net.Self.Team ? Ui.Teal*1.6f : Ui.Coral*1.6f;
            float k = Net.Board.Progress(z);
            return k > 0 ? c*(.7f+.5f*Mathf.Sin(Time.time*9)) : c;
        }

        // ---- input
        void Steer(float dt)
        {
            var l = Controls.Look*Cam.Slow(Zoom);
            Yaw = Mathf.Repeat(Yaw+l.x, 360);
            Pitch = Mathf.Clamp(Pitch+l.y, -85, 85);
            if (Controls.Down("jump")) pressed |= Keys.Jump;
            if (Controls.Down("dash")) pressed |= Keys.Dash;
            if (Controls.Down("reload")) pressed |= Keys.Reload;
            if (Controls.Down("melee")) pressed |= Keys.Melee;
            if (Controls.Down("fire")) pressed |= Keys.Fire;
            for (int i = 0; i < 4; i++) if (Controls.Down("skill"+(i+1))) Choose(i);
            if (Controls.Down("swap") || Controls.Down("scroll_down")) Turn(1);
            if (Controls.Down("scroll_up")) Turn(-1);
            Kit.Spring(ref kick, ref kickV, 0, 4, .7f, dt);
        }

        void Choose(int i)
        {
            if (Net == null || Net.Me.AmmoAt(i) == 255 || slot == i) return;
            slot = i;
            Sfx.Ui("weapon_swap", .7f);
        }

        void Turn(int by)
        {
            for (int k = 1; k < 4; k++)
            {
                int i = (slot+by*k+16)%4;
                if (Net == null || Net.Me.AmmoAt(i) == 255) continue;
                Choose(i);
                return;
            }
        }

        public bool Aiming => InMatch && Net.Alive && (Net.Me.Held & Keys.Aim) != 0;
        float Zoom => Aiming && Net.Me.Gun < Tables.Guns.Length ? Mathf.Max(1.2f, Tables.Guns[Net.Me.Gun].Zoom) : 1;

        /// <summary>Asked by the network client in every tick, sixty times a second.</summary>
        Cmd Think()
        {
            if (Pilot != null)
            {
                var a = Pilot();
                Yaw = a.YawR*Mathf.Rad2Deg;
                Pitch = a.PitchR*Mathf.Rad2Deg;
                return a;
            }
            var c = new Cmd { Slot = (byte)slot };
            Vector3 eye = ArenaSet.P(Nexus.Net.Mover.EyeOf(Net.Me, Tables.Kinds[0])), d = aimPoint-eye;
            float yaw = Yaw, pitch = Pitch;
            if (d.sqrMagnitude > 9)
            {
                // The camera stands beside the head. The shot still goes where the crosshair points.
                yaw = Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg;
                pitch = Mathf.Asin(Mathf.Clamp(d.normalized.y, -1, 1))*Mathf.Rad2Deg;
            }
            c.Look(yaw*Mathf.Deg2Rad, pitch*Mathf.Deg2Rad);
            if (Screens.Open) return c;
            Vector2 m = Controls.Move;
            float k = (Yaw-yaw)*Mathf.Deg2Rad, sin = Mathf.Sin(k), cos = Mathf.Cos(k);
            c.Move(m.x*cos+m.y*sin, m.y*cos-m.x*sin);
            c.Keys = pressed;
            pressed = Keys.None;
            if (Controls.Held("jump")) c.Keys |= Keys.Jump;
            if (Controls.Held("fire")) c.Keys |= Keys.Fire;
            if (Controls.Held("aim")) c.Keys |= Keys.Aim;
            if (Controls.Held("boost")) c.Keys |= Keys.Sprint;
            if (Controls.Held("down")) c.Keys |= Keys.Slide;
            return c;
        }

        /// <summary>Own actions show at once, without waiting for the server.</summary>
        void Acted(Deed d, Cmd c)
        {
            var b = Own;
            if (!b || !Set) return;
            slot = Net.Me.Slot;
            if (d.Swung) b.Swing();
            if (!d.Fired) return;
            var me = Net.Me;
            Vector3 eye = ArenaSet.P(Nexus.Net.Mover.EyeOf(me, Tables.Kinds[0]));
            effects.Fire(b, d.Gun, eye, Vector3.forward, i =>
            {
                V3 v = Nexus.Net.Mover.Pellet(me, c.Seq, i, d.Spread);
                return new Vector3(v.X, v.Y, v.Z);
            });
            if (d.Gun >= Tables.Guns.Length) return;
            float power = Catalog.Gun(Tables.Guns[d.Gun].Id).Kick;
            kickV += power*14;
            Controls.Rumble(.12f*power, .2f*power, .06f);
        }

        // ---- camera
        void LateUpdate()
        {
            if (!Set || !Cam.View) return;
            float dt = Time.unscaledDeltaTime;
            if (!InMatch || Net.Board.Phase == Phase.Lobby || !Own)
            {
                Circle(dt);
                return;
            }
            var b = Own;
            Vector3 want = b.transform.position+Vector3.up*(b.Now.Has(Nexus.Net.Look.Sliding) ? 1 : 1.52f);
            pivot = (want-pivot).sqrMagnitude > 25 ? want : Kit.Damp(pivot, want, 30, dt);
            if (!b.Alive && killer >= 0 && killer < Match.Max && Bodies[killer] && killer != b.Slot)
            {
                Vector3 d = Bodies[killer].Center-pivot;
                Yaw = Mathf.LerpAngle(Yaw, Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg, 1-Mathf.Exp(-4*dt));
                Pitch = Mathf.Lerp(Pitch, -12, 1-Mathf.Exp(-4*dt));
            }
            Place(b, dt);
            Look.Focus = Aiming ? 1 : 0;
        }

        void Place(NetBody b, float dt)
        {
            float zoom = Zoom;
            bool aim = zoom > 1, scope = zoom > 3;
            dist = Kit.Damp(dist, !b.Alive ? 5 : scope ? .25f : aim ? 1.7f : 3.4f, 12, dt);
            fov = Kit.Damp(fov, aim ? Mathf.Clamp(Settings.Fov/zoom, 9, 90) : Settings.Fov+(Kit.Flat(b.Now.Velocity).magnitude > 7.5f ? 6 : 0), 14, dt);
            var q = Quaternion.Euler(-Pitch-kick, Yaw, 0);
            Vector3 beside = q*new Vector3(scope ? .08f : aim ? .5f : .48f, .14f, 0);
            Vector3 s = pivot+beside.normalized*Reach(pivot, beside.normalized, beside.magnitude, .12f), back = q*Vector3.back;
            float free = Reach(s, back, dist, .25f);
            block = free < block ? free : Kit.Damp(block, free, 7, dt);
            var t = Cam.View.transform;
            t.position = s+back*block;
            t.rotation = q;
            Cam.View.fieldOfView = fov;
            b.Fade(b.Alive && (block < .34f || scope));
            // Where the middle of the screen points, looked for behind the own body.
            Vector3 f = q*Vector3.forward, start = t.position+f*block;
            aimPoint = start+f*Look_(start, f);
        }

        /// <summary>Free way in the arena along a direction, minus a margin.</summary>
        float Reach(Vector3 from, Vector3 d, float max, float margin)
        {
            if (!Set.Data.Ray(ArenaSet.Q(from), new V3(d.x, d.y, d.z), max+margin, out float t, out _)) return max;
            return Mathf.Clamp(t-margin, .05f, max);
        }

        float Look_(Vector3 from, Vector3 f)
        {
            V3 o = ArenaSet.Q(from), d = new V3(f.x, f.y, f.z);
            if (!Set.Data.Ray(o, d, 200, out float t, out _)) t = 200;
            Target = null;
            foreach (var b in Bodies)
            {
                if (b == null || b == Own || !b.Alive) continue;
                if (!Match.Body(o, d, ArenaSet.Q(b.transform.position), Tables.Kinds[(int)b.Mate.Kind].Radius+.1f, b.Height, out float k, out _) || k > t) continue;
                t = k;
                Target = b;
            }
            return t;
        }

        /// <summary>The body under the crosshair, or null.</summary>
        public NetBody Target { get; private set; }

        /// <summary>A slow flight around the arena while the lobby or the result is shown.</summary>
        void Circle(float dt)
        {
            orbit += dt*4;
            var q = Quaternion.Euler(0, orbit, 0);
            float r = Mathf.Max(Set.Data.HalfX, Set.Data.HalfZ);
            var t = Cam.View.transform;
            t.position = ArenaSet.Home+q*new Vector3(0, r*.62f, -r*1.12f);
            t.rotation = Quaternion.LookRotation(ArenaSet.Home+Vector3.up*2-t.position);
            Cam.View.fieldOfView = 52;
        }
    }
}
