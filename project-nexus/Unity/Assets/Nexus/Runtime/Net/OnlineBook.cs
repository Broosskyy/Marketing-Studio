using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace Nexus
{
    /// <summary>
    /// What this computer remembers about servers: address, fingerprint of the key and the secret of the own guest account there.
    /// Kept apart from the save file of the single player game.
    /// </summary>
    [Serializable]
    public sealed class OnlineBook
    {
        public const int Port = 27960;

        [Serializable]
        public class Entry
        {
            public string address, key, account, secret;
        }

        public string name = "Courier", last = "127.0.0.1";
        public List<Entry> servers = new List<Entry>();
        public string Name => string.IsNullOrEmpty(name) ? "Courier" : name;
        static string File_ => Path.Combine(Application.persistentDataPath, Game.Auto ? $"nexus_online_auto_{Walkthrough.Tag}.json" : "nexus_online.json");

        public static OnlineBook Load()
        {
            try
            {
                if (File.Exists(File_)) return JsonUtility.FromJson<OnlineBook>(File.ReadAllText(File_)) ?? new OnlineBook();
            }
            catch (Exception e)
            {
                Debug.LogWarning("Nexus: list of servers is not readable ("+e.Message+")");
            }
            return new OnlineBook();
        }

        public void Save()
        {
            try
            {
                string t = File_+".tmp";
                File.WriteAllText(t, JsonUtility.ToJson(this));
                if (File.Exists(File_)) File.Delete(File_);
                File.Move(t, File_);
            }
            catch (Exception e)
            {
                Debug.LogWarning("Nexus: list of servers could not be stored ("+e.Message+")");
            }
        }

        /// <summary>Host and port of an address. Knows [::1]:27960, name:port and plain names.</summary>
        public static void Split(string address, out string host, out int port)
        {
            string a = (address ?? "").Trim();
            port = Port;
            host = a;
            int k = a.LastIndexOf(':');
            if (k < 0 || a.IndexOf(':') != k && !a.StartsWith("[") || a.EndsWith("]"))
            {
                host = a.Trim('[', ']');
                return;
            }
            if (!int.TryParse(a.Substring(k+1), out port) || port < 1 || port > 65535) port = Port;
            host = a.Substring(0, k).Trim('[', ']');
        }

        public Entry For(string address)
        {
            Split(address, out string host, out int port);
            string key = (host+":"+port).ToLowerInvariant();
            foreach (var e in servers) if (e.address == key) return e;
            var n = new Entry { address = key };
            servers.Add(n);
            return n;
        }

        /// <summary>Starts a new account at a server. The old entry stays in the file under another name.</summary>
        public void Renew(string address)
        {
            For(address).address += " (until "+DateTime.UtcNow.ToString("yyyy-MM-dd HH:mm:ss")+")";
            Save();
        }
    }
}
