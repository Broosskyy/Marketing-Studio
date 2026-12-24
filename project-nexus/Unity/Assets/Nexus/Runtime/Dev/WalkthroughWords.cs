#if !NEXUS_SIM
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using UnityEngine;

namespace Nexus
{
    /// <summary>How many words a new player sees, second by second.</summary>
    public sealed partial class Walkthrough
    {
        /// <summary>With -nexus-words (and for example -nexus-lang de): notes every second which new texts appear, to see how much a new player has to read.</summary>
        IEnumerator Words()
        {
            string language = Argument("-nexus-lang");
            if (!string.IsNullOrEmpty(language)) Loc.Use(language);
            var known = new HashSet<string>();
            var s = new StringBuilder("second;words visible;new words;new texts\n");
            float began = Time.realtimeSinceStartup;
            while (true)
            {
                yield return new WaitForSecondsRealtime(1);
                int all = 0, more = 0;
                var fresh = new List<string>();
                foreach (var x in FindObjectsByType<UnityEngine.UI.Text>(FindObjectsSortMode.None))
                {
                    if (!x.isActiveAndEnabled || x.color.a < .1f || string.IsNullOrWhiteSpace(x.text) || x.canvasRenderer.GetInheritedAlpha() < .1f) continue;
                    int n = x.text.Split(' ', '\n').Count(w => w.Any(char.IsLetter));
                    all += n;
                    if (n > 0 && known.Add(x.text)) { more += n; fresh.Add(x.text.Replace('\n', ' ').Replace(';', ',')); }
                }
                s.AppendLine($"{Time.realtimeSinceStartup-began:0};{all};{more};{string.Join(" | ", fresh)}");
                Table("words", s);
            }
        }
    }
}
#else
using System.Collections;

namespace Nexus
{
    /// <summary>The simulation draws no texts.</summary>
    public sealed partial class Walkthrough
    {
        IEnumerator Words() { yield break; }
    }
}
#endif
