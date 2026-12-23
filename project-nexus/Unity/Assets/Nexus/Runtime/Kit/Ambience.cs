using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// Near sounds of the place, on top of the wide beds of city and wilderness in World/Look.cs: water laps where there is water within earshot, and
    /// it blows on roofs and towers. One ray every tenth of a second looks around, so this costs next to nothing.
    /// </summary>
    public sealed class Ambience : MonoBehaviour
    {
        readonly bool[] wet = new bool[8];
        AudioSource water, height;
        float next;
        int at;

        public static void Create(Transform root) => Kit.Child(root, "Ambience").gameObject.AddComponent<Ambience>();
        void Start()
        {
            water = Sfx.Loop("water_loop", transform, 5, true);
            height = Sfx.Loop("wind_loop", transform, 5, true);
            height.name = "loop_height";
            height.pitch = .72f;        // slower than the wind of a flight
        }
        static bool City(Vector3 p) => Kit.Flat(p).sqrMagnitude < 420*420 && !VoxelZone.Inside;
        /// <summary>Is the open sea or a canal below this point?</summary>
        public static bool Wet(Vector3 p) => City(p) && p.y > World.Water && !Physics.Raycast(p, Vector3.down, p.y-World.Water+.4f, L.Sight, QueryTriggerInteraction.Ignore);

        void Update()
        {
            if (!Cam.View || !World.Ready) return;
            Vector3 p = Cam.View.transform.position;
            float dt = Time.unscaledDeltaTime;
            if ((next -= dt) < 0)
            {
                next = .1f;
                at = (at+1)%wet.Length;
                wet[at] = p.y < 60 && Wet(p+Quaternion.Euler(0, at*45, 0)*Vector3.forward*(at%2 == 0 ? 8 : 17)+Vector3.up*2);
            }
            int n = 0;
            foreach (bool w in wet) if (w) n++;
            var h = Game.Hero;
            float near = Mathf.InverseLerp(50, 5, p.y-World.Water)*Mathf.Min(1, n/3f);
            float up = City(p) && h && !h.Flying ? Mathf.InverseLerp(14, 95, p.y) : 0;
            Level(water, near*.55f, dt);
            Level(height, up*.32f, dt);
        }
        static void Level(AudioSource s, float v, float dt) => s.volume = Mathf.MoveTowards(s.volume, v*Sfx.Effects, dt*.5f);
    }
}
