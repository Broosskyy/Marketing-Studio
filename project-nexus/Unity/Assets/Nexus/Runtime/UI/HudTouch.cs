using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Arrangement of the in-game display for fingers. The thumbs cover the lower corners, so life, weapon and speed move out of there,
    /// and nothing lies under a cutout. With a controller, a mouse or a keyboard everything goes back to its normal place.
    /// </summary>
    public sealed partial class Hud
    {
        struct Home { public RectTransform R; public Vector2 Min, Max, Pivot, At, Size; public Vector3 Scale; }
        readonly List<Home> homes = new List<Home>();
        (bool, bool, Rect, int, float, bool, float) arranged;
        float objX = 58, objY = -52, noteTop;
        /// <summary>Free part of the lower edge between stick and buttons, in units of this canvas: middle and width.</summary>
        float zoneAt, zoneWide;

        void Handy()
        {
            bool on = TouchPad.On;
            var s = Device.Safe;
            bool scene = Cam.Directing;
            var now = (on, scene, s, UnityEngine.Screen.width, canvas.scaleFactor, TouchLayout.LeftHanded, TouchLayout.Size);
            if (arranged.Equals(now)) return;
            arranged = now;
            if (homes.Count == 0) Remember();
            foreach (var h in homes) { h.R.anchorMin = h.Min; h.R.anchorMax = h.Max; h.R.pivot = h.Pivot; h.R.anchoredPosition = h.At; h.R.sizeDelta = h.Size; h.R.localScale = h.Scale; }
            objX = 58;
            objY = -52;
            noteTop = 0;
            sub.fontSize = 31;
            if (!on) return;

            float k = Device.Density/canvas.scaleFactor;   // units per dp
            float l = s.xMin/canvas.scaleFactor+12*k, r = (UnityEngine.Screen.width-s.xMax)/canvas.scaleFactor+12*k, w = UnityEngine.Screen.width/canvas.scaleFactor;
            Zone(new Vector2(s.width, s.height)/Device.Density, k, s.xMin/canvas.scaleFactor);
            float fit = Mathf.Min(1, zoneWide/430);
            objX = l;
            objY = -12*k;
            float right = r+172*k;   // left of the three buttons in the upper corner
            vitals.At(0, 0, zoneAt, 6*k, 430, 110, .5f, 0);
            vitals.localScale = Vector3.one*fit;
            feed.At(0, 1, l+150*k, -60*k, 420, 400, 0, 1);   // between the buttons of the left hand and the hero
            credits.At(1, 1, -right-40, -14*k, 300, 44);
            place.At(0, 1, l, -49*k, 600, 50);
            gunBox.At(0, 0, zoneAt, 6*k+118*fit, 420, 120, .5f, 0);
            compass.sizeDelta = new Vector2(Mathf.Min(760, w-2*Mathf.Max(right+150, l+300)), 60);
            float task = Mathf.Max(300, (w-compass.sizeDelta.x)*.5f-l-30);   // the task ends before the compass
            foreach (var c in new Component[] { objT, objH }) c.R().sizeDelta = new Vector2(task, c.R().sizeDelta.y);
            bossBox.localScale = Vector3.one*.8f;
            flight.At(.5f, .5f, Mathf.Max(-470, l+130*k*TouchLayout.Scale(new Vector2(s.width, s.height)/Device.Density)-w*.5f), 40, 200, 110, 0, .5f);
            vehT.At(1, 1, -r, -60*k, 400, 76);
            vehBoost.transform.parent.At(1, 1, -r, -60*k-84, 320, 12);
            vehArmor.transform.parent.At(1, 1, -r, -60*k-100, 320, 8);
            noteTop = -88*k;
            float low = 6*k+118*fit;
            sub.At(0, 0, zoneAt, low+74, Mathf.Max(zoneWide, 560), 72, .5f, 1);
            sub.fontSize = 28;
            who.At(0, 0, zoneAt, low+78, zoneWide, 32, .5f, 0);
            hints.Box.At(0, 0, zoneAt, low+12, hints.Box.sizeDelta.x, hints.Box.sizeDelta.y, .5f, 0);   // where the subtitles are; it waits while somebody talks
            // In a conversation the buttons are gone and the lines may be as wide as on a monitor.
            if (scene) { sub.At(.5f, 0, 0, 104, 1060, 72, .5f, 1); who.At(.5f, 0, 0, 108, 1060, 32, .5f, 0); }
        }
        /// <summary>The name of a place stands under the task, which can have one or two lines.</summary>
        void Below()
        {
            if (!TouchPad.On || placeT <= 0) return;
            float y = objective.gameObject.activeSelf && objH.text != "" ? Mathf.Max(30, objH.preferredHeight)-objH.R().anchoredPosition.y+4 : 0;
            place.R().anchoredPosition = new Vector2(place.R().anchoredPosition.x, objY-y);
        }
        /// <summary>On a phone the list of found things stands at the left edge, so its lines begin there.</summary>
        static void FromLeft(RectTransform line)
        {
            line.At(0, 1, 60, 0, line.sizeDelta.x, line.sizeDelta.y);
            var bar = (RectTransform)line.GetChild(0);
            bar.At(0, .5f, 0, 0, bar.sizeDelta.x, bar.sizeDelta.y);
            var t = line.GetComponentInChildren<UnityEngine.UI.Text>();
            t.alignment = TextAnchor.MiddleLeft;
            t.Fill(16, 0, 8, 0);
        }
        void Remember()
        {
            foreach (var c in new Component[] { vitals, feed, credits, place, gunBox, compass, bossBox, flight, vehT, vehBoost.transform.parent, vehArmor.transform.parent, sub, who, objT, objH, hints.Box }) homes.Add(Now(c));
        }
        static Home Now(Component c) { var r = c.R(); return new Home { R = r, Min = r.anchorMin, Max = r.anchorMax, Pivot = r.pivot, At = r.anchoredPosition, Size = r.sizeDelta, Scale = r.localScale }; }
        /// <summary>These were just put into their normal places again, for another text size or language.</summary>
        void Moved(params Component[] list)
        {
            foreach (var c in list) { int i = homes.FindIndex(h => h.R == c.R()); if (i >= 0) homes[i] = Now(c); }
            arranged = default;
        }
        /// <summary>How far left and right the mark of the goal may go: to the edges of the screen, on a phone only to the buttons.</summary>
        (float, float) Between()
        {
            if (!TouchPad.On || zoneWide <= 0) return (.04f, .96f);
            float w = UnityEngine.Screen.width/canvas.scaleFactor;
            return ((zoneAt-zoneWide*.5f)/w+.02f, (zoneAt+zoneWide*.5f)/w-.02f);
        }
        void Zone(Vector2 area, float k, float left)
        {
            float lo = 8, hi = area.x-8, mid = area.x*.5f, line = 66*Mathf.Max(1, TouchLayout.Scale(area));
            (lo, hi) = Free(area, lo, hi, mid, line);
            zoneAt = left+(lo+hi)*.5f*k;
            zoneWide = Mathf.Max(200, (hi-lo-14)*k);
        }
        static (float, float) Free(Vector2 area, float lo, float hi, float mid, float line)
        {
            void See(TouchSpot p)
            {
                if (p.Top || !TouchLayout.Chosen(p, area)) return;
                var at = TouchLayout.Where(Stand.Foot, p, area);
                float r = TouchLayout.Big(p, area)*.5f;
                if (at.y-r > line) return;
                if (at.x < mid) lo = Mathf.Max(lo, at.x+r); else hi = Mathf.Min(hi, at.x-r);
            }
            See(TouchLayout.Stick);
            foreach (var p in TouchLayout.Of(Stand.Foot)) See(p);
            return (lo, hi);
        }

        /// <summary>The same for the display of an online match: life and weapon between the thumbs, texts beside a cutout.</summary>
        public static void Between(Canvas c, RectTransform life, RectTransform gun, params Component[] left)
        {
            if (!TouchPad.On) return;
            var s = Device.Safe;
            var area = new Vector2(s.width, s.height)/Device.Density;
            float k = Device.Density/c.scaleFactor;
            var (lo, hi) = Free(area, 8, area.x-8, area.x*.5f, 66*Mathf.Max(1, TouchLayout.Scale(area)));
            float wide = Mathf.Max(200, (hi-lo-14)*k), at = s.xMin/c.scaleFactor+(lo+hi)*.5f*k, fit = Mathf.Min(1, wide/430);
            life.At(0, 0, at, 6*k, 430, 110, .5f, 0);
            life.localScale = Vector3.one*fit;
            gun.At(0, 0, at, 6*k+100*fit, 420, 120, .5f, 0);
            gun.localScale = Vector3.one*fit*.7f;
            foreach (var t in left) t.R().anchoredPosition += new Vector2(s.xMin/c.scaleFactor, 0);
        }
    }
}
