"""Two save files (owner 2026-12-10, for the stats card: the third file's save RAM is the cards' room).

The game keeps three files in save RAM (file A, the one kept: names $6002, items $601A, world flags $6092, a byte
each at $6512-$652C) and works on a copy of each in RAM page $06 (the save slot info: active $0633, names $0638,
hearts $0650, deaths $0630, quests $062D) and, in the menus, a file B copy ($6880-$6D9B, room the levels use in
play). With the third file gone the game never reads or writes its file A: its name ($6012-$6019), items
($606A-$6091) and world flags ($6392-$6511, 384 bytes) are free (FILE3_ROOM).

Bank 2's menus (every spot's bytes checked, PRG0 and PRG1 alike), as Legend of Link did it for two files gone:
  - boot (UpdateMode0Demo_Sub2 $9067): files 1-2 copied to the slot info (LDY #$01, hearts CPX #$04, names 16
    bytes) and the third's slot info set empty (SLOT3: inactive, no deaths, first quest, no hearts, a blank name) -
    its file A never formatted (the game formats an inactive file A here);
  - every file A/B pass (the checksums' and B-to-A copy's at $A2FC, the B formats' at $9E28, the register's
    commit at $9F94): two files (CMP #$02);
  - the file select draws two files' rows (the third's row record emptied: no dash, no hearts; bank 2 $A519,
    ROW_END), two Links (bank 2 $A696: CMP #$02) and two ring colors ($A49F: CPX #$08); its cursor
    skips an inactive file already (the third's slot info is inactive);
  - register: the first free file (bank 2 $9EC8) and the cursor's walk over free files ($A24E) see the third file
    as taken (ACTIVE); elimination's cursor ($A20F: INC $16 / wrap at 4) steps over it (CYCLE)."""
from . import rom as R, space
from .asm import Asm

FILE3_ROOM = (0x6392, 0x6512)           # the third file's world flags (384 bytes, save RAM): the stats cards'
SPOTS = {                               # bank 2: (address, the game's bytes)
    "boot_slots": (0x9067, "a002b106993306"),        # LDY #$02 / LDA ($06),Y / STA $0633,Y
    "boot_hearts": (0x90AD, "e006f0"),               # CPX #$06 / BEQ
    "boot_names": (0x90BC, "a017b1049938068810f8"),  # LDY #$17 / LDA ($04),Y / STA $0638,Y / DEY / BPL
    "fmt_b": (0x9E28, "e616a516c903d0f2"),           # INC $16 / LDA $16 / CMP #$03 / BNE (file B formats)
    "find_free": (0x9EC8, "b93306"),                 # LDA $0633,Y (register: the first free file)
    "commit": (0x9F94, "e616a516c903f003"),          # (register's END: each file's B)
    "cycle": (0xA20F, "e616a416c004d004a0008416"),   # INC $16 / LDY $16 / CPY #$04 / BNE / LDY #0 / STY $16
    "walk_free": (0xA24E, "b93306d0b7"),             # LDA $0633,Y / BNE (register: the cursor over free files)
    "check": (0xA2FC, "e616a516c903d0"),             # (boot: each file B to A, each file A checked)
    "row_end": (0xA519, "e616e61360"),               # INC $16 / INC $13 / RTS (a file's row made: names, hearts)
    "rings": (0xA49F, "e00c90"),                     # CPX #$0C / BCC (the files' ring colors)
    "links": (0xA696, "e604e605a504c903d0"),         # (the files' Links)
}


def apply(rom: bytearray) -> dict:
    """Returns the routines' addresses."""
    for name, (at, hexs) in SPOTS.items():
        R.expect(rom, R.off(2, at), bytes.fromhex(hexs), f"slots: {name}")
    a = Asm(space.next_free(rom, "bank2b"))
    # ACTIVE: the third file is taken (register's searches); else the slot info's flag. Z/A as LDA $0633,Y.
    a.label("active").b(0xC0, 0x02).br(0xD0, "ac_n").b(0xA9, 0x01, 0x60)
    a.label("ac_n").abs(0xB9, 0x0633).b(0x60)
    # CYCLE: the cursor's next spot (registers: 0-3, END at 3); elimination steps over the third file. Y = $16.
    a.label("cycle").b(0xE6, 0x16, 0xA5, 0x12, 0xC9, 0x0F).br(0xD0, "cy_w")
    a.b(0xA5, 0x16, 0xC9, 0x02).br(0xD0, "cy_w").b(0xE6, 0x16)
    a.label("cy_w").b(0xA4, 0x16, 0xC0, 0x04).br(0xD0, "cy_r").b(0xA0, 0x00, 0x84, 0x16)
    a.label("cy_r").b(0x60)
    # SLOT3: files 1-2's names in, the third file's slot info empty (a blank name; the rest cleared).
    a.label("slot3").b(0xA0, 0x0F)
    a.label("s3_n").b(0xB1, 0x04).abs(0x99, 0x0638).b(0x88).br(0x10, "s3_n")
    a.b(0xA9, 0x24, 0xA0, 0x07)
    a.label("s3_b").abs(0x99, 0x0648).b(0x88).br(0x10, "s3_b")
    a.b(0xA9, 0x00)
    for addr in (0x0635, 0x0632, 0x062F, 0x0654, 0x0655):
        a.abs(0x8D, addr)
    a.b(0x60)
    # ROW_END: the third file's row isn't drawn (its transfer record ends before it begins).
    a.label("row_end").b(0xA5, 0x16, 0xC9, 0x02).br(0xD0, "re_n").b(0xA9, 0xFF).abs(0x8D, 0x0302)
    a.label("re_n").b(0xE6, 0x16, 0xE6, 0x13, 0x60)
    assert space.alloc(rom, "bank2b", a.bytes()) == a.org
    L = a.labels

    def put(name, new):
        at, old = SPOTS[name]
        old = bytes.fromhex(old)
        assert len(new) <= len(old), name
        rom[R.off(2, at):R.off(2, at) + len(new)] = bytes(new)

    jsr = lambda lab: [0x20, L[lab] & 0xFF, L[lab] >> 8]
    put("boot_slots", [0xA0, 0x01])
    put("boot_hearts", [0xE0, 0x04])
    put("boot_names", jsr("slot3") + [0xEA] * 7)
    for name in ("fmt_b", "commit", "check"):
        put(name, bytes.fromhex(SPOTS[name][1])[:5] + b"\x02")
    put("find_free", jsr("active"))
    put("walk_free", jsr("active"))
    put("cycle", jsr("cycle") + [0xA4, 0x16] + [0xEA] * 7)
    put("rings", [0xE0, 0x08])
    put("row_end", [0x4C, L["row_end"] & 0xFF, L["row_end"] >> 8])
    put("links", bytes.fromhex(SPOTS["links"][1])[:7] + b"\x02")
    return dict(L)
