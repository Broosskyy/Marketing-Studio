#if !NEXUS_SIM
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace Nexus
{
    /// <summary>
    /// A small stage high above the world with a camera of its own: the page of forms shows one being on it, alive and turning. It exists only while the page is open,
    /// draws one picture of 900 pixels each frame while the game stands still, and is gone without a trace afterwards.
    /// </summary>
    public sealed class BeingStage : MonoBehaviour
    {
        static BeingStage I; public static RenderTexture Picture => I ? I.view.targetTexture : null;
        Camera view; Transform stand; Guise shown; string id; bool dark; float turn = 200; static Material shade;
        static readonly Vector3 Place = new Vector3(0, 6000, 0);

        /// <summary>Shows a being, or its silhouette while it is not found.</summary>
        public static void Show(string id, bool dark)
        {
            if (!I) { var g = new GameObject("being stage"); g.transform.position = Place; I = g.AddComponent<BeingStage>(); I.Make(); }
            if (I.id == id && I.dark == dark) return; I.id = id; I.dark = dark; I.shown?.Drop(); I.shown = Guise.For(Game.Hero, id, I.stand); if (I.shown == null) return; I.shown.On = true; I.shown.K = 1;
            for (int i = 0; i < 60; i++) I.shown.Show(.033f); if (dark) foreach (var r in I.shown.Space.GetComponentsInChildren<Renderer>(true)) { var m = new Material[r.sharedMaterials.Length]; for (int i = 0; i < m.Length; i++) m[i] = Shade; r.sharedMaterials = m; }
        }
        public static void Close() { if (I) Destroy(I.gameObject); I = null; }
        static Material Shade { get { if (!shade) { shade = new Material(Kit.Sh("Surface")); shade.SetColor(Kit.ColorId, new Color(.02f, .024f, .032f)); shade.SetVector(Kit.SurfaceId, new Vector4(.45f, 0, 0, 0)); } return shade; } }

        void Make()
        {
            stand = new GameObject("stand").transform; stand.SetParent(transform, false); view = new GameObject("eye").AddComponent<Camera>(); view.transform.SetParent(transform, false); view.targetTexture = new RenderTexture(900, 900, 24, RenderTextureFormat.ARGB32) { antiAliasing = 4, name = "being" };
            view.fieldOfView = 26; view.nearClipPlane = .2f; view.farClipPlane = 24; view.clearFlags = CameraClearFlags.SolidColor; view.backgroundColor = new Color(.055f, .07f, .095f); view.transform.localPosition = new Vector3(0, 1.75f, 6.1f); view.transform.LookAt(Place+Vector3.up*.98f); var d = view.GetUniversalAdditionalCameraData(); d.renderPostProcessing = false; d.renderShadows = false;
            void Lamp(Vector3 at, Color c, float power) { var l = new GameObject("lamp").AddComponent<Light>(); l.transform.SetParent(transform, false); l.transform.localPosition = at; l.type = LightType.Point; l.range = 12; l.intensity = power; l.color = c; }
            Lamp(new Vector3(2.4f, 3.4f, 3), new Color(1, .93f, .82f), 16); Lamp(new Vector3(-3, 2.2f, -2.4f), new Color(.55f, .75f, 1), 18); Lamp(new Vector3(2.6f, 1, -2.8f), new Color(1, .62f, .35f), 9);
        }
        void Update() { float dt = Mathf.Min(Time.unscaledDeltaTime, .04f); turn += dt*24; stand.localRotation = Quaternion.Euler(0, turn, 0); shown?.Show(dt); }
        void OnDestroy() { shown?.Drop(); if (view && view.targetTexture) { var t = view.targetTexture; view.targetTexture = null; t.Release(); Destroy(t); } if (I == this) I = null; }
    }
}
#else
namespace Nexus { public static class BeingStage { public static UnityEngine.Texture Picture => null; public static void Show(string id, bool dark) { } public static void Close() { } } }
#endif
