"""python3 manual/logo.py : the Link's Gambit logo (web/img/logo.png, transparent): LINK'S over a big banded-gold
GAMBIT in the game's own letters (the title screen's font, copied here as bitmaps), a sword under it, card suits by
LINK'S. (owner 2026-12-07)"""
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
}
SPADE = ["...#...", "..###..", ".#####.", "#######", "#######", "..#.#..", ".#####."]
DIAMOND = ["...#...", "..###..", ".#####.", "#######", ".#####.", "..###..", "...#..."]
# a sword lying right (the hilt at the left): pommel, grip, guard, blade
SWORD = [
    "......##.......................................................................",
    ".....#yy#......................................................................",
    "###..#yy#......................................................................",
    "#yy##byyb#wwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwww...",
    "#yybbbbbbbbggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggwww.",
    "#yy##byyb#wwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwww...",
    "###..#yy#......................................................................",
    ".....#yy#......................................................................",
    "......##.......................................................................",
]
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


def make(path):
    S = 7                                           # GAMBIT: a game pixel 7 screen pixels
    g = mask("GAMBIT", S)
    grad = Image.new("RGBA", g.size)
    for y in range(g.height):
        c = BANDS[min(7, y // S)]
        ImageDraw.Draw(grad).line([(0, y), (g.width, y)], fill=c + (255,))
    gam = outlined(g, grad, o=4, shadow=5)
    s2 = 3                                          # LINK'S: 3
    l = mask("LINK'S", s2)
    cream = Image.new("RGBA", l.size, (243, 223, 162, 255))
    link = outlined(l, cream, o=2, shadow=3)
    spade = bitmap(SPADE, 3, {"#": (232, 237, 244, 255)})
    dia = bitmap(DIAMOND, 3, {"#": (228, 87, 46, 255)})
    sword = bitmap(SWORD, 3, {"#": (58, 22, 0, 255), "y": (252, 208, 76, 255), "b": (150, 80, 20, 255),
                              "w": (240, 244, 250, 255), "g": (160, 176, 196, 255)})
    W = gam.width + 8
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


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "..", "web", "img", "logo.png")
    print(make(out))
