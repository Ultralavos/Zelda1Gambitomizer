using System.Collections.Generic;
using System.Drawing;

namespace GambitTracker
{
    /// <summary>An overworld's entrance screens, Armos screens and what opens which (owdata.js).</summary>
    class OwInfo
    {
        public readonly int[] Ents, Armos;
        public readonly Dictionary<string, int[]> Access;
        public OwInfo(int[] ents, int[] armos, Dictionary<string, int[]> access) { Ents = ents; Armos = armos; Access = access; }
    }

    class ItemDef
    {
        public string Id; public string[] Steps; public string[] Names;
        public ItemDef(string id, string[] steps, string[] names) { Id = id; Steps = steps; Names = names; }
    }

    class Mark
    {
        public string Id, Label, Kind, Name;
        public Mark(string id, string label, string kind, string name) { Id = id; Label = label; Kind = kind; Name = name; }
    }

    /// <summary>The tracker's fixed lists, as the web tracker's (web/tracker/tracker.js).</summary>
    static partial class Data
    {
        /// <summary>(owner 2026-12-13) every screen with Armos statues, by overworld (the ROM's layouts): never dark.</summary>
        public static readonly Dictionary<string, int[]> ArmosStatues = new Dictionary<string, int[]>
        {
            { "1q", new[] { 11, 20, 28, 34, 36, 37, 51, 52, 60, 61, 78, 116 } },
            { "gambit", new[] { 11, 20, 28, 34, 36, 37, 51, 52, 60, 61, 78, 116 } },
            { "2q", new[] { 20, 28, 34, 36, 37, 51, 52, 61, 78 } },
        };
        public static readonly ItemDef[] Items =
        {
            new ItemDef("sword", new[] { "sword1", "sword2", "sword3" }, new[] { "Wood sword", "White sword", "Magical sword" }),
            new ItemDef("bomb", new[] { "bomb" }, new[] { "Bombs" }),
            new ItemDef("boom", new[] { "boom1", "boom2" }, new[] { "Boomerang", "Magical boomerang" }),
            new ItemDef("bow", new[] { "bow" }, new[] { "Bow" }),
            new ItemDef("arrow", new[] { "arrow1", "arrow2" }, new[] { "Arrows", "Silver arrows" }),
            new ItemDef("candle", new[] { "candle1", "candle2" }, new[] { "Blue candle", "Red candle" }),
            new ItemDef("recorder", new[] { "recorder" }, new[] { "Recorder" }),
            new ItemDef("bait", new[] { "bait" }, new[] { "Bait" }),
            new ItemDef("letter", new[] { "letter" }, new[] { "Letter" }),
            new ItemDef("potion", new[] { "potion1", "potion2" }, new[] { "Blue potion", "Red potion" }),
            new ItemDef("wand", new[] { "wand" }, new[] { "Wand" }),
            new ItemDef("raft", new[] { "raft" }, new[] { "Raft" }),
            new ItemDef("book", new[] { "book1" }, new[] { "Book of Magic" }),
            new ItemDef("ring", new[] { "ring1", "ring2" }, new[] { "Blue ring", "Red ring" }),
            new ItemDef("ladder", new[] { "ladder" }, new[] { "Ladder" }),
            new ItemDef("magickey", new[] { "magickey" }, new[] { "Magic key" }),
            new ItemDef("bracelet", new[] { "bracelet" }, new[] { "Power bracelet" }),
            new ItemDef("shield", new[] { "shield" }, new[] { "Magical shield" }),
        };

        // the overworld's marks: id, label on the map, kind (its colour), name
        public static readonly List<Mark> Marks = MakeMarks();
        static List<Mark> MakeMarks()
        {
            var m = new List<Mark>();
            for (int n = 1; n <= 9; n++) m.Add(new Mark("L" + n, n.ToString(), "lvl", "Level " + n));
            foreach (var c in new[] { "A", "B", "C", "D" }) m.Add(new Mark("S" + c, c, "shr", "Shrine " + c));
            m.Add(new Mark("shop", "SHOP", "shop", "Shop"));
            m.Add(new Mark("relic", "REL", "upg", "Relic shop"));
            m.Add(new Mark("book", "BOOK", "upg", "Book old man"));
            m.Add(new Mark("potion", "POT", "shop", "Potion shop"));
            m.Add(new Mark("hint", "HINT", "hint", "Hint"));
            m.Add(new Mark("take", "TAKE", "hint", "Take any"));
            m.Add(new Mark("gamble", "$?", "dice", "Money game"));
            m.Add(new Mark("sec1", "¢", "sec", "Small secret"));
            m.Add(new Mark("sec2", "$$", "sec", "Medium secret"));
            m.Add(new Mark("sec3", "$", "sec", "Large secret"));
            m.Add(new Mark("secq", "?", "sec", "Secret, not taken"));
            m.Add(new Mark("rupee", "$", "misc", "Secret rupees"));
            // (owner 2026-12-13) the two triforce caves: 3-5 pieces (the white sword's) and 6-8 (the magical sword's)
            m.Add(new Mark("tri35", "3-5", "tri", "Triforce cave (3-5 pieces)"));
            m.Add(new Mark("tri68", "6-8", "tri", "Triforce cave (6-8 pieces)"));
            m.Add(new Mark("armos", "ARM", "arm", "Armos item"));
            m.Add(new Mark("door", "DOOR", "door", "Door repair"));
            m.Add(new Mark("road", "ROAD", "road", "Any Road"));
            // (owner 2026-12-13) the four Any Roads, each numbered once (picked from the road's own box)
            for (int n = 1; n <= 4; n++) m.Add(new Mark("road" + n, "R" + n, "road", "Any Road " + n));
            m.Add(new Mark("wood", "SWORD", "fixed", "Wood sword cave"));
            m.Add(new Mark("coast", "COAST", "coast", "Coast item"));
            m.Add(new Mark("wsw", "WSW", "fixed", "White sword cave"));
            m.Add(new Mark("msw", "MSW", "fixed", "Magical sword cave"));
            m.Add(new Mark("letter", "LTR", "hint", "Letter cave"));
            return m;
        }
        public static Mark MarkOf(string id) { foreach (var m in Marks) if (m.Id == id) return m; return null; }

        public static Color KindColor(string kind)
        {
            switch (kind)
            {
                case "lvl": return Color.FromArgb(224, 64, 48);
                case "shr": return Color.FromArgb(160, 96, 224);
                case "shop": return Color.FromArgb(48, 144, 224);
                case "upg": return Color.FromArgb(232, 168, 32);
                case "hint": return Color.FromArgb(96, 176, 96);
                case "sec": case "misc": return Color.FromArgb(64, 168, 160);
                case "tri": return Color.FromArgb(240, 140, 30);
                case "dice": return Color.FromArgb(200, 200, 200);
                case "door": return Color.FromArgb(150, 110, 70);
                case "road": return Color.FromArgb(120, 120, 200);
                case "coast": return Color.FromArgb(40, 120, 200);
                default: return Color.FromArgb(200, 200, 120);
            }
        }

        public static readonly string[] Dungeons = { "1", "2", "3", "4", "5", "6", "7", "8", "9", "A", "B", "C", "D" };
        public static bool IsShrine(string k) { return k.Length == 1 && k[0] >= 'A' && k[0] <= 'D'; }

        // the Choose Wisely old men's items (picture, name)
        public static readonly string[,] OldManItems =
        {
            { "boom1", "Boomerang" }, { "candle1", "Blue candle" }, { "bait", "Bait" }, { "bracelet", "Power bracelet" },
            { "raft", "Raft" }, { "sword1", "Wood sword" }, { "sword2", "White sword" }, { "bow", "Bow" }, { "arrow1", "Arrows" },
            { "wand", "Wand" }, { "ladder", "Ladder" }, { "recorder", "Recorder" }, { "book1", "Book of Magic" },
            { "ring1", "Blue ring" }, { "candle2", "Red candle" }, { "shield", "Magical shield" }, { "key", "Key" },
            { "bomb", "Bomb pack" }, { "heart", "Pity heart" }, { "boom2", "Magical boomerang" }, { "arrow2", "Silver arrows" },
            { "sword3", "Magical sword" }, { "ring2", "Red ring" }, { "magickey", "Magic key" }, { "potion2", "Red potion" },
            { "bombs", "Bomb upgrade" },
        };

        // a room's kind (right-click): id, name
        public static readonly string[,] RoomKinds =
        {
            { "blank", "Plain room" }, { "E", "Entrance" }, { "O", "Old man" }, { "stair", "Item stairs" },
            { "n1", "Stairs 1" }, { "n2", "Stairs 2" }, { "n3", "Stairs 3" }, { "n4", "Stairs 4" }, { "n5", "Stairs 5" },
            { "n6", "Stairs 6" }, { "n7", "Stairs 7" }, { "n8", "Stairs 8" }, { "q", "? (maybe stairs)" },
            { "vmoat", "Vertical moat" }, { "hmoat", "Horizontal moat" }, { "hmoat2", "Double horizontal moat" },
            { "chevy", "Chevy moat" }, { "circle", "Circle moat" }, { "tmoat", "T moat" }, { "lava", "Lava moat (2Q 6)" },
            { "hchute", "Horizontal chute" }, { "vchute", "Vertical chute" },
            { "ganon", "Ganon's room" }, { "zelda", "Zelda's room" }, { "x", "Remove room" },
        };
        public static string RoomKindName(string id)
        {
            for (int i = 0; i < RoomKinds.GetLength(0); i++) if (RoomKinds[i, 0] == id) return RoomKinds[i, 1];
            return id;
        }

        // a room's item (mouse wheel down) and enemy (wheel up): id, picture, name
        public static readonly string[,] RoomItems =
        {
            { "map", "map", "Map" }, { "compass", "compass", "Compass" }, { "key", "key", "Key" }, { "bomb", "bombs", "Bomb" },
            { "tri", "triforce", "Triforce" }, { "potion", "potion1", "Potion" }, { "rupee5", "rupee", "5 rupees" }, { "I", null, "Item" },
        };
        public static readonly string[,] RoomEnemies =
        {
            { "dig", "en_digdogger", "Digdogger" }, { "gohma", "en_gohma", "Blue Gohma" }, { "gleeok", "en_gleeok", "Gleeok" },
            { "wiz", "en_wizzrobe", "Blue Wizzrobes" }, { "nut", "en_darknut", "Blue Darknuts" }, { "dod", "en_dodongo", "Dodongos" },
            { "patra", "en_patra_main", "Patra" },
        };

        // doors: 1 green, 2 yellow, 3 dark blue, 4 red, 5 purple; 9 a wall (a thin red line)
        public static readonly Color[] DoorColors =
        {
            Color.Empty, Color.FromArgb(64, 200, 80), Color.FromArgb(240, 200, 40), Color.FromArgb(40, 60, 170),
            Color.FromArgb(220, 50, 50), Color.FromArgb(160, 70, 200),
        };
        public const int WallDoor = 9;
        public static readonly int[] WheelDoors = { 2, 3, 5, 4 };

        public static readonly string[,] OwModes = { { "gambit", "Gambit" }, { "1q", "1Q" }, { "2q", "2Q" }, { "chaos", "Chaos" } };

        /// <summary>An item a room or prize can hold (the item deck's: every item step, the filler too).</summary>
        public static readonly string[,] FindItems = MakeFinds();
        static string[,] MakeFinds()
        {
            var l = new List<string[]>();
            foreach (var it in Items) if (it.Id != "bomb") for (int i = 0; i < it.Steps.Length; i++) l.Add(new[] { it.Steps[i], it.Names[i] });
            l.Add(new[] { "bomb", "Bomb pack" }); l.Add(new[] { "key", "Key" }); l.Add(new[] { "rupee", "Rupees" });
            l.Add(new[] { "heart", "Heart container" }); l.Add(new[] { "bombs", "Bomb upgrade" });
            var a = new string[l.Count, 2];
            for (int i = 0; i < l.Count; i++) { a[i, 0] = l[i][0]; a[i, 1] = l[i][1]; }
            return a;
        }
        /// <summary>A lasting item (one of a kind: once picked, not offered again): every item step but the potions.</summary>
        public static bool Lasting(string img)
        {
            if (img == "potion1" || img == "potion2") return false;
            foreach (var it in Items) if (System.Array.IndexOf(it.Steps, img) >= 0) return true;
            return false;
        }
        // item stairs per level (the most either quest has: 1Q's and 2Q's cellars)
        public static readonly int[] StairsOf = { 1, 0, 1, 1, 2, 1, 2, 2 };

        // (Chaos) the screens with two versions (middle-click flips the picture: img/flip/NAME_1q / _2q), and those that
        // flip together: the Raft Isle (D8, D9, E8) and the East Island (C16, C15, D15)
        public static readonly Dictionary<int, string> Flips = new Dictionary<int, string>
        {
            { 11, "A12" }, { 116, "H5" }, { 60, "D13" }, { 34, "C3" }, { 41, "C10" }, { 4, "A5" },
            { 55, "D8" }, { 56, "D9" }, { 71, "E8" }, { 47, "C16" }, { 46, "C15" }, { 62, "D15" },
        };
        public static readonly int[][] FlipSets = { new[] { 55, 56, 71 }, new[] { 47, 46, 62 } };
        public const int Coast = 95;

        // (owner 2026-12-13) what opens which entrances (the bar under the overworld): id, picture (null: OPEN), name
        public static readonly string[,] Access =
        {
            { "open", null, "Open caves, gravestones and the Armos' stairs" }, { "bomb", "bombs", "Bomb walls" },
            { "candle1", "candle1", "Bushes the blue candle burns" }, { "candle2", "candle2", "Bushes to burn (red candle: all of them)" },
            { "bracelet", "bracelet", "Rocks to push (power bracelet)" }, { "recorder", "recorder", "The recorder's secrets" },
            { "raft", "raft", "Docks (raft)" }, { "ladder", "ladder", "Across the water (ladder; and a bomb)" },
        };
        public static bool CanOpen(State s, string id)
        {
            switch (id)
            {
                case "open": return true;
                case "bomb": return s.Has("bomb");
                case "candle1": return s.Has("candle");
                case "candle2": return s.Has("candle", 2);
                case "bracelet": return s.Has("bracelet");
                case "recorder": return s.Has("recorder");
                case "raft": return s.Has("raft");
                case "ladder": return s.Has("ladder") && s.Has("bomb");
            }
            return false;
        }

        // (owner 2026-12-13) BLOCKED: what stopped Link in a level (three boxes beside its map)
        public static readonly string[,] Blockers =
        {
            { "ladder", "Ladder" }, { "recorder", "Recorder" }, { "bow", "Bow" }, { "key", "Key" }, { "bomb", "Bomb" },
            { "sword1", "Combat" }, { "bait", "Bait" },
        };

        public static string ScreenName(int s) { return "ABCDEFGH"[s >> 4].ToString() + ((s & 15) + 1); }
        public static string RoomName(int i) { return "ABCDEFGH"[i >> 3].ToString() + ((i & 7) + 1); }

        // what each relic needs before it's offered (gambit.relics); the Divining Rod and the Boomstick never both
        public static bool RelicOffered(State s, int i)
        {
            string need = i < RelicNeeds.Length ? RelicNeeds[i] : null;     // (a branch's list may be shorter)
            bool ok;
            switch (need)
            {
                case "sword": ok = s.Has("sword"); break;
                case "bombs": ok = s.Has("bomb"); break;
                case "boomerang": ok = s.Has("boom"); break;
                case "wand": ok = s.Has("wand"); break;
                case "candle": ok = s.Has("candle"); break;
                case "bow": ok = s.Has("bow"); break;
                case "bombup": ok = s.BombMax > 8; break;
                default: ok = true; break;
            }
            int rod = System.Array.IndexOf(RelicNames, "Divining Rod"), stick = System.Array.IndexOf(RelicNames, "Boomstick");
            if (i == rod && s.Relic(stick) == 2) ok = false;
            if (i == stick && s.Relic(rod) == 2) ok = false;
            return ok;
        }
    }
}
