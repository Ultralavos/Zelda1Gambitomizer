"""python3 scripts/dungeon_map.py ROM.nes OUT.png [--dungeons own --seed N] : the nine levels' rooms and doors."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from PIL import Image, ImageDraw
from gambit import dungeons as D
from zora.model.enums import WallType, Side, RoomType

COL = {WallType.OPEN_DOOR: (60, 200, 60), WallType.LOCKED_DOOR_1: (230, 180, 40), WallType.LOCKED_DOOR_2: (230, 180, 40),
       WallType.BOMB_HOLE: (220, 70, 60), WallType.WALK_THROUGH_WALL_1: (160, 90, 220), WallType.WALK_THROUGH_WALL_2: (160, 90, 220),
       WallType.SHUTTER_DOOR: (60, 140, 230)}
SHORT = {RoomType.ZELDA_ROOM: "ZEL", RoomType.GANON_ROOM: "GAN", RoomType.BLACK_ROOM: "MAN", RoomType.HORIZONTAL_CHUTE_ROOM: "H-",
         RoomType.VERTICAL_CHUTE_ROOM: "V|", RoomType.T_ROOM: "T", RoomType.NARROW_STAIR_ROOM: "nST", RoomType.SPIRAL_STAIR_ROOM: "sST",
         RoomType.DIAMOND_STAIR_ROOM: "dST", RoomType.ENTRANCE_ROOM: "ENT"}


def draw(src, mode, seed):
    out = bytearray(src)
    if mode != "vanilla":
        D.shuffle(src, out, mode, random.Random(seed))
    w = D.parse(bytes(out))
    cw, ch = 46, 34
    im = Image.new("RGB", (3 * (16 * cw + 20), 3 * (8 * ch + 30)), (25, 25, 30))
    d = ImageDraw.Draw(im)
    for i, lv in enumerate(w.levels):
        ox, oy = (i % 3) * (16 * cw + 20) + 10, (i // 3) * (8 * ch + 30) + 22
        d.text((ox, oy - 16), f"Level {lv.level_num}", fill=(255, 255, 255))
        rooms = {r.room_num: r for r in lv.rooms if r.room_num in lv.room_nums}
        for c, r in rooms.items():
            x, y = ox + (c % 16) * cw, oy + (c // 16) * ch
            ent = c == lv.entrance_room
            d.rectangle([x + 3, y + 3, x + cw - 3, y + ch - 3], fill=(70, 70, 90) if not ent else (40, 110, 40))
            d.text((x + 6, y + 10), SHORT.get(r.room_type, str(int(r.room_type))), fill=(255, 255, 255))
            for side, (x0, y0, x1, y1) in ((Side.NORTH, (x + 3, y + 3, x + cw - 3, y + 5)), (Side.SOUTH, (x + 3, y + ch - 5, x + cw - 3, y + ch - 3)),
                                           (Side.WEST, (x + 3, y + 3, x + 5, y + ch - 3)), (Side.EAST, (x + cw - 5, y + 3, x + cw - 3, y + ch - 3))):
                t = r.walls[side]
                d.rectangle([x0, y0, x1, y1], fill=COL.get(t, (15, 15, 15)))
    return im


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    mode = sys.argv[sys.argv.index("--dungeons") + 1] if "--dungeons" in sys.argv else "vanilla"
    seed = sys.argv[sys.argv.index("--seed") + 1] if "--seed" in sys.argv else "0"
    a = [x for x in a if x not in (mode, seed)]
    draw(open(a[0], "rb").read(), mode, f"gambitomizer dungeons {seed}").save(a[1])
