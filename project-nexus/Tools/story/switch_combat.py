"""Turns Troops.cs of the story area over to the troops and the boss of the combat area. Run it once after merging the combat area, then delete it. Usage: switch_combat.py <Troops.cs>"""
import sys
p=sys.argv[1]; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r('''    /// The one place that decides who the Cinder Syndicate sends. Human troops come from the combat area; until they are merged
    /// the armoured warden stands in for them. To switch, change the four lines in <see cref="Spawn"/>.
''','''    /// The one place that decides who the Cinder Syndicate sends.
''')
r('case Troop.Shield: return Foe.Spawn<Warden>(p, yaw);','case Troop.Shield: return Foe.Spawn<Breacher>(p, yaw);')
r('case Troop.Officer: return Foe.Spawn<Warden>(p, yaw);','case Troop.Officer: return Foe.Spawn<Engineer>(p, yaw);')
r('default: return Foe.Spawn<Warden>(p, yaw);','default: return Foe.Spawn<Trooper>(p, yaw);')
r('''    /// While it is unaware its own senses stay off.
''','''    /// While it is unaware its own senses stay off. People of the Syndicate walk and look for themselves, there the guard only listens in.
''')
r('''        Use take;
''','''        Use take;
        Human human;
''')
r('''            f.Sense = 0;
            f.Leash = 200;
            f.Duty = g.Patrol;
''','''            g.human = f as Human;
            f.Leash = 200;
            if (g.human)
            {
                new Squad { Route = posts }.Add(g.human);
                f.Home = posts[0];
            }
            else
            {
                f.Sense = 0;
                f.Duty = g.Patrol;
            }
''')
r('''            g.eye = Fx.Surface(''','''            All.Add(g);
            if (g.human) return g;
            g.eye = Fx.Surface(''')
r('''            g.eye.gameObject.AddComponent<Facing>();
            All.Add(g);
''','''            g.eye.gameObject.AddComponent<Facing>();
''')
r('''            Foe.Take(new Hit { Damage = 5000''','''            if (human)
            {
                human.Subdue();
                return;
            }
            Foe.Take(new Hit { Damage = 5000''')
r('''            Notice = 1;
            Foe.Sense = 120;
''','''            Notice = 1;
            if (human)
            {
                human.Warn(Kit.R(.2f, .9f));
                return;
            }
            Foe.Sense = 120;
''')
r('''            if (dt <= 0 || !Foe.Alive) return;
            float s = Aware''','''            if (dt <= 0 || !Foe.Alive) return;
            if (human)
            {
                Listen();
                return;
            }
            float s = Aware''')
r('''        void Patrol(float dt)
''','''        void Listen()
        {
            if (human.Mood == GuardMood.Surrender)
            {
                Gone();
                enabled = false;
                return;
            }
            if (Aware) return;
            Notice = human.Suspicion;
            if (human.Mood == GuardMood.Fight) Raise();
        }

        void Patrol(float dt)
''')
# boss
a=s.index('    /// <summary>\n    /// The Postmaster on stage.'); 
s=s[:a]+'''    /// <summary>The Postmaster on stage: what the story needs to know about the boss.</summary>
    public sealed class PostmasterStage : MonoBehaviour
    {
        public Action Fallen;
        public Action<int> Phase;
        public Foe Body => boss;
        public int Stage { get; private set; } = 1;
        public float Ratio => boss && boss.Alive ? boss.Ratio : 0;
        /// <summary>Kept for the choice in chapter four: without the engine he starts with a little less.</summary>
        public bool Drones = true;
        Postmaster boss;
        float hold;

        public static PostmasterStage Spawn(Vector3 at, float yaw, Transform parent)
        {
            var go = new GameObject("Postmaster");
            go.transform.SetParent(parent, false);
            go.transform.position = at;
            var s = go.AddComponent<PostmasterStage>();
            s.boss = Postmaster.Spawn(at, yaw);
            s.boss.Health = s.boss.Max *= Director.Level.EnemyHealth;
            s.boss.transform.SetParent(go.transform, true);
            s.boss.Fallen = () => s.Fallen?.Invoke();
            return s;
        }
        /// <summary>He hesitates for a moment and can be hit freely.</summary>
        public void Stun(float seconds) => hold = seconds;

        void Update()
        {
            float dt = Time.deltaTime;
            if (dt <= 0 || !boss || !boss.Alive) return;
            // He finishes what he is doing before he hesitates.
            if (hold > 0 && (!boss.enabled || boss.Doing == "Stalk"))
            {
                if (boss.enabled) Fx.Shell(boss.Center, 1, 5, .6f, Fx.Cyan, Fx.White);
                hold -= dt;
                boss.enabled = hold <= 0;
            }
            if (boss.Phase <= Stage) return;
            Stage = boss.Phase;
            Phase?.Invoke(Stage);
        }
    }
}
'''
open(p,'w').write(s)
