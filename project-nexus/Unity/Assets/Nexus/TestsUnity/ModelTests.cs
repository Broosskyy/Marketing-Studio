using System.Collections.Generic;
using System.Linq;
using Nexus.EditorTools;
using NUnit.Framework;
using Unity.Collections;
using UnityEditor;
using UnityEngine;

namespace Nexus.Tests
{
    /// <summary>Tests that need the real engine and the imported models. They run in the editor: Unity -batchmode -runTests -testPlatform EditMode.</summary>
    public class ModelTests
    {
        const string Models = "Assets/Nexus/Resources/Models";

        [Test] public void DarkFloorGetsLight()
        {
            var pos = new[] { new Vector3(0, 0, 0), new Vector3(0, 0, 8), new Vector3(8, 0, 8), new Vector3(8, 0, 0) };
            var up = Enumerable.Repeat(Vector3.up, 4).ToArray();
            var col = Enumerable.Repeat(new Color32(0, 9, 8, 7), 4).ToArray();
            Assert.AreEqual(2, Shade.Floors(pos, up, col, new[] { 0, 1, 2, 0, 2, 3 }, Vector3.up));
            Assert.IsTrue(col.All(c => c.r == Shade.Open && c.g == 9 && c.b == 8 && c.a == 7));
        }

        [Test] public void OtherShadeStaysAsBaked()
        {
            var pos = new[] { new Vector3(0, 0, 0), new Vector3(0, 0, 8), new Vector3(8, 0, 8), new Vector3(8, 0, 0) };
            var idx = new[] { 0, 1, 2, 0, 2, 3 };
            var half = new[] { new Color32(0, 0, 0, 0), new Color32(200, 0, 0, 0), new Color32(0, 0, 0, 0), new Color32(200, 0, 0, 0) };
            Assert.AreEqual(0, Shade.Floors(pos, Enumerable.Repeat(Vector3.up, 4).ToArray(), half, idx, Vector3.up), "one lit corner");
            Assert.AreEqual(0, Shade.Floors(pos, Enumerable.Repeat(Vector3.down, 4).ToArray(), new Color32[4], idx, Vector3.up), "ceiling");
            Assert.AreEqual(0, Shade.Floors(pos.Select(p => p*.1f).ToArray(), Enumerable.Repeat(Vector3.up, 4).ToArray(), new Color32[4], idx, Vector3.up), "small corner");
        }

        [Test] public void NoModelHasABlackFloor()
        {
            var bad = new List<string>();
            foreach (var guid in AssetDatabase.FindAssets("t:GameObject", new[] { Models }))
            {
                var path = AssetDatabase.GUIDToAssetPath(guid);
                foreach (var f in AssetDatabase.LoadAssetAtPath<GameObject>(path).GetComponentsInChildren<MeshFilter>(true))
                    using (var data = MeshUtility.AcquireReadOnlyMeshData(f.sharedMesh))
                        if (Black(data[0], Quaternion.Inverse(f.transform.rotation)*Vector3.up)) bad.Add(path+" "+f.name);
            }
            Assert.IsEmpty(bad, string.Join("\n", bad));
        }
        static bool Black(Mesh.MeshData d, Vector3 up)
        {
            using (var p = new NativeArray<Vector3>(d.vertexCount, Allocator.Temp))
            using (var n = new NativeArray<Vector3>(d.vertexCount, Allocator.Temp))
            using (var c = new NativeArray<Color32>(d.vertexCount, Allocator.Temp))
            {
                d.GetVertices(p);
                d.GetNormals(n);
                d.GetColors(c);
                var idx = new List<int>();
                for (int s = 0; s < d.subMeshCount; s++)
                    using (var i = new NativeArray<int>(d.GetSubMesh(s).indexCount, Allocator.Temp))
                    {
                        d.GetIndices(i, s);
                        idx.AddRange(i);
                    }
                return Shade.Floors(p.ToArray(), n.ToArray(), c.ToArray(), idx.ToArray(), up) > 0;
            }
        }

        [Test] public void NewMenuTextsAreTranslated()
        {
            var table = JsonUtility.FromJson<LocTable>(Resources.Load<TextAsset>("Data/loc/de_core").text);
            var have = new HashSet<string>(Resources.LoadAll<TextAsset>("Data/loc").SelectMany(t => JsonUtility.FromJson<LocTable>(t.text).rows).Select(r => r.en));
            Assert.Greater(table.rows.Count, 10);
            foreach (var s in Skills.All)
            {
                Assert.IsTrue(have.Contains(s.Name), s.Name);
                Assert.IsTrue(have.Contains(s.Text), s.Text);
            }
            foreach (var d in PowerBook.All) Assert.IsTrue(have.Contains(d.Name) && have.Contains(d.Text), d.Name);
            foreach (var t in Skills.Pages.Concat(new[] { "Sky", "Arms", "Resolve", "Power slots", "Learn {0} first", "Fold" })) Assert.IsTrue(have.Contains(t), t);
        }
    }
}
