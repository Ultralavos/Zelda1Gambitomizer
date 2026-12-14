using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Text;
using System.Linq;
using System.Windows.Forms;

namespace GambitTracker
{
    enum Hit { None, Side, Blk, Acc, Avail, Cave, Item, HeartsMinus, HeartsPlus, BombMinus, BombPlus, Tri, Shrine, OldMan, TimerGo, TimerReset, Ow, Relic, Tab, Title, Done, Room, DoorH, DoorV }

    struct Target
    {
        public Hit Kind; public int Index; public string Key;
        public Target(Hit k, int i, string key = null) { Kind = k; Index = i; Key = key; }
        public bool Same(Target o) { return Kind == o.Kind && Index == o.Index && Key == o.Key; }
    }

    /// <summary>
    /// The whole tracker, drawn on one canvas (W x H, scaled to the window): items, counters, triforce, shrines, old
    /// men and the timer on the left; the overworld and the relics in the middle; the dungeon maps on the right.
    /// Click: a step on (right-click: back, or the other choice); the mouse wheel on a room: its item / enemy.
    /// </summary>
    class TrackerView : Control
    {
        // (owner 2026-12-13) two layouts: Wide (everything side by side) and Tall (the items and the dungeon map side by
        // side on top, the overworld and the relics under them)
        public const float WideW = 1400, WideH = 474, TallW = 724, TallH = 916;
        public float W = WideW, H = WideH;
        bool tall;
        public bool Tall
        {
            get { return tall; }
            set
            {
                tall = value;
                W = tall ? TallW : WideW; H = tall ? TallH : WideH;
                MX = tall ? 10 : 336; MY = tall ? 490 : 24;
                RLX = MX + 36; RLY = MY + MH + 56;
                DX = tall ? 372 : 1054;
                Invalidate();
            }
        }
        public State S;
        public event Action Changed;
        public Target Hover;
        public string Status = "";

        // ---- layout (the canvas's units)
        const float LX = 10, ITEM_Y = 24, ICW = 52, ICH = 44;
        const float CNT_Y = 162, TRI_Y = 212, OM_Y = 272, SHR_Y = 334, TIME_Y = 378;   // (owner 2026-12-13: the old men
                                                                                  //  under the triforce, the shrines below)
        float SideY { get { return GY + 8 * STRIDE + 6; } }                        // the level's boxes under its map
        const float MW = 704, MH = 242, CW = MW / 16, CH = MH / 8;
        float MX = 336, MY = 24, RLX = 372, RLY = 322, DX = 1054;
        const float RLS = 32, RLROW = 34;
        const float TAB_Y = 6, TITLE_Y = 32, LAB_Y = 55, GY = 74, RC = 36, GAP = 6, STRIDE = RC + GAP;   // (LAB_Y: LEVEL-X)

        static readonly Color Bg = Color.FromArgb(18, 20, 26), Panel = Color.FromArgb(30, 33, 42), Ink = Color.FromArgb(226, 228, 235),
            Dim = Color.FromArgb(120, 126, 140), Gold = Color.FromArgb(240, 192, 64), Green = Color.FromArgb(80, 200, 110);
        readonly Font fHead = new Font("Segoe UI", 9f, FontStyle.Bold), fSmall = new Font("Segoe UI", 8f),
            fTag = new Font("Segoe UI", 7.5f, FontStyle.Bold), fBig = new Font("Consolas", 18f, FontStyle.Bold),
            fNum = new Font("Segoe UI", 10f, FontStyle.Bold),
            fLetter = new Font("Consolas", 12f, FontStyle.Bold);

        public TrackerView()
        {
            SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.UserPaint |
                     ControlStyles.ResizeRedraw | ControlStyles.Selectable, true);
            BackColor = Bg;
        }

        void Change() { AutoAccess(); if (Changed != null) Changed(); Invalidate(); }

        // ------------------------------------------------------------ the entrance gates (the bar under the overworld)
        float AccY { get { return MY + MH + 4; } }
        RectangleF AvailRect { get { return new RectangleF(MX, AccY, 150, 24); } }
        RectangleF AccRect(int j) { return new RectangleF(MX + 160 + j * 46, AccY, 42, 24); }
        int[] AccScreens(string id)
        {
            var o = Ow; int[] v;
            return o != null && S.Owm != "chaos" && o.Access.TryGetValue(id, out v) ? v : new int[0];
        }
        bool Unchecked(int s) { return S.OwMark(s) == null && !S.OwDone(s); }
        bool Openable(int s)
        {
            if (S.Owm == "chaos") return true;
            for (int j = 0; j < Data.Access.GetLength(0); j++)
            {
                string id = Data.Access[j, 0];
                if (Data.CanOpen(S, id) && AccScreens(id).Contains(s)) return true;
            }
            return false;
        }
        IEnumerable<int> Ents() { for (int s = 0; s < 128; s++) if (IsEntrance(s)) yield return s; }
        /// <summary>The screens lit now: the gates held on and the one pointed at.</summary>
        HashSet<int> LitScreens(out bool any)
        {
            var ids = new HashSet<string>(S.AccHeld);
            if (Hover.Kind == Hit.Acc) ids.Add(Data.Access[Hover.Index, 0]);
            if (Hover.Kind == Hit.Avail) ids.Add("avail");
            any = ids.Count > 0;
            var lit = new HashSet<int>();
            foreach (var id in ids)
                if (id == "avail") { foreach (var s in Ents()) if (Unchecked(s) && Openable(s)) lit.Add(s); }
                else foreach (var s in AccScreens(id)) lit.Add(s);
            return lit;
        }
        /// <summary>An item that opens a gate, once Link has it, lights that gate's screens (taken off: dark again).</summary>
        void AutoAccess()
        {
            if (S == null) return;
            for (int j = 1; j < Data.Access.GetLength(0); j++)
            {
                string id = Data.Access[j, 0]; bool ok = Data.CanOpen(S, id), had;
                if (S.AccHad.TryGetValue(id, out had))
                {
                    if (ok && !had && !S.AccHeld.Contains(id)) S.AccHeld.Add(id);
                    if (!ok && had) S.AccHeld.Remove(id);
                }
                S.AccHad[id] = ok;
            }
        }
        void ToggleAcc(string id) { if (S.AccHeld.Contains(id)) S.AccHeld.Remove(id); else S.AccHeld.Add(id); Change(); }

        void PaintAccess(Graphics g)
        {
            if (S.Owm == "chaos") return;
            int left = Ents().Count(Unchecked), avail = Ents().Count(s => Unchecked(s) && Openable(s));
            bool on = S.AccHeld.Contains("avail");
            Box(g, AvailRect, on ? Color.FromArgb(70, 62, 30) : Panel, on ? Gold : Color.FromArgb(70, 74, 90), Hover.Kind == Hit.Avail);
            Text(g, left + " left  ·  " + avail + " available", fSmall, Ink, AvailRect);
            for (int j = 0; j < Data.Access.GetLength(0); j++)
            {
                string id = Data.Access[j, 0], pic = Data.Access[j, 1]; var r = AccRect(j);
                bool held = S.AccHeld.Contains(id), can = Data.CanOpen(S, id);
                int n = AccScreens(id).Count(Unchecked);
                Box(g, r, held ? Color.FromArgb(70, 62, 30) : Panel, held ? Gold : can ? Green : Color.FromArgb(70, 74, 90), IsHover(Hit.Acc, j));
                if (pic != null) Images.Draw(g, can ? Images.Get(pic) : Images.Grey(pic), new RectangleF(r.X + 3, r.Y + 3, 18, 18));
                else using (var ft = new Font("Segoe UI", 6f, FontStyle.Bold)) using (var ib = new SolidBrush(Ink)) g.DrawString("OPEN", ft, ib, r.X + 1, r.Y + 6);
                Text(g, n.ToString(), fTag, n == 0 ? Dim : Ink, new RectangleF(r.X + 22, r.Y, 18, r.Height));
            }
            if (Hover.Kind == Hit.Acc || Hover.Kind == Hit.Avail)
            {
                string t = Hover.Kind == Hit.Avail ? "Everything Link can open now (click: keep lit)" : Data.Access[Hover.Index, 2] + " (click: keep lit)";
                Text(g, t, fSmall, Ink, new RectangleF(MX + 160 + 8 * 46, AccY, MW - 160 - 8 * 46, 24), StringAlignment.Near);
            }
        }

        // ------------------------------------------------------------ scale
        float K { get { return Math.Max(0.1f, Math.Min(Width / W, Height / H)); } }
        PointF Off { get { float k = K; return new PointF((Width - W * k) / 2, (Height - H * k) / 2); } }
        PointF ToCanvas(Point p) { var o = Off; float k = K; return new PointF((p.X - o.X) / k, (p.Y - o.Y) / k); }
        Point ToScreen(float x, float y) { var o = Off; float k = K; return new Point((int)(o.X + x * k), (int)(o.Y + y * k)); }

        // ------------------------------------------------------------ geometry
        static RectangleF ItemRect(int i) { return new RectangleF(LX + (i % 6) * ICW, ITEM_Y + (i / 6) * ICH, ICW - 4, ICH - 4); }
        static RectangleF TriRect(int n) { return new RectangleF(LX + (n - 1) * 39, TRI_Y, 36, 38); }
        static RectangleF CaveRect(int j) { return new RectangleF(LX + 168 + j * 48, SHR_Y - 4, 44, 38); }
        static readonly string[] CaveKeys = { "35", "68", "coast" };
        static RectangleF ShrRect(int i) { return new RectangleF(LX + i * 39, SHR_Y, 36, 30); }
        static RectangleF OMRect(int n) { return new RectangleF(LX + (n - 1) * 35, OM_Y, 32, 42); }
        RectangleF OwRect(int s) { return new RectangleF(MX + (s & 15) * CW, MY + (s >> 4) * CH, CW, CH); }
        RectangleF TabRect(int i) { return new RectangleF(DX + i * 25.6f, TAB_Y, 24, 22); }
        RectangleF RoomRect(int i) { return new RectangleF(DX + 2 + (i & 7) * STRIDE, GY + (i >> 3) * STRIDE, RC, RC); }
        RectangleF DoorRectH(int i) { var r = RoomRect(i); return new RectangleF(r.Right, r.Y + 9, GAP, RC - 18); }
        RectangleF DoorRectV(int i) { var r = RoomRect(i); return new RectangleF(r.X + 9, r.Bottom, RC - 18, GAP); }
        RectangleF RelicRect(int tier, int slot) { return new RectangleF(RLX + slot * RLS, RLY + tier * RLROW, RLS - 3, RLROW - 4); }

        /// <summary>The current level's / shrine's boxes: tri, om, pot (heart room), box (boomerang room), st0, st1,
        /// ganon, zelda; a shrine's prize.</summary>
        List<string> SideSlots()
        {
            var l = new List<string>(); string k = S.Cur;
            if (Data.IsShrine(k)) { l.Add("prize"); return l; }
            int lv = int.Parse(k);
            if (lv <= 8)
            {
                l.Add("tri");
                if (S.OptGambitomized) l.Add("om");
                l.Add("pot");
                if (lv <= 2) l.Add("box");
                for (int i = 0; i < Data.StairsOf[lv - 1]; i++) l.Add("st" + i);
            }
            else
            {
                if (S.OptGambitomized) l.Add("om");
                l.Add("st0"); l.Add("st1"); l.Add("ganon"); l.Add("zelda");
            }
            return l;
        }
        RectangleF SideRect(int j) { return new RectangleF(DX + 2 + j * 42, SideY, 38, 38); }
        RectangleF BlkRect(int j) { return new RectangleF(DX + 226 + j * 36, SideY + 4, 32, 32); }

        IEnumerable<string> Tabs() { return Data.Dungeons.Where(k => S.OptShrines || !Data.IsShrine(k)); }

        /// <summary>The relics shown in each tier (those offered yet, or seen, or all).</summary>
        List<int>[] RelicRows()
        {
            var rows = new[] { new List<int>(), new List<int>(), new List<int>() };
            for (int i = 0; i < Data.RelicNames.Length; i++)
                if (S.ShowAllRelics || S.Relic(i) > 0 || Data.RelicOffered(S, i)) rows[i < Data.RelicTiers.Length ? Math.Min(2, Data.RelicTiers[i]) : 0].Add(i);
            return rows;
        }

        public Target HitTest(PointF p)
        {
            for (int i = 0; i < Data.Items.Length; i++) if (ItemRect(i).Contains(p)) return new Target(Hit.Item, i);
            if (new RectangleF(LX + 80, CNT_Y, 24, 26).Contains(p)) return new Target(Hit.HeartsMinus, 0);
            if (new RectangleF(LX + 106, CNT_Y, 24, 26).Contains(p)) return new Target(Hit.HeartsPlus, 0);
            if (new RectangleF(LX + 254, CNT_Y, 24, 26).Contains(p)) return new Target(Hit.BombMinus, 0);
            if (new RectangleF(LX + 284, CNT_Y, 24, 26).Contains(p)) return new Target(Hit.BombPlus, 0);
            for (int n = 1; n <= 8; n++) if (TriRect(n).Contains(p)) return new Target(Hit.Tri, n);
            if (S.OptShrines) for (int i = 0; i < 4; i++) if (ShrRect(i).Contains(p)) return new Target(Hit.Shrine, i);
            for (int j = 0; j < 3; j++) if (CaveRect(j).Contains(p)) return new Target(Hit.Cave, j);
            if (S.OptGambitomized) for (int n = 1; n <= 9; n++) if (OMRect(n).Contains(p)) return new Target(Hit.OldMan, n);
            if (new RectangleF(LX + 150, TIME_Y, 76, 28).Contains(p)) return new Target(Hit.TimerGo, 0);
            if (new RectangleF(LX + 232, TIME_Y, 76, 28).Contains(p)) return new Target(Hit.TimerReset, 0);
            if (new RectangleF(MX, MY, MW, MH).Contains(p))
            {
                int s = (int)((p.Y - MY) / CH) * 16 + (int)((p.X - MX) / CW);
                if (s >= 0 && s < 128 && Used(s)) return new Target(Hit.Ow, s);
            }
            if (S.Owm != "chaos")
            {
                if (AvailRect.Contains(p)) return new Target(Hit.Avail, 0);
                for (int j = 0; j < Data.Access.GetLength(0); j++) if (AccRect(j).Contains(p)) return new Target(Hit.Acc, j);
            }
            if (S.OptRelics)
            {
                var rows = RelicRows();
                for (int t = 0; t < 3; t++)
                    for (int j = 0; j < rows[t].Count; j++) if (RelicRect(t, j).Contains(p)) return new Target(Hit.Relic, rows[t][j]);
            }
            int ti = 0;
            foreach (var k in Tabs()) { if (TabRect(ti).Contains(p)) return new Target(Hit.Tab, ti, k); ti++; }
            if (new RectangleF(DX, TITLE_Y, 250, 20).Contains(p)) return new Target(Hit.Title, 0);
            if (new RectangleF(DX + 262, TITLE_Y, 72, 20).Contains(p)) return new Target(Hit.Done, 0);
            var slots = SideSlots();
            for (int j = 0; j < slots.Count; j++) if (SideRect(j).Contains(p)) return new Target(Hit.Side, j, slots[j]);
            for (int j = 0; j < 3; j++) if (BlkRect(j).Contains(p)) return new Target(Hit.Blk, j);
            for (int i = 0; i < 64; i++)
            {
                if (RoomRect(i).Contains(p)) return new Target(Hit.Room, i);
                if ((i & 7) < 7 && DoorRectH(i).Contains(p)) return new Target(Hit.DoorH, i);
                if (i < 56 && DoorRectV(i).Contains(p)) return new Target(Hit.DoorV, i);
            }
            return new Target(Hit.None, 0);
        }

        // ------------------------------------------------------------ painting
        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.Clear(Bg);
            var o = Off; float k = K;
            g.TranslateTransform(o.X, o.Y);
            g.ScaleTransform(k, k);
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.TextRenderingHint = TextRenderingHint.ClearTypeGridFit;
            if (S == null) return;
            PaintLeft(g);
            PaintMap(g);
            PaintAccess(g);
            PaintRelics(g);
            PaintDungeon(g);
        }

        void Head(Graphics g, string t, float x, float y) { using (var b = new SolidBrush(Dim)) g.DrawString(t, fHead, b, x, y); }
        void Text(Graphics g, string t, Font f, Color c, RectangleF r, StringAlignment h = StringAlignment.Center)
        {
            using (var b = new SolidBrush(c))
            using (var sf = new StringFormat { Alignment = h, LineAlignment = StringAlignment.Center, Trimming = StringTrimming.EllipsisCharacter, FormatFlags = StringFormatFlags.NoWrap })
                g.DrawString(t, f, b, r, sf);
        }
        static GraphicsPath Round(RectangleF r, float rad)
        {
            var p = new GraphicsPath(); float d = rad * 2;
            p.AddArc(r.X, r.Y, d, d, 180, 90); p.AddArc(r.Right - d, r.Y, d, d, 270, 90);
            p.AddArc(r.Right - d, r.Bottom - d, d, d, 0, 90); p.AddArc(r.X, r.Bottom - d, d, d, 90, 90); p.CloseFigure();
            return p;
        }
        void Box(Graphics g, RectangleF r, Color fill, Color edge, bool hover = false)
        {
            using (var p = Round(r, 4))
            using (var b = new SolidBrush(fill))
            using (var pen = new Pen(hover ? Ink : edge, hover ? 1.6f : 1f))
            { g.FillPath(b, p); g.DrawPath(pen, p); }
        }
        bool IsHover(Hit h, int i, string key = null) { return Hover.Kind == h && Hover.Index == i && (key == null || Hover.Key == key); }

        void PaintLeft(Graphics g)
        {
            Head(g, "ITEMS", LX, 6);
            for (int i = 0; i < Data.Items.Length; i++)
            {
                var it = Data.Items[i]; int v = S.Item(it.Id); var r = ItemRect(i);
                Box(g, r, v > 0 ? Color.FromArgb(44, 50, 66) : Panel, Color.FromArgb(54, 58, 70), IsHover(Hit.Item, i));
                string img = it.Steps[Math.Max(0, v - 1)];
                Images.Draw(g, v > 0 ? Images.Get(img) : Images.Grey(img), RectangleF.Inflate(r, -8, -6));
                if (it.Steps.Length > 1 && v > 0) Text(g, v.ToString(), fTag, Gold, new RectangleF(r.Right - 14, r.Bottom - 14, 12, 12));
            }
            // counters
            Images.Draw(g, Images.Get("heart"), new RectangleF(LX, CNT_Y + 4, 18, 18));
            Text(g, "Hearts " + S.Hearts, fSmall, Ink, new RectangleF(LX + 22, CNT_Y, 58, 26), StringAlignment.Near);
            Pm(g, LX + 80, "−", Hit.HeartsMinus); Pm(g, LX + 106, "+", Hit.HeartsPlus);
            Images.Draw(g, Images.Get("bombs"), new RectangleF(LX + 140, CNT_Y + 4, 18, 18));
            Text(g, "Bombs " + S.BombMax + (S.BombStep > 0 ? " (+" + S.BombStep + ")" : ""), fSmall, S.BombMax >= 32 ? Gold : Ink, new RectangleF(LX + 160, CNT_Y, 94, 26), StringAlignment.Near);
            Pm(g, LX + 254, "−", Hit.BombMinus); Pm(g, LX + 284, "+", Hit.BombPlus);
            // triforce
            Head(g, "TRIFORCE", LX, TRI_Y - 16);
            for (int n = 1; n <= 8; n++)
            {
                var r = TriRect(n); bool on = S.Tri.Contains(n); bool found = S.Ow.ContainsValue("L" + n);
                Box(g, r, on ? Color.FromArgb(70, 60, 24) : Panel, found ? Gold : Color.FromArgb(54, 58, 70), IsHover(Hit.Tri, n));
                Images.Draw(g, on ? Images.Get("triforce") : Images.Grey("triforce"), new RectangleF(r.X + 8, r.Y + 3, 20, 20));
                Text(g, n.ToString(), fSmall, on ? Gold : Dim, new RectangleF(r.X, r.Y + 22, r.Width, 14));
            }
            if (S.OptShrines)
            {
                using (var ft = new Font("Segoe UI", 6.5f, FontStyle.Bold)) using (var db = new SolidBrush(Dim)) g.DrawString("SHRINES", ft, db, LX, SHR_Y + 30);
                for (int i = 0; i < 4; i++)
                {
                    var r = ShrRect(i); string c = "ABCD"[i].ToString(); bool on = S.Shrines.Contains(c);
                    Box(g, r, on ? Color.FromArgb(64, 40, 90) : Panel, S.Ow.ContainsValue("S" + c) ? Data.KindColor("shr") : Color.FromArgb(54, 58, 70), IsHover(Hit.Shrine, i));
                    Text(g, c, fNum, on ? Ink : Dim, r);
                }
            }
            if (S.OptGambitomized)
            {
                Head(g, "OLD MEN", LX, OM_Y - 16);
                for (int n = 1; n <= 9; n++)
                {
                    var r = OMRect(n); var om = S.OM(n);
                    bool lit = om.Found || om.Item != null || OldManDrawn(n);
                    Box(g, r, om.Item != null ? Color.FromArgb(40, 66, 48) : Panel, lit ? Green : Color.FromArgb(54, 58, 70), IsHover(Hit.OldMan, n));
                    Text(g, n.ToString(), fTag, lit ? Ink : Dim, new RectangleF(r.X, r.Y + 1, r.Width, 12));
                    var pic = om.Item ?? "oldman";
                    Images.Draw(g, lit ? Images.Get(pic) : Images.Grey(pic), new RectangleF(r.X + 4, r.Y + 14, r.Width - 8, 24));
                }
            }
            // (owner 2026-12-13) the triforce caves' and the coast's boxes
            for (int j = 0; j < 3; j++)
            {
                var r = CaveRect(j); string k = CaveKeys[j];
                string item = k == "coast" ? S.Coast : (S.CaveItem.ContainsKey(k) ? S.CaveItem[k] : null);
                int n; S.CaveN.TryGetValue(k, out n);
                Box(g, r, item != null ? Color.FromArgb(40, 66, 48) : Panel, item != null ? Green : Color.FromArgb(70, 74, 90), IsHover(Hit.Cave, j));
                if (item != null) Images.Draw(g, Images.Get(item), new RectangleF(r.X + 10, r.Y + 3, r.Width - 20, 22));
                else if (k != "coast") Images.Draw(g, Images.Grey("triforce"), new RectangleF(r.X + 13, r.Y + 4, 18, 18));
                else Images.Draw(g, Images.Grey("raft"), new RectangleF(r.X + 13, r.Y + 4, 18, 18));
                string lab = k == "coast" ? "COAST" : n > 0 ? n + "▲" : (k == "35" ? "3-5" : "6-8");
                Text(g, lab, fTag, n > 0 || item != null ? Gold : Dim, new RectangleF(r.X, r.Bottom - 13, r.Width, 12));
            }
            // timer
            Text(g, FormatTime(S.Elapsed), fBig, Ink, new RectangleF(LX, TIME_Y, 140, 30), StringAlignment.Near);
            Btn(g, new RectangleF(LX + 150, TIME_Y, 76, 28), S.TimerStart != 0 ? "Pause" : "Start", Hit.TimerGo);
            Btn(g, new RectangleF(LX + 232, TIME_Y, 76, 28), "Reset", Hit.TimerReset);
            Text(g, Status, fSmall, Dim, new RectangleF(LX, TIME_Y + 32, 320, 16), StringAlignment.Near);
        }

        public static string FormatTime(TimeSpan t) { return string.Format("{0}:{1:00}:{2:00}", (int)t.TotalHours, t.Minutes, t.Seconds); }

        void Pm(Graphics g, float x, string t, Hit h) { Btn(g, new RectangleF(x, CNT_Y + 1, 24, 24), t, h); }
        void Btn(Graphics g, RectangleF r, string t, Hit h)
        {
            Box(g, r, Color.FromArgb(40, 44, 56), Color.FromArgb(70, 74, 90), Hover.Kind == h);
            Text(g, t, fSmall, Ink, r);
        }

        bool OldManDrawn(int n)
        {
            Dungeon d;
            return S.Dun.TryGetValue(n.ToString(), out d) && d.Cells.Values.Any(c => c.M == "O");
        }

        public OwInfo Ow { get { OwInfo o; return Data.Overworlds.TryGetValue(S.Owm, out o) ? o : null; } }
        /// <summary>(owner 2026-12-13) a screen this overworld uses: an entrance, an Armos screen, the coast, the wood
        /// sword's; the others dark, not clickable (Chaos: every screen).</summary>
        public bool Used(int s)
        {
            var o = Ow;
            int[] st;
            return o == null || S.Owm == "chaos" || o.Ents.Contains(s) || o.Armos.Contains(s) || s == 119 || s == Data.Coast || S.OwMark(s) != null
                || (Data.ArmosStatues.TryGetValue(S.Owm, out st) && st.Contains(s));
        }
        public bool IsEntrance(int s) { var o = Ow; return o == null || o.Ents.Contains(s) || s == 119; }
        public int EntrancesLeft()
        {
            int n = 0;
            for (int s = 0; s < 128; s++) if (IsEntrance(s) && S.OwMark(s) == null && !S.OwDone(s)) n++;
            return S.Owm == "chaos" ? Math.Max(0, 75 - S.Ow.Count(kv => IsCave(kv.Value))) : n;
        }
        static bool IsCave(string mark) { return mark != "armos" && mark != "coast"; }

        void PaintMap(Graphics g)
        {
            Head(g, "OVERWORLD  ·  " + EntrancesLeft() + " entrances left", MX, MY - 18);
            var pic = Images.Get("overworld_" + S.Owm) ?? Images.Get("overworld_gambit");
            if (pic != null)
            {
                var im = g.InterpolationMode; g.InterpolationMode = InterpolationMode.HighQualityBilinear;
                g.DrawImage(pic, new RectangleF(MX, MY, MW, MH));
                g.InterpolationMode = im;
            }
            using (var shade = new SolidBrush(Color.FromArgb(110, 0, 0, 0)))
            using (var edge = new Pen(Color.FromArgb(150, 255, 255, 255), 1f))
            using (var xpen = new Pen(Color.FromArgb(220, 230, 60, 60), 2.2f))
            {
                using (var dark = new SolidBrush(Color.FromArgb(170, 8, 9, 12)))
                    for (int s = 0; s < 128; s++)
                    {
                        var r = OwRect(s); string fl;
                        if (!Used(s)) g.FillRectangle(dark, r);
                        else if (S.Owm == "chaos" && Data.Flips.TryGetValue(s, out fl))
                        {
                            bool two; S.Flip.TryGetValue(s.ToString(), out two);
                            var fp = Images.Get("flip_" + fl + (two ? "_2q" : "_1q"));
                            if (fp != null) { var im = g.InterpolationMode; g.InterpolationMode = InterpolationMode.HighQualityBilinear; g.DrawImage(fp, r); g.InterpolationMode = im; }
                            using (var fpen = new Pen(Color.FromArgb(160, 120, 200, 255), 1f) { DashStyle = DashStyle.Dot }) g.DrawRectangle(fpen, r.X + 1, r.Y + 1, r.Width - 2, r.Height - 2);
                        }
                    }
                for (int s = 0; s < 128; s++)
                {
                    var r = OwRect(s); string m = S.OwMark(s); bool ent = IsEntrance(s);
                    if (S.Owm != "chaos" && !ent && m == null) continue;
                    if (S.OwDone(s)) g.FillRectangle(shade, r);
                    if (m != null) DrawTag(g, Data.MarkOf(m), r, S.OwDone(s), s);
                    else if (ent && !S.OwDone(s) && S.Owm != "chaos") g.DrawRectangle(edge, r.X + r.Width / 2 - 4, r.Y + r.Height / 2 - 4, 8, 8);
                    if (S.OwDone(s) && m == null)
                    {
                        float cx = r.X + r.Width / 2, cy = r.Y + r.Height / 2;
                        g.DrawLine(xpen, cx - 7, cy - 7, cx + 7, cy + 7); g.DrawLine(xpen, cx - 7, cy + 7, cx + 7, cy - 7);
                    }
                }
                bool anyLit; var lit = LitScreens(out anyLit);
                // (owner 2026-12-13) the gates lit: their screens outlined; nothing else darkened (only the screens this
                // overworld can't have are dark)
                if (anyLit)
                    using (var glow = new Pen(Gold, 2.2f))
                        for (int s = 0; s < 128; s++)
                        {
                            if (!Used(s) || !lit.Contains(s)) continue;
                            var r = OwRect(s);
                            g.DrawRectangle(glow, r.X + 1, r.Y + 1, r.Width - 2, r.Height - 2);
                        }
                if (Hover.Kind == Hit.Ow)
                    using (var hp = new Pen(Color.White, 1.8f)) { var r = OwRect(Hover.Index); g.DrawRectangle(hp, r.X, r.Y, r.Width, r.Height); }
            }
        }

        void DrawTag(Graphics g, Mark m, RectangleF cell, bool done, int s = -1)
        {
            if (m == null) return;
            if (m.Kind == "tri")
            {
                int n; string ck = m.Id.Substring(3);
                if (S.CaveN.TryGetValue(ck, out n)) m = new Mark(m.Id, n + "▲", m.Kind, m.Name);
            }
            var c = Data.KindColor(m.Kind);
            if (done) c = Color.FromArgb(110, c.R / 2, c.G / 2, c.B / 2);
            var r = RectangleF.Inflate(cell, -3, -5);
            Box(g, r, c, Color.FromArgb(200, 0, 0, 0));
            Text(g, m.Label, m.Label.Length > 3 ? fTag : fNum, m.Kind == "dice" || m.Kind == "tri" ? Color.Black : Color.White, r);
            // (owner 2026-12-13) what was bought / found here: its picture in the tag's corner
            string got = null;
            if (s >= 0) S.Buy.TryGetValue(s.ToString(), out got);
            if (m.Kind == "tri") { string ck = m.Id.Substring(3); if (S.CaveItem.ContainsKey(ck)) got = S.CaveItem[ck]; }
            if (m.Id == "coast" && S.Coast != null) got = S.Coast;
            if (got != null) Images.Draw(g, Images.Get(got), new RectangleF(r.Right - 13, r.Bottom - 12, 14, 14));
        }

        void PaintRelics(Graphics g)
        {
            if (!S.OptRelics) { Head(g, "RELICS (off)", MX, RLY - 18); return; }
            Head(g, "RELICS  ·  click: seen, again: bought" + (S.ShowAllRelics ? "  ·  all shown" : ""), MX, RLY - 18);
            var rows = RelicRows();
            for (int t = 0; t < 3; t++)
            {
                Text(g, "T" + (t + 1), fHead, Dim, new RectangleF(MX, RLY + t * RLROW, 30, RLROW - 4), StringAlignment.Near);
                for (int j = 0; j < rows[t].Count; j++)
                {
                    int i = rows[t][j]; int v = S.Relic(i); var r = RelicRect(t, j);
                    bool offered = Data.RelicOffered(S, i);
                    Box(g, r, v == 2 ? Color.FromArgb(36, 70, 44) : v == 1 ? Color.FromArgb(70, 62, 30) : Panel,
                        v == 2 ? Green : v == 1 ? Gold : Color.FromArgb(54, 58, 70), IsHover(Hit.Relic, i));
                    string name = "rel_" + i.ToString("00");
                    Images.Draw(g, v > 0 || offered ? Images.Get(name) : Images.Grey(name), RectangleF.Inflate(r, -4, -4));
                }
            }
            if (Hover.Kind == Hit.Relic)
            {
                int i = Hover.Index;
                string t = Data.RelicNames[i] + (i < Data.RelicPrices.Length ? "  ·  about " + Data.RelicPrices[i] + " rupees" : "") + (i < Data.RelicEffects.Length ? "  ·  " + Data.RelicEffects[i] : "")
                           + (Data.RelicOffered(S, i) ? "" : "  ·  not offered yet");
                Text(g, t, fSmall, Ink, new RectangleF(MX, RLY + 3 * RLROW + 2, MW, 16), StringAlignment.Near);
            }
        }

        void PaintDungeon(Graphics g)
        {
            int ti = 0;
            foreach (var k in Tabs())
            {
                var r = TabRect(ti); Dungeon d; S.Dun.TryGetValue(k, out d);
                bool cur = k == S.Cur, done = d != null && d.Done;
                Box(g, r, cur ? Color.FromArgb(70, 80, 120) : done ? Color.FromArgb(36, 64, 44) : Panel,
                    Data.IsShrine(k) ? Data.KindColor("shr") : Color.FromArgb(70, 74, 90), IsHover(Hit.Tab, ti));
                Text(g, k, fHead, cur ? Color.White : done ? Green : Ink, r);
                Side bs; string blk = S.Sides.TryGetValue(k, out bs) ? bs.Blk.FirstOrDefault(x => x != null) : null;
                if (blk != null) Images.Draw(g, Images.Get(blk), new RectangleF(r.Right - 9, r.Y - 2, 10, 10));   // (blocked here)
                ti++;
            }
            var dd = S.D(S.Cur);
            string lab = dd.Name != "" ? dd.Name : "(click: name, clear)";
            Text(g, lab, fHead, Hover.Kind == Hit.Title ? Color.White : Ink, new RectangleF(DX, TITLE_Y, 250, 20), StringAlignment.Near);
            // (owner 2026-12-13, as the web tracker) LEVEL-X / SHRINE-X, one letter over each column, as the game's map
            // screen has it: the map lines up with the game's
            string word = ((Data.IsShrine(S.Cur) ? "SHRINE-" : "LEVEL-") + S.Cur).PadRight(8).Substring(0, 8);
            for (int c = 0; c < 8; c++)
                if (word[c] != ' ')
                    Text(g, word[c].ToString(), fLetter, Color.FromArgb(240, 240, 240), new RectangleF(DX + 2 + c * STRIDE, LAB_Y, RC, 18));
            Btn(g, new RectangleF(DX + 262, TITLE_Y, 72, 20), dd.Done ? "✓ Done" : "Done", Hit.Done);
            for (int i = 0; i < 64; i++) PaintRoom(g, dd, i);
            for (int i = 0; i < 64; i++)
            {
                if ((i & 7) < 7) PaintDoor(g, dd, "h" + i, DoorRectH(i), true, IsHover(Hit.DoorH, i));
                if (i < 56) PaintDoor(g, dd, "v" + i, DoorRectV(i), false, IsHover(Hit.DoorV, i));
            }
            PaintSide(g);
        }

        void PaintSide(Graphics g)
        {
            var slots = SideSlots(); var sd = S.SideOf(S.Cur);
            for (int j = 0; j < slots.Count; j++)
            {
                var r = SideRect(j); string k = slots[j]; bool hov = IsHover(Hit.Side, j);
                string pic = null; bool on = false; string label = null;
                switch (k)
                {
                    case "tri": on = S.Tri.Contains(int.Parse(S.Cur)); pic = "triforce"; label = S.Cur; break;
                    case "om": { var om = S.OM(int.Parse(S.Cur)); on = om.Item != null || om.Found; pic = om.Item ?? "oldman"; break; }
                    case "pot": on = sd.Pot != null; pic = sd.Pot; break;
                    case "box": on = sd.Box != null; pic = sd.Box; break;
                    case "st0": case "st1": { string v = sd.St[k[2] - '0']; on = v != null; pic = v; break; }
                    case "prize": on = sd.Prize != null; pic = sd.Prize; label = on ? null : "PRIZE"; break;
                    case "ganon": on = sd.Ganon; pic = "en_ganon"; break;
                    case "zelda": on = sd.Zelda; pic = "en_zelda"; break;
                }
                Box(g, r, on ? Color.FromArgb(40, 66, 48) : Panel, on ? Green : Color.FromArgb(70, 74, 90), hov);
                if (pic != null && (on || k == "tri" || k == "om" || k == "ganon" || k == "zelda"))
                    Images.Draw(g, on ? Images.Get(pic) : Images.Grey(pic), RectangleF.Inflate(r, -7, -7));
                if (!on && k == "pot") Images.Draw(g, Images.Silhouette("heart"), RectangleF.Inflate(r, -8, -8));   // (an empty heart room)
                if (!on && (k == "st0" || k == "st1")) PaintKind(g, "stair", RectangleF.Inflate(r, -4, -4));          // (item stairs)
                if (label != null && !(k == "tri" && false))
                    Text(g, label, k == "tri" ? fTag : fTag, on ? Gold : Dim, k == "tri" ? new RectangleF(r.Right - 12, r.Bottom - 13, 11, 12) : r);
            }
            // BLOCKED: three boxes, each what stopped Link here
            for (int j = 0; j < 3; j++)
            {
                var r = BlkRect(j); string v = sd.Blk[j];
                Box(g, r, v != null ? Color.FromArgb(80, 34, 34) : Panel, v != null ? Color.FromArgb(220, 70, 70) : Color.FromArgb(110, 60, 60), IsHover(Hit.Blk, j));
                if (v != null) Images.Draw(g, Images.Get(v), RectangleF.Inflate(r, -6, -6));
                else Text(g, "BLK", fTag, Color.FromArgb(150, 90, 90), r);
            }
            if (Hover.Kind == Hit.Side)
                Text(g, SideName(Hover.Key), fSmall, Ink, new RectangleF(DX + 2, SideY + 40, 330, 14), StringAlignment.Near);
            if (Hover.Kind == Hit.Blk)
                Text(g, "Blocked by" + (sd.Blk[Hover.Index] != null ? ": " + BlockerName(sd.Blk[Hover.Index]) : " (click: what?)"), fSmall, Ink, new RectangleF(DX + 2, SideY + 40, 330, 14), StringAlignment.Near);
        }

        string SideName(string k)
        {
            switch (k)
            {
                case "tri": return "Triforce piece " + S.Cur;
                case "om": return "Level " + S.Cur + " old man: what did you take?";
                case "pot": return "Heart room: its item";
                case "box": return S.Cur == "1" ? "Boomerang room: its item" : "Magical boomerang room: its item";
                case "st0": case "st1": return "Item stairs: the item";
                case "prize": return "Shrine " + S.Cur + " prize";
                case "ganon": return "Ganon beaten";
                case "zelda": return "Zelda saved";
            }
            return k;
        }

        void PaintRoom(Graphics g, Dungeon d, int i)
        {
            var r = RoomRect(i); Room c; d.Cells.TryGetValue(i.ToString(), out c);
            bool hov = IsHover(Hit.Room, i);
            if (c == null || c.R == 0)
            {
                using (var p = new Pen(hov ? Ink : Color.FromArgb(44, 48, 58), hov ? 1.6f : 1f)) g.DrawRectangle(p, r.X, r.Y, r.Width, r.Height);
                if (c == null) return;
            }
            else Box(g, r, c.R == 2 ? Color.FromArgb(46, 92, 60) : Color.FromArgb(78, 84, 104), Color.FromArgb(20, 20, 24), hov);
            string kind = c.M == "O" ? "O" : c.K;
            if (kind != null) PaintKind(g, kind, r);
            if (c.M == "E")
                using (var b = new SolidBrush(Gold))
                    g.FillPolygon(b, new[] { new PointF(r.X + r.Width / 2, r.Bottom - 14), new PointF(r.X + r.Width / 2 + 6, r.Bottom - 6), new PointF(r.X + r.Width / 2 - 6, r.Bottom - 6) });
            if (c.It != null)
            {
                string pic = null;
                for (int j = 0; j < Data.RoomItems.GetLength(0); j++) if (Data.RoomItems[j, 0] == c.It) pic = Data.RoomItems[j, 1];
                var ir = new RectangleF(r.Right - 15, r.Bottom - 15, 13, 13);
                if (pic != null) Images.Draw(g, Images.Get(pic), ir); else Text(g, "I", fHead, Gold, ir);
            }
            if (c.En != null)
            {
                string pic = null;
                for (int j = 0; j < Data.RoomEnemies.GetLength(0); j++) if (Data.RoomEnemies[j, 0] == c.En) pic = Data.RoomEnemies[j, 1];
                Images.Draw(g, Images.Get(pic), new RectangleF(r.X + 2, r.Bottom - 15, 13, 13));
            }
        }

        void PaintKind(Graphics g, string kind, RectangleF r)
        {
            var water = new SolidBrush(Color.FromArgb(60, 110, 210));
            var block = new SolidBrush(Color.FromArgb(30, 30, 36));
            float x = r.X, y = r.Y, w = r.Width, h = r.Height;
            Func<float, float, float, float, RectangleF> R = (a, b, c, d) => new RectangleF(x + w * a / 100, y + h * b / 100, w * c / 100, h * d / 100);
            switch (kind)
            {
                case "O": Images.Draw(g, Images.Get("oldman"), RectangleF.Inflate(r, -8, -8)); break;
                case "ganon": case "zelda": Images.Draw(g, Images.Get("en_" + kind), RectangleF.Inflate(r, -5, -5)); break;
                case "vmoat": g.FillRectangle(water, R(60, 0, 14, 100)); break;
                case "hmoat": g.FillRectangle(water, R(0, 24, 100, 14)); break;
                case "hmoat2": g.FillRectangle(water, R(0, 22, 100, 13)); g.FillRectangle(water, R(0, 65, 100, 13)); break;
                case "circle":
                    using (var p = new Pen(water.Color, w * 0.13f)) { var q = R(20, 20, 60, 60); g.DrawRectangle(p, q.X, q.Y, q.Width, q.Height); }
                    break;
                case "chevy":           // (owner 2026-12-13: as the room - all water but its chevy of land and a spot by each door)
                    using (var path = new GraphicsPath(FillMode.Alternate))
                    {
                        path.AddRectangle(R(0, 0, 100, 100));
                        path.AddPolygon(new[] { Pt(r, 14, 38), Pt(r, 32, 38), Pt(r, 32, 26), Pt(r, 68, 26), Pt(r, 68, 38), Pt(r, 86, 38),
                                                Pt(r, 86, 62), Pt(r, 68, 62), Pt(r, 68, 74), Pt(r, 32, 74), Pt(r, 32, 62), Pt(r, 14, 62) });
                        path.AddRectangle(R(40, 0, 20, 12)); path.AddRectangle(R(40, 88, 20, 12));
                        path.AddRectangle(R(0, 40, 10, 20)); path.AddRectangle(R(90, 40, 10, 20));
                        g.FillPath(water, path);
                    }
                    break;
                case "tmoat": g.FillRectangle(water, R(8, 14, 84, 29)); g.FillRectangle(water, R(8, 43, 17, 57)); g.FillRectangle(water, R(75, 43, 17, 57)); break;
                case "lava":
                    using (var lava = new SolidBrush(Color.FromArgb(220, 80, 30))) { g.FillRectangle(lava, R(8, 0, 17, 100)); g.FillRectangle(lava, R(17, 14, 75, 29)); g.FillRectangle(lava, R(75, 43, 17, 57)); }
                    break;
                case "hchute": g.FillRectangle(block, R(10, 28, 80, 10)); g.FillRectangle(block, R(10, 62, 80, 10)); break;
                case "vchute": g.FillRectangle(block, R(34, 8, 8, 84)); g.FillRectangle(block, R(58, 8, 8, 84)); break;
                case "stair":
                    using (var st = new SolidBrush(Color.FromArgb(200, 200, 210)))
                        g.FillPolygon(st, new[] { Pt(r, 20, 80), Pt(r, 40, 80), Pt(r, 40, 62), Pt(r, 58, 62), Pt(r, 58, 44), Pt(r, 76, 44), Pt(r, 76, 26), Pt(r, 86, 26), Pt(r, 86, 80), Pt(r, 20, 80) });
                    Text(g, "I", fHead, Gold, R(4, 4, 34, 34));
                    break;
                case "q": Text(g, "?", fNum, Gold, r); break;
                default:
                    if (kind.Length == 2 && kind[0] == 'n')
                    {
                        Color[] cs = { Color.White, Color.FromArgb(255, 120, 120), Color.FromArgb(120, 200, 255), Color.FromArgb(140, 240, 140),
                                       Color.FromArgb(255, 210, 90), Color.FromArgb(220, 140, 255), Color.FromArgb(255, 170, 90), Color.FromArgb(150, 255, 230), Color.FromArgb(255, 140, 200) };
                        Text(g, kind.Substring(1), fNum, cs[kind[1] - '0'], r);
                    }
                    break;
            }
            water.Dispose(); block.Dispose();
        }
        static PointF Pt(RectangleF r, float a, float b) { return new PointF(r.X + r.Width * a / 100, r.Y + r.Height * b / 100); }

        void PaintDoor(Graphics g, Dungeon d, string key, RectangleF r, bool h, bool hov)
        {
            int v; d.Doors.TryGetValue(key, out v);
            if (v == Data.WallDoor)
                using (var p = new Pen(Color.FromArgb(220, 50, 50), 1.6f))
                {
                    if (h) g.DrawLine(p, r.X + r.Width / 2, r.Y - 8, r.X + r.Width / 2, r.Bottom + 8);
                    else g.DrawLine(p, r.X - 8, r.Y + r.Height / 2, r.Right + 8, r.Y + r.Height / 2);
                }
            else if (v > 0 && v < Data.DoorColors.Length)
                using (var b = new SolidBrush(Data.DoorColors[v])) g.FillRectangle(b, r);
            if (hov) using (var p = new Pen(Ink, 1f)) g.DrawRectangle(p, r.X, r.Y, r.Width, r.Height);
        }

        // ------------------------------------------------------------ input
        protected override void OnMouseMove(MouseEventArgs e)
        {
            base.OnMouseMove(e);
            var t = HitTest(ToCanvas(e.Location));
            if (!t.Same(Hover)) { Hover = t; Invalidate(); }
        }
        protected override void OnMouseLeave(EventArgs e) { base.OnMouseLeave(e); Hover = new Target(Hit.None, 0); Invalidate(); }

        protected override void OnMouseDown(MouseEventArgs e)
        {
            base.OnMouseDown(e);
            Focus();
            var t = HitTest(ToCanvas(e.Location));
            bool right = e.Button == MouseButtons.Right;
            if (e.Button == MouseButtons.Middle)
            {
                // (owner 2026-12-13) Chaos: the middle button flips a two-version screen's picture (its set together)
                if (t.Kind == Hit.Ow && S.Owm == "chaos" && Data.Flips.ContainsKey(t.Index))
                {
                    bool on; S.Flip.TryGetValue(t.Index.ToString(), out on); on = !on;
                    int[] set = Data.FlipSets.FirstOrDefault(x => x.Contains(t.Index)) ?? new[] { t.Index };
                    foreach (var x in set) S.Flip[x.ToString()] = on;
                    Status = Data.ScreenName(t.Index) + ": its " + (on ? "2Q" : "1Q") + " version";
                    Change();
                }
                return;
            }
            Click_(t, right, e.Location);
        }

        protected override void OnMouseWheel(MouseEventArgs e)
        {
            base.OnMouseWheel(e);
            var t = HitTest(ToCanvas(e.Location));
            int w = e.Delta < 0 ? 1 : e.Delta > 0 ? -1 : 0;
            if (w == 0) return;
            var d = S.D(S.Cur);
            if (t.Kind == Hit.Room) { if (w > 0) RoomItemMenu(t.Index, false, e.Location); else RoomItemMenu(t.Index, true, e.Location); }
            else if (t.Kind == Hit.DoorH || t.Kind == Hit.DoorV)
            {
                string key = (t.Kind == Hit.DoorH ? "h" : "v") + t.Index; int v; d.Doors.TryGetValue(key, out v);
                int k = Array.IndexOf(Data.WheelDoors, v), n = Data.WheelDoors.Length;
                int nv = k < 0 ? (w < 0 ? Data.WheelDoors[0] : Data.WheelDoors[n - 1]) : Data.WheelDoors[(k + (w < 0 ? 1 : -1) + n) % n];
                d.Doors[key] = nv; Change();
            }
            else if (t.Kind == Hit.Item) Click_(t, w > 0, e.Location);
        }

        void Click_(Target t, bool right, Point at)
        {
            switch (t.Kind)
            {
                case Hit.Item:
                    {
                        var it = Data.Items[t.Index]; int n = it.Steps.Length + 1;
                        S.Items[it.Id] = (S.Item(it.Id) + (right ? -1 : 1) + n) % n; Change(); break;
                    }
                case Hit.HeartsMinus: S.Hearts = Math.Max(3, S.Hearts - 1); Change(); break;
                case Hit.HeartsPlus: S.Hearts = Math.Min(16, S.Hearts + 1); Change(); break;
                case Hit.BombMinus: S.BombMax = Math.Max(8, S.BombMax - Math.Max(1, S.BombStep)); Change(); break;
                case Hit.BombPlus: if (right) AskBombStep(at, false); else Give("bombs", at); break;
                case Hit.Tri: if (S.Tri.Contains(t.Index)) S.Tri.Remove(t.Index); else S.Tri.Add(t.Index); Change(); break;
                case Hit.Shrine: { string c = "ABCD"[t.Index].ToString(); if (S.Shrines.Contains(c)) S.Shrines.Remove(c); else S.Shrines.Add(c); Change(); break; }
                case Hit.OldMan: OldManMenu(t.Index, at); break;
                case Hit.Side: SideClick(t.Key, right, at); break;
                case Hit.Blk:
                    if (right) { S.SideOf(S.Cur).Blk[t.Index] = null; Change(); } else BlockMenu(t.Index, at);
                    break;
                case Hit.Acc: ToggleAcc(Data.Access[t.Index, 0]); break;
                case Hit.Avail: ToggleAcc("avail"); break;
                case Hit.TimerGo:
                    if (S.TimerStart != 0) { S.TimerMs = (long)S.Elapsed.TotalMilliseconds; S.TimerStart = 0; }
                    else S.TimerStart = DateTime.UtcNow.Ticks;
                    Change(); break;
                case Hit.TimerReset:
                    if (MessageBox.Show(this, "Reset the timer?", "Timer", MessageBoxButtons.OKCancel) == DialogResult.OK) { S.TimerMs = 0; S.TimerStart = 0; Change(); }
                    break;
                case Hit.Cave: CaveMenu(CaveKeys[t.Index], right, at); break;
                case Hit.Ow:
                    if (right) OwRight(t.Index, at); else OwMenu(t.Index, at);
                    break;
                case Hit.Relic: S.Relics[t.Index.ToString()] = (S.Relic(t.Index) + (right ? 2 : 1)) % 3; Change(); break;
                case Hit.Tab: S.Cur = t.Key; Change(); break;
                case Hit.Title: TitleMenu(at); break;
                case Hit.Done: S.D(S.Cur).Done = !S.D(S.Cur).Done; Change(); break;
                case Hit.Room: RoomClick(t.Index, right, at); break;
                case Hit.DoorH:
                case Hit.DoorV:
                    {
                        var d = S.D(S.Cur); string key = (t.Kind == Hit.DoorH ? "h" : "v") + t.Index; int v; d.Doors.TryGetValue(key, out v);
                        int nv = right ? (v == Data.WallDoor ? 0 : Data.WallDoor) : (v == 1 ? 0 : 1);
                        if (nv == 0) d.Doors.Remove(key); else d.Doors[key] = nv;
                        Change(); break;
                    }
            }
        }

        // ------------------------------------------------------------ the overworld
        public void ToggleX(int s) { if (S.OwDone(s)) S.OwX.Remove(s.ToString()); else S.OwX[s.ToString()] = true; }

        /// <summary>A mark on a screen (the same again: off). Each level and shrine on one screen only.</summary>
        public void SetMark(int s, string id)
        {
            string key = s.ToString();
            if (S.OwMark(s) == id) { S.Ow.Remove(key); Change(); return; }
            if (id.Length == 2 && (id[0] == 'L' || id[0] == 'S'))
                foreach (var kv in S.Ow.Where(kv => kv.Value == id).ToList()) S.Ow.Remove(kv.Key);
            S.Ow[key] = id;
            // (owner 2026-12-13) a level or shrine marked: its map opened
            if (id.Length == 2 && id[0] == 'L' && char.IsDigit(id[1])) S.Cur = id.Substring(1);
            if (id.Length == 2 && id[0] == 'S' && "ABCD".IndexOf(id[1]) >= 0 && S.OptShrines) S.Cur = id.Substring(1);
            Change();
        }

        /// <summary>(owner 2026-12-13) right-click on the map: a shop's purchase, a relic shop's relic, a triforce
        /// cave's / the coast's item; anywhere else, the X.</summary>
        void OwRight(int s, Point at)
        {
            string m = S.OwMark(s);
            if (m == "shop" || m == "potion") { BuyMenu(s, at); return; }
            if (m == "relic") { RelicBuyMenu(s, at); return; }
            if (m == "tri35" || m == "tri68") { CaveMenu(m.Substring(3), false, at); return; }
            if (m == "coast" || (s == Data.Coast && m == null)) { CaveMenu("coast", false, at); return; }
            ToggleX(s); Change();
        }

        /// <summary>(owner 2026-12-13) which Any Road a screen is: 1 to 4, each on one screen only.</summary>
        void RoadMenu(int s, Point at)
        {
            string cur = S.OwMark(s);
            var ch = new List<Choice>();
            for (int n = 1; n <= 4; n++)
            {
                string id = "road" + n;
                if (S.Ow.Any(kv => kv.Value == id && kv.Key != s.ToString())) continue;   // (used on another screen)
                ch.Add(Choice.Label("R" + n, Data.KindColor("road"), "Any Road " + n, () => SetMark(s, id), cur == id));
            }
            var btn = new List<KeyValuePair<string, Action>>();
            if (cur != null && cur.StartsWith("road")) btn.Add(new KeyValuePair<string, Action>("Clear", () => { S.Ow.Remove(s.ToString()); Change(); }));
            new Picker(Data.ScreenName(s) + ": which Any Road?", ch, btn, 4).ShowAt(this, at);
        }

        /// <summary>(owner 2026-12-13) Gambitomized, a shop closes once Link buys: its mark off the map, the screen X'd
        /// (what he bought still kept, so it isn't offered again).</summary>
        void Closed(string key)
        {
            if (!S.OptGambitomized) return;
            S.Ow.Remove(key);
            S.OwX[key] = true;
        }

        void BuyMenu(int s, Point at)
        {
            string key = s.ToString(), cur; S.Buy.TryGetValue(key, out cur);
            var taken = S.Taken();
            var ch = new List<Choice>();
            for (int i = 0; i < Data.FindItems.GetLength(0); i++)
            {
                string img = Data.FindItems[i, 0], name = Data.FindItems[i, 1];
                if (img == "rupee") continue;
                if (taken.Contains(img) && cur != img) continue;
                ch.Add(Choice.Pic(img, name, () => { S.Buy[key] = img; Closed(key); Give(img, at); Change(); }, cur == img));
            }
            var btn = new List<KeyValuePair<string, Action>>
            {
                new KeyValuePair<string, Action>("Clear", () => { S.Buy.Remove(key); Change(); }),
                new KeyValuePair<string, Action>(S.OwDone(s) ? "Take the X off" : "X it out", () => { ToggleX(s); Change(); }),
            };
            new Picker(Data.ScreenName(s) + " shop: what did you buy?", ch, btn, 8).ShowAt(this, at);
        }

        void RelicBuyMenu(int s, Point at)
        {
            string key = s.ToString(), cur; S.Buy.TryGetValue(key, out cur);
            var ch = new List<Choice>();
            for (int i = 0; i < Data.RelicNames.Length; i++)
            {
                int ri = i; string pic = "rel_" + i.ToString("00");
                if (S.Relic(i) == 2 && cur != pic) continue;                      // (bought already)
                if (!S.ShowAllRelics && !Data.RelicOffered(S, i) && S.Relic(i) == 0) continue;
                ch.Add(Choice.Pic(pic, Data.RelicNames[i] + (i < Data.RelicEffects.Length ? "  ·  " + Data.RelicEffects[i] : ""), () =>
                {
                    string old; if (S.Buy.TryGetValue(key, out old) && old.StartsWith("rel_")) S.Relics[int.Parse(old.Substring(4)).ToString()] = 1;
                    S.Buy[key] = pic; S.Relics[ri.ToString()] = 2; Closed(key); Change();
                }, cur == pic));
            }
            var btn = new List<KeyValuePair<string, Action>>
            {
                new KeyValuePair<string, Action>("Clear", () =>
                {
                    string old; if (S.Buy.TryGetValue(key, out old) && old.StartsWith("rel_")) S.Relics[int.Parse(old.Substring(4)).ToString()] = 1;
                    S.Buy.Remove(key); Change();
                }),
                new KeyValuePair<string, Action>(S.OwDone(s) ? "Take the X off" : "X it out", () => { ToggleX(s); Change(); }),
            };
            new Picker(Data.ScreenName(s) + " relic shop: what did you buy?", ch, btn, 9).ShowAt(this, at);
        }

        /// <summary>A triforce cave (its pieces asked, then its item) or the coast (its item).</summary>
        void CaveMenu(string k, bool right, Point at)
        {
            if (right)
            {
                if (k == "coast") S.Coast = null; else { S.CaveItem.Remove(k); S.CaveN.Remove(k); }
                Change(); return;
            }
            var ch = new List<Choice>();
            string cur = k == "coast" ? S.Coast : (S.CaveItem.ContainsKey(k) ? S.CaveItem[k] : null);
            int n0; S.CaveN.TryGetValue(k, out n0);
            if (k != "coast")
                for (int n = k == "35" ? 3 : 6; n <= (k == "35" ? 5 : 8); n++)
                {
                    int v = n;
                    ch.Add(Choice.Label(n + "▲", Color.FromArgb(240, 140, 30), "Asks for " + n + " triforce pieces", () =>
                    {
                        S.CaveN[k] = v; Change();
                        if (!S.CaveItem.ContainsKey(k)) CaveMenu(k, false, at);       // (then its item)
                    }, n0 == n));
                }
            var taken = S.Taken();
            for (int i = 0; i < Data.FindItems.GetLength(0); i++)
            {
                string img = Data.FindItems[i, 0], name = Data.FindItems[i, 1];
                if (taken.Contains(img) && cur != img) continue;
                ch.Add(Choice.Pic(img, name, () =>
                {
                    if (k == "coast") S.Coast = img; else S.CaveItem[k] = img;
                    Give(img, at); Change();
                }, cur == img));
            }
            var btn = new List<KeyValuePair<string, Action>>
            {
                new KeyValuePair<string, Action>("Clear", () => CaveMenu(k, true, at)),
            };
            string title = k == "coast" ? "The coast item" : "Triforce cave (" + (k == "35" ? "3-5" : "6-8") + " pieces): pieces asked, and its item";
            new Picker(title, ch, btn, 8).ShowAt(this, at);
        }

        ContextMenuStrip NewMenu(string title)
        {
            var m = new ContextMenuStrip { ShowImageMargin = true, ImageScalingSize = new Size(24, 24), Font = new Font("Segoe UI", 9f) };
            m.Items.Add(new ToolStripLabel(title) { Font = new Font("Segoe UI", 9f, FontStyle.Bold) });
            m.Items.Add(new ToolStripSeparator());
            return m;
        }
        static ToolStripMenuItem Item(string text, Image img, Action a, bool check = false)
        {
            var i = new ToolStripMenuItem(text, img, (s, e) => a()) { Checked = check };
            return i;
        }

        void OwMenu(int s, Point at)
        {
            string cur = S.OwMark(s);
            var ch = new List<Choice>();
            foreach (var mk in Data.Marks)
            {
                if (mk.Kind == "shr" && !S.OptShrines) continue;
                if (mk.Kind == "road" && mk.Id != "road") continue;                   // (the numbered roads: the road's box)
                if (mk.Id == "rupee" && cur != "rupee") continue;                     // (owner 2026-12-13: not offered)
                if (!S.OptRelics && (mk.Id == "relic" || mk.Id == "book")) continue;
                // (owner 2026-12-13) Gambitomized seeds have no potion shops, sword caves or take anys: not offered
                if (S.OptGambitomized && (mk.Id == "potion" || mk.Id == "wsw" || mk.Id == "msw" || mk.Id == "take") && cur != mk.Id) continue;
                string id = mk.Id;
                if (id == "road")
                {
                    bool isRoad = cur != null && cur.StartsWith("road");
                    ch.Add(Choice.Label(isRoad ? Data.MarkOf(cur).Label : mk.Label, Data.KindColor(mk.Kind), "Any Road (which one: 1-4)", () => RoadMenu(s, at), isRoad));
                    continue;
                }
                ch.Add(Choice.Label(mk.Label, Data.KindColor(mk.Kind), mk.Name, () => SetMark(s, id), cur == id));
            }
            var btn = new List<KeyValuePair<string, Action>>
            {
                new KeyValuePair<string, Action>(S.OwDone(s) ? "Take the X off" : "X it out", () => { ToggleX(s); Change(); }),
            };
            if (cur != null) btn.Add(new KeyValuePair<string, Action>("Clear", () => { S.Ow.Remove(s.ToString()); Change(); }));
            new Picker(Data.ScreenName(s) + (IsEntrance(s) ? "" : " (not an entrance)"), ch, btn, 9).ShowAt(this, at);
        }

        // ------------------------------------------------------------ old men
        void OldManMenu(int n, Point at)
        {
            var om = S.OM(n);
            var taken = S.Taken();
            var ch = new List<Choice>();
            for (int i = 0; i < Data.OldManItems.GetLength(0); i++)
            {
                string img = Data.OldManItems[i, 0], name = Data.OldManItems[i, 1];
                if (taken.Contains(img) && om.Item != img) continue;          // (owner 2026-12-13: picked elsewhere)
                ch.Add(Choice.Pic(img, name, () => { om.Item = img; om.Found = true; Give(img, at); Change(); }, om.Item == img));
            }
            var btn = new List<KeyValuePair<string, Action>>
            {
                new KeyValuePair<string, Action>("Found, nothing taken", () => { om.Found = true; om.Item = null; Change(); }),
                new KeyValuePair<string, Action>("Clear", () => { S.OldMen.Remove(n.ToString()); Change(); }),
            };
            new Picker("Level " + n + " old man: what did you take?", ch, btn, 7).ShowAt(this, at);
        }

        /// <summary>An item taken: into the inventory. The first bomb upgrade asks the seed's amount (+2 to +6); after
        /// that each adds it by itself (owner 2026-12-13).</summary>
        void Give(string img, Point at)
        {
            if (img == "bombs" && S.BombStep == 0) { AskBombStep(at, true); return; }
            S.Give(img);
            Change();
        }

        void AskBombStep(Point at, bool add)
        {
            var ch = new List<Choice>();
            for (int n = 2; n <= 6; n++)
            {
                int v = n;
                ch.Add(Choice.Label("+" + n, Color.FromArgb(70, 90, 150), "Each bomb upgrade: +" + n + " bombs", () =>
                {
                    S.BombStep = v;
                    if (add) S.BombMax = Math.Min(32, S.BombMax + v);
                    Change();
                }, S.BombStep == n));
            }
            new Picker(add ? "Bomb upgrade: how many more bombs?" : "This seed's bomb upgrade amount", ch, null, 5).ShowAt(this, at);
        }

        // ------------------------------------------------------------ the level's boxes
        void SideClick(string k, bool right, Point at)
        {
            var sd = S.SideOf(S.Cur);
            switch (k)
            {
                case "tri": { int n = int.Parse(S.Cur); if (S.Tri.Contains(n)) S.Tri.Remove(n); else S.Tri.Add(n); Change(); return; }
                case "om": OldManMenu(int.Parse(S.Cur), at); return;
                case "ganon": sd.Ganon = !sd.Ganon; Change(); return;
                case "zelda": sd.Zelda = !sd.Zelda; Change(); return;
            }
            string cur = k == "pot" ? sd.Pot : k == "box" ? sd.Box : k == "prize" ? sd.Prize : sd.St[k[2] - '0'];
            Action<string> set = v =>
            {
                if (k == "pot") sd.Pot = v; else if (k == "box") sd.Box = v; else if (k == "prize") sd.Prize = v; else sd.St[k[2] - '0'] = v;
                if (v != null) Give(v, at);
                if (k == "prize") { string c = S.Cur; if (v != null && !S.Shrines.Contains(c)) S.Shrines.Add(c); if (v == null) S.Shrines.Remove(c); }
                Change();
            };
            if (right && cur != null) { set(null); return; }
            FindMenu(SideName(k), cur, set, at);
        }

        static string BlockerName(string img)
        {
            for (int i = 0; i < Data.Blockers.GetLength(0); i++) if (Data.Blockers[i, 0] == img) return Data.Blockers[i, 1];
            return img;
        }

        void BlockMenu(int j, Point at)
        {
            var sd = S.SideOf(S.Cur);
            var ch = new List<Choice>();
            for (int i = 0; i < Data.Blockers.GetLength(0); i++)
            {
                string img = Data.Blockers[i, 0], name = Data.Blockers[i, 1];
                ch.Add(Choice.Pic(img, name, () => { sd.Blk[j] = sd.Blk[j] == img ? null : img; Change(); }, sd.Blk[j] == img));
            }
            var btn = new List<KeyValuePair<string, Action>> { new KeyValuePair<string, Action>("Clear", () => { sd.Blk[j] = null; Change(); }) };
            new Picker((Data.IsShrine(S.Cur) ? "Shrine " : "Level ") + S.Cur + ": blocked by", ch, btn, 7).ShowAt(this, at);
        }

        /// <summary>What a room or prize held: the item deck's items, those already picked elsewhere left out.</summary>
        void FindMenu(string title, string cur, Action<string> set, Point at)
        {
            var taken = S.Taken();
            var ch = new List<Choice>();
            for (int i = 0; i < Data.FindItems.GetLength(0); i++)
            {
                string img = Data.FindItems[i, 0], name = Data.FindItems[i, 1];
                if (taken.Contains(img) && cur != img) continue;
                ch.Add(Choice.Pic(img, name, () => set(img), cur == img));
            }
            var btn = new List<KeyValuePair<string, Action>> { new KeyValuePair<string, Action>("Clear", () => set(null)) };
            new Picker(title, ch, btn, 8).ShowAt(this, at);
        }

        // ------------------------------------------------------------ dungeons
        void TitleMenu(Point at)
        {
            var d = S.D(S.Cur);
            var m = NewMenu((Data.IsShrine(S.Cur) ? "Shrine " : "Level ") + S.Cur);
            var nick = new ToolStripMenuItem("Nickname");
            nick.DropDownItems.Add(Item("(none)", null, () => { d.Name = ""; Change(); }, d.Name == ""));
            foreach (var nm in Data.Nicknames) { string v = nm; nick.DropDownItems.Add(Item(v, null, () => { d.Name = v; Change(); }, d.Name == v)); }
            m.Items.Add(nick);
            m.Items.Add(Item("Clear this map", null, () =>
            {
                if (MessageBox.Show(this, "Clear this dungeon's map?", "Clear map", MessageBoxButtons.OKCancel) == DialogResult.OK)
                { S.Dun.Remove(S.Cur); Change(); }
            }));
            m.Show(this, at);
        }

        void RoomClick(int i, bool right, Point at)
        {
            var d = S.D(S.Cur); string key = i.ToString();
            if (d.Cells.Count == 0) { d.Cells[key] = new Room { R = 1, M = "E" }; Change(); return; }
            if (right) { KindMenu(i, at); return; }
            Room c; if (!d.Cells.TryGetValue(key, out c)) { c = new Room(); d.Cells[key] = c; }
            c.R = c.R == 1 ? 2 : 1;
            Change();
        }

        /// <summary>A room's kind (from the menu or a hotkey); the same again: a plain room.</summary>
        public void SetKind(int i, string id, bool toggle = true)
        {
            var d = S.D(S.Cur); string key = i.ToString();
            if (id == "x") { d.Cells.Remove(key); Change(); return; }
            Room c; if (!d.Cells.TryGetValue(key, out c)) { c = new Room(); d.Cells[key] = c; }
            if (c.R == 0) c.R = 1;
            if (id == "E" || id == "O")
            {
                bool off = toggle && c.M == id;
                if (!off && !(id == "O" && S.Cur == "9"))
                    foreach (var kv in d.Cells.Where(kv => kv.Key != key && kv.Value.M == id).ToList())
                    { kv.Value.M = null; if (kv.Value.Empty) d.Cells.Remove(kv.Key); }
                c.M = off ? null : id;
            }
            else if (id == "blank") c.K = null;
            else
            {
                if (toggle && c.K == id) c.K = null;
                else
                {
                    if (id.Length == 2 && id[0] == 'n' && d.Cells.Count(kv => kv.Key != key && kv.Value.K == id) >= 2) return;  // (a pair at most)
                    c.K = id;
                }
            }
            Change();
        }

        static readonly Dictionary<string, string> KindTag = new Dictionary<string, string>
        {
            { "blank", "□" }, { "E", "↑" }, { "stair", "I" }, { "q", "?" }, { "vmoat", "│" }, { "hmoat", "─" }, { "hmoat2", "═" },
            { "chevy", "CHV" }, { "circle", "○" }, { "tmoat", "T" }, { "lava", "LAV" }, { "hchute", "⇔" }, { "vchute", "⇕" }, { "x", "✕" },
        };
        void KindMenu(int i, Point at)
        {
            var d = S.D(S.Cur); Room c; d.Cells.TryGetValue(i.ToString(), out c);
            var ch = new List<Choice>();
            for (int j = 0; j < Data.RoomKinds.GetLength(0); j++)
            {
                string id = Data.RoomKinds[j, 0], name = Data.RoomKinds[j, 1];
                if (id == "O" && Data.IsShrine(S.Cur)) continue;
                bool cur = c != null && (id == "E" || id == "O" ? c.M == id : id == "blank" ? c.R > 0 && c.K == null : c.K == id);
                Action a = () => SetKind(i, id);
                if (id == "O") ch.Add(Choice.Pic("oldman", name, a, cur));
                else if (id == "ganon" || id == "zelda") ch.Add(Choice.Pic("en_" + id, name, a, cur));
                else if (id.Length == 2 && id[0] == 'n') ch.Add(Choice.Label(id.Substring(1), Color.FromArgb(70, 76, 96), name, a, cur));
                else
                {
                    string tag; if (!KindTag.TryGetValue(id, out tag)) tag = id;
                    Color col = id.Contains("moat") || id == "chevy" || id == "circle" ? Color.FromArgb(60, 110, 210) : id == "lava" ? Color.FromArgb(220, 80, 30)
                        : id == "x" ? Color.FromArgb(150, 50, 50) : id == "E" || id == "stair" ? Color.FromArgb(200, 160, 40) : Color.FromArgb(70, 76, 96);
                    ch.Add(Choice.Label(tag, col, name, a, cur));
                }
            }
            var btn = new List<KeyValuePair<string, Action>>();
            if (c != null && c.M == "O" && !Data.IsShrine(S.Cur))
            {
                int n = int.Parse(S.Cur);
                btn.Add(new KeyValuePair<string, Action>("Old man: what did you take?", () => OldManMenu(n, at)));
            }
            new Picker(Data.RoomName(i) + ": room", ch, btn, 7).ShowAt(this, at);
        }

        void RoomItemMenu(int i, bool enemies, Point at)
        {
            var d = S.D(S.Cur); string key = i.ToString(); Room c0; d.Cells.TryGetValue(key, out c0);
            var list = enemies ? Data.RoomEnemies : Data.RoomItems;
            var ch = new List<Choice>();
            for (int j = 0; j < list.GetLength(0); j++)
            {
                string id = list[j, 0], pic = list[j, 1], name = list[j, 2];
                bool cur = c0 != null && (enemies ? c0.En : c0.It) == id;
                Action a = () =>
                {
                    Room c; if (!d.Cells.TryGetValue(key, out c)) { c = new Room(); d.Cells[key] = c; }
                    if (c.R == 0) c.R = 1;
                    if (enemies) c.En = c.En == id ? null : id; else c.It = c.It == id ? null : id;
                    if (c.Empty) d.Cells.Remove(key);
                    Change();
                };
                ch.Add(pic != null ? Choice.Pic(pic, name, a, cur) : Choice.Label("I", Color.FromArgb(200, 160, 40), name, a, cur));
            }
            var btn = new List<KeyValuePair<string, Action>>
            {
                new KeyValuePair<string, Action>(enemies ? "No enemy" : "No item", () =>
                {
                    Room c; if (d.Cells.TryGetValue(key, out c)) { if (enemies) c.En = null; else c.It = null; if (c.Empty) d.Cells.Remove(key); }
                    Change();
                }),
                new KeyValuePair<string, Action>(enemies ? "Items" : "Enemies", () => RoomItemMenu(i, !enemies, at)),
            };
            new Picker(Data.RoomName(i) + ": " + (enemies ? "enemy" : "item"), ch, btn, 8).ShowAt(this, at);
        }

        // ------------------------------------------------------------ hotkeys
        /// <summary>A hotkey pressed (anywhere): the action for the square or room under the mouse, if any.</summary>
        public bool HotKey(KeyConfig cfg, Keys key)
        {
            if (Hover.Kind == Hit.Ow)
            {
                var act = cfg.ActionFor("ow", key);
                if (act == null) return false;
                if (act == "X") { ToggleX(Hover.Index); Change(); }
                else if (act[0] == 'S' && act.Length == 2 && !S.OptShrines) return false;
                else SetMark(Hover.Index, act);
                Status = Data.ScreenName(Hover.Index) + ": " + (act == "X" ? "X" : (Data.MarkOf(act) != null ? Data.MarkOf(act).Name : act));
                Invalidate();
                return true;
            }
            if (Hover.Kind == Hit.Blk)
            {
                var act = cfg.ActionFor("blk", key);
                if (act == null) return false;
                var sd = S.SideOf(S.Cur); sd.Blk[Hover.Index] = sd.Blk[Hover.Index] == act ? null : act;
                Status = "Blocked by " + BlockerName(act); Change();
                return true;
            }
            if (Hover.Kind == Hit.Room)
            {
                var act = cfg.ActionFor("dun", key);
                if (act == null) return false;
                SetKind(Hover.Index, act);
                Status = Data.RoomName(Hover.Index) + ": " + Data.RoomKindName(act);
                Invalidate();
                return true;
            }
            return false;
        }

        /// <summary>The hovered target from where the mouse is now (the hook's keys come with no mouse event).</summary>
        public void UpdateHover()
        {
            var p = PointToClient(Cursor.Position);
            var t = ClientRectangle.Contains(p) ? HitTest(ToCanvas(p)) : new Target(Hit.None, 0);
            if (!t.Same(Hover)) { Hover = t; Invalidate(); }
        }
    }
}
