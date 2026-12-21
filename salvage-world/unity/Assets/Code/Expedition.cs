using System;
using System.Collections.Generic;

namespace Kranich
{
    // One session owns the warehouse. Only the pack and carrier belong to a run.
    public sealed class Expedition
    {
        public const int Core = 10, Capacity = 12;
        public const double Hold = 1.6;
        public static readonly string[] Names = { "Kupferdraht", "Solarglas", "Filter", "Servomotor",
            "Datentape", "Leuchtalgen", "Dichtungen", "Titanschrott", "Keramik", "Linsen", "Reaktorkern" };
        public static readonly int[] Prices = { 14,21,17,38,29,22,14,32,18,30,180 };
        public readonly List<int> Pack = new List<int>();
        public readonly int[] Warehouse = new int[11];
        public int Credits { get; private set; }
        public int Runs { get; private set; }
        public bool Carrying { get; private set; }
        public bool Blade { get; private set; }
        public float Health { get; private set; } = 100;
        public float Repair, Pulse, Shot;
        public double Progress { get; private set; }
        public bool Loaded => Carrying || Pack.Count > 0;
        public int Value {
            get {
                int sum = 0;
                for (int i=0; i<Warehouse.Length; ++i) sum += Warehouse[i]*Prices[i];
                return sum;
            }
        }
        public bool Take(int id)
        {
            if (id<0 || id>Core || Carrying) return false;
            if (id == Core) Carrying = true;
            else if (Pack.Count < Capacity) Pack.Add(id);
            else return false;
            return true;
        }
        public void Release() { Carrying = false; Progress = 0; }
        public bool Secure(bool holdingAtExit, double seconds)
        {
            Progress = holdingAtExit && Loaded ? Progress + Math.Max(0, seconds) : 0;
            if (Progress + 1e-7 < Hold) return false;
            foreach (int id in Pack) Warehouse[id]++;
            if (Carrying) Warehouse[Core]++;
            Runs++;
            Reset();
            return true;
        }
        public void Reset()
        {
            Pack.Clear();
            Release();
            Health = 100;
            Pulse = Shot = Repair = 0;
        }
        public int Sell()
        {
            int amount = Value;
            Credits += amount;
            Array.Clear(Warehouse,0,Warehouse.Length);
            return amount;
        }
        public void Tick(float dt, bool safe)
        {
            Pulse = Math.Max(0,Pulse-dt);
            Repair = Math.Max(0,Repair-dt);
            Shot = Math.Max(0,Shot-dt);
            if (safe) Health = Math.Min(100,Health+7*dt);
        }
        public bool Damage(bool ranged, bool safe, bool dodge)
        {
            if (safe || dodge) return false;
            Health = Math.Max(0, Health-(ranged ? 9 : 13));
            return true;
        }
        public bool Heal()
        {
            if (Carrying || Repair>0 || Health>=100) return false;
            Health = Math.Min(Health+45,100);
            Repair = 15;
            return true;
        }
        public bool Blast()
        {
            if (Carrying || Pulse>0) return false;
            Pulse = 8;
            return true;
        }
        public void Equip() { if (!Carrying) Blade = !Blade; }
        public int Attack()
        {
            if (Carrying || Shot>0) return 0;
            Shot = Blade ? .49f : .173f;
            return Blade ? 42 : 24;
        }
    }
}
