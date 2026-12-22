using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Nexus
{
    /// <summary>Builds a person from a PersonLook: switches the nodes of the body model, tints skin, hair, eyes and cloth, sets the face sliders.</summary>
    public static class Persona
    {
        static Color Rgb(int v) => new Color((v >> 16 & 255)/255f, (v >> 8 & 255)/255f, (v & 255)/255f);

        public static NxModel Spawn(PersonLook look, Transform parent)
        {
            look = look.Copy().Clean(); var m = Kit.Spawn("heroes/"+look.body, parent); Apply(m, look); return m;
        }

        /// <summary>May be called again on the same model while the editor is open. The body must stay the same.</summary>
        public static void Apply(NxModel m, PersonLook look)
        {
            string hair = "hair_"+look.hair, wear = "wear_"+look.wear+"_";
            foreach (var n in m.nodes) { if (!n) continue; bool h = n.name.StartsWith("hair_"), w = n.name.StartsWith("wear_"); if (h || w) n.gameObject.SetActive(h ? n.name == hair || n.name == hair+"_lod1" : n.name.StartsWith(wear)); }
            m.Paint(); m.Own(); m.transform.localScale = Vector3.one*look.height; Color skin = Rgb(PersonLook.Skins[look.skin]), hc = Rgb(PersonLook.Hairs[look.hairColour]), eye = Rgb(PersonLook.Eyes[look.eyes]);
            foreach (var mat in m.Mine)
            {
                if (!mat) continue; string n = mat.name;
                if (mat.HasProperty("_ScatterColor")) mat.SetColor(Kit.ColorId, skin);
                else if (mat.HasProperty("_RootColor")) CharacterMats.HairColour(mat, hc*.72f, Color.Lerp(hc, Color.white, .12f));
                else if (mat.HasProperty("_IrisColor")) { mat.SetColor("_IrisColor", eye); mat.SetColor("_IrisEdgeColor", eye*.35f); }
                else if (n.Contains(look.wear+"_") && mat.HasProperty("_ColorA"))
                {
                    if (look.colourA >= 0 && Main(n)) mat.SetColor("_ColorA", Rgb(PersonLook.Cloths[look.colourA])); if (look.colourB >= 0 && Main(n)) mat.SetColor("_ColorB", Rgb(PersonLook.Cloths[look.colourB])); if (look.colourC >= 0 && n.Contains("trousers")) mat.SetColor("_ColorA", Rgb(PersonLook.Cloths[look.colourC]));
                }
            }
            Sliders(m, look);
        }
        /// <summary>Other cloth colours for a repeated passer-by, always the same for the same number.</summary>
        public static void Recolour(NxModel m, int seed)
        {
            var r = new System.Random(seed*7919); m.Own(); var a = Rgb(PersonLook.Cloths[r.Next(PersonLook.Cloths.Length)]); var b = Rgb(PersonLook.Cloths[r.Next(PersonLook.Cloths.Length)]);
            foreach (var mat in m.Mine) if (mat && mat.HasProperty("_ColorA") && Main(mat.name)) { mat.SetColor("_ColorA", a); mat.SetColor("_ColorB", b); }
        }
        static bool Main(string n) => n.Contains("_top") || n.Contains("_coat") || n.Contains("_skirt") || n.Contains("_jacket");

        public static void Sliders(NxModel m, PersonLook look)
        {
            foreach (var p in m.parts)
            {
                var s = p.renderer as SkinnedMeshRenderer; if (!s || !s.sharedMesh || s.sharedMesh.blendShapeCount == 0) continue;
                foreach (var (id, _) in PersonLook.Sliders) { float v = look.Slider(id); int a = s.sharedMesh.GetBlendShapeIndex("s_"+id+"_up"), b = s.sharedMesh.GetBlendShapeIndex("s_"+id+"_down"); if (a >= 0) s.SetBlendShapeWeight(a, Mathf.Max(0, v)*100); if (b >= 0) s.SetBlendShapeWeight(b, Mathf.Max(0, -v)*100); }
            }
        }
    }
}
