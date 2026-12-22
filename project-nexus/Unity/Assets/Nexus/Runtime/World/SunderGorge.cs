using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Play in the Sunder Gorge: rising air that carries the hero up to the islands, and five hidden Fold shards.</summary>
    public sealed class SunderGorge : MonoBehaviour
    {
        public const int Shards = 5;
        const float Radius = 4.5f, Height = 70, Lift = 24, Near = 260;
        const int Credits = 150, Experience = 120, AllCredits = 1000;
        readonly List<Vector3> winds = new List<Vector3>();
        readonly Transform[] shards = new Transform[Shards];
        float puff;

        public static void Create(Transform root)
        {
            var g = new GameObject("Gorge").AddComponent<SunderGorge>();
            g.transform.SetParent(root, false);
            g.Fill();
        }

        static string Key(int i) => "gorge_shard_"+(i+1);

        public static int Found
        {
            get
            {
                int n = 0;
                for (int i = 0; i < Shards; i++)
                {
                    if (Game.Profile.Flag(Key(i))) n++;
                }
                return n;
            }
        }

        void Fill()
        {
            for (int i = 1; World.Has("gorge_updraft_"+i); i++) winds.Add(World.At("gorge_updraft_"+i));
            for (int i = 0; i < Shards; i++)
            {
                string anchor = "gorge_secret_"+(i+1);
                if (!World.Has(anchor)) continue;
                int k = i;
                Vector3 p = World.At(anchor);
                var m = Kit.Spawn("city/gorge_shard", transform);
                m.transform.position = p+Vector3.up*.9f;
                shards[i] = m.transform;
                Use.Add(p+Vector3.up*.9f, 3.2f, "Take the Fold shard", () => Take(k), () => !Game.Profile.Flag(Key(k)));
            }
        }

        void Take(int i)
        {
            if (!Game.Profile.Raise(Key(i))) return;
            Game.Profile.Earn(Credits);
            Game.Profile.Learn(Experience);
            Vector3 p = shards[i].position;
            Fx.Shell(p, .5f, 5, .5f, Fx.Violet, Fx.Teal);
            Fx.Emit(Puff.Spark, p, Vector3.up, 1, 40, 9, .14f, 1, Fx.Violet, .4f);
            int n = Found;
            if (n == Shards)
            {
                Game.Profile.Earn(AllCredits);
                Hud.Banner(Loc.T("ALL SHARDS FOUND"), Loc.T("Sunder Gorge"));
                Sfx.Ui("stinger_victory");
            }
            else
            {
                Hud.Note(Loc.F("Fold shards: {0} of {1}", n, Shards));
                Sfx.Ui("ui_reward");
            }
            Game.Save();
        }

        void Update()
        {
            var h = Game.Hero;
            if (!h) return;
            for (int i = 0; i < Shards; i++)
            {
                if (!shards[i]) continue;
                bool show = !Game.Profile.Flag(Key(i)) && (shards[i].position-h.Center).sqrMagnitude < Near*Near;
                if (shards[i].gameObject.activeSelf != show) shards[i].gameObject.SetActive(show);
                if (show) shards[i].Rotate(0, 50*Time.deltaTime, 0);
            }
            puff -= Time.deltaTime;
            bool blow = puff <= 0;
            if (blow) puff = .12f;
            foreach (var w in winds) Blow(w, h, blow);
        }

        /// <summary>Lifts a hero without boost inside the column; the pull fades out towards the top.</summary>
        void Blow(Vector3 w, Hero h, bool show)
        {
            Vector3 to = h.transform.position-w;
            float side = Kit.Flat(to).magnitude;
            if (show && side < 120) Fx.Emit(Puff.Glow, w+Vector3.up*Random.Range(0, Height*.6f), Vector3.up, .05f, 2, 16, .3f, 1.4f, Fx.Teal, Radius*.7f);
            if (side > Radius || to.y < -1 || to.y > Height || h.Dead || h.Riding || h.Flying) return;
            float want = Lift*Mathf.Clamp01((Height-to.y)/12);
            if (h.Grounded) h.Launch(Kit.Flat(h.Velocity)*.5f+Vector3.up*12);
            else if (h.Velocity.y < want) h.Velocity.y = Mathf.MoveTowards(h.Velocity.y, want, 70*Time.deltaTime);
        }
    }
}
