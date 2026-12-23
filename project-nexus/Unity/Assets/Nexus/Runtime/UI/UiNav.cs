using System.Linq;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace Nexus
{
#if NEXUS_SIM   // the bots of the simulation only click
    public static class Nav { public static bool On => false; public static bool Cancel => false; public static GameObject Now => null; public static void Set(GameObject g) { } public static void Keep(Transform root) { } public static void Forget() { } public static void Back(Transform root) { } public static void Tick(Transform root, GameObject first) { } public static void Reveal(RectTransform r) { } }
#else
    /// <summary>
    /// Menus with a pad or the arrow keys. Every screen is built again after a choice, so the place of the player has to be found again:
    /// by the name and caption of the element, otherwise by its number.
    /// </summary>
    public static class Nav
    {
        /// <summary>True from the first arrow key or stick until the mouse moves.</summary>
        public static bool On { get; private set; }
        static string name; static int number = -1;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Reset() { On = false; name = null; number = -1; }

        static bool Usable(Selectable s) => s && s.isActiveAndEnabled && s.IsInteractable() && s.navigation.mode != Navigation.Mode.None;
        static Selectable[] All(Transform root) => root.GetComponentsInChildren<Selectable>().Where(Usable).ToArray();
        static string Name(Selectable s) { var t = s.GetComponentInChildren<Text>(); return s.name+"|"+(t ? t.text : ""); }

        public static GameObject Now => EventSystem.current ? EventSystem.current.currentSelectedGameObject : null;
        public static void Set(GameObject g) { if (EventSystem.current) EventSystem.current.SetSelectedGameObject(g); }

        /// <summary>Remember the element in use before a screen is built again.</summary>
        public static void Keep(Transform root)
        {
            var g = Now;
            if (!g || !g.transform.IsChildOf(root)) return;
            var s = g.GetComponent<Selectable>();
            if (!s) return;
            name = Name(s);
            number = System.Array.IndexOf(All(root), s);
        }
        public static void Forget() { name = null; number = -1; }
        /// <summary>Select the same element again. With the mouse nothing is marked, the place is only remembered.</summary>
        public static void Back(Transform root)
        {
            if (!On || name == null) return;
            var l = All(root);
            if (l.Length == 0) return;
            string plain = name.Split('|')[0];
            var s = l.FirstOrDefault(x => Name(x) == name) ?? (plain != "img" ? l.FirstOrDefault(x => x.name == plain) : null) ?? (number >= 0 ? l[Mathf.Min(number, l.Length-1)] : null);
            if (s) Set(s.gameObject);
        }

        static bool Pushed()
        {
            var g = Gamepad.current;
            if (g != null && (g.leftStick.ReadValue().sqrMagnitude > .3f || g.dpad.up.isPressed || g.dpad.down.isPressed || g.dpad.left.isPressed || g.dpad.right.isPressed)) return true;
            var k = Keyboard.current;
            return k != null && (k.upArrowKey.isPressed || k.downArrowKey.isPressed || k.leftArrowKey.isPressed || k.rightArrowKey.isPressed);
        }
        static bool Mouse_ => Mouse.current != null && Mouse.current.delta.ReadValue().sqrMagnitude > 4;

        /// <summary>Once per frame while a screen is open. The first push of a stick or an arrow key marks an element if none is marked.</summary>
        public static void Tick(Transform root, GameObject first)
        {
            if (Pushed())
            {
                On = true;
                var g = Now;
                if (g && g.activeInHierarchy && g.transform.IsChildOf(root) && Usable(g.GetComponent<Selectable>())) return;
                Back(root);
                g = Now;
                if (g && g.activeInHierarchy) return;
                var s = first ? first.GetComponent<Selectable>() : null;
                if (!Usable(s)) s = All(root).FirstOrDefault();
                if (s) Set(s.gameObject);
            }
            else if (On && Mouse_) On = false;
        }

        /// <summary>Scrolls the list around an element until all of it can be seen.</summary>
        public static void Reveal(RectTransform r)
        {
            if (!On) return;
            var s = r.GetComponentInParent<ScrollRect>();
            if (!s || !s.content || !r.IsChildOf(s.content)) return;
            Canvas.ForceUpdateCanvases();
            var view = s.viewport.rect;
            // the row that holds the element, so that its caption can be seen as well
            Transform row = r;
            while (row.parent && row.parent != s.content) row = row.parent;
            var b = RectTransformUtility.CalculateRelativeRectTransformBounds(s.viewport, row);
            float up = b.max.y+8-view.yMax, down = view.yMin-(b.min.y-8);
            if (up > 0) s.content.anchoredPosition -= new Vector2(0, up);
            else if (down > 0) s.content.anchoredPosition += new Vector2(0, down);
        }
        public static bool Cancel => Gamepad.current != null && Gamepad.current.buttonEast.wasPressedThisFrame;
    }
#endif
}
