"""python3 manual/logo.py : the Link's Gambit logo (web/img/logo.png, transparent): LINK'S over a big banded-gold
GAMBIT in the game's own letters (the title screen's font, copied here as bitmaps), a sword under it with A ZELDA 1
GAMBITOMIZER on its blade, card suits by LINK'S. (owner 2026-12-07)"""
import os
from PIL import Image, ImageDraw, ImageFilter

FONT = {   # the game's letters (8 x 8: the title screen's text tiles)
    "L": [".##.....", ".##.....", ".##.....", ".##.....", ".##.....", ".##.....", ".######.", "........"],
    "I": ["..####..", "...##...", "...##...", "...##...", "...##...", "...##...", "..####..", "........"],
    "N": ["##...##.", "###..##.", "####.##.", "#######.", "##.####.", "##..###.", "##...##.", "........"],
    "K": ["##...##.", "##..##..", "##.##...", "####....", "##.##...", "##..##..", "##...##.", "........"],
    "'": ["..##....", "...#....", "..#.....", "........", "........", "........", "........", "........"],
    "S": [".####...", "##..##..", "##......", ".#####..", ".....##.", "##...##.", ".#####..", "........"],
    "G": ["..#####.", ".##.....", "##......", "##..###.", "##...##.", ".##..##.", "..#####.", "........"],
    "A": ["..###...", ".##.##..", "##...##.", "##...##.", "#######.", "##...##.", "##...##.", "........"],
    "M": ["##...##.", "###.###.", "#######.", "#######.", "##.#.##.", "##...##.", "##...##.", "........"],
    "B": ["######..", "##...##.", "##...##.", "######..", "##...##.", "##...##.", "######..", "........"],
    "T": [".######.", "...##...", "...##...", "...##...", "...##...", "...##...", "...##...", "........"],
    "1": ["...##...", "..###...", "...##...", "...##...", "...##...", "...##...", ".######.", "........"],
    "D": ["#####...", "##..##..", "##...##.", "##...##.", "##...##.", "##..##..", "#####...", "........"],
    "E": ["#######.", "##......", "##......", "######..", "##......", "##......", "#######.", "........"],
    "O": [".#####..", "##...##.", "##...##.", "##...##.", "##...##.", "##...##.", ".#####..", "........"],
    "R": ["######..", "##...##.", "##...##.", "######..", "##.##...", "##..##..", "##...##.", "........"],
    "Z": ["#######.", "....###.", "...###..", "..###...", ".###....", "###.....", "#######.", "........"],
    " ": ["........"] * 8,
}
SPADE = ["...#...", "..###..", ".#####.", "#######", "#######", "..#.#..", ".#####."]
DIAMOND = ["...#...", "..###..", ".#####.", "#######", ".#####.", "..###..", "...#..."]
INK, SHADOW = (58, 22, 0, 255), (0, 0, 0, 255)
BANDS = [(255, 251, 224), (255, 240, 170), (252, 222, 110), (252, 208, 76), (248, 184, 52), (240, 150, 40), (232, 137, 28), (210, 110, 20)]


def mask(text, s):
    w = 8 * len(text)
    m = Image.new("L", (w * s, 8 * s), 0)
    d = ImageDraw.Draw(m)
    for i, c in enumerate(text):
        for y, row in enumerate(FONT[c]):
            for x, v in enumerate(row):
                if v == "#":
                    d.rectangle([(8 * i + x) * s, y * s, (8 * i + x + 1) * s - 1, (y + 1) * s - 1], fill=255)
    return m


def bitmap(rows, s, colors):
    im = Image.new("RGBA", (len(rows[0]) * s, len(rows) * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for y, row in enumerate(rows):
        for x, v in enumerate(row):
            if v in colors:
                d.rectangle([x * s, y * s, (x + 1) * s - 1, (y + 1) * s - 1], fill=colors[v])
    return im


def outlined(m, fill, ink=INK, o=3, shadow=4):
    """m (a mask) filled, an ink outline o wide, a black drop shadow."""
    big = Image.new("L", (m.width + 2 * o + shadow, m.height + 2 * o + shadow), 0)
    big.paste(m, (o, o))
    out = big.filter(ImageFilter.MaxFilter(2 * o + 1))
    im = Image.new("RGBA", big.size, (0, 0, 0, 0))
    sh = Image.new("L", big.size, 0); sh.paste(out, (shadow, shadow))
    im.paste(SHADOW, (0, 0), sh)
    im.paste(ink, (0, 0), out)
    im.paste(fill.crop((0, 0, m.width, m.height)), (o, o), m)
    return im


def make_sword(text, s):
    """A sword lying right, the words on its blade (the game's letters, s screen pixels a game pixel)."""
    t = mask(text, s)
    edge, white, grey, gold, brown, words = INK, (240, 244, 250, 255), (160, 176, 196, 255), (252, 208, 76, 255), (150, 80, 20, 255), (34, 44, 62, 255)
    bh = 8 * s + 2 * s                              # (the blade: the words and a game pixel above and below)
    hilt = 15 * s                                   # (pommel, grip, guard)
    tip = bh // 2 + s
    bl = t.width + 4 * s
    W, H = hilt + bl + tip + s, bh + 8 * s
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cy = H // 2
    x0 = hilt
    # the blade: outline, white, its lower edge grey, the tip
    d.rectangle([x0, cy - bh // 2 - s, x0 + bl, cy + bh // 2 + s - 1], fill=edge)
    d.polygon([(x0 + bl, cy - bh // 2 - s), (x0 + bl + tip, cy), (x0 + bl, cy + bh // 2 + s - 1)], fill=edge)
    d.rectangle([x0, cy - bh // 2, x0 + bl, cy + bh // 2 - 1], fill=white)
    d.polygon([(x0 + bl, cy - bh // 2), (x0 + bl + tip - 2 * s, cy - 1), (x0 + bl, cy + bh // 2 - 1)], fill=white)
    d.rectangle([x0, cy + bh // 2 - s, x0 + bl, cy + bh // 2 - 1], fill=grey)
    im.paste(Image.new("RGBA", t.size, words), (x0 + 3 * s, cy - bh // 2 + s), t)
    # the guard (tall, gold), the grip (brown), the pommel (gold)
    gx = hilt - 4 * s
    d.rectangle([gx, 0, gx + 4 * s - 1, H - 1], fill=edge)
    d.rectangle([gx + s, s, gx + 3 * s - 1, H - s - 1], fill=gold)
    d.rectangle([4 * s, cy - 3 * s, gx, cy + 3 * s - 1], fill=edge)
    d.rectangle([4 * s, cy - 2 * s, gx, cy + 2 * s - 1], fill=brown)
    d.rectangle([0, cy - 4 * s, 5 * s - 1, cy + 4 * s - 1], fill=edge)
    d.rectangle([s, cy - 3 * s, 4 * s - 1, cy + 3 * s - 1], fill=gold)
    return im


def make(path, S=7, s2=3, sw=2):
    # (S: GAMBIT's screen pixels a game pixel; s2: LINK'S'; sw: the sword's)
    g = mask("GAMBIT", S)
    grad = Image.new("RGBA", g.size)
    for y in range(g.height):
        c = BANDS[min(7, y // S)]
        ImageDraw.Draw(grad).line([(0, y), (g.width, y)], fill=c + (255,))
    gam = outlined(g, grad, o=max(2, S * 4 // 7), shadow=max(2, S * 5 // 7))
    l = mask("LINK'S", s2)
    cream = Image.new("RGBA", l.size, (243, 223, 162, 255))
    link = outlined(l, cream, o=max(1, s2 * 2 // 3), shadow=s2)
    spade = bitmap(SPADE, s2, {"#": (232, 237, 244, 255)})
    dia = bitmap(DIAMOND, s2, {"#": (228, 87, 46, 255)})
    sword = make_sword("A ZELDA 1 GAMBITOMIZER", sw)
    W = max(gam.width, sword.width) + 8
    top = link.height
    H = top + 6 + gam.height + 4 + sword.height
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lx = (W - link.width) // 2
    im.alpha_composite(link, (lx, 0))
    im.alpha_composite(spade, (lx - spade.width - 12, (link.height - spade.height) // 2))
    im.alpha_composite(dia, (lx + link.width + 10, (link.height - dia.height) // 2))
    gy = top + 6
    im.alpha_composite(gam, ((W - gam.width) // 2, gy))
    im.alpha_composite(sword, ((W - sword.width) // 2, gy + gam.height + 4))
    im.save(path)
    return im.size


def make_line(S=5, sw=2):
    """The logo on one line - LINK'S (cream) and GAMBIT (banded gold), the same size, the sword under (for banners)."""
    l, g = mask("LINK'S", S), mask("GAMBIT", S)
    cream = Image.new("RGBA", l.size, (243, 223, 162, 255))
    grad = Image.new("RGBA", g.size)
    for y in range(g.height):
        ImageDraw.Draw(grad).line([(0, y), (g.width, y)], fill=BANDS[min(7, y // S)] + (255,))
    o, sh = max(2, S * 4 // 7), max(2, S * 5 // 7)
    link, gam = outlined(l, cream, o=o, shadow=sh), outlined(g, grad, o=o, shadow=sh)
    sword = make_sword("A ZELDA 1 GAMBITOMIZER", sw)
    gap = 3 * S
    W = max(link.width + gap + gam.width, sword.width)
    im = Image.new("RGBA", (W, gam.height + 2 + sword.height), (0, 0, 0, 0))
    im.alpha_composite(link, (0, 0))
    im.alpha_composite(gam, (link.width + gap, 0))
    im.alpha_composite(sword, (W - sword.width, gam.height + 2))
    return im


if __name__ == "__main__":
    img = os.path.join(os.path.dirname(__file__), "..", "web", "img")
    print(make(os.path.join(img, "logo.png")))
    print(make(os.path.join(img, "logo_small.png"), 4, 2, 1))   # (the race layout's: shown at its own size)
