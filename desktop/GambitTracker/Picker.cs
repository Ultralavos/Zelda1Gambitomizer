using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Windows.Forms;

namespace GambitTracker
{
    /// <summary>One choice in a picture picker: a picture, or a coloured tag with a short label; its name shows when
    /// pointed at.</summary>
    class Choice
    {
        public string Img, Tag, Name; public Color TagColor; public bool Selected; public Action Act;
        public static Choice Pic(string img, string name, Action act, bool sel = false) { return new Choice { Img = img, Name = name, Act = act, Selected = sel }; }
        public static Choice Label(string tag, Color c, string name, Action act, bool sel = false) { return new Choice { Tag = tag, TagColor = c, Name = name, Act = act, Selected = sel }; }
    }

    /// <summary>
    /// (owner 2026-12-13) The pickers as boxes of pictures, as the web tracker's: a title, a grid of choices (pointed
    /// at: its name), a row of buttons under it. Closes on a pick, a click outside or Escape.
    /// </summary>
    class Picker : ToolStripDropDown
    {
        readonly Grid grid;
        public Picker(string title, List<Choice> choices, List<KeyValuePair<string, Action>> buttons, int cols = 7, float scale = 1f)
        {
            grid = new Grid(this, title, choices, buttons, cols, scale);
            var host = new ToolStripControlHost(grid) { Margin = Padding.Empty, Padding = Padding.Empty, AutoSize = false, Size = grid.Size };
            Padding = Padding.Empty; Margin = Padding.Empty;
            DropShadowEnabled = true;
            Items.Add(host);
        }

        /// <summary>A picture of it (the build's checks).</summary>
        public void Snapshot(string path)
        {
            grid.CreateControl();
            using (var b = new Bitmap(grid.Width, grid.Height)) { grid.DrawToBitmap(b, new Rectangle(0, 0, grid.Width, grid.Height)); b.Save(path); }
        }

        public void ShowAt(Control c, Point at)
        {
            var scr = c.PointToScreen(at);
            var area = Screen.FromPoint(scr).WorkingArea;
            int x = Math.Max(area.Left, Math.Min(scr.X - 20, area.Right - grid.Width - 4));
            int y = scr.Y - grid.Height - 8;                      // (its bottom just above the pointer, as the web's)
            if (y < area.Top) y = Math.Min(scr.Y + 12, area.Bottom - grid.Height - 4);
            Show(new Point(x, y));
            grid.Focus();
        }

        class Grid : Control
        {
            readonly Picker owner; readonly string title; readonly List<Choice> choices;
            readonly List<KeyValuePair<string, Action>> buttons; readonly int cols; readonly float k;
            int hover = -1, hoverBtn = -1;
            const int Tile = 38, Pad = 8, Head = 24, BtnH = 26;
            static readonly Color Bg = Color.FromArgb(26, 29, 38), Edge = Color.FromArgb(80, 86, 104), Ink = Color.FromArgb(226, 228, 235);
            readonly Font fTitle = new Font("Segoe UI", 9f, FontStyle.Bold), fTag = new Font("Segoe UI", 8f, FontStyle.Bold), fBtn = new Font("Segoe UI", 8.5f);

            public Grid(Picker owner, string title, List<Choice> choices, List<KeyValuePair<string, Action>> buttons, int cols, float scale)
            {
                this.owner = owner; this.title = title; this.choices = choices; this.buttons = buttons ?? new List<KeyValuePair<string, Action>>();
                this.cols = Math.Max(1, Math.Min(cols, Math.Max(1, choices.Count)));
                SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.UserPaint | ControlStyles.Selectable, true);
                k = scale * (DeviceDpiOf() / 96f);
                int rows = (choices.Count + this.cols - 1) / this.cols;
                int w = Math.Max(this.cols * Tile + 2 * Pad, 220);
                int h = Head + rows * Tile + Pad + (this.buttons.Count > 0 ? BtnH + Pad : 0) + 18;
                Size = new Size((int)(w * k), (int)(h * k));
            }
            static int DeviceDpiOf() { using (var g = Graphics.FromHwnd(IntPtr.Zero)) return (int)g.DpiX; }

            RectangleF TileRect(int i) { return new RectangleF(Pad + (i % cols) * Tile, Head + (i / cols) * Tile, Tile - 4, Tile - 4); }
            int Rows { get { return (choices.Count + cols - 1) / cols; } }
            RectangleF BtnRect(int j)
            {
                float w = (Width / k - 2 * Pad - (buttons.Count - 1) * 6) / Math.Max(1, buttons.Count);
                return new RectangleF(Pad + j * (w + 6), Head + Rows * Tile + 18 + 4, w, BtnH);
            }

            protected override void OnPaint(PaintEventArgs e)
            {
                var g = e.Graphics;
                g.Clear(Bg);
                g.ScaleTransform(k, k);
                g.SmoothingMode = SmoothingMode.AntiAlias;
                using (var p = new Pen(Edge)) g.DrawRectangle(p, 0, 0, Width / k - 1, Height / k - 1);
                using (var b = new SolidBrush(Ink)) g.DrawString(title, fTitle, b, Pad, 5);
                for (int i = 0; i < choices.Count; i++)
                {
                    var c = choices[i]; var r = TileRect(i);
                    using (var fill = new SolidBrush(c.Selected ? Color.FromArgb(52, 80, 60) : Color.FromArgb(38, 42, 54)))
                    using (var edge = new Pen(i == hover ? Color.White : c.Selected ? Color.FromArgb(80, 200, 110) : Color.FromArgb(60, 64, 78), i == hover ? 1.8f : 1f))
                    { g.FillRectangle(fill, r); g.DrawRectangle(edge, r.X, r.Y, r.Width, r.Height); }
                    if (c.Img != null) Images.Draw(g, Images.Get(c.Img), RectangleF.Inflate(r, -5, -5));
                    if (c.Img == "bombs")                 // (the bomb upgrade: a big plus, apart from the bomb pack)
                        using (var pb = new SolidBrush(Color.FromArgb(240, 192, 64))) g.DrawString("+", fTitle, pb, r.Right - 13, r.Y);
                    else if (c.Tag != null)
                    {
                        var tr = RectangleF.Inflate(r, -3, -8);
                        using (var tb = new SolidBrush(c.TagColor)) g.FillRectangle(tb, tr);
                        using (var sf = new StringFormat { Alignment = StringAlignment.Center, LineAlignment = StringAlignment.Center, FormatFlags = StringFormatFlags.NoWrap })
                        using (var tx = new SolidBrush(c.TagColor.GetBrightness() > 0.6f ? Color.Black : Color.White))
                            g.DrawString(c.Tag, fTag, tx, tr, sf);
                    }
                }
                string name = hover >= 0 ? choices[hover].Name : "";
                using (var b = new SolidBrush(Color.FromArgb(170, 176, 190))) g.DrawString(name, fBtn, b, Pad, Head + Rows * Tile + 2);
                for (int j = 0; j < buttons.Count; j++)
                {
                    var r = BtnRect(j);
                    using (var fill = new SolidBrush(j == hoverBtn ? Color.FromArgb(60, 66, 84) : Color.FromArgb(40, 44, 56)))
                    using (var edge = new Pen(Color.FromArgb(80, 86, 104)))
                    { g.FillRectangle(fill, r); g.DrawRectangle(edge, r.X, r.Y, r.Width, r.Height); }
                    using (var sf = new StringFormat { Alignment = StringAlignment.Center, LineAlignment = StringAlignment.Center })
                    using (var tx = new SolidBrush(Ink)) g.DrawString(buttons[j].Key, fBtn, tx, r, sf);
                }
            }

            PointF P(Point p) { return new PointF(p.X / k, p.Y / k); }
            protected override void OnMouseMove(MouseEventArgs e)
            {
                base.OnMouseMove(e);
                var p = P(e.Location); int h = -1, hb = -1;
                for (int i = 0; i < choices.Count; i++) if (TileRect(i).Contains(p)) h = i;
                for (int j = 0; j < buttons.Count; j++) if (BtnRect(j).Contains(p)) hb = j;
                if (h != hover || hb != hoverBtn) { hover = h; hoverBtn = hb; Invalidate(); }
            }
            protected override void OnMouseUp(MouseEventArgs e)
            {
                base.OnMouseUp(e);
                var p = P(e.Location);
                for (int i = 0; i < choices.Count; i++)
                    if (TileRect(i).Contains(p)) { owner.Close(); choices[i].Act(); return; }
                for (int j = 0; j < buttons.Count; j++)
                    if (BtnRect(j).Contains(p)) { owner.Close(); buttons[j].Value(); return; }
            }
            protected override bool IsInputKey(Keys keyData) { return true; }
            protected override void OnKeyDown(KeyEventArgs e) { if (e.KeyCode == Keys.Escape) owner.Close(); }
        }
    }
}
