using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Small effects of blows and families. None of them is an explosion: a handful of particles that leave in the direction of the force, a light no
    /// larger than a hand at the point of contact, and a form that belongs to the family. Called by Impact, and by powers that only need an accent.
    /// </summary>
    public sealed partial class Fx
    {
        struct Tint { public Color Core, Rim; }
        static readonly Dictionary<Family, Tint> tints = new Dictionary<Family, Tint>();
        static Tint Of(Family f)
        {
            if (tints.TryGetValue(f, out var t)) return t;
            var d = Families.Of(f);
            return tints[f] = new Tint { Core = Kit.Hex(d.Core, d.Shine), Rim = Kit.Hex(d.Rim, d.Shine*.8f) };
        }
        static readonly Color dust = new Color(.8f, .75f, .67f, .5f);
        static Color warm_, steel_, shield_, shieldRim_;
        static Color Warm => warm_.a > 0 ? warm_ : warm_ = Kit.Hex("#FFD9A0", 1.8f);
        static Color Steel => steel_.a > 0 ? steel_ : steel_ = Kit.Hex("#DCE8F0", 1.3f);
        static Color ShieldCore => shield_.a > 0 ? shield_ : shield_ = Kit.Hex("#A8FFF0", 1.8f);
        static Color ShieldRim => shieldRim_.a > 0 ? shieldRim_ : shieldRim_ = Kit.Hex("#2AB8C8", 1.4f);

        static readonly Color PixelDark = new Color(.20f, .11f, .42f), PixelLit = new Color(.35f, .95f, 1);

        /// <summary>Contact light: small, short, never wider than a hand times the strength.</summary>
        static void Touch(Vector3 p, float size, float glow, Color c)
        {
            if (glow <= .02f) return;
            Flare(p, .30f+.28f*size, .06f+.02f*size, c*(glow*1.4f), c*(glow*.6f));
        }

        /// <summary>A blow that got through to the body. Dir is the way the force travels, the spray leaves on the far side of it.</summary>
        public static void Strike(Vector3 p, Vector3 n, Vector3 dir, int surface, int skin, Element kind, float size, float glow, bool strong)
        {
            if (!me) return;
            if (skin != 0) { Skinned(p, n, surface, skin, strong); return; }
            Vector3 away = (dir*.75f+n*.45f).normalized;
            float s = Mathf.Sqrt(Mathf.Max(.2f, size));
            Color c = strong ? Amber : surface == 1 ? Of(Family.Cyber).Core : Warm;
            // An element answers with its own form, so the material holds back there.
            bool formed = kind != Element.Kinetic && kind != Element.Impact && kind != Element.Blade;
            if (formed) size *= .6f;
            if (surface == 1)
            {
                Emit(Puff.Pixel, p, away, .38f, Mathf.CeilToInt(4*size), 5.5f*s, .11f*s, .6f, PixelDark);
                Emit(Puff.Pixel, p, away, .45f, Mathf.CeilToInt(2*size), 6.5f*s, .07f*s, .5f, PixelLit);
            }
            else if (surface == 2)
            {
                Emit(Puff.Spark, p, n, .42f, Mathf.CeilToInt(6*size), 9*s, .045f, .32f, c);
                if (size > 1.2f) Emit(Puff.Chip, p, away, .35f, 3, 6, .05f, .9f, Color.white);
            }
            else
            {
                Emit(Puff.Dust, p, away, .35f, Mathf.CeilToInt(1.6f*size), 1.8f*s, .28f*s, .55f, dust);
                Emit(Puff.Chip, p, away, .4f, Mathf.CeilToInt(2*size), 4.5f*s, .03f, .7f, Color.white);
            }
            Touch(p+n*.05f, size, glow, c);
            if (kind == Element.Kinetic || kind == Element.Impact && size < 1.4f) return;
            Accent(Families.Of(kind).Family, p+n*.12f, n, dir, formed ? size*1.7f : size*.6f);
        }

        /// <summary>The older impact looks that can be bought and equipped. Unchanged.</summary>
        static void Skinned(Vector3 pos, Vector3 normal, int surface, int skin, bool crit)
        {
            Color c = crit ? Amber*1.5f : surface == 1 ? Cyan : Kit.Hex("#FFD9A0", 2);
            if (skin == 1)
            {
                Ring(pos, normal, .05f, crit ? 1.3f : .75f, .3f, Kit.Hex("#FFB7D0", 2.4f), Coral, .3f);
                Emit(Puff.Glow, pos, normal, .7f, 5, 2.2f, .28f, .45f, Kit.Hex("#FF9FC0", 2));
            }
            if (surface == 1 || skin == 2) Emit(Puff.Pixel, pos, normal, .55f, crit ? 12 : 6, 5, .14f, .6f, Color.white);
            else
            {
                Emit(Puff.Spark, pos, normal, .45f, crit ? 14 : 7, 9, .05f, .35f, c);
                if (surface == 0)
                {
                    Emit(Puff.Dust, pos, normal, .4f, 2, 1.4f, .4f, .7f, dust);
                    Emit(Puff.Chip, pos, normal, .4f, 2, 4, .045f, .9f, Color.white);
                }
            }
            Flare(pos+normal*.05f, crit ? 1.1f : .55f, .07f, c, c*.5f);
        }

        /// <summary>Nothing happened to the body: two sparks slide off, a thin grey ring.</summary>
        public static void Deflect(Vector3 p, Vector3 n, float size)
        {
            Ring(p, n, .04f, .32f*size+.1f, .16f, Steel*.6f, Steel*.3f, .18f);
            Emit(Puff.Spark, p, n, .7f, 2, 7, .03f, .2f, Steel);
        }
        /// <summary>A shield took it: its cells light up around the point.</summary>
        public static void Cells(Vector3 p, Vector3 n, float size)
        {
            if (!me) return;
            var i = Put(quad, 27, p+n*.06f, 1.1f*size, 1.5f*size, .30f, ShieldCore, ShieldRim, new Vector4(0, 0, 0, 0));
            i.T.rotation = Quaternion.LookRotation(-n, Mathf.Abs(n.y) > .9f ? Vector3.forward : Vector3.up);
        }
        /// <summary>Plates took most of it: sparks along the surface, a flake, no light on the body.</summary>
        public static void Clank(Vector3 p, Vector3 n, Vector3 dir, float size)
        {
            Vector3 along = Vector3.ProjectOnPlane(dir, n);
            Emit(Puff.Spark, p, (along.sqrMagnitude > .05f ? along.normalized : n)+n*.35f, .25f, Mathf.CeilToInt(7*size), 11, .04f, .28f, Steel);
            Emit(Puff.Chip, p, n, .4f, 1, 4, .04f, .8f, Color.white);
        }
        /// <summary>
        /// A guard holds: two brackets left and right of the body, because the camera stands behind it and would not see a mark on the blade. An area that
        /// the guard only halves leaves them open and red.
        /// </summary>
        public static void Guard(Vector3 p, Vector3 front, float size, bool half)
        {
            if (!me) return;
            var i = Put(quad, 28, p, 1.7f*size, 2.1f*size, .2f, half ? Coral : Amber, half ? Coral*.5f : White*.7f, new Vector4(half ? 1 : 0, 0, 0, 0));
            i.Face = true;
        }
        /// <summary>A guard or shield breaks: pieces fall, and that is the whole effect.</summary>
        public static void Shards(Vector3 p, Vector3 n, float size)
        {
            Emit(Puff.Chip, p, n+Vector3.up*.4f, .6f, Mathf.CeilToInt(16*size), 6, .07f, 1.3f, Color.white, .35f*size);
            Emit(Puff.Glow, p, n, .7f, 7, 3.5f, .07f, .6f, ShieldCore, .3f*size);
            Cells(p, n, 1.8f*size);
        }
        /// <summary>The brackets of a guard that held until now fly apart, red. It is their opposite: what stood left and right is torn away.</summary>
        public static void Split(Vector3 p, float size)
        {
            if (!me || !Cam.View) return;
            var i = Put(quad, 28, p, 1.7f*size, 3.4f*size, .30f, Coral, Coral*.5f, new Vector4(1, 0, 0, 0));
            i.Face = true;
            Vector3 side = Cam.View.transform.right;
            for (int s = -1; s <= 1; s += 2) Emit(Puff.Spark, p+side*s*.6f*size, side*s+Vector3.up*.2f, .30f, 7, 8, .05f, .45f, Coral);
        }
        /// <summary>
        /// The energy shield of a body is used up: its cells light up on both sides and run down. No glass and no burst, those belong to a guard that
        /// was broken by a blow.
        /// </summary>
        public static void Shed(Vector3 c)
        {
            if (!me || !Cam.View) return;
            Vector3 eye = (Cam.Position-c).normalized, side = Vector3.Cross(Vector3.up, eye).normalized;
            for (int i = -1; i <= 1; i += 2)
            {
                Cells(c+side*i*.62f+Vector3.up*.25f, eye, .95f);
                Cells(c+side*i*.5f-Vector3.up*.45f, eye, .7f);
                Emit(Puff.Glow, c+side*i*.45f+Vector3.up*.4f, Vector3.down, .35f, 6, 3.2f, .06f, .55f, ShieldCore, .3f);
            }
        }
        /// <summary>Steel on steel at the right moment: a crossed star and a fan of sparks to both sides.</summary>
        public static void Parry(Vector3 p, Vector3 front)
        {
            if (!me) return;
            Vector3 side = Vector3.Cross(Vector3.up, front).normalized;
            var i = Put(quad, 24, p, 1.5f, 1.9f, .14f, White, Amber, new Vector4(4, 1, .16f, 0));
            i.Face = true;
            Emit(Puff.Spark, p, side+Vector3.up*.35f, .22f, 9, 12, .05f, .4f, Amber);
            Emit(Puff.Spark, p, -side+Vector3.up*.35f, .22f, 9, 12, .05f, .4f, Amber);
            Ring(p, front, .1f, 1.1f, .22f, White*.8f, Amber*.5f, .14f);
            Light(p, Amber, 8, 5, .1f);
        }

        /// <summary>
        /// Signature of a family at a point, in its own movement: fire rises, frost grows edges, storm jumps, nature circles, light draws lines, shadow
        /// runs down, technology clicks into place, healing settles. Size 1 is about a metre.
        /// </summary>
        public static void Accent(Family family, Vector3 p, Vector3 n, Vector3 dir, float size)
        {
            if (!me || size < .1f) return;
            var t = Of(family);
            var d = Families.Of(family);
            float s = size, life = d.Life;
            switch (d.Motion)
            {
                case Motion.Burst:
                    Emit(Puff.Spark, p, n, .5f, 4, 8, .04f, life, t.Core);
                    break;
                case Motion.Slash:
                {
                    Vector3 across = Vector3.Cross(n, dir.sqrMagnitude > .01f ? dir : Vector3.up);
                    if (across.sqrMagnitude < .01f) across = Vector3.up;
                    across = Vector3.Slerp(across.normalized, Vector3.up, .35f);
                    Beam(p-across*.55f*s, p+across*.55f*s, .07f*s, .10f, t.Core, t.Rim);
                    break;
                }
                case Motion.Rise:
                    Emit(Puff.Fire, p, Vector3.up, .25f, Mathf.CeilToInt(3*s), 2.2f, .30f*s, life, Color.white, .15f*s);
                    Emit(Puff.Glow, p, Vector3.up, .35f, 3, 2.6f, .05f, life*1.4f, t.Core, .2f*s);
                    break;
                case Motion.Grow:
                    Emit(Puff.Chip, p, n, .55f, Mathf.CeilToInt(4*s), 2.4f, .06f*s, life*1.4f, Color.white, .1f*s);
                    for (int k = 0; k < 3; k++)
                    {
                        Vector3 v = (n+Random.onUnitSphere*.9f).normalized;
                        Beam(p, p+v*Kit.R(.35f, .6f)*s, .10f*s, life*.6f, t.Core, t.Rim);
                    }
                    break;
                case Motion.Arc:
                    for (int k = 0; k < 3; k++)
                    {
                        Vector3 v = Vector3.ProjectOnPlane(Random.onUnitSphere, n).normalized;
                        Beam(p, p+(v+n*.3f)*Kit.R(.4f, .8f)*s, .06f*s, life*Kit.R(.7f, 1.2f), t.Core, t.Rim, true);
                    }
                    break;
                case Motion.Wind:
                    for (int k = 0; k < 5; k++)
                    {
                        Vector3 v = Quaternion.AngleAxis(k*72, Vector3.up)*Vector3.forward;
                        Emit(Puff.Glow, p+v*.35f*s, Vector3.Cross(Vector3.up, v)+Vector3.up*.5f, .08f, 1, 2.4f*s, .06f, life, t.Core);
                    }
                    break;
                case Motion.Line:
                    for (int k = 0; k < 3; k++)
                    {
                        Vector3 v = Quaternion.AngleAxis(k*120+Kit.R(-14, 14), n)*Vector3.ProjectOnPlane(Vector3.up+Vector3.right*.3f, n).normalized;
                        Beam(p+v*.12f*s, p+v*.62f*s, .035f*s, life*.5f, t.Core, t.Rim);
                    }
                    break;
                case Motion.Sink:
                    Emit(Puff.Smoke, p, Vector3.down, .25f, Mathf.CeilToInt(3*s), 1.4f, .35f*s, life, new Color(.10f, .07f, .16f, .7f), .15f*s);
                    Emit(Puff.Glow, p, Vector3.down, .3f, 3, 1.6f, .05f, life, t.Core, .2f*s);
                    break;
                case Motion.Orbit:
                    Ring(p, (n+Vector3.up*.6f).normalized, .55f*s, .12f*s, life*.5f, t.Core, t.Rim, .10f);
                    Emit(Puff.Glow, p, Vector3.up, .9f, 4, 1.2f, .06f, life, t.Core, .4f*s);
                    break;
                case Motion.Click:
                    Ring(p, n, .30f*s, .34f*s, life*.5f, t.Core, t.Rim, .12f);
                    Ring(p, n, .52f*s, .48f*s, life*.8f, t.Rim, t.Rim, .06f);
                    break;
                case Motion.Glitch:
                    Emit(Puff.Pixel, p, Vector3.ProjectOnPlane(Random.onUnitSphere, Vector3.up), .1f, 4, 4*s, .10f, life, t.Core, .25f*s);
                    break;
                case Motion.Push:
                    Ring(p, dir.sqrMagnitude > .01f ? dir : n, .10f*s, .75f*s, life*.6f, t.Core*.5f, t.Rim*.3f, .16f);
                    Emit(Puff.Dust, p, dir, .4f, Mathf.CeilToInt(2*s), 3*s, .3f*s, .5f, dust);
                    break;
                case Motion.Settle:
                    Emit(Puff.Glow, p+Vector3.up*.9f*s, Vector3.down, .2f, 6, 1.0f, .07f, life, t.Core, .45f*s);
                    Ring(p, Vector3.up, .7f*s, .25f*s, life*.8f, t.Core*.6f, t.Rim*.5f, .08f);
                    break;
            }
        }
    }
}
