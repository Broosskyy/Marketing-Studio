using System.Collections.Generic;
using System.Linq;
using System.Text.RegularExpressions;
using NUnit.Framework;

namespace Nexus.Tests
{
    /// <summary>Translations: patterns, numbers, plural, key tokens and the tables themselves.</summary>
    public class LocTests
    {
        string was;
        [SetUp] public void Remember() => was = Loc.Language;
        [TearDown] public void PutBack() { Loc.Missing = null; Loc.Use(was); }

        static LocTable Table(params (string en, string to)[] rows) => new LocTable { rows = rows.Select(r => new LocPair { en = r.en, de = r.to }).ToList() };

        [Test] public void OneAndManyTakeTheirOwnWord()
        {
            Loc.Use("en");
            Assert.AreEqual("1 point", Loc.F("{0} {0|point|points}", 1));
            Assert.AreEqual("0 points", Loc.F("{0} {0|point|points}", 0));
            Assert.AreEqual("7 points", Loc.F("{0} {0|point|points}", 7));
            Assert.AreEqual("2 wins, 1 loss", Loc.F("{0} {0|win|wins}, {1} {1|loss|losses}", 2, 1));
        }
        [Test] public void NumbersFollowTheLanguage()
        {
            Loc.Use("en");
            Assert.AreEqual("12,500", Loc.N(12500));
            Assert.AreEqual("1.5", Loc.N(1.5f, "0.0"));
            Loc.Use("de");
            Assert.AreEqual("12.500", Loc.N(12500));
            Assert.AreEqual("1,5", Loc.N(1.5f, "0.0"));
            Assert.AreEqual("1,5 s", Loc.F("{0:0.0} s", 1.5f));
        }
        [Test] public void AUnitStaysWithItsNumber()
        {
            Assert.AreEqual("bis zu 35\u00A0% mehr, 120\u00A0m weit, 3 Minuten", Loc.Tidy("bis zu 35 % mehr, 120 m weit, 3 Minuten"));
            Assert.AreEqual("{0}\u00A0% Energie", Loc.Tidy("{0} % Energie"));
        }
        [Test] public void ALineWithNumbersFindsItsPattern()
        {
            Loc.Add(Table(("+{0} test coins", "+{0} Testtaler"), ("Test wave {0} of {1}", "Von {1} Testwellen die {0}.")));
            Loc.Use("de");
            Assert.AreEqual("+150 Testtaler", Loc.Line("+150 test coins"));
            Assert.AreEqual("Von 9 Testwellen die 3.", Loc.Line("Test wave 3 of 9"));
            Assert.AreEqual("no entry 5", Loc.Line("no entry 5"));
            Assert.AreEqual("+12.500 Testtaler", Loc.Line("+12500 test coins"));
            Loc.Use("en");
            Assert.AreEqual("+12,500 test coins at 1:07", Loc.Line("+12500 test coins at 1:07"));
        }
        [Test] public void AnUnknownLanguageFallsBackToEnglish()
        {
            Loc.Use("de");
            Loc.Use("xx");
            Assert.AreEqual("en", Loc.Language);
            Assert.AreEqual("some text", Loc.T("some text"));
        }
        [Test] public void MissingTextsAreCollected()
        {
            Loc.Use("de");
            Loc.Missing = new HashSet<string>();
            Loc.T("a text nobody translated");
            Assert.IsTrue(Loc.Missing.Contains("a text nobody translated"));
        }
        [Test] public void KeysAreCutOutOfALine()
        {
            var p = Loc.Pieces("[jump] jump  ·  hold [boost] and [skill1]");
            Assert.AreEqual("|jump  ·  hold||and|", string.Join("|", p.Select(x => x.text ?? "")));
            Assert.AreEqual("jump boost skill1", string.Join(" ", p.Where(x => x.key != null).Select(x => x.key)));
            Assert.AreEqual("<jump> jump", Loc.Keys("[jump] jump", k => "<"+k+">"));
        }
    }

    /// <summary>The help pages of the pause menu.</summary>
    public class HelpTests
    {
        /// <summary>Actions of Controls. A token that is not in this list would be drawn as plain text.</summary>
        static readonly HashSet<string> actions = new HashSet<string> { "move", "jump", "fly", "boost", "dash", "down", "fire", "aim", "melee", "block", "reload", "swap", "form", "use", "suit", "overdrive", "ascend", "skill1", "skill2", "skill3", "skill4", "ultimate", "grenade", "heal", "slow", "lock", "map", "inventory", "pause", "grapple", "shoulder", "emote", "inspect", "brake", "horn" };
        [Test] public void EveryTokenIsAnAction()
        {
            foreach (var page in HelpBook.Pages)
                foreach (var line in page.Lines)
                    foreach (var (_, key) in Loc.Pieces(line)) if (key != null) Assert.IsTrue(actions.Contains(key), page.Id+": "+key);
        }
        [Test] public void PagesAreShortAndDifferent()
        {
            Assert.AreEqual(HelpBook.Pages.Length, HelpBook.Pages.Select(p => p.Id).Distinct().Count());
            foreach (var p in HelpBook.Pages) { Assert.IsNotEmpty(p.Title); Assert.LessOrEqual(p.Lines.Length, 8, p.Id); Assert.GreaterOrEqual(p.Lines.Length, 3, p.Id); }
        }
    }

#if UNITY_5_3_OR_NEWER   // reads the tables of the project, the simulation has none
    public class TableTests
    {
        static readonly Regex hole = new Regex(@"\{(\d+)[^}]*\}"), token = new Regex(@"\[[a-z]+\d?\]");
        static IEnumerable<(string file, LocPair row)> Rows() { foreach (var f in UnityEngine.Resources.LoadAll<UnityEngine.TextAsset>("Data/loc")) foreach (var r in UnityEngine.JsonUtility.FromJson<LocTable>(f.text).rows) yield return (f.name, r); }
        static string Set(Regex r, string s) => string.Join(" ", r.Matches(s).Cast<Match>().Select(m => m.Groups.Count > 1 ? m.Groups[1].Value : m.Value).Distinct().OrderBy(x => x));

        [Test] public void EveryFileNameStartsWithItsLanguage() { foreach (var f in UnityEngine.Resources.LoadAll<UnityEngine.TextAsset>("Data/loc")) Assert.IsTrue(Loc.Languages.Any(l => f.name.StartsWith(l.Code+"_")), f.name); }
        [Test] public void NothingIsEmptyOrThereTwice()
        {
            var seen = new HashSet<string>();
            foreach (var (file, r) in Rows()) { Assert.IsNotEmpty(r.Text, file+": "+r.en); Assert.IsTrue(seen.Add(file.Split('_')[0]+r.en), file+": "+r.en); }
            Assert.Greater(seen.Count, 1900);
        }
        [Test] public void PlaceholdersAndKeysAreTheSameInBothLanguages()
        {
            foreach (var (file, r) in Rows())
            {
                Assert.AreEqual(Set(hole, r.en), Set(hole, r.Text), file+": "+r.en);
                Assert.AreEqual(Set(token, r.en), Set(token, r.Text), file+": "+r.en);
            }
        }
        [Test] public void ItemsSkillsHelpAndStoryAreTranslated()
        {
            var de = new HashSet<string>(Rows().Where(r => r.file.StartsWith("de_")).Select(r => r.row.en));
            var gone = new List<string>();
            void Ask(string s) { if (!string.IsNullOrEmpty(s) && !de.Contains(s)) gone.Add(s); }
            foreach (var d in Catalog.All) { Ask(d.Name); Ask(d.Text); }
            foreach (var p in HelpBook.Pages) { Ask(p.Title); foreach (var l in p.Lines) Ask(l); }
            foreach (var t in CampaignTalks.All) foreach (var l in t.Every()) { Ask(l.Text); if (l.Ask != null) foreach (var o in l.Ask.Options) Ask(o.Text); }
            foreach (var m in CampaignScript.All)
            {
                Ask(m.Title); Ask(m.Summary);
                foreach (var s in m.Steps) { Ask(s.Title); Ask(s.Log); foreach (var g in s.Goals) Ask(g.Text); }
                foreach (var x in m.Extras) Ask(x.Text);
            }
            Assert.IsEmpty(gone, string.Join("\n", gone));
        }
    }
#endif
}
