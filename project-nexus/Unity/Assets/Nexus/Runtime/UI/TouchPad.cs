using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;

namespace Nexus
{
    /// <summary>Touch controls: floating stick, look area and action buttons that adapt to the situation.</summary>
    public sealed class TouchPad : MonoBehaviour
    {
        RectTransform stick, knob; Vector2 origin; int moveId = -1, lookId = -1; sealed class Key { public string N; public RectTransform R; public Func<bool> When; public Image Bg; public int Id = -1; public bool Look; } readonly List<Key> keys = new List<Key>(); Canvas c; bool sprint;
        public static TouchPad Make(Transform p) { var o = Ui.Box(p, "touch").Fill().gameObject.AddComponent<TouchPad>(); o.c = p.GetComponent<Canvas>(); o.stick = Ui.Img(o.transform, Ui.Arc, new Color(1, 1, 1, .3f)).At(0, 0, 230, 230, 220, 220, .5f, .5f).R(); o.knob = Ui.Img(o.stick, Ui.Disc, new Color(1, .95f, .85f, .5f)).At(.5f, .5f, 0, 0, 92, 92).R(); bool Suit() => Game.Hero && Game.Hero.Armored && !Game.Hero.Riding; bool Foot() => Game.Hero && !Game.Hero.Riding; bool Fly() => Suit(); bool Ride() => Game.Hero && Game.Hero.Riding;
            o.K("grapple", "goal", -500, 440, 80, Foot); o.K("block", "shield", -640, 320, 78, Foot); o.K("shoulder", "eye", -285, 950, 70, Foot);
            o.K("fire", "gun", -150, 190, 150, null, true); o.K("jump", "jump", -330, 120, 112, null); o.K("aim", "eye", -150, 370, 96, null); o.K("melee", "sword", -300, 260, 100, Foot); o.K("dash", "dash", -455, 220, 92, Foot); o.K("fly", "wing", -470, 100, 96, Fly); o.K("down", "down", -600, 100, 84, Foot); o.K("reload", "reload", -290, 385, 78, Foot); o.K("swap", "swap", -60, 480, 78, Foot); o.K("skill1", "missile", -420, 350, 84, Foot); o.K("skill2", "beam", -520, 330, 84, Foot); o.K("skill3", "shield", -390, 460, 84, Foot); o.K("skill4", "well", -290, 500, 84, Foot); o.K("ultimate", "ult", -170, 520, 100, Suit); o.K("boost", "boost", 420, 120, 96, null, false, 0); o.K("suit", "suit", 60, 470, 78, Foot, false, 0); o.K("overdrive", "core", 60, 570, 78, Suit, false, 0); o.K("use", "hand", -30, 640, 100, () => Use.Now != null || Ride()); o.K("pause", "pause", -30, 950, 70, null); o.K("inventory", "bag", -115, 950, 70, null); o.K("map", "map", -200, 950, 70, null); o.K("grenade", "grenade", -620, 210, 76, Suit); o.K("heal", "heal", 160, 470, 78, Foot, false, 0); return o; }
        void K(string n, string icon, float x, float y, float s, Func<bool> when, bool look = false, float side = 1) { var b = Ui.Img(transform, Ui.Disc, new Color(.045f, .065f, .09f, .5f)).At(side, 0, x, y, s, s, .5f, .5f); Ui.Img(b.transform, Ui.Arc, new Color(1, .92f, .78f, .35f)).Fill(); Ui.Glyph(b.transform, icon, Ui.Cream).At(.5f, .5f, 0, 0, s*.5f, s*.5f); keys.Add(new Key { N = n, R = b.R(), When = when, Bg = b, Look = look }); }
        void OnDisable() { Controls.TouchHeld.Clear(); Controls.TouchMove = Vector2.zero; moveId = lookId = -1; foreach (var k in keys) k.Id = -1; }
        void Update()
        {
            var ts = UnityEngine.InputSystem.Touchscreen.current; if (ts == null) return; float sc = c.scaleFactor; Controls.TouchLook = Vector2.zero; foreach (var k in keys) { bool on = k.When == null || k.When(); if (k.R.gameObject.activeSelf != on) k.R.gameObject.SetActive(on); if (!on && k.Id >= 0) { k.Id = -1; Controls.TouchHeld.Remove(k.N); } } foreach (var t in ts.touches)
            {
                int id = t.touchId.ReadValue(); var ph = t.phase.ReadValue(); Vector2 p = t.position.ReadValue(); if (ph == UnityEngine.InputSystem.TouchPhase.Began)
                {
                    Key hit = null; foreach (var k in keys) if (k.R.gameObject.activeSelf && ((Vector2)k.R.position-p).magnitude < k.R.sizeDelta.x*.58f*sc) { hit = k; break; } if (hit != null) { hit.Id = id; Controls.TouchPress(hit.N); hit.Bg.color = new Color(1, .69f, .29f, .6f); if (hit.Look && lookId < 0) lookId = id; } else if (p.x < UnityEngine.Screen.width*.42f && moveId < 0) { moveId = id; origin = p; stick.position = p; } else if (lookId < 0) lookId = id;
                }
                else if (ph == UnityEngine.InputSystem.TouchPhase.Moved || ph == UnityEngine.InputSystem.TouchPhase.Stationary) { if (id == moveId) { Vector2 d = (p-origin)/(95*sc); Controls.TouchMove = Vector2.ClampMagnitude(d, 1); knob.anchoredPosition = Controls.TouchMove*80; } if (id == lookId) Controls.TouchLook += t.delta.ReadValue()/sc; }
                else if (ph == UnityEngine.InputSystem.TouchPhase.Ended || ph == UnityEngine.InputSystem.TouchPhase.Canceled) { if (id == moveId) { moveId = -1; Controls.TouchMove = Vector2.zero; knob.anchoredPosition = Vector2.zero; } if (id == lookId) lookId = -1; foreach (var k in keys) if (k.Id == id) { k.Id = -1; Controls.TouchRelease(k.N); k.Bg.color = new Color(.045f, .065f, .09f, .5f); } }
            }
        }
    }
}
