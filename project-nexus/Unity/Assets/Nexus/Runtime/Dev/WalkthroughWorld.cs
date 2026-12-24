using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Part "districts": visits every quarter, goes into the interiors, uses doors, a lift and the metro, drives the chase route and flies to the gorge.</summary>
    public sealed partial class Walkthrough
    {
        static readonly (string shot, string anchor)[] quarters =
        {
            ("oldtown", "oldtown_center"), ("weighhouse", "blocks_center"), ("station", "station_center"), ("saltgate", "harbour_center"), ("customs", "customs_yard"), ("works", "works_center"), ("tech", "tech_center")
        };

        static readonly string[] rooms =
        {
            "customs_vault", "customs_office", "customs_roof", "station_inside", "station_gallery", "station_platform", "tea_inside", "home_inside", "lab_inside", "lab_upper", "foundry_inside", "foundry_catwalk", "dome_inside", "post_roof", "undercroft_start", "undercroft_engine"
        };

        /// <summary>No sky reaches the halls below the city. Before 0.2.4 they turned black together with the evening above.</summary>
        IEnumerator Halls()
        {
            float hour = Look.Hour;
            var sky = Look.Weather;
            yield return Visit("undercroft_start");
            Look.Hour = 17.35f;
            yield return Wait(.6f);
            Color evening = RenderSettings.ambientEquatorColor;
            Look.Hour = 23;
            Look.Set(Sky.Storm, true);
            yield return Wait(.6f);
            Color night = RenderSettings.ambientEquatorColor;
            Check($"light below the city does not follow the night above ({evening.grayscale:0.00} and {night.grayscale:0.00})", Mathf.Abs(evening.grayscale-night.grayscale) < .02f);
            yield return Visit("plaza_center");
            yield return Wait(.6f);
            Color above = RenderSettings.ambientEquatorColor;
            Check($"the night above stays a night ({above.grayscale:0.00})", above.grayscale < evening.grayscale*.8f);
            Look.Hour = hour;
            Look.Set(sky, true);
        }

        IEnumerator Districts()
        {
            var h = Game.Hero;
            Game.God = true;
            foreach (var (shot, anchor) in quarters)
            {
                yield return Visit(anchor);
                float t = 0;
                while (World.I.Stream.Waiting > 0 && t < 6)
                {
                    t += Time.unscaledDeltaTime;
                    yield return null;
                }
                int active = 0;
                foreach (var c in Life.I.Crowd.People)
                    if (c.Active) active++;
                Check($"{anchor}: stands on the ground, {active} people around, streaming finished", h.Grounded && active > 3 && World.I.Stream.Waiting == 0);
                Check($"{anchor}: the place of arrival is free", !Buried(World.At(anchor)));
                yield return Shot("district_"+shot);
            }
            foreach (var a in rooms)
            {
                yield return Visit(a);
                Check($"{a}: hero stays inside", Kit.Flat(h.transform.position-World.At(a)).magnitude < 2 && Mathf.Abs(h.transform.position.y-World.At(a).y) < 1.2f);
                if (a != "undercroft_engine") Check($"{a}: the place of arrival is free", !Buried(World.At(a)));      // that point is the middle of the machine, nobody arrives there
                if (a == "customs_office" || a == "station_inside" || a == "tea_inside" || a == "home_inside" || a == "lab_inside" || a == "undercroft_engine") yield return Shot("room_"+a);
            }
            yield return Halls();
            yield return Doors();
            yield return Metro();
            yield return Escape();
            yield return Gorge();
            Game.God = false;
        }

        /// <summary>
        /// Inside of something? Walls only stop what comes from outside, so a hero set down in a hollow column stands there without being touched.
        /// From in there a ray meets backs before it meets fronts.
        /// </summary>
        static bool Buried(Vector3 p)
        {
            bool was = Physics.queriesHitBackfaces;
            int backs = 0;
            for (int i = 0; i < 12; i++)
            {
                Vector3 eye = p+Vector3.up, d = Quaternion.Euler(0, i*30, 0)*Vector3.forward;
                Physics.queriesHitBackfaces = false;
                float front = Physics.Raycast(eye, d, out var f, 6, L.Solid, QueryTriggerInteraction.Ignore) ? f.distance : 99;
                Physics.queriesHitBackfaces = true;
                if (Physics.Raycast(eye, d, out var b, 6, L.Solid, QueryTriggerInteraction.Ignore) && b.distance < front-.02f) backs++;
            }
            Physics.queriesHitBackfaces = was;
            return backs > 8;
        }

        IEnumerator Visit(string anchor)
        {
            var h = Game.Hero;
            h.Teleport(World.On(anchor)+Vector3.up*.1f, World.Yaw(anchor));
            yield return Wait(1.6f);
        }

        IEnumerator Doors()
        {
            var h = Game.Hero;
            yield return Visit("tea_door");
            Vector3 to = World.At("tea_inside");
            float t = 0;
            while (Kit.Flat(h.transform.position-to).magnitude > 1.2f && t < 8)
            {
                t += Time.unscaledDeltaTime;
                Aim(to+Vector3.up*1.6f);
                Controls.AutoMove = Vector2.up*.6f;
                yield return null;
            }
            Controls.LetGo();
            Check("the door of the tea house opens and lets the hero in", Kit.Flat(h.transform.position-to).magnitude < 1.4f);
            Door.Lock("door_vault");
            yield return Visit("customs_stairs");
            var vault = Door.Find("door_vault");
            Check("the vault door exists and stays locked", vault && !vault.Open);
            Door.Unlock("door_vault");
            yield return Visit("station_inside");
            var lift = Object.FindObjectsByType<Lift>(FindObjectsSortMode.None);
            Lift station = null;
            foreach (var l in lift)
                if (l.name == "lift_station") station = l;
            if (!station)
            {
                Check("the station has a lift", false);
                yield break;
            }
            h.Teleport(station.transform.position+Vector3.up*.15f, 0);
            yield return Wait(.6f);
            float from = h.transform.position.y;
            station.Go();
            yield return Until(() => station.Up, 10);
            yield return Wait(.3f);
            Check($"the station lift carries the hero up ({h.transform.position.y-from:0.0} m)", h.transform.position.y-from > 4);
        }

        IEnumerator Metro()
        {
            var h = Game.Hero;
            yield return Visit("metro_core");
            Check("the metro can be used", Use.Now != null);
            Use.Now?.Do();
            yield return Until(() => World.In("metro", h.transform.position), 5);
            yield return Wait(1.2f);
            Check("the hero stands in the metro hall", World.In("metro", h.transform.position) && h.Grounded);
            yield return Shot("metro");
            h.Teleport(World.On("metro_center")+new Vector3(-2.5f, .1f, 8), 0);
            yield return Wait(.6f);
            string label = Use.Now != null ? Use.Now.Label() : "nothing";
            Use.Now?.Do();
            yield return Until(() => !World.In("metro", h.transform.position), 5);
            yield return Wait(1);
            Check($"the train arrives in another quarter ({label})", h.Grounded && Kit.Flat(h.transform.position-World.At("metro_station")).magnitude < 6);
        }

        /// <summary>One lap of the chase route with the Kestrel among the normal traffic.</summary>
        IEnumerator Escape()
        {
            var h = Game.Hero;
            var path = World.Path("chase");
            var car = Game.Car;
            car.Place(World.On("chase_start")+Vector3.up*.4f, World.Yaw("chase_start"));
            h.Teleport(World.On("chase_start")+Vector3.right*2.6f, World.Yaw("chase_start"));
            yield return Wait(.6f);
            car.Enter();
            float t = 0, done = 0, stuck = 0, mark = 0, last = World.Nearest(path, car.transform.position), worst = 0;
            int resets = 0;
            bool pictured = false;
            while (done < path.Length*.97f && t < 200)
            {
                t += Time.unscaledDeltaTime;
                Vector3 p = car.transform.position;
                float at = World.Nearest(path, p), v = car.B.linearVelocity.magnitude;
                float step = Mathf.Repeat(at-last+path.Length*.5f, path.Length)-path.Length*.5f;
                if (Mathf.Abs(step) < 60) done += step;
                last = at;
                worst = Mathf.Max(worst, Kit.Flat(World.Along(path, at, out _)-p).magnitude);
                Vector3 l = car.transform.InverseTransformPoint(World.Along(path, at+8+v*.5f, out _));
                Vector3 far = car.transform.InverseTransformPoint(World.Along(path, at+16+v*1.3f, out _));
                float bend = Mathf.Abs(Mathf.Atan2(far.x, far.z));
                float want = Mathf.Lerp(24, 8, bend*1.6f);
                if (done > mark+4)
                {
                    mark = done;
                    stuck = 0;
                }
                else stuck += Time.unscaledDeltaTime;
                if (stuck > 5)      // blocked by traffic, or circling after a bump: this simple driver does not reverse
                {
                    stuck = 0;
                    resets++;
                    Vector3 to = World.Along(path, at+14, out var d);
                    car.Place(to, Mathf.Atan2(d.x, d.z)*Mathf.Rad2Deg);
                }
                float steer = Mathf.Clamp(Mathf.Atan2(l.x, l.z)*1.7f, -1, 1);
                Controls.AutoMove = new Vector2(steer, v < want ? 1 : -.6f);
                if (!pictured && done > path.Length*.45f)
                {
                    pictured = true;
                    yield return Shot("chase_route");
                }
                yield return null;
            }
            Controls.LetGo();
            Check($"the chase route can be driven ({done:0} of {path.Length:0} m in {t:0} s, up to {worst:0.0} m off the line, {resets} times held up)", done >= path.Length*.97f && resets < 4);
            if (Vehicle.Now) Vehicle.Now.Exit();
            yield return Wait(1);
        }

        IEnumerator Gorge()
        {
            var h = Game.Hero;
            h.Change(Form.Suit, true);
            yield return Visit("tech_center");
            h.TakeOff();
            Vector3 start = h.transform.position;
            yield return Fly(start+Vector3.up*75, 6, 14);
            yield return Fly(World.At("gorge_center")+Vector3.up*50, 12, 45);
            Check("the hero reaches the Sunder Gorge in flight", World.In("gorge", h.transform.position));
            yield return Shot("gorge_air");
            yield return Fly(World.At("gorge_scar")+Vector3.up*6, 7, 40);
            Check("the hero reaches the island of the scar", (h.transform.position-World.At("gorge_scar")).magnitude < 12);
            yield return Shot("gorge_scar");
            foreach (var a in new[] { "gorge_start", "gorge_bridge_1", "gorge_camp", "gorge_shrine", "gorge_isle_1", "gorge_lookout" })
            {
                yield return Visit(a);
                Check($"{a}: hero stands", h.Grounded && Mathf.Abs(h.transform.position.y-World.At(a).y) < 1.5f);
                if (a == "gorge_bridge_1") yield return Shot("gorge_bridge");
            }
            yield return Wind();
            yield return Shard();
        }

        /// <summary>The rising air has to carry a hero who does nothing.</summary>
        IEnumerator Wind()
        {
            var h = Game.Hero;
            h.Change(Form.Civilian, true);
            yield return Visit("gorge_updraft_1");
            float low = World.At("gorge_updraft_1").y, top = low, t = 0;
            while (t < 6)
            {
                t += Time.unscaledDeltaTime;
                top = Mathf.Max(top, h.transform.position.y);
                yield return null;
            }
            Check($"rising air lifts the hero ({top-low:0} m)", top-low > 35);
        }

        IEnumerator Shard()
        {
            int before = SunderGorge.Found;
            yield return Visit("gorge_secret_1");
            var use = Use.Now;
            Check("the first shard can be reached", use != null);
            use?.Do();
            yield return Wait(.5f);
            Check("a found shard counts once", SunderGorge.Found == before+1 && Use.Now != use);
        }
    }
}
