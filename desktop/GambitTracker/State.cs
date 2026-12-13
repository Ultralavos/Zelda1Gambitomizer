using System;
using System.Collections.Generic;
using System.IO;
using System.Web.Script.Serialization;

namespace GambitTracker
{
    public class OldMan { public bool Found; public string Item; }

    public class Room
    {
        public int R;          // 0 none, 1 a room, 2 cleared
        public string M;       // "E" the entrance, "O" the old man
        public string K;       // its kind (a moat, stairs, a number...)
        public string It;      // its item
        public string En;      // its enemy
        [ScriptIgnore] public bool Empty { get { return R == 0 && M == null && K == null && It == null && En == null; } }
    }

    /// <summary>A level's / shrine's boxes beside its map (owner 2026-12-13): its item rooms' finds, a shrine's prize,
    /// Level 9's Ganon and Zelda.</summary>
    public class Side
    {
        public string Pot, Box, Prize;     // the heart room's item, the boomerang room's (levels 1-2), a shrine's prize
        public List<string> St = new List<string> { null, null };   // the item stairs'
        public bool Ganon, Zelda;
        public List<string> Blk = new List<string> { null, null, null };   // (owner 2026-12-13) BLOCKED: what stopped Link
    }

    public class Dungeon
    {
        public string Name = "";
        public bool Done;
        public Dictionary<string, Room> Cells = new Dictionary<string, Room>();
        public Dictionary<string, int> Doors = new Dictionary<string, int>();
    }

    /// <summary>A run: everything marked, kept in %APPDATA%\GambitTracker\run.json as it changes.</summary>
    public class State
    {
        public Dictionary<string, int> Items = new Dictionary<string, int>();
        public int Hearts = 3;
        // (owner 2026-12-13) the bombs Link can carry: 8 to 32, each bomb upgrade the seed's amount (+2 to +6: asked at
        // the first, then added by itself)
        public int BombMax = 8, BombStep;
        public int BombUps;                // (older saves' count: read once into BombMax)
        public List<int> Tri = new List<int>();
        public List<string> Shrines = new List<string>();
        public Dictionary<string, OldMan> OldMen = new Dictionary<string, OldMan>();
        public Dictionary<string, int> Relics = new Dictionary<string, int>();
        public string Owm = "gambit";
        public Dictionary<string, string> Ow = new Dictionary<string, string>();
        public Dictionary<string, bool> OwX = new Dictionary<string, bool>();
        public Dictionary<string, bool> Flip = new Dictionary<string, bool>();
        // (owner 2026-12-13) what Link bought at a shop screen (an item picture, or "rel_NN" a relic); the triforce
        // caves' pieces asked and items ("35", "68"); the coast item
        public Dictionary<string, string> Buy = new Dictionary<string, string>();
        public Dictionary<string, int> CaveN = new Dictionary<string, int>();
        public Dictionary<string, string> CaveItem = new Dictionary<string, string>();
        public string Coast;
        // (owner 2026-12-13) the entrance gates lit under the overworld ("avail": everything Link can open now), and
        // what Link could open when last looked (an item got lights its gate by itself)
        public List<string> AccHeld = new List<string>();
        public Dictionary<string, bool> AccHad = new Dictionary<string, bool>();   // (Chaos: a screen showing its 2Q version)
        public Dictionary<string, Dungeon> Dun = new Dictionary<string, Dungeon>();
        public Dictionary<string, Side> Sides = new Dictionary<string, Side>();
        public string Cur = "1";
        public string Notes = "";
        public long TimerMs;               // the time run up while paused
        public long TimerStart;            // DateTime.UtcNow ticks it was started (0: stopped)
        public bool OptGambitomized = true, OptShrines = true, OptRelics = true, ShowAllRelics;
        public bool TallLayout;            // (owner 2026-12-13: the tall layout)

        public int Item(string id) { int v; return Items.TryGetValue(id, out v) ? v : 0; }
        public bool Has(string id, int n = 1) { return Item(id) >= n; }
        public int Relic(int i) { int v; return Relics.TryGetValue(i.ToString(), out v) ? v : 0; }
        public string OwMark(int s) { string v; return Ow.TryGetValue(s.ToString(), out v) ? v : null; }
        public bool OwDone(int s) { bool v; return OwX.TryGetValue(s.ToString(), out v) && v; }
        public OldMan OM(int n)
        {
            OldMan o;
            if (!OldMen.TryGetValue(n.ToString(), out o)) { o = new OldMan(); OldMen[n.ToString()] = o; }
            return o;
        }
        public Side SideOf(string k)
        {
            Side d;
            if (!Sides.TryGetValue(k, out d)) { d = new Side(); Sides[k] = d; }
            while (d.St.Count < 2) d.St.Add(null);
            while (d.Blk.Count < 3) d.Blk.Add(null);
            return d;
        }

        /// <summary>(owner 2026-12-13) the lasting items already picked somewhere (an old man, an item room, a prize):
        /// not offered again in the other pickers. Potions, keys, bombs and such can come more than once.</summary>
        public HashSet<string> Taken()
        {
            var t = new HashSet<string>();
            Action<string> add = img => { if (img != null && Data.Lasting(img)) t.Add(img); };
            foreach (var o in OldMen.Values) add(o.Item);
            foreach (var sd in Sides.Values) { add(sd.Pot); add(sd.Box); add(sd.Prize); foreach (var x in sd.St) add(x); }
            foreach (var x in Buy.Values) add(x);
            foreach (var x in CaveItem.Values) add(x);
            add(Coast);
            return t;
        }

        public Dungeon D(string k)
        {
            Dungeon d;
            if (!Dun.TryGetValue(k, out d)) { d = new Dungeon(); Dun[k] = d; }
            return d;
        }

        /// <summary>An item taken (from an old man, a shop): the inventory up to it, never down.</summary>
        public void Give(string img)
        {
            if (img == "bombs") { if (BombStep > 0) BombMax = Math.Min(32, BombMax + BombStep); return; }
            foreach (var it in Data.Items)
            {
                int k = Array.IndexOf(it.Steps, img);
                if (k >= 0) { Items[it.Id] = Math.Max(Item(it.Id), k + 1); return; }
            }
        }

        [ScriptIgnore] public TimeSpan Elapsed
        {
            get
            {
                long ms = TimerMs;
                if (TimerStart != 0) ms += (long)(DateTime.UtcNow - new DateTime(TimerStart, DateTimeKind.Utc)).TotalMilliseconds;
                return TimeSpan.FromMilliseconds(ms);
            }
        }

        // ------------------------------------------------------------ saving
        public static string Folder
        {
            get { return Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "GambitTracker"); }
        }
        static string RunFile { get { return Path.Combine(Folder, "run.json"); } }
        static JavaScriptSerializer Json() { return new JavaScriptSerializer { MaxJsonLength = 16 * 1024 * 1024 }; }

        public static State Load()
        {
            try
            {
                if (File.Exists(RunFile))
                {
                    var s = Json().Deserialize<State>(File.ReadAllText(RunFile)) ?? new State();
                    if (s.BombUps > 0 && s.BombMax == 8) { s.BombMax = Math.Min(32, 8 + 4 * s.BombUps); s.BombUps = 0; }
                    foreach (var kv in new List<KeyValuePair<string, string>>(s.Ow))     // (older saves: tri3..tri8)
                        if (kv.Value.Length == 4 && kv.Value.StartsWith("tri"))
                        {
                            int n = kv.Value[3] - '0'; string c = n <= 5 ? "35" : "68";
                            s.Ow[kv.Key] = "tri" + c; s.CaveN[c] = n;
                        }
                    return s;
                }
            }
            catch (Exception) { /* a damaged file: a new run (the old one kept beside it) */
                try { File.Copy(RunFile, RunFile + ".bad", true); } catch (Exception) { }
            }
            return new State();
        }

        public void Save()
        {
            try
            {
                Directory.CreateDirectory(Folder);
                string tmp = RunFile + ".tmp";
                File.WriteAllText(tmp, Json().Serialize(this));
                if (File.Exists(RunFile)) File.Delete(RunFile);
                File.Move(tmp, RunFile);
            }
            catch (Exception) { /* can't save just now: the next change tries again */ }
        }

        /// <summary>A new run: the seed's options and the overworld kept, everything marked cleared.</summary>
        public State Fresh()
        {
            return new State
            {
                Owm = Owm, OptGambitomized = OptGambitomized, OptShrines = OptShrines, OptRelics = OptRelics,
                ShowAllRelics = ShowAllRelics, TallLayout = TallLayout, BombStep = BombStep,
            };
        }
    }
}
