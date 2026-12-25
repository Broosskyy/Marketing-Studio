using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Explosions. Every kind has its own form and its own movement, colour comes last: they have to be told apart in grey, too. A sphere around
    /// something means a shield and nothing else.
    ///   Fire     tongues tear out to uneven lengths, smoke climbs after them
    ///   Plasma   a level disc snaps open, drops fly off flat
    ///   Pixel    matter jumps into a grid of cubes and is gone at once
    ///   Gold     thin straight lines run out and leave the middle empty
    ///   Void     everything runs inward to a dark point and falls
    ///   Shock    one bent thread comes down and creeps on over the ground
    ///   Frost    needles shoot up from the ground and stand for a moment
    ///   Impact   no light at all: a crown of dust, slabs, cracks
    /// Classic keeps the first version, the same sphere in five colours.
    /// </summary>
    public sealed partial class Fx
    {
        static Mesh spike, box;

        /// <summary>Where an explosion happens and what is below it.</summary>
        struct Site
        {
            public Vector3 P, G, N;
            public float R, K;
            public bool Floor, Rich;
        }

        /// <summary>Form of the explosion that belongs to a kind of damage. For everybody who has an element and no weapon.</summary>
        public static Boom BoomOf(Element e) => e switch
        {
            Element.Blast => Boom.Fire,
            Element.Shock => Boom.Shock,
            Element.Frost => Boom.Frost,
            Element.Gravity => Boom.Void,
            Element.Energy => Boom.Gold,
            Element.Time => Boom.Plasma,
            _ => Boom.Impact
        };
        public static void Explode(Vector3 pos, float radius, Element kind, bool sound = true) => Explode(pos, radius, BoomOf(kind), sound);

        /// <summary>Full explosion: form, light, ground, shake and sound of its kind.</summary>
        public static void Explode(Vector3 pos, float radius, Boom style = Boom.Fire, bool sound = true)
        {
            if (!me) return;
            Meadow.Gust(pos, radius*1.8f, 1.1f);
            bool floor = Kit.Ground(pos, out var h, .5f, radius);
            var s = new Site { P = pos, R = radius, Floor = floor, G = floor ? h.point : pos, N = floor ? h.normal : Vector3.up, Rich = Profiles.Now.Tier > 0, K = Lens(pos, radius*.8f) };
            float shake = 1;
            string voice = null;
            switch (style)
            {
                case Boom.Plasma: Disc(s); shake = .8f; break;
                case Boom.Pixel: Grid(s); break;
                case Boom.Gold: Rays(s); shake = .8f; break;
                case Boom.Void: Inward(s); shake = .9f; voice = "fam_shadow"; break;
                case Boom.Shock: Threads(s); shake = .5f; voice = "fam_storm"; break;
                case Boom.Frost: Needles(s); shake = .5f; voice = "fam_frost"; break;
                case Boom.Impact: Crown(s); shake = 1.1f; break;
                default: Blaze(s); break;
            }
            Cam.Quake(pos, (.25f+.14f*radius)*shake, 14+radius*7);
            if (!sound) return;
            Sfx.Play(radius > 4.5f ? "boom_big" : "boom_small", pos, voice == null ? 1 : .55f, 1, 10+radius*3);
            if (voice != null) Sfx.Play(voice, pos, 1, .85f, 8+radius*2);
        }

        /// <summary>Ends all surfaces at once, marks on the ground included.</summary>
        public static void Clear()
        {
            if (!me) return;
            foreach (var i in me.live) i.Age = i.Span;
        }

        // ---------------------------------------------------------------- single forms
        static Item Hoop(Vector3 pos, Vector3 normal, float from, float to, float life, Color a, Color b, float width, float wait = 0)
        {
            var i = Put(quad, 4, pos, from*2, to*2, life, a, b, new Vector4(width, 0, 0, 0));
            i.T.rotation = Quaternion.LookRotation(-normal, Mathf.Abs(normal.y) > .9f ? Vector3.forward : Vector3.up);
            Hold(i, wait);
            return i;
        }
        /// <summary>A line that flies: its head runs from a to b, its tail follows and leaves nothing behind.</summary>
        static void Dash(Vector3 a, Vector3 b, float width, float life, Color ca, Color cb, float wait = 0)
        {
            var i = Line(a, b, width, life, ca, cb, false, wait);
            i.Run = true;
        }
        static Item Line(Vector3 a, Vector3 b, float width, float life, Color ca, Color cb, bool bolt, float wait)
        {
            var i = me.Get(cross, bolt ? 13 : 5);
            i.Beam = true;
            i.Va = a;
            i.Vb = b;
            i.S0 = new Vector3(width, width, 1);
            i.S1 = new Vector3(width*.15f, width*.15f, 1);
            i.Span = life;
            i.A = ca;
            i.B = cb;
            i.P.x = Mathf.Max(1, Vector3.Distance(a, b)*.15f);
            Hold(i, wait);
            return i;
        }
        /// <summary>Starts later. Costs nothing but a surface, no timer and no callback.</summary>
        static void Hold(Item i, float wait)
        {
            if (wait <= 0) return;
            i.Age = -wait;
            i.T.localScale = Vector3.zero;
        }
        /// <summary>A torn flame that points somewhere and drifts upward.</summary>
        static void Tongue(Vector3 foot, Vector3 dir, float length, float width, float life, Color a, Color b)
        {
            var i = Put(cone, 16, foot, 0, 0, life, a, b, Vector4.zero);
            i.S0 = new Vector3(width*.45f, length*.3f, width*.45f);
            i.S1 = new Vector3(width, length, width);
            i.T.rotation = Quaternion.FromToRotation(Vector3.up, dir);
            i.Drift = Vector3.up*length*.7f;
        }
        /// <summary>One jagged thread with a branch. It grows from a to b.</summary>
        static void Thread(Vector3 a, Vector3 b, float width, float life, Color core, Color glow, float wait)
        {
            float length = Vector3.Distance(a, b);
            if (length < .05f) return;
            const int parts = 4;
            Vector3 last = a, along = (b-a)/length;
            for (int k = 1; k <= parts; k++)
            {
                Vector3 p = Vector3.Lerp(a, b, k/(float)parts);
                if (k < parts) p += Vector3.ProjectOnPlane(Random.onUnitSphere, along).normalized*length*Kit.R(.07f, .15f);
                Line(last, p, width, life, core, glow, true, wait+k*.012f);
                if (k == 2) Line(p, p+(along+Random.onUnitSphere*.9f).normalized*length*.28f, width*.5f, life*.7f, core, glow, true, wait+k*.012f+.01f);
                last = p;
            }
        }
        /// <summary>Clear ice that shoots out of a surface, stands and melts. The outer needles lean along it.</summary>
        public static void Crystals(Vector3 pos, Vector3 normal, float size, int count, float life)
        {
            if (!me) return;
            if (!spike) Spike();
            Color ice = Kit.Hex("#EAF8FF", 1.25f), blue = Kit.Hex("#4C93C4", .9f);
            Vector3 side = Vector3.ProjectOnPlane(Vector3.forward, normal);
            side = side.sqrMagnitude > .01f ? side.normalized : Vector3.right;
            float tall = size < 2 ? size : 2+(size-2)*.35f;     // a wide field gets more ground, not a wall that hides the fight
            for (int k = 0; k < count; k++)
            {
                float far = Mathf.Sqrt((k+.5f)/count);
                Vector3 d = Quaternion.AngleAxis(k*137.5f+Kit.R(-16, 16), normal)*side;
                Vector3 dir = (normal+d*(.25f+1.15f*far*far)).normalized;
                float length = tall*Mathf.Lerp(.95f, .5f, far)*Kit.R(.65f, 1.25f), width = length*Kit.R(.15f, .23f);
                var i = Put(spike, 29, pos+d*size*far*.5f-dir*length*.06f, 0, 0, life*Kit.R(.8f, 1.1f), ice, blue, Vector4.zero);
                i.S0 = new Vector3(width*.5f, width*.5f, length*.05f);
                i.S1 = new Vector3(width, width, length);
                i.T.rotation = Quaternion.LookRotation(dir, d)*Quaternion.Euler(0, 0, Kit.R(0, 360));
                i.Quick = .10f;
                i.Fade = false;
                Hold(i, far*.06f);
            }
        }
        /// <summary>
        /// A body sends its strength out in all directions: a level ring at its middle, thin lines that fly off, dust along the ground. For everything
        /// that used to be a growing sphere without being a shield.
        /// </summary>
        public static void Wave(Vector3 c, float radius, float life, Color a, Color b)
        {
            if (!me) return;
            float k = Lens(c, radius*.5f);
            a *= k;
            b *= k;
            Hoop(c, Vector3.up, radius*.1f, radius, life, a*.7f, b, Mathf.Clamp(.5f/radius, .03f, .12f));
            int n = Mathf.Min(8+(int)radius, Profiles.Now.Surfaces/8);
            float turn = Kit.R(0, 360), width = Mathf.Clamp(radius*.012f, .04f, .5f);
            for (int i = 0; i < n; i++)
            {
                Vector3 d = Quaternion.Euler(-Kit.R(4, i%3 == 0 ? 50 : 16), turn+i*360f/n+Kit.R(-9, 9), 0)*Vector3.forward;
                Dash(c+d*radius*.12f, c+d*radius*Kit.R(.6f, 1.05f), width, life*Kit.R(.6f, 1), a, b, Kit.R(0, .05f));
            }
            if (!Kit.Ground(c, out var h, 0, Mathf.Max(3, radius))) return;
            int m = Profiles.Now.Tier > 1 ? 12 : 6;
            for (int i = 0; i < m; i++)
            {
                Vector3 d = Vector3.ProjectOnPlane(Quaternion.Euler(0, turn+i*360f/m, 0)*Vector3.forward, h.normal).normalized;
                Emit(Puff.Dust, h.point+d*Mathf.Min(1, radius*.2f), d+h.normal*.1f, .06f, 1, radius*1.6f, Mathf.Min(3.4f, radius*.16f), 1, dust);
            }
        }

        // ---------------------------------------------------------------- the kinds
        static void Blaze(in Site s)
        {
            float r = s.R;
            Color a = Kit.Hex("#FFC670", 1.7f)*s.K, b = Kit.Hex("#F0540F", 1.5f)*s.K;
            Flare(s.P, r*1.3f, .09f, a*1.6f, b);
            Light(s.P+Vector3.up*.6f, b, 26*r, r*7, .42f);
            if (s.Rich) Pressure(s.P, r*2.2f, .30f, Color.black, .08f);
            int n = 5+Mathf.Min(4, (int)(r*.7f));
            float turn = Kit.R(0, 360);
            for (int k = 0; k < n; k++)
            {
                float up = s.Floor ? Kit.R(16, 76) : Kit.R(-50, 80), reach = r*(k%2 == 0 ? Kit.R(1.1f, 1.6f) : Kit.R(.5f, .85f));
                Vector3 d = Quaternion.Euler(-up, turn+k*360f/n+Kit.R(-24, 24), 0)*Vector3.forward;
                Tongue(s.P+d*r*.05f, d, reach, r*Kit.R(.30f, .46f), Kit.R(.24f, .40f), a, b);
                Emit(Puff.Fire, s.P+d*reach*.3f, d+Vector3.up*.35f, .10f, 2+(int)(r*.4f), reach*2.4f, r*.42f, .5f, Color.white, r*.08f);
            }
            var smoke = new Color(.40f, .37f, .35f);
            Emit(Puff.Smoke, s.P+Vector3.up*r*.25f, Vector3.up, .35f, 5+(int)(r*1.4f), 1.4f+r*.9f, r*.8f, 1.9f, smoke, r*.3f);
            if (s.Rich && r > 2.5f) Emit(Puff.Smoke, s.P+Vector3.up*r*.5f, Vector3.up, .12f, 4+(int)r, 2.4f+r*.45f, r*.7f, 3, smoke*.8f, r*.2f);
            Emit(Puff.Spark, s.P, Vector3.up, .8f, 14+(int)(r*4), 11+r*3.2f, .07f+.010f*r, .55f, a);
            Emit(Puff.Glow, s.P, Vector3.up, .5f, 5+(int)r, 2+r, .06f+.015f*r, 1.3f, b, r*.4f);
            if (!s.Floor) return;
            Scorch(s.G, s.N, r*2.2f, b);
            Emit(Puff.Dust, s.G, s.N, .75f, 7+(int)(r*2), 4+r*1.4f, r*.55f, 1.3f, dust, r*.4f);
            Emit(Puff.Chip, s.G, s.N, .5f, 6+(int)(r*2), 5+r*1.4f, .10f+.025f*r, 1.8f, Color.white);
        }

        static void Disc(in Site s)
        {
            float r = s.R;
            Color a = Teal*s.K, b = Kit.Hex("#1A9C9A", 1.6f)*s.K;
            Flare(s.P, r*.8f, .08f, a*1.3f, b);
            Light(s.P+Vector3.up*.4f, b, 22*r, r*6, .35f);
            // A lens of light, wide and flat. It gets thinner while it gets wider.
            var i = Put(quad, 0, s.P, 0, 0, .20f, a, b, Vector4.zero);
            i.Face = true;
            i.S0 = new Vector3(r*1.2f, r*.42f, 1);
            i.S1 = new Vector3(r*3.4f, r*.08f, 1);
            Hoop(s.P, Vector3.up, r*.15f, r*1.35f, .24f, a, b, .10f);
            // It clicks into place: this ring does not grow, it is there and goes out.
            Hoop(s.P, Vector3.up, r*1.12f, r*1.12f, .34f, a*.6f, b*.8f, .05f, .10f);
            int n = 9+(int)(r*1.5f);
            float turn = Kit.R(0, 360);
            for (int k = 0; k < n; k++)
            {
                Vector3 d = Quaternion.Euler(Kit.R(-5, 5), turn+k*360f/n+Kit.R(-10, 10), 0)*Vector3.forward;
                Emit(Puff.Glow, s.P+d*r*.2f, d, 0, 1, r*7, .14f+.05f*r, .5f, b);
                if (k%2 == 0) Emit(Puff.Spark, s.P+d*r*.2f, d, .02f, 2, 8+r*3, .06f+.01f*r, .4f, a);
            }
            if (s.Floor) Scorch(s.G, s.N, r*1.4f, b, 9);
        }

        static void Grid(in Site s)
        {
            float r = s.R, g = Mathf.Clamp(r*.33f, .16f, 2.4f);
            if (!box) Box();
            Flare(s.P, r*.7f, .06f, Cyan*s.K, Magenta*s.K);
            Light(s.P+Vector3.up*.4f, Kit.Pick(Cyan, Magenta), 16*r, r*6, .26f);
            int most = Mathf.Min(9+(int)(r*2.2f), Profiles.Now.Surfaces/6), left = most;
            Vector3 mid = new Vector3(Mathf.Round(s.P.x/g), Mathf.Round(s.P.y/g), Mathf.Round(s.P.z/g))*g;
            for (int tries = 0; tries < most*4 && left > 0; tries++)
            {
                int x = Random.Range(-3, 4), y = Random.Range(-2, 4), z = Random.Range(-3, 4), away = Mathf.Abs(x)+Mathf.Abs(y)+Mathf.Abs(z);
                if (away > 4) continue;
                Vector3 at = mid+new Vector3(x, y, z)*g;
                if (s.Floor && at.y < s.G.y) continue;
                left--;
                var c = Kit.Pick(Cyan*.42f, Magenta*.42f, Violet*.40f, Cyan*.42f)*s.K;
                var i = Put(box, 12, at, g*.12f, g*.95f, Kit.R(.13f, .24f), c, c*.55f, Vector4.zero);
                i.Quick = .04f;
                i.Fade = false;
                Hold(i, away*.030f);
            }
            Emit(Puff.Pixel, s.P, Vector3.up, .8f, 18+(int)(r*6), 5+r*2.2f, .18f+.045f*r, 1.1f, Color.white, r*.25f);
            if (s.Floor) Scorch(s.G, s.N, r*1.5f, Magenta*.7f);
        }

        static void Rays(in Site s)
        {
            float r = s.R;
            Color a = Kit.Hex("#FFF0CC", 2.2f)*s.K, b = Kit.Hex("#FFB04A", 1.6f)*s.K;
            Flare(s.P, r*.9f, .10f, a, b);
            Light(s.P+Vector3.up*.6f, b, 24*r, r*7, .36f);
            int n = 9+Mathf.Min(7, (int)(r*1.6f));
            float turn = Kit.R(0, 360), w = .035f+.012f*r;
            for (int k = 0; k < n; k++)
            {
                float up = s.Floor ? 6+70*((k*7%n)/(float)n) : Kit.R(-60, 80), reach = r*(k%2 == 0 ? Kit.R(1.7f, 2.3f) : Kit.R(.9f, 1.3f));
                Vector3 d = Quaternion.Euler(-up, turn+k*360f/n, 0)*Vector3.forward;
                Dash(s.P+d*r*.12f, s.P+d*reach, w*(k%2 == 0 ? 1.5f : 1), Kit.R(.22f, .32f), a, b, Kit.R(0, .03f));
            }
            Dash(s.P, s.P+Vector3.up*r*2.6f, w*1.8f, .34f, a, b);
            Emit(Puff.Spark, s.P, Vector3.up, .55f, 10+(int)(r*3), 5+r*1.8f, .06f+.008f*r, 1.5f, b, r*.2f);
            Emit(Puff.Smoke, s.P, Vector3.up, .5f, 3, 1+r*.4f, r*.55f, 1.2f, new Color(.62f, .56f, .47f, .45f), r*.2f);
            if (!s.Floor) return;
            Scorch(s.G, s.N, r*1.5f, b);
            Emit(Puff.Dust, s.G, s.N, .75f, 5+(int)r, 3+r, r*.45f, 1.1f, dust, r*.3f);
        }

        static void Inward(in Site s)
        {
            float r = s.R;
            Color a = Violet*s.K, b = Kit.Hex("#3A1C9C", 1.6f)*s.K;
            Vector3 eye = Cam.View ? Cam.View.transform.forward : Vector3.forward;
            Vector3 axis = (Vector3.up-Kit.Flat(eye)*.35f).normalized, side = Vector3.Cross(axis, Vector3.right).normalized;
            Lens(s.P, r*1.3f, .62f, .9f);
            Hoop(s.P, axis, r*2, r*.15f, .32f, a*.7f, b, .07f);
            Hoop(s.P, axis, r*1.6f, r*.12f, .30f, a*.5f, b, .09f, .16f);
            int n = 9+Mathf.Min(7, (int)r);
            for (int k = 0; k < n; k++)
            {
                // Two points on a spiral, so that the lines look wound and not like the spokes of a wheel.
                Vector3 from = Quaternion.AngleAxis(k*360f/n+Kit.R(-12, 12), axis)*side, to = Quaternion.AngleAxis(75, axis)*from;
                Dash(s.P+from*r*Kit.R(1.5f, 2.3f)+axis*Kit.R(-.12f, .12f)*r, s.P+to*r*.22f, .04f+.016f*r, Kit.R(.20f, .30f), a, b, Kit.R(0, .30f));
            }
            Emit(Puff.Smoke, s.P+Vector3.up*r*.25f, Vector3.down, .22f, 5+(int)r, 1.6f+r*.5f, r*.5f, 1.4f, new Color(.10f, .07f, .16f, .75f), r*.35f);
            if (!s.Floor) return;
            Scorch(s.G, s.N, r*1.4f, b*.35f, 9);
            Emit(Puff.Chip, s.G, s.N, .2f, 5+(int)(r*1.5f), 3+r*.6f, .08f+.02f*r, 1.5f, Color.white, r*.8f);
        }

        static void Threads(in Site s)
        {
            float r = s.R, w = .22f+.07f*r;
            Color a = Kit.Hex("#E6F6FF", 2.4f)*s.K, b = Kit.Hex("#3F8CFF", 2)*s.K;
            Vector3 foot = s.G+s.N*.05f, top = s.P+Vector3.up*r*2.1f+Kit.Flat(Random.onUnitSphere).normalized*r*.7f;
            Thread(top, foot, w*1.5f, .20f, a, b, 0);
            Flare(foot, r*.6f, .12f, a, b);
            Light(foot+s.N*.8f, b, 26*r, r*6, .30f);
            int n = 4+Mathf.Min(2, (int)(r*.4f));
            float turn = Kit.R(0, 360);
            Vector3 side = Vector3.ProjectOnPlane(Vector3.forward, s.N).normalized;
            for (int k = 0; k < n; k++)
            {
                // One after the other: lightning looks for its way, it does not burst.
                Vector3 end = foot+Quaternion.AngleAxis(turn+k*360f/n+Kit.R(-20, 20), s.N)*side*r*Kit.R(1, 1.6f)+s.N*(s.Floor ? .05f : Kit.R(-.6f, .6f)*r);
                Thread(foot, end, w, .15f, a, b, .06f+k*.055f);
                Emit(Puff.Spark, end, s.N, .6f, 3, 6, .05f, .4f, b);
            }
            Emit(Puff.Spark, foot, s.N, .6f, 8+(int)(r*2), 8+r, .05f+.008f*r, .5f, a);
            if (!s.Floor) return;
            Scorch(s.G, s.N, r*1.6f, b, 9);
            Emit(Puff.Smoke, s.G, s.N, .3f, 3, 1.2f, r*.35f, 1.3f, new Color(.55f, .57f, .60f, .5f), r*.2f);
        }

        static void Needles(in Site s)
        {
            float r = s.R;
            Color ice = Kit.Hex("#DDF4FF", 1.3f);
            Light(s.P+Vector3.up*.5f, Kit.Hex("#8FD4FF", 1), 9*r, r*5, .30f);
            int n = Mathf.Min(9+(int)(r*2.4f), Profiles.Now.Surfaces/5);
            if (s.Floor)
            {
                Crystals(s.G, s.N, r, n, 1.25f);
                Frost(s.G, s.N, r*2, 6);
                for (int k = 0; k < 8; k++)
                {
                    Vector3 d = Quaternion.AngleAxis(k*45+Kit.R(-12, 12), s.N)*Vector3.ProjectOnPlane(Vector3.forward, s.N).normalized;
                    Emit(Puff.Dust, s.G+d*r*.3f, d, .04f, 1, r*1.5f, r*.45f, 1.5f, new Color(.80f, .91f, 1, .45f));
                }
            }
            else
            {
                Vector3 up = Vector3.up;
                Crystals(s.P, up, r*.7f, n/2, .6f);
                Crystals(s.P, -up, r*.7f, n/2, .6f);
            }
            Emit(Puff.Chip, s.P, s.N, .6f, 8+(int)(r*3), 4+r*1.2f, .05f+.015f*r, 1.2f, Color.white, r*.3f);
            Emit(Puff.Glow, s.P, s.N, .8f, 6, 2+r*.5f, .06f, .9f, ice*s.K, r*.4f);
        }

        static void Crown(in Site s)
        {
            float r = s.R;
            if (s.Rich) Pressure(s.P, r*2.2f, .26f, Color.black, .10f);
            int n = 9+Mathf.Min(6, (int)(r*1.2f));
            float turn = Kit.R(0, 360);
            Vector3 side = Vector3.ProjectOnPlane(Vector3.forward, s.N).normalized;
            for (int k = 0; k < n; k++)
            {
                Vector3 d = Quaternion.AngleAxis(turn+k*360f/n+Kit.R(-8, 8), s.N)*side;
                Emit(Puff.Dust, s.G+d*r*.25f, d+s.N*.65f, .05f, 2, 2+r*2.8f, r*.34f, 1.0f, dust);
            }
            Emit(Puff.Chip, s.G, s.N, .42f, 9+(int)(r*3), 6+r*1.5f, .12f+.035f*r, 2, Color.white, r*.3f);
            if (!s.Floor) return;
            Emit(Puff.Dust, s.G, s.N, .10f, 4, 2+r*3.2f, r*.36f, .9f, dust);
            Hoop(s.G+s.N*.06f, s.N, r*.2f, r*1.5f, .30f, dust*.5f, dust*.3f, .22f);
            Decal(25, s.G, s.N, r*1.5f, 14, Color.black, Color.gray*.5f, new Vector4(1, 0, 0, 0));
        }

        // ---------------------------------------------------------------- meshes
        /// <summary>Five flat sides, thickest near the foot, along z.</summary>
        static void Spike()
        {
            var v = new System.Collections.Generic.List<Vector3>();
            var t = new System.Collections.Generic.List<int>();
            const int sides = 5;
            Vector3 At(int k, float z, float w) { float a = k*Mathf.PI*2/sides; return new Vector3(Mathf.Cos(a)*w, Mathf.Sin(a)*w, z); }
            void Tri(Vector3 a, Vector3 b, Vector3 c) { t.Add(v.Count); v.Add(a); t.Add(v.Count); v.Add(b); t.Add(v.Count); v.Add(c); }
            for (int k = 0; k < sides; k++)
            {
                Vector3 a = At(k, 0, .36f), b = At(k+1, 0, .36f), c = At(k, .22f, .5f), d = At(k+1, .22f, .5f);
                Tri(a, b, d);
                Tri(a, d, c);
                Tri(c, d, Vector3.forward);
            }
            spike = new Mesh { name = "fx_spike" };
            spike.SetVertices(v);
            spike.SetTriangles(t, 0);
            Finish(spike, v.Count);
        }
        static void Box()
        {
            var v = new System.Collections.Generic.List<Vector3>();
            var u = new System.Collections.Generic.List<Vector4>();
            var t = new System.Collections.Generic.List<int>();
            foreach (var d in new[] { Vector3.up, Vector3.down, Vector3.left, Vector3.right, Vector3.forward, Vector3.back })
            {
                Vector3 a = Mathf.Abs(d.y) > .5f ? Vector3.right : Vector3.up, b = Vector3.Cross(d, a);
                int o = v.Count;
                v.Add((d-a-b)*.5f);
                v.Add((d+a-b)*.5f);
                v.Add((d+a+b)*.5f);
                v.Add((d-a+b)*.5f);
                u.Add(new Vector4(0, 0));
                u.Add(new Vector4(0, 1));
                u.Add(new Vector4(1, 1));
                u.Add(new Vector4(1, 0));
                t.AddRange(new[] { o, o+1, o+2, o, o+2, o+3 });
            }
            box = new Mesh { name = "fx_box" };
            box.SetVertices(v);
            box.SetUVs(0, u);
            box.SetTriangles(t, 0);
            Finish(box, v.Count);
        }
        static void Finish(Mesh m, int n)
        {
            var white = new Color[n];
            for (int i = 0; i < n; i++) white[i] = Color.white;
            m.colors = white;
            m.RecalculateNormals();
            m.RecalculateBounds();
        }

        // ---------------------------------------------------------------- the first version
        static void Style(Boom s, out Color a, out Color b)
        {
            switch (s)
            {
                case Boom.Plasma: a = Teal; b = Kit.Hex("#1A9C9A", 1.6f); break;
                case Boom.Pixel: a = Cyan; b = Magenta; break;
                case Boom.Gold: a = Kit.Hex("#FFE9B0", 3); b = Amber; break;
                case Boom.Void: a = Violet; b = Kit.Hex("#3A1C9C", 1.6f); break;
                default: a = Kit.Hex("#FFD08A", 3); b = Kit.Hex("#FF6A1E", 2.2f); break;
            }
        }
        /// <summary>The first version, kept for the showroom and as the measure of the check: flash, fire or plasma, smoke, sparks, chips, ground ring, air distortion, scorch mark, light, shake, sound.</summary>
        public static void Classic(Vector3 pos, float radius, Boom style = Boom.Fire, bool sound = true)
        {
            if (!me) return;
            Style(style, out var a, out var b);
            float r = radius;
            bool rich = Profiles.Now.Tier > 0;
            // 1 flash and light
            Flare(pos, r*2.6f, .14f, a*1.5f, b);
            Light(pos+Vector3.up*.6f, b, 26*r, r*7, .42f);
            Shell(pos, r*.25f, r*1.05f, .30f, a, b);
            // 2 pressure
            if (rich) Pressure(pos, r*2.3f, .38f, b*.35f, .10f);
            else Warp(pos, r*3.2f, .42f, .06f);
            // 3 body
            if (style == Boom.Fire || style == Boom.Gold)
            {
                Emit(Puff.Fire, pos, Vector3.up, .85f, 8+(int)(r*2), 1.2f+r*.7f, r*.85f, .45f, Color.white, r*.3f);
                Emit(Puff.Fire, pos+Vector3.up*r*.25f, Vector3.up, .6f, 5+(int)r, 2+r*.8f, r*.55f, .75f, Color.white, r*.35f);
            }
            if (style == Boom.Pixel) Emit(Puff.Pixel, pos, Vector3.up, .85f, 26+(int)(r*8), 5+r*2.2f, .2f+.045f*r, 1.1f, Color.white, r*.25f);
            if (style == Boom.Plasma || style == Boom.Void) Plasma(pos, r*1.1f, .5f, a, b);
            if (style == Boom.Plasma && rich) for (int i = 0; i < 3; i++) Lightning(pos, pos+(Random.onUnitSphere+Vector3.up*.4f).normalized*r*1.5f, .16f+r*.03f, a, b, .16f+.05f*i, 0);
            if (style == Boom.Void) Lens(pos, r*2.2f, .55f, .8f);
            // 4 smoke that stays after the light has gone
            if (style != Boom.Pixel)
            {
                Color smoke = style == Boom.Fire || style == Boom.Gold ? new Color(.40f, .37f, .35f) : Color.Lerp(b/b.maxColorComponent, Color.gray, .55f);
                Emit(Puff.Smoke, pos+Vector3.up*r*.2f, Vector3.up, .6f, 6+(int)(r*1.6f), 1+r*.5f, r*.95f, 1.9f, smoke, r*.4f);
                if (rich && r > 2.5f) Emit(Puff.Smoke, pos+Vector3.up*r*.5f, Vector3.up, .15f, 4+(int)r, 2.4f+r*.35f, r*.8f, 3.2f, smoke*.8f, r*.25f);
            }
            // 5 sparks in two speeds: a fast ring of streaks and slow embers
            Emit(Puff.Spark, pos, Vector3.up, .85f, 16+(int)(r*5), 11+r*3.4f, .08f+.011f*r, .55f, a);
            Emit(Puff.Spark, pos, Vector3.up, .7f, 8+(int)(r*2), 4+r*1.5f, .07f+.008f*r, 1.5f, b, r*.2f);
            Emit(Puff.Glow, pos, Vector3.up, .9f, 6, 2+r, .5f+r*.16f, .5f, b, r*.3f);
            // 6 what the ground answers
            if (Kit.Ground(pos, out var h, .5f, r))
            {
                Ring(h.point, h.normal, r*.2f, r*2.1f, .5f, a, b, .22f);
                Scorch(h.point, h.normal, r*2.2f, b);
                Emit(Puff.Dust, h.point, h.normal, .75f, 8+(int)(r*2), 4+r*1.6f, r*.6f, 1.4f, new Color(.78f, .72f, .62f, .55f), r*.4f);
                Emit(Puff.Chip, h.point, h.normal, .5f, 6+(int)(r*2), 5+r*1.4f, .10f+.025f*r, 1.8f, Color.white);
            }
            Cam.Quake(pos, .25f+.14f*r, 14+r*7);
            if (sound) Sfx.Play(r > 4.5f ? "boom_big" : "boom_small", pos, 1, 1, 10+r*3);
        }
    }
}
