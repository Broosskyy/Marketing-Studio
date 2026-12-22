using System.Collections.Generic;
using UnityEngine;

namespace Nexus
{
    /// <summary>Small keyed pool. Objects are parked inactive below one root and handed out again.</summary>
    public static class Pool
    {
        static readonly Dictionary<string, Stack<GameObject>> free = new Dictionary<string, Stack<GameObject>>();
        static Transform root;
        public static int Made { get; private set; }
        public static int Reused { get; private set; }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset()
        {
            free.Clear();
            root = null;
            Made = Reused = 0;
        }

        public static GameObject Take(string key, System.Func<GameObject> make)
        {
            if (free.TryGetValue(key, out var s))
                while (s.Count > 0)
                {
                    var o = s.Pop();
                    if (!o) continue;
                    Reused++;
                    o.SetActive(true);
                    return o;
                }
            Made++;
            var fresh = make();
            fresh.transform.SetParent(Root, true);
            return fresh;
        }

        public static void Give(string key, GameObject o)
        {
            if (!o) return;
            if (!free.TryGetValue(key, out var s)) free[key] = s = new Stack<GameObject>();
            if (s.Count > 60)
            {
                Object.Destroy(o);
                return;
            }
            o.SetActive(false);
            s.Push(o);
        }

        static Transform Root
        {
            get
            {
                if (!root) root = new GameObject("pool").transform;
                return root;
            }
        }
    }
}
