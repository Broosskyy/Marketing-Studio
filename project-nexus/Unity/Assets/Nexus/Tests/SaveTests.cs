#if UNITY_5_3_OR_NEWER   // writes real files with the serialiser of the game
using System.IO;
using System.Linq;
using NUnit.Framework;
using UnityEngine;

namespace Nexus.Tests
{
    /// <summary>A save the game cannot read must never be lost.</summary>
    public class SaveTests
    {
        string dir;
        [SetUp] public void Up() { dir = Path.Combine(Path.GetTempPath(), "nexus_save_"+System.Guid.NewGuid().ToString("N")); Directory.CreateDirectory(dir); }
        [TearDown] public void Down() => Directory.Delete(dir, true);

        SaveBox Box() => new SaveBox(dir, "nexus_save", JsonUtility.FromJson<SaveData>, d => JsonUtility.ToJson(d));
        string Main => Path.Combine(dir, "nexus_save.json");
        /// <summary>Is this text still somewhere in the folder?</summary>
        bool Somewhere(string text) => Directory.GetFiles(dir).Any(f => File.ReadAllText(f) == text);
        static SaveData Rich(int credits) => new SaveData { credits = credits };

        [Test] public void SaveAndLoad()
        {
            var a = Box(); Assert.IsNull(a.Load()); a.Save(Rich(777)); a.Save(Rich(778));
            Assert.AreEqual(778, Box().Load().credits);
            Assert.AreEqual(777, JsonUtility.FromJson<SaveData>(File.ReadAllText(Main+".bak")).credits);
        }

        [Test] public void SaveOfNewerVersionSurvives()
        {
            var next = Rich(9000); next.version = SaveData.Current+1; string text = JsonUtility.ToJson(next);
            File.WriteAllText(Main, text); File.WriteAllText(Main+".bak", text);
            var b = Box(); Assert.IsNull(b.Load());
            for (int i = 0; i < 3; i++) b.Save(Rich(i));
            Assert.IsTrue(Somewhere(text), "the newer save is gone");
        }

        [Test] public void DamagedSaveSurvives()
        {
            string text = JsonUtility.ToJson(Rich(5000)); text = text.Substring(0, text.Length/2); File.WriteAllText(Main, text);
            var b = Box(); Assert.IsNull(b.Load());
            for (int i = 0; i < 3; i++) b.Save(Rich(i));
            Assert.IsTrue(Somewhere(text), "the damaged save is gone, nobody can repair it any more");
        }

        [Test] public void DamagedSaveDoesNotReplaceTheBackup()
        {
            string good = JsonUtility.ToJson(Rich(4321)); File.WriteAllText(Main+".bak", good); File.WriteAllText(Main, "{\"version\":3,\"cred");
            var b = Box(); Assert.AreEqual(4321, b.Load().credits);
            b.Save(Rich(4400));
            Assert.AreEqual(good, File.ReadAllText(Main+".bak"), "the last good backup was replaced by the damaged file");
        }

        [Test] public void OnlyAUsableSaveCanBeContinued()
        {
            var b = Box(); b.Load(); Assert.IsFalse(b.Exists); b.Save(Rich(1)); Assert.IsTrue(b.Exists);
            File.WriteAllText(Main, "{\"version\":3,\"cred"); b = Box(); b.Load(); Assert.IsFalse(b.Exists); Assert.AreEqual(Found.Damaged, b.State);
        }

        [Test] public void MissingFileIsReplacedByTheBackup()
        {
            var a = Box(); a.Load(); a.Save(Rich(10)); a.Save(Rich(11)); File.Delete(Main);
            var b = Box(); Assert.AreEqual(10, b.Load().credits); Assert.IsTrue(b.Exists); Assert.AreEqual(Found.Backup, b.State); Assert.IsNull(b.Kept);
        }

        [Test] public void StartingOverKeepsTheOldFilesAndDoesNotBringThemBack()
        {
            var a = Box(); a.Load(); a.Save(Rich(10)); a.Save(Rich(11)); string text = File.ReadAllText(Main); a.Retire();
            Assert.IsFalse(a.Exists); Assert.IsTrue(Somewhere(text)); Assert.IsNull(Box().Load());
        }

        [Test] public void UnknownItemsAreKept()
        {
            var d = new SaveData(); d.items.Add(new Stack { id = "from_a_later_version", n = 2 }); d.items.Add(new Stack { id = "lark", n = 1 });
            var p = new Profile(d); Assert.IsTrue(p.Owns("lark")); Assert.IsFalse(p.Owns("from_a_later_version"));
            StringAssert.Contains("from_a_later_version", JsonUtility.ToJson(p.Data));
        }
    }
}
#endif
