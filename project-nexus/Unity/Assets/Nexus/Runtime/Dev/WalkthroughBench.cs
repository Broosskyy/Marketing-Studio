#if !NEXUS_SIM
using System.Collections;
using System.IO;
using System.Linq;
using UnityEngine;

namespace Nexus
{
    /// <summary>Part "bench": the test bench of the Atelier does what its buttons say.</summary>
    public sealed partial class Walkthrough
    {
        IEnumerator TestBench()
        {
            var S = Showroom.I; var B = Bench.I; int bugs = errors;
            Game.Hero.Teleport(World.On("plaza_center")+Vector3.forward*30, 0);
            yield return Wait(.5f);
            S.Enter();
            yield return Wait(2);
            var juno = S.Entries.First(e => e.Model == "heroes/juno");
            S.Show(juno);
            yield return Wait(.5f);
            Rig Of() => S.Shown ? S.Shown.GetComponent<Rig>() : null;

            // Ankles of a standing person are about a hand above the floor.
            float ankle = Mathf.Min(Of().FootL.position.y, Of().FootR.position.y)-S.Floor;
            Check($"figure stands on the floor, ankle {ankle*100:0} cm above it, box rule would add {S.BoxLift*100:0} cm", ankle > .02f && ankle < .16f);

            // Time stands still, then goes on by single pictures.
            B.Way = 1; B.Pace = 1;
            yield return Wait(.6f);
            B.Rate = 4;
            yield return null; yield return null;
            Quaternion a = Of().T[1].localRotation; var foot = Of().FootR.position;
            yield return Wait(.4f);
            Check("stopped time keeps the pose", Quaternion.Angle(a, Of().T[1].localRotation) < .05f && (foot-Of().FootR.position).magnitude < .001f);
            B.Step(6);
            yield return null; yield return null;
            Check("single pictures move the figure on", (foot-Of().FootR.position).magnitude > .02f);
            B.Rate = 0;

            B.Skeleton = true;
            foreach (int way in new[] { 1, 3, 4, 5, 8 })
            {
                B.Way = way;
                yield return Wait(1.6f);
                yield return Shot("bench_"+Bench.Ways[way].ToLowerInvariant().Replace(' ', '_'));
            }
            S.Trio(true);
            for (int pace = 0; pace < 3; pace++)
            {
                B.Way = 1; B.Pace = pace;
                yield return Wait(1.6f);
                yield return Shot("bench_three_"+Bench.Paces[pace].ToLowerInvariant());
            }
            float low = float.MaxValue, high = float.MinValue;
            B.Way = 0;
            yield return Wait(.8f);
            foreach (var r in S.GetComponentsInChildren<Rig>()) { float y = Mathf.Min(r.FootL.position.y, r.FootR.position.y)-S.Floor; low = Mathf.Min(low, y); high = Mathf.Max(high, y); }
            Check($"all three stand on the same floor, ankles {low*100:0} to {high*100:0} cm", low > .02f && high < .2f);
            Check("three bodies walk side by side", S.Team && S.GetComponentsInChildren<Rig>().Length >= 3);

            B.Way = 1; B.Pace = 1;
            yield return Wait(1.2f);
            // A plate that hangs on nothing keeps its distance to the stage while the shin below it swings.
            float swing = 0, plate = 0; var legs = S.GetComponentsInChildren<NxModel>().Where(m => m.nodes.Any(n => n.name.StartsWith("shin_r__"))).ToArray();
            var shins = legs.Select(m => m.GetComponent<Rig>().T.First(t => t.name == "shin_r")).ToArray(); var plates = legs.Select(m => m.nodes.First(n => n.name.StartsWith("shin_r__"))).ToArray();
            var a0 = shins.Select(t => t.eulerAngles).ToArray(); var b0 = plates.Select(t => Quaternion.Inverse(shins[System.Array.IndexOf(plates, t)].rotation)*t.rotation).ToArray();
            for (int i = 0; i < 40; i++) { yield return null; for (int k = 0; k < shins.Length; k++) { swing = Mathf.Max(swing, Quaternion.Angle(Quaternion.Euler(a0[k]), shins[k].rotation)); plate = Mathf.Max(plate, Quaternion.Angle(b0[k], Quaternion.Inverse(shins[k].rotation)*plates[k].rotation)); } }
            Check($"plates go with the legs, {legs.Length} suits, shin swings {swing:0} degrees, plate lags {plate:0.0}", legs.Length == 2 && swing > 20 && plate < 1);

            bool done = false;
            B.Series("test", () => done = true);
            yield return Until(() => done, 60);
            Check("eight pictures are written", done && Directory.GetFiles(B.Last, "*.png").Length == 8);
            if (Directory.Exists(B.Last)) Directory.Delete(B.Last, true);   // made by this test a moment ago
            B.Clear(); S.Trio(false); Hud.Close(); S.Leave();
            yield return Wait(1.5f);
            Check("the bench causes no error", errors == bugs);
        }
    }
}
#endif
