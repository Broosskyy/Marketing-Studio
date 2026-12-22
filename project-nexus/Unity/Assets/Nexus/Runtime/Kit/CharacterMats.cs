using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Builds the character materials from materials.json. Used by Kit.Make for "shader": "skin" | "hair" | "eye" | "cloth".
    ///
    /// Fields for all four (every field may be left out):
    ///   color        tint, sRGB 0..1, multiplied with the texture
    ///   tex          texture family below Resources/Textures: loads tex_A (albedo, alpha), tex_N, tex_M
    ///   texNormal    full texture name, replaces tex_N
    ///   texMask      full texture name, replaces tex_M: R metallic, G occlusion, B detail (see below), A smoothness
    ///   texDetail    full name of a tiled normal texture: skin pores, cloth weave (default skin_N, weave_N)
    ///   texRegion    skin: R blush, G wetness, B dirt.  cloth: areas for colour A (R), B (G), C (B)
    ///   metallic, smoothness (use 1 to take the mask as painted), bump, tile (1 for unwrapped meshes)
    ///   cutoff       hair and cloth holes, 0..1; twoSided  true draws both sides (hair always does)
    ///   colorA/B/C   sRGB. skin: scatter, blush, dirt. hair: root, tip, second highlight. eye: iris, iris ring, white. cloth: the three areas
    ///   emission     cloth glow, eye glow (inside the iris), scaled by "glow"
    ///   param        4 numbers. skin: scatter 1, light through thin parts 1, pore strength .45, pore tiles per uv 4
    ///                hair: highlight shift .08, highlight 1, glow from behind .6, gradient source (0 mask blue, 1 uv y, 2 none)
    ///                eye: iris radius in uv .16, depth .35, pupil 0..1 .34, dark ring .16
    ///                cloth: fuzz .35, fuzz roughness .45, weave strength .6, weave tiles per uv 12
    ///   extra        4 numbers. skin: amount of blush, wetness, dirt, share of the sharp highlight .18
    ///                hair: strand direction in uv x 0, y 1, noise .6, variation .25
    ///                eye: iris centre uv x .5, y .5, veins .35, 1 if the texture already shows the iris
    /// Mask blue: skin 1 = thick, 0 = thin (ears, nostrils); hair 0 = root, 1 = tip; cloth 1 = full fuzz.
    /// </summary>
    public static class CharacterMats
    {
        static readonly int Bump = Shader.PropertyToID("_BumpMap"), Mask = Shader.PropertyToID("_MaskMap"), Base = Shader.PropertyToID("_BaseMap");
        static readonly int DetailMap = Shader.PropertyToID("_DetailMap"), RegionMap = Shader.PropertyToID("_RegionMap"), TintMap = Shader.PropertyToID("_TintMap");
        static readonly int Params = Shader.PropertyToID("_Params"), Dissolve = Shader.PropertyToID("_Dissolve"), Cutoff = Shader.PropertyToID("_Cutoff"), CullId = Shader.PropertyToID("_Cull");
        static readonly int ColorAId = Shader.PropertyToID("_ColorA"), ColorBId = Shader.PropertyToID("_ColorB"), ColorCId = Shader.PropertyToID("_ColorC");
        static readonly int Region = Shader.PropertyToID("_Region"), PupilParams = Params;

        public static bool Is(string shader) => shader == "skin" || shader == "hair" || shader == "eye" || shader == "cloth";

        public static Material Make(Kit.MatDef d)
        {
            string shader = d.shader == "skin" ? "Skin" : d.shader == "hair" ? "Hair" : d.shader == "eye" ? "Eye" : "Cloth";
            var m = new Material(Kit.Sh(shader)) { name = d.name, enableInstancing = true };
            m.SetColor(Kit.ColorId, Kit.C(d.color));
            bool bump = Map(m, Bump, d.texNormal, d.tex, "_N"), painted = !string.IsNullOrEmpty(d.texMask), tiled = Map(m, Mask, d.texMask, d.tex, "_M") && !painted;
            Map(m, Base, null, d.tex, "_A");
            // The tiled texture families store smoothness around .5 as "as given", painted masks store it directly.
            m.SetVector(Kit.SurfaceId, new Vector4(d.metallic, d.smoothness*(tiled ? 2 : 1), bump ? d.bump : 0, 1/Mathf.Max(.01f, d.tile)));
            m.SetVector(Kit.StateId, new Vector4(1, 0, 0, 0));
            if (d.cutoff > 0) m.SetFloat(Cutoff, d.cutoff);
            if (d.twoSided) m.SetFloat(CullId, 0);
            float perUv = d.tile < .99f ? 1/Mathf.Max(.01f, d.tile) : 0;
            switch (shader)
            {
                case "Skin": Skin(m, d, tiled, perUv); break;
                case "Hair": Hair(m, d, painted); break;
                case "Eye": Eye(m, d); break;
                default: Cloth(m, d, perUv); break;
            }
            return m;
        }

        static void Skin(Material m, Kit.MatDef d, bool tiled, float perUv)
        {
            Colour(m, "_ScatterColor", d.colorA);
            Colour(m, "_BlushColor", d.colorB);
            Colour(m, "_DirtColor", d.colorC);
            Map(m, DetailMap, string.IsNullOrEmpty(d.texDetail) ? "skin_N" : d.texDetail, null, null);
            Map(m, RegionMap, d.texRegion, null, null);
            // Blue of a tiled family is height, not thinness, so nothing shines through there.
            m.SetVector(Params, Four(d.param, new Vector4(1, tiled ? 0 : 1, .45f, perUv > 0 ? perUv*3 : 4)));
            m.SetVector(Region, Four(d.extra, new Vector4(0, 0, 0, .18f)));
        }

        static void Hair(Material m, Kit.MatDef d, bool painted)
        {
            Colour(m, "_RootColor", Has(d.colorA) ? d.colorA : White);
            Colour(m, "_TipColor", Has(d.colorB) ? d.colorB : Has(d.colorA) ? d.colorA : White);
            Colour(m, "_GlintColor", d.colorC);
            m.SetVector(Params, Four(d.param, new Vector4(.08f, 1, .6f, painted ? 0 : 2)));
            m.SetVector("_Strand", Four(d.extra, new Vector4(0, 1, .6f, .25f)));
            m.renderQueue = -1;
        }

        static void Eye(Material m, Kit.MatDef d)
        {
            Colour(m, "_IrisColor", d.colorA);
            Colour(m, "_IrisEdgeColor", d.colorB);
            Colour(m, "_ScleraColor", Has(d.colorC) ? d.colorC : string.IsNullOrEmpty(d.tex) ? null : White);
            if (Has(d.emission)) m.SetColor("_GlowColor", Kit.C(d.emission).linear*Mathf.Max(0, d.glow));
            m.SetVector(Params, Four(d.param, new Vector4(.16f, .35f, .34f, .16f)));
            m.SetVector("_Center", Four(d.extra, new Vector4(.5f, .5f, .35f, 0)));
        }

        static void Cloth(Material m, Kit.MatDef d, float perUv)
        {
            Colour(m, "_ColorA", d.colorA);
            Colour(m, "_ColorB", d.colorB);
            Colour(m, "_ColorC", d.colorC);
            Map(m, DetailMap, string.IsNullOrEmpty(d.texDetail) ? "weave_N" : d.texDetail, null, null);
            // Without an area texture colour A tints the whole material.
            if (!Map(m, TintMap, d.texRegion, null, null) && Has(d.colorA)) m.SetTexture(TintMap, Texture2D.redTexture);
            if (Has(d.emission)) m.SetColor(Kit.EmissionId, Kit.C(d.emission).linear*Mathf.Max(0, d.glow));
            m.SetVector(Params, Four(d.param, new Vector4(.35f, .45f, .6f, perUv > 0 ? 8 : 12)));
        }

        // ---- live changes, on materials from NxModel.Own() or a private copy

        /// <summary>Blush, wetness and dirt of a skin material, 0..1 each.</summary>
        public static void SkinState(Material m, float blush, float wet, float dirt)
        {
            if (!m || !m.HasProperty(Region)) return;
            var v = m.GetVector(Region);
            m.SetVector(Region, new Vector4(blush, wet, dirt, v.w));
        }

        /// <summary>Pupil size 0..1: small in bright light, wide in the dark or in fear.</summary>
        public static void Pupil(Material m, float size)
        {
            if (!m || !m.HasProperty("_IrisColor")) return;
            var v = m.GetVector(PupilParams);
            v.z = Mathf.Clamp(size, .12f, .7f);
            m.SetVector(PupilParams, v);
        }

        /// <summary>The three customisable colours of a cloth material.</summary>
        public static void Tint(Material m, Color a, Color b, Color c)
        {
            if (!m || !m.HasProperty(TintMap)) return;
            m.SetColor(ColorAId, a);
            m.SetColor(ColorBId, b);
            m.SetColor(ColorCId, c);
        }

        /// <summary>Hair colour from root to tip.</summary>
        public static void HairColour(Material m, Color root, Color tip)
        {
            if (!m || !m.HasProperty("_RootColor")) return;
            m.SetColor("_RootColor", root);
            m.SetColor("_TipColor", tip);
        }

        /// <summary>0 = solid, 1 = gone. Works on all character materials.</summary>
        public static void Fade(Material m, float amount)
        {
            if (m && m.HasProperty(Dissolve)) m.SetFloat(Dissolve, amount);
        }

        // ---- helpers
        static readonly float[] White = { 1, 1, 1 };
        static bool Has(float[] a) => a != null && a.Length >= 3;
        static void Colour(Material m, string property, float[] c)
        {
            if (Has(c)) m.SetColor(property, Kit.C(c));
        }
        static Vector4 Four(float[] v, Vector4 fallback)
        {
            if (v == null) return fallback;
            for (int i = 0; i < v.Length && i < 4; i++) fallback[i] = v[i];
            return fallback;
        }
        /// <summary>Sets a texture by full name, or by family and suffix. Reports a missing full name or albedo.</summary>
        static bool Map(Material m, int property, string name, string family, string suffix)
        {
            bool named = !string.IsNullOrEmpty(name);
            if (!named && string.IsNullOrEmpty(family)) return false;
            string file = named ? name : family+suffix;
            var t = Kit.Tex(file);
            if (t) m.SetTexture(property, t);
            else if (named || suffix == "_A") Kit.Lack("texture "+file);
            return t;
        }
    }
}
