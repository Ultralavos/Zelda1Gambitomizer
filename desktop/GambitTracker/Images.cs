using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;

namespace GambitTracker
{
    /// <summary>The web tracker's pictures (built into the .exe as img.NAME.png), loaded once.</summary>
    static class Images
    {
        static readonly Dictionary<string, Bitmap> cache = new Dictionary<string, Bitmap>();
        static readonly Dictionary<string, Bitmap> grey = new Dictionary<string, Bitmap>();

        public static Bitmap Get(string name)
        {
            if (name == null) return null;
            Bitmap b;
            if (cache.TryGetValue(name, out b)) return b;
            var s = typeof(Images).Assembly.GetManifestResourceStream("img." + name + ".png");
            b = s == null ? null : new Bitmap(s);
            cache[name] = b;
            return b;
        }

        /// <summary>A picture in grey (an item not had yet).</summary>
        public static Bitmap Grey(string name)
        {
            Bitmap g;
            if (grey.TryGetValue(name, out g)) return g;
            var src = Get(name);
            if (src == null) return null;
            g = new Bitmap(src.Width, src.Height, PixelFormat.Format32bppArgb);
            using (var gr = Graphics.FromImage(g))
            {
                var cm = new ColorMatrix(new[]
                {
                    new float[] { .2f, .2f, .2f, 0, 0 }, new float[] { .35f, .35f, .35f, 0, 0 },
                    new float[] { .1f, .1f, .1f, 0, 0 }, new float[] { 0, 0, 0, .45f, 0 }, new float[] { 0, 0, 0, 0, 1 },
                });
                var ia = new ImageAttributes();
                ia.SetColorMatrix(cm);
                gr.DrawImage(src, new Rectangle(0, 0, src.Width, src.Height), 0, 0, src.Width, src.Height, GraphicsUnit.Pixel, ia);
            }
            grey[name] = g;
            return g;
        }

        /// <summary>A picture as a dark silhouette (an empty heart room's box, as the web tracker's).</summary>
        public static Bitmap Silhouette(string name)
        {
            Bitmap g;
            if (grey.TryGetValue("sil:" + name, out g)) return g;
            var src = Get(name);
            if (src == null) return null;
            g = new Bitmap(src.Width, src.Height, PixelFormat.Format32bppArgb);
            using (var gr = Graphics.FromImage(g))
            {
                var cm = new ColorMatrix(new[]
                {
                    new float[] { 0, 0, 0, 0, 0 }, new float[] { 0, 0, 0, 0, 0 }, new float[] { 0, 0, 0, 0, 0 },
                    new float[] { 0, 0, 0, .9f, 0 }, new float[] { .22f, .23f, .28f, 0, 1 },
                });
                var ia = new ImageAttributes();
                ia.SetColorMatrix(cm);
                gr.DrawImage(src, new Rectangle(0, 0, src.Width, src.Height), 0, 0, src.Width, src.Height, GraphicsUnit.Pixel, ia);
            }
            grey["sil:" + name] = g;
            return g;
        }

        /// <summary>Pixel art drawn sharp (no smoothing) into r, its proportions kept.</summary>
        public static void Draw(Graphics g, Bitmap b, RectangleF r)
        {
            if (b == null) return;
            var im = g.InterpolationMode; var po = g.PixelOffsetMode;
            g.InterpolationMode = InterpolationMode.NearestNeighbor;
            g.PixelOffsetMode = PixelOffsetMode.Half;
            float k = System.Math.Min(r.Width / b.Width, r.Height / b.Height);
            float w = b.Width * k, h = b.Height * k;
            g.DrawImage(b, r.X + (r.Width - w) / 2, r.Y + (r.Height - h) / 2, w, h);
            g.InterpolationMode = im; g.PixelOffsetMode = po;
        }

        /// <summary>A picture for a menu (32 x 32, sharp).</summary>
        public static Image Menu(string name)
        {
            var b = Get(name);
            if (b == null) return null;
            var m = new Bitmap(32, 32, PixelFormat.Format32bppArgb);
            using (var g = Graphics.FromImage(m)) Draw(g, b, new RectangleF(0, 0, 32, 32));
            return m;
        }
    }
}
