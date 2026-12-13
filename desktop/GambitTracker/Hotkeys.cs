using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Runtime.InteropServices;
using System.Web.Script.Serialization;
using System.Windows.Forms;

namespace GambitTracker
{
    /// <summary>
    /// Global hotkeys: a low-level keyboard hook sees every key pressed, whichever window has focus (the emulator's,
    /// usually), and always passes it on - the game still gets it. A key acts on the square or room under the mouse in
    /// the tracker; with a modifier chosen (Ctrl, Shift or Alt), only while it is held.
    /// </summary>
    class KeyHook : IDisposable
    {
        const int WH_KEYBOARD_LL = 13, WM_KEYDOWN = 0x0100, WM_SYSKEYDOWN = 0x0104;
        delegate IntPtr Proc(int nCode, IntPtr wParam, IntPtr lParam);
        [DllImport("user32.dll", SetLastError = true)] static extern IntPtr SetWindowsHookEx(int idHook, Proc fn, IntPtr hMod, uint threadId);
        [DllImport("user32.dll", SetLastError = true)] static extern bool UnhookWindowsHookEx(IntPtr hhk);
        [DllImport("user32.dll")] static extern IntPtr CallNextHookEx(IntPtr hhk, int nCode, IntPtr wParam, IntPtr lParam);
        [DllImport("kernel32.dll", CharSet = CharSet.Unicode)] static extern IntPtr GetModuleHandle(string name);
        [DllImport("user32.dll")] static extern short GetAsyncKeyState(int vKey);

        readonly Proc proc;              // (kept: the hook holds a pointer to it)
        IntPtr hook = IntPtr.Zero;
        public event Action<Keys> KeyDown;

        public KeyHook()
        {
            proc = Hook;
            using (var p = Process.GetCurrentProcess())
            using (var m = p.MainModule)
                hook = SetWindowsHookEx(WH_KEYBOARD_LL, proc, GetModuleHandle(m.ModuleName), 0);
        }

        public bool Active { get { return hook != IntPtr.Zero; } }

        IntPtr Hook(int nCode, IntPtr wParam, IntPtr lParam)
        {
            if (nCode >= 0 && (wParam == (IntPtr)WM_KEYDOWN || wParam == (IntPtr)WM_SYSKEYDOWN))
            {
                var key = (Keys)Marshal.ReadInt32(lParam);
                try { if (KeyDown != null) KeyDown(key); } catch (Exception) { /* never stop the key */ }
            }
            return CallNextHookEx(hook, nCode, wParam, lParam);
        }

        public static bool Held(Keys k) { return (GetAsyncKeyState((int)k) & 0x8000) != 0; }

        public void Dispose()
        {
            if (hook != IntPtr.Zero) { UnhookWindowsHookEx(hook); hook = IntPtr.Zero; }
        }
    }

    /// <summary>The hotkeys (as the web tracker's: per group, each action a key), kept in keys.json.</summary>
    class KeyConfig
    {
        public static readonly string[] Groups = { "ow", "dun", "blk" };
        public static readonly Dictionary<string, string> GroupNames = new Dictionary<string, string>
        {
            { "ow", "Overworld (mouse on an entrance)" }, { "dun", "Dungeon map (mouse on a room)" }, { "blk", "BLOCKED boxes (mouse on one)" },
        };
        // group -> (action, name, default key)
        public static readonly Dictionary<string, List<string[]>> Acts = MakeActs();
        static Dictionary<string, List<string[]>> MakeActs()
        {
            var ow = new List<string[]>();
            for (int n = 1; n <= 9; n++) ow.Add(new[] { "L" + n, "Level " + n, "D" + n });
            foreach (var c in new[] { "A", "B", "C", "D" }) ow.Add(new[] { "S" + c, "Shrine " + c, c });
            ow.Add(new[] { "shop", "Shop", "S" }); ow.Add(new[] { "relic", "Relic shop", "U" });
            ow.Add(new[] { "door", "Door repair", "R" }); ow.Add(new[] { "X", "X it out", "X" });
            var dun = new List<string[]>();
            for (int n = 1; n <= 8; n++) dun.Add(new[] { "n" + n, "Stairs " + n, "D" + n });
            dun.Add(new[] { "stair", "Item stairs", "I" }); dun.Add(new[] { "ganon", "Ganon's room", "G" });
            dun.Add(new[] { "zelda", "Zelda's room", "Z" }); dun.Add(new[] { "hmoat", "Horizontal moat", "H" });
            dun.Add(new[] { "vmoat", "Vertical moat", "V" }); dun.Add(new[] { "circle", "Circle moat", "O" });
            dun.Add(new[] { "q", "? (maybe stairs)", "P" }); dun.Add(new[] { "chevy", "Chevy moat", "C" });
            dun.Add(new[] { "tmoat", "T moat", "T" });
            var blk = new List<string[]>
            {
                new[] { "ladder", "Ladder", "L" }, new[] { "recorder", "Recorder", "R" }, new[] { "bow", "Bow (arrows)", "A" },
                new[] { "bait", "Bait (meat)", "M" }, new[] { "bomb", "Bomb", "B" }, new[] { "key", "Key", "K" }, new[] { "sword1", "Combat", "C" },
            };
            return new Dictionary<string, List<string[]>> { { "ow", ow }, { "dun", dun }, { "blk", blk } };
        }

        public Dictionary<string, Dictionary<string, string>> Mine = new Dictionary<string, Dictionary<string, string>>();
        public string Modifier = "None";      // None, Ctrl, Shift, Alt
        public bool Enabled = true;

        public string KeyOf(string g, string act)
        {
            Dictionary<string, string> m; string k;
            if (Mine.TryGetValue(g, out m) && m.TryGetValue(act, out k)) return k;
            foreach (var a in Acts[g]) if (a[0] == act) return a[2];
            return "";
        }

        public string ActionFor(string g, Keys key)
        {
            string name = key.ToString();
            foreach (var a in Acts[g]) if (KeyOf(g, a[0]) == name) return a[0];
            return null;
        }

        /// <summary>A key for an action; another action of the group with that key is left without.</summary>
        public void Set(string g, string act, string key)
        {
            if (!Mine.ContainsKey(g)) Mine[g] = new Dictionary<string, string>();
            if (key != "")
                foreach (var a in Acts[g]) if (a[0] != act && KeyOf(g, a[0]) == key) Mine[g][a[0]] = "";
            Mine[g][act] = key;
            foreach (var a in Acts[g]) if (Mine[g].ContainsKey(a[0]) && Mine[g][a[0]] == a[2]) Mine[g].Remove(a[0]);
        }

        public bool ModifierHeld()
        {
            switch (Modifier)
            {
                case "Ctrl": return KeyHook.Held(Keys.ControlKey);
                case "Shift": return KeyHook.Held(Keys.ShiftKey);
                case "Alt": return KeyHook.Held(Keys.Menu);
                default: return !KeyHook.Held(Keys.ControlKey) && !KeyHook.Held(Keys.Menu);
            }
        }

        static string File_ { get { return Path.Combine(State.Folder, "keys.json"); } }
        public static KeyConfig Load()
        {
            try { if (File.Exists(File_)) return new JavaScriptSerializer().Deserialize<KeyConfig>(File.ReadAllText(File_)) ?? new KeyConfig(); }
            catch (Exception) { }
            return new KeyConfig();
        }
        public void Save()
        {
            try { Directory.CreateDirectory(State.Folder); File.WriteAllText(File_, new JavaScriptSerializer().Serialize(this)); }
            catch (Exception) { }
        }

        public static string Show(string k)
        {
            if (string.IsNullOrEmpty(k)) return "—";
            if (k.Length == 2 && k[0] == 'D' && char.IsDigit(k[1])) return k.Substring(1);
            if (k.StartsWith("NumPad")) return "Num " + k.Substring(6);
            return k;
        }
    }

    /// <summary>The hotkeys box: click a key, then press the new one (Backspace: none).</summary>
    class KeysForm : Form
    {
        readonly KeyConfig cfg;
        Button waiting; string wg, wa;

        public KeysForm(KeyConfig cfg)
        {
            this.cfg = cfg;
            Text = "Hotkeys"; FormBorderStyle = FormBorderStyle.FixedDialog; MaximizeBox = MinimizeBox = false;
            StartPosition = FormStartPosition.CenterParent; KeyPreview = true;
            BackColor = Color.FromArgb(24, 26, 32); ForeColor = Color.Gainsboro; Font = new Font("Segoe UI", 9f);
            AutoScaleMode = AutoScaleMode.Dpi;
            var help = new Label
            {
                Text = "Point the mouse at a square or room in the tracker and press a key - it works while the game has focus, and the game still gets the key. Click a key below, then press the new one (Backspace: none).",
                AutoSize = false, Width = 560, Height = 40, Left = 12, Top = 10,
            };
            Controls.Add(help);
            int y = 56;
            var mod = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Left = 220, Top = y, Width = 120 };
            mod.Items.AddRange(new object[] { "None", "Ctrl", "Shift", "Alt" });
            mod.SelectedItem = cfg.Modifier;
            mod.SelectedIndexChanged += (s, e) => { cfg.Modifier = (string)mod.SelectedItem; cfg.Save(); };
            Controls.Add(new Label { Text = "Only while holding:", Left = 12, Top = y + 4, Width = 200 });
            Controls.Add(mod);
            var en = new CheckBox { Text = "Hotkeys on", Checked = cfg.Enabled, Left = 360, Top = y + 2, Width = 160, ForeColor = Color.Gainsboro };
            en.CheckedChanged += (s, e) => { cfg.Enabled = en.Checked; cfg.Save(); };
            Controls.Add(en);
            y += 36;
            foreach (var g in KeyConfig.Groups)
            {
                Controls.Add(new Label { Text = KeyConfig.GroupNames[g], Left = 12, Top = y, Width = 560, Font = new Font(Font, FontStyle.Bold) });
                y += 24;
                int col = 0;
                foreach (var a in KeyConfig.Acts[g])
                {
                    int x = 12 + col * 186;
                    Controls.Add(new Label { Text = a[1], Left = x, Top = y + 4, Width = 110 });
                    var b = new Button { Text = KeyConfig.Show(cfg.KeyOf(g, a[0])), Left = x + 112, Top = y, Width = 64, Height = 24, FlatStyle = FlatStyle.Flat, Tag = new[] { g, a[0] } };
                    b.Click += (s, e) => { if (waiting != null) waiting.BackColor = BackColor; waiting = b; var t = (string[])b.Tag; wg = t[0]; wa = t[1]; b.Text = "press..."; b.BackColor = Color.FromArgb(60, 70, 110); };
                    Controls.Add(b);
                    if (++col == 3) { col = 0; y += 28; }
                }
                if (col != 0) y += 28;
                y += 8;
            }
            var defaults = new Button { Text = "Defaults", Left = 12, Top = y, Width = 100, Height = 28, FlatStyle = FlatStyle.Flat };
            defaults.Click += (s, e) => { cfg.Mine.Clear(); cfg.Save(); Refresh_(); };
            var done = new Button { Text = "Done", Left = 470, Top = y, Width = 100, Height = 28, FlatStyle = FlatStyle.Flat, DialogResult = DialogResult.OK };
            Controls.Add(defaults); Controls.Add(done);
            AcceptButton = null;
            ClientSize = new Size(584, y + 40);
        }

        void Refresh_()
        {
            foreach (Control c in Controls)
            {
                var t = c.Tag as string[];
                if (t != null) c.Text = KeyConfig.Show(cfg.KeyOf(t[0], t[1]));
            }
        }

        protected override bool ProcessCmdKey(ref Message msg, Keys keyData)
        {
            if (waiting == null) return base.ProcessCmdKey(ref msg, keyData);
            var k = keyData & Keys.KeyCode;
            if (k == Keys.ShiftKey || k == Keys.ControlKey || k == Keys.Menu) return true;
            if (k == Keys.Escape) { waiting.BackColor = BackColor; waiting = null; Refresh_(); return true; }
            cfg.Set(wg, wa, k == Keys.Back ? "" : k.ToString());
            cfg.Save();
            waiting.BackColor = BackColor; waiting = null;
            Refresh_();
            return true;
        }
    }
}
