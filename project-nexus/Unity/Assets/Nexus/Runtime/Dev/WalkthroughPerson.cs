using System.Collections;
using System.Linq;
using UnityEngine;

namespace Nexus
{
    public sealed partial class Walkthrough
    {
        /// <summary>Character editor: every body with every hairstyle and outfit, face sliders, all buttons, the hero with an own look.</summary>
        IEnumerator Person()
        {
            Game.Hero.Teleport(World.On("plaza_center")+Vector3.forward*30, 0); yield return Wait(.5f); int bugs = errors; var S = Showroom.I; S.Tailor(); yield return Wait(2); Check("character editor opens", Hud.Screen == "person" && S.Draft != null);
            S.Custom = true; foreach (var b in PersonLook.Bodies)
            {
                S.Draft.body = b.Id; S.Draft.Clean(); S.Fit(); yield return null; var m = S.Shown; Check($"{b.Id} is there", m && m.nodes.Any(n => n.name == "head")); if (!m) continue; string missing = "";
                foreach (var h in b.Hair) { S.Draft.hair = h; S.Fit(); int on = m.nodes.Count(n => n.name.StartsWith("hair_") && n.gameObject.activeSelf); if (h == "none" ? on != 0 : on < 1 || on > 2) missing += " hair "+h; }
                foreach (var w in b.Wear) { S.Draft.wear = w; S.Fit(); if (!m.nodes.Any(n => n.name.StartsWith("wear_"+w+"_") && n.gameObject.activeSelf)) missing += " "+w; if (m.nodes.Any(n => n.name.StartsWith("wear_") && !n.name.StartsWith("wear_"+w+"_") && n.gameObject.activeSelf)) missing += " two outfits with "+w; }
                foreach (var (id, _) in PersonLook.Sliders) { bool up = false, down = false; foreach (var p in m.parts) if (p.renderer is SkinnedMeshRenderer s && s.sharedMesh) { up |= s.sharedMesh.GetBlendShapeIndex("s_"+id+"_up") >= 0; down |= s.sharedMesh.GetBlendShapeIndex("s_"+id+"_down") >= 0; } if (!up || !down) missing += " slider "+id; }
                Check($"{b.Id}: all hairstyles, outfits and sliders work{missing}", missing == ""); S.Closeup(2); yield return Wait(.2f); yield return Shot("person_"+b.Id);
            }
            for (int i = 0; i < 12; i++) { S.Draft = PersonLook.Random(new System.Random(i)); S.Fit(); yield return null; } Check("random characters without an error", errors == bugs);
            var hero = Persona.Spawn(PersonLook.Random(new System.Random(3)), Game.Hero.transform.parent); var rig = Rig.On(hero); rig.Play("run", 0); rig.Tick(.1f); Check("own character has the hero skeleton", rig.Chest && rig.HandR && rig.FootL && rig.Face != null); Destroy(hero.gameObject); Hud.Close(); S.Leave(); yield return Wait(2);
            S.Enter(); yield return Wait(2); var people = S.Entries.Where(e => e.Tab == Showroom.Tabs[0] && !e.Live).ToArray(); S.Show(people[0]); S.Pin(true); S.Show(people[1]); yield return null; Check("two models stand side by side", S.Pinned == people[0] && S.Compared); for (int v = 0; v < 3; v++) { S.View = v; S.Technical(); yield return null; } S.View = 0; for (int l = 0; l < 3; l++) { S.Detail = l-1; S.Technical(); yield return null; } S.Detail = -1; S.Technical(); Check("model numbers are counted: "+S.Numbers.Replace("\n", ", "), S.Numbers.Length > 20); S.Pin(false); Hud.Close(); S.Leave(); yield return Wait(2); Check("back in the city", !Showroom.Inside && !Controls.Locked);
        }
    }
}
