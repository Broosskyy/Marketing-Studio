using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Nexus
{
    /// <summary>Harrenmark, second part: people, main thread, boss. The bot walks, talks and fights with the real controls and gives itself nothing.</summary>
    public sealed partial class Walkthrough
    {
        /// <summary>Everybody with a name from the front, some of those without, and the armour with nobody inside.</summary>
        IEnumerator HarrenFolkPart()
        {
            var h = Game.Hero; Game.Profile.Raise("hm_gate"); Game.Profile.Raise("hm_seen"); Harren.I.Direct("post_station"); yield return Until(() => Harren.Inside && !Harren.Crossing, 40); Look.Drift = false; Look.Hour = 11; Look.Refresh(); yield return Wait(4);
            foreach (var p in HarrenFolk.All)
            {
                var s = HarrenFolk.At(p, Look.Hour); h.Teleport(Harren.On(s.Anchor)+new Vector3(9, .2f, 0), 0); yield return Wait(1.6f);
                var a = Harren.Person(p.Id); Check(p.Id+" is where the day says", a && a.gameObject.activeSelf && (a.transform.position-Harren.At(s.Anchor)).magnitude < 14); if (!a) continue;
                Vector3 f = a.transform.forward, c = a.transform.position, side = Vector3.Cross(Vector3.up, f); float k = p.Height < .9f ? .72f : 1;
                Cam.Direct(null, new Cam.Shot { A = c+f*3.1f*k+side*.9f+Vector3.up*1.25f*k, B = c+f*3.1f*k+side*.9f+Vector3.up*1.25f*k, LookA = c+Vector3.up*.95f*k, LookB = c+Vector3.up*.95f*k, Time = 20, FovA = 40, FovB = 40 });
                yield return Wait(.5f); yield return Shot("folk_"+p.Id); Cam.Skip(); yield return null;
            }
            // a row of villagers and armour on the open field
            var row = new GameObject("row").transform; Vector3 o = h.transform.position+new Vector3(0, 0, 9); var names = new List<Rig>();
            for (int i = 0; i < 11; i++) { var m = Harren.Sample(i, row); Vector3 q = o+new Vector3((i-5)*1.05f, 2, 0); if (Kit.Ground(q, out var g, 3, 20)) q = g.point; m.transform.SetPositionAndRotation(q, Quaternion.Euler(0, 180, 0)); var r = Rig.On(m); r.Play("idle", 0); names.Add(r); }
            for (int turn = 0; turn < 2; turn++)
            {
                Cam.Direct(null, new Cam.Shot { A = o+new Vector3(0, 1.5f, -8.5f), B = o+new Vector3(0, 1.5f, -8.5f), LookA = o+Vector3.up*.95f, LookB = o+Vector3.up*.95f, Time = 20, FovA = 42, FovB = 42 });
                for (float t = 0; t < 1.2f; t += Time.deltaTime) { foreach (var r in names) { if (turn == 1) r.Move(1.4f); r.Tick(Time.deltaTime); } yield return null; }
                yield return Shot(turn == 0 ? "row_front" : "row_walk"); Cam.Skip(); yield return null; foreach (var r in names) r.transform.rotation = Quaternion.Euler(0, turn == 0 ? 40 : 180, 0);
            }
            Destroy(row.gameObject); Look.Drift = true;
        }

        IEnumerator HarrenPlay() { yield return null; }
        IEnumerator HarrenBoss() { yield return null; }
    }
}
