using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.Windows.Forms;

namespace GambitTracker
{
    static class Program
    {
        /// <summary>
        /// GambitTracker.exe: the tracker. GambitTracker.exe --shot FILE.png [demo] [WIDTHxHEIGHT]: a picture of it (for
        /// the build's checks; "demo" a run with things marked), nothing kept.
        /// </summary>
        [STAThread]
        static int Main(string[] args)
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            if (args.Length >= 1 && args[0].StartsWith("--"))
            {
                // (the build's pictures: an error ends it with a message, never a box waiting for a click)
                Application.SetUnhandledExceptionMode(UnhandledExceptionMode.ThrowException);
                try { return args[0] == "--shot" ? Shot(args) : args[0] == "--pick" ? Pick(args[1]) : 2; }
                catch (Exception e) { Console.Error.WriteLine(e); System.IO.File.WriteAllText("shot-error.txt", e.ToString()); return 1; }
            }
            // a slip in the tracker: noted (error.log beside the run), the tracker carries on
            Application.ThreadException += (o, e) =>
            {
                try { System.IO.Directory.CreateDirectory(State.Folder); System.IO.File.AppendAllText(System.IO.Path.Combine(State.Folder, "error.log"), DateTime.Now + " " + e.Exception + "\r\n"); } catch (Exception) { }
            };
            if (args.Length >= 2 && args[0] == "--shot") return Shot(args);
            if (args.Length >= 2 && args[0] == "--pick") return Pick(args[1]);
            Application.Run(new MainForm(State.Load()));
            return 0;
        }

        static int Shot(string[] args)
        {
            var s = Array.IndexOf(args, "demo") >= 0 ? Demo() : new State();
            s.TallLayout = Array.IndexOf(args, "tall") >= 0;
            if (Array.IndexOf(args, "chaos") >= 0) { s.Owm = "chaos"; s.Ow.Clear(); s.OwX.Clear(); s.Flip["55"] = s.Flip["56"] = s.Flip["71"] = true; s.Ow["60"] = "L3"; }
            int w = s.TallLayout ? 724 : 1400, h = s.TallLayout ? 1000 : 560;
            foreach (var a in args)
            {
                var p = a.Split('x');
                int pw, ph;
                if (p.Length == 2 && int.TryParse(p[0], out pw) && int.TryParse(p[1], out ph)) { w = pw; h = ph; }
            }
            using (var f = new MainForm(s, false))
            {
                f.StartPosition = FormStartPosition.Manual; f.Location = new Point(-20000, -20000);
                f.ClientSize = new Size(w, h);
                f.Show();
                Application.DoEvents();
                using (var b = new Bitmap(f.Width, f.Height))
                {
                    f.DrawToBitmap(b, new Rectangle(0, 0, f.Width, f.Height));
                    b.Save(args[1], ImageFormat.Png);
                }
                f.Hide();
            }
            return 0;
        }

        /// <summary>A picture of the item picker (the build's checks): a heart room's, the bow already picked elsewhere.</summary>
        static int Pick(string path)
        {
            var s = Demo();
            var taken = s.Taken();
            var ch = new System.Collections.Generic.List<Choice>();
            for (int i = 0; i < Data.FindItems.GetLength(0); i++)
            {
                string img = Data.FindItems[i, 0];
                if (taken.Contains(img)) continue;
                ch.Add(Choice.Pic(img, Data.FindItems[i, 1], () => { }, img == "key"));
            }
            var btn = new System.Collections.Generic.List<System.Collections.Generic.KeyValuePair<string, Action>>
                { new System.Collections.Generic.KeyValuePair<string, Action>("Clear", () => { }) };
            new Picker("Heart room: its item", ch, btn, 8).Snapshot(path);
            return 0;
        }

        /// <summary>A run part way through, for the build's pictures.</summary>
        static State Demo()
        {
            var s = new State();
            s.Items["sword"] = 2; s.Items["bomb"] = 1; s.Items["boom"] = 1; s.Items["bow"] = 1; s.Items["arrow"] = 1; s.Items["candle"] = 1;
            s.Items["raft"] = 1; s.Items["ring"] = 1;
            s.Hearts = 7; s.BombStep = 6; s.BombMax = 14;
            s.Tri.AddRange(new[] { 1, 2, 4 }); s.Shrines.Add("A");
            s.OM(1).Found = true; s.OM(1).Item = "bow"; s.OM(2).Found = true; s.OM(4).Item = "ring1"; s.OM(4).Found = true;
            s.Relics["1"] = 2; s.Relics["4"] = 1; s.Relics["13"] = 1;
            s.Ow["119"] = "wood"; s.Ow["116"] = "L1"; s.Ow["60"] = "L2"; s.Ow["86"] = "shop"; s.Ow["102"] = "sec2"; s.Ow["123"] = "hint";
            s.Ow["74"] = "L4"; s.Ow["40"] = "SA"; s.Ow["100"] = "tri35"; s.CaveN["35"] = 4; s.CaveItem["35"] = "wand"; s.Buy["86"] = "shield"; s.Buy["28"] = "rel_04"; s.Coast = "recorder"; s.Ow["28"] = "relic"; s.Ow["111"] = "door";
            s.OwX["102"] = true; s.OwX["123"] = true; s.OwX["10"] = true;
            var d = s.D("1"); d.Name = "The Serpent";
            int[] rooms = { 59, 51, 50, 43, 42, 35, 34, 26, 27, 19, 18 };
            foreach (var i in rooms) d.Cells[i.ToString()] = new Room { R = 2 };
            d.Cells["59"].M = "E"; d.Cells["43"].K = "hmoat"; d.Cells["34"].M = "O"; d.Cells["26"].K = "n1"; d.Cells["18"].It = "tri";
            d.Cells["19"].K = "stair"; d.Cells["50"].It = "key"; d.Cells["27"].En = "patra"; d.Cells["42"].R = 1; d.Cells["42"].K = "chevy";
            d.Doors["v51"] = 1; d.Doors["h50"] = 2; d.Doors["v43"] = 3; d.Doors["h42"] = 9; d.Doors["v35"] = 4;
            var sd = s.SideOf("1"); sd.Box = "boom1"; sd.St[0] = null;
            s.SideOf("A").Prize = "ladder"; sd.Blk[0] = "ladder"; s.SideOf("3").Blk[0] = "bow";
            s.AccHeld.Add("raft"); s.AccHad["raft"] = true;
            s.Notes = "Shop C6: bow 80. Hint: the raft is in level 4.";
            s.TimerMs = 1000L * (47 * 60 + 13);
            return s;
        }
    }
}
