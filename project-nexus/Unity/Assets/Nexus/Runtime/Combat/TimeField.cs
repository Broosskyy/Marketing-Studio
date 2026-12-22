using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>A bubble in which enemies and their shots crawl. The hero is not affected.</summary>
    public sealed class TimeField : MonoBehaviour
    {
        const float Slow = .14f;
        static readonly List<TimeField> all = new List<TimeField>();
        float age, life, radius;
        Transform shell;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() => all.Clear();

        public static bool Any => all.Count > 0;
        /// <summary>Speed of time for hostile things at this place.</summary>
        public static float Rate(Vector3 p)
        {
            foreach (var f in all)
                if (f && (f.transform.position-p).sqrMagnitude < f.radius*f.radius) return Slow;
            return 1;
        }

        public static TimeField Open(Vector3 p, float radius, float seconds)
        {
            var f = new GameObject("time field").AddComponent<TimeField>();
            f.transform.position = p;
            f.radius = radius;
            f.life = seconds;
            f.shell = Fx.Surface(f.transform, Fx.Sphere, 17, Fx.Violet, Kit.Hex("#2A2C8C"), new Vector4(0, .2f, 1, 0), .5f).transform;
            f.shell.localScale = Vector3.one*.2f;
            all.Add(f);
            Fx.Warp(p, radius*2.4f, .6f, -.08f);
            Sfx.Play("time_slow_in", p, 1, 1, 14);
            return f;
        }

        void Update()
        {
            float dt = Time.deltaTime;
            age += dt;
            float k = Mathf.Min(Kit.OutBack(age*2.4f), Kit.Ease((life-age)*3));
            shell.localScale = Vector3.one*radius*Mathf.Max(.02f, k);
            shell.Rotate(0, 9*dt, 0);
            if (Kit.Chance(dt*22))
                Fx.Emit(Puff.Glow, transform.position+Random.onUnitSphere*radius*Kit.R(.2f, .95f), Vector3.up, .4f, 1, .25f, .14f, 1.8f, Fx.Violet);
            if (age < life) return;
            Sfx.Play("time_slow_out", transform.position, .8f, 1, 10);
            Destroy(gameObject);
        }
        void OnDestroy() => all.Remove(this);
    }
}
