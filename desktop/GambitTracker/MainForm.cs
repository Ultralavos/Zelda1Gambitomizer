using System;
using System.Drawing;
using System.Windows.Forms;

namespace GambitTracker
{
    /// <summary>The window: a bar of the seed's options on top, the tracker, the notes below.</summary>
    class MainForm : Form
    {
        public readonly TrackerView View = new TrackerView();
        readonly TextBox notes = new TextBox();
        readonly FlowLayoutPanel bar = new FlowLayoutPanel();
        readonly Timer tick = new Timer { Interval = 500 }, saver = new Timer { Interval = 400 };
        readonly ComboBox mode = new ComboBox();
        readonly CheckBox gz = new CheckBox(), shr = new CheckBox(), rel = new CheckBox(), allRel = new CheckBox(), onTop = new CheckBox(), tallBox = new CheckBox();
        KeyHook hook;
        public readonly KeyConfig Keys_ = KeyConfig.Load();
        State S;
        bool loading;

        static readonly Color Bg = Color.FromArgb(18, 20, 26), Bar = Color.FromArgb(28, 31, 40), Ink = Color.FromArgb(226, 228, 235);

        public MainForm(State s, bool hooks = true)
        {
            S = s;
            Text = "Gambitomizer Tracker (BETA - still in development)";      // (owner 2026-12-13: a beta)
            Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath);
            BackColor = Bg; ForeColor = Ink; Font = new Font("Segoe UI", 9f);
            AutoScaleMode = AutoScaleMode.Dpi;
            ClientSize = new Size(1400, (int)TrackerView.WideH + 36 + 64);
            MinimumSize = new Size(700, 320);
            KeyPreview = true;

            bar.Dock = DockStyle.Top; bar.BackColor = Bar; bar.Padding = new Padding(6, 5, 6, 4); bar.WrapContents = true;
            bar.AutoSize = true; bar.AutoSizeMode = AutoSizeMode.GrowAndShrink;      // (a narrow window: its buttons on a second row)
            mode.DropDownStyle = ComboBoxStyle.DropDownList; mode.Width = 90; mode.FlatStyle = FlatStyle.Flat;
            for (int i = 0; i < Data.OwModes.GetLength(0); i++) mode.Items.Add(Data.OwModes[i, 1]);
            mode.SelectedIndexChanged += (o, e) => { if (loading) return; S.Owm = Data.OwModes[mode.SelectedIndex, 0]; Changed(); };
            bar.Controls.Add(Lbl("Overworld")); bar.Controls.Add(mode);
            Opt(gz, "Gambitomized", "The seed was built with Gambitomize on: the dungeons' old men", v => S.OptGambitomized = v);
            Opt(shr, "Shrines", "The seed has shrines", v => { S.OptShrines = v; if (!v && Data.IsShrine(S.Cur)) S.Cur = "1"; });
            Opt(rel, "Relics", "The seed has relics", v => S.OptRelics = v);
            Opt(allRel, "All relics", "Show every relic, not just those offered yet", v => S.ShowAllRelics = v);
            Opt(tallBox, "Tall", "The tall layout: the items and the dungeon map on top, the overworld under them", v => { S.TallLayout = v; View.Tall = v; FitWindow(); });
            Opt(onTop, "On top", "Keep the tracker above other windows (the emulator)", v => { TopMost = v; Properties.OnTop = v; });
            bar.Controls.Add(Btn("Hotkeys", () => { using (var f = new KeysForm(Keys_)) f.ShowDialog(this); }));
            bar.Controls.Add(Btn("New run", NewRun));

            View.Dock = DockStyle.Fill; View.S = S;
            View.Changed += Changed;
            notes.Dock = DockStyle.Bottom; notes.Height = 64; notes.Multiline = true; notes.ScrollBars = ScrollBars.Vertical;
            notes.BackColor = Color.FromArgb(28, 31, 40); notes.ForeColor = Ink; notes.BorderStyle = BorderStyle.FixedSingle;
            notes.Font = new Font("Segoe UI", 9.5f);
            notes.TextChanged += (o, e) => { if (loading) return; S.Notes = notes.Text; saver.Stop(); saver.Start(); };
            Controls.Add(View); Controls.Add(notes); Controls.Add(bar);

            saver.Tick += (o, e) => { saver.Stop(); S.Save(); };
            tick.Tick += (o, e) => { if (S.TimerStart != 0) View.Invalidate(); };
            tick.Start();
            Load_();

            if (hooks)
            {
                hook = new KeyHook();
                hook.KeyDown += OnGlobalKey;
                if (!hook.Active) View.Status = "Global hotkeys couldn't start: keys work only while the tracker has focus.";
            }
            TopMost = onTop.Checked = Properties.OnTop;
        }

        Label Lbl(string t) { return new Label { Text = t, AutoSize = true, ForeColor = Color.FromArgb(150, 156, 170), Padding = new Padding(0, 5, 0, 0) }; }
        Button Btn(string t, Action a)
        {
            var b = new Button { Text = t, AutoSize = true, FlatStyle = FlatStyle.Flat, ForeColor = Ink, BackColor = Color.FromArgb(40, 44, 56), Height = 26, Margin = new Padding(6, 0, 0, 0) };
            b.FlatAppearance.BorderColor = Color.FromArgb(70, 74, 90);
            b.Click += (o, e) => a();
            return b;
        }
        readonly ToolTip tips = new ToolTip();
        void Opt(CheckBox c, string t, string tip, Action<bool> set)
        {
            c.Text = t; c.AutoSize = true; c.ForeColor = Ink; c.Margin = new Padding(10, 4, 0, 0);
            tips.SetToolTip(c, tip);
            c.CheckedChanged += (o, e) => { if (loading) return; set(c.Checked); Changed(); };
            bar.Controls.Add(c);
        }

        void Load_()
        {
            loading = true;
            int mi = 0;
            for (int i = 0; i < Data.OwModes.GetLength(0); i++) if (Data.OwModes[i, 0] == S.Owm) mi = i;
            mode.SelectedIndex = mi;
            tallBox.Checked = S.TallLayout; View.Tall = S.TallLayout;
            gz.Checked = S.OptGambitomized; shr.Checked = S.OptShrines; rel.Checked = S.OptRelics; allRel.Checked = S.ShowAllRelics;
            notes.Text = S.Notes ?? "";
            View.S = S;
            loading = false;
            View.Invalidate();
        }

        /// <summary>The window sized to the layout (its width kept to the screen's working area).</summary>
        public void FitWindow()
        {
            float k = DeviceDpi / 96f;
            var area = Screen.FromControl(this).WorkingArea;
            int w = (int)(View.W * k), h = (int)((View.H + 36 + 64) * k);
            float fit = Math.Min(1f, Math.Min((area.Width - 40) / (float)w, (area.Height - 60) / (float)h));
            ClientSize = new Size((int)(w * fit), (int)(h * fit));
        }

        void Changed()
        {
            saver.Stop(); saver.Start();
            View.Invalidate();
        }

        void NewRun()
        {
            if (MessageBox.Show(this, "Clear everything and start a new run? (The seed's options and your hotkeys stay.)", "New run",
                MessageBoxButtons.OKCancel, MessageBoxIcon.Question) != DialogResult.OK) return;
            S = S.Fresh();
            S.Save();
            Load_();
        }

        void OnGlobalKey(Keys key)
        {
            if (!Keys_.Enabled || !Keys_.ModifierHeld()) return;
            if (ContainsFocus && (notes.Focused || ActiveForm != this)) return;      // (typing notes, or a box open)
            View.UpdateHover();
            View.HotKey(Keys_, key);
        }

        protected override void OnFormClosing(FormClosingEventArgs e)
        {
            S.Save();
            Properties.Bounds = WindowState == FormWindowState.Normal ? Bounds : RestoreBounds;
            Properties.Save();
            if (hook != null) hook.Dispose();
            base.OnFormClosing(e);
        }

        protected override void OnLoad(EventArgs e)
        {
            base.OnLoad(e);
            var b = Properties.Bounds;
            if (b.Width > 200 && b.Height > 150 && Screen.AllScreens.Length > 0)
            {
                foreach (var sc in Screen.AllScreens)
                    if (sc.WorkingArea.IntersectsWith(b)) { StartPosition = FormStartPosition.Manual; Bounds = b; break; }
            }
        }
    }

    /// <summary>The window's own settings (where it was, on top), kept in window.json.</summary>
    static class Properties
    {
        public class Saved { public int X, Y, W, H; public bool OnTop; }
        static Saved s = Load();
        static string File_ { get { return System.IO.Path.Combine(State.Folder, "window.json"); } }
        static Saved Load()
        {
            try
            {
                if (System.IO.File.Exists(File_))
                    return new System.Web.Script.Serialization.JavaScriptSerializer().Deserialize<Saved>(System.IO.File.ReadAllText(File_)) ?? new Saved();
            }
            catch (Exception) { }
            return new Saved();
        }
        public static void Save()
        {
            try
            {
                System.IO.Directory.CreateDirectory(State.Folder);
                System.IO.File.WriteAllText(File_, new System.Web.Script.Serialization.JavaScriptSerializer().Serialize(s));
            }
            catch (Exception) { }
        }
        public static bool OnTop { get { return s.OnTop; } set { s.OnTop = value; Save(); } }
        public static Rectangle Bounds { get { return new Rectangle(s.X, s.Y, s.W, s.H); } set { s.X = value.X; s.Y = value.Y; s.W = value.Width; s.H = value.Height; } }
    }
}
