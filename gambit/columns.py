"""New columns for the overworld's screens. A screen's layout is 16 column codes; a code's high nibble picks one of
16 heaps (through ColumnDirectoryOW), its low nibble a column in it (the game counts column starts, bit 7). A column
is up to 11 square bytes (bits 0-5 the square, bit 6: the same square on the next row too).

The vanilla heaps are packed one after another, 9 or 10 columns each (heap 15: 16), so a new column cannot be added
in place. The first time a heap gets one, the whole heap is copied to the build's own room (gambit.space,
"columns") with room after it for the columns it can still take, and its directory entry repointed; the old copy
stays where it was, unused."""
from . import overworld as O, rom as R, space

HEAPS = 16
HEAP0_POINTER = 0x9F9E          # bank 5: the first heap's address (after RoomLayoutsOW's), copied into the directory
MAX_COLUMN = 11                 # bytes a new column can take at most


def _heap(rom, h):
    return rom[O.COLUMN_DIRECTORY + 2 * h] | rom[O.COLUMN_DIRECTORY + 2 * h + 1] << 8


def _count(rom, h):
    """The heap's columns, and its length in bytes (vanilla heaps end where the next begins; heap 15 has 16)."""
    start = R.off(5, _heap(rom, h))
    bank, lo, hi = space.REGIONS["columns"]
    if lo <= _heap(rom, h) < hi:                         # one of ours: its count is kept in front of it
        return rom[start - 1], None
    if h == HEAPS - 1:
        return 16, None
    end = R.off(5, _heap(rom, h + 1))
    return sum(1 for b in rom[start:end] if b & 0x80), end - start


def column_of(rom, code):
    return O.column(rom, code)


def encode(squares) -> bytes:
    assert len(squares) == 11 and all(0 <= s < 0x40 for s in squares)
    out, i = [], 0
    while i < 11:
        if i + 1 < 11 and squares[i + 1] == squares[i]:
            out.append(squares[i] | 0x40); i += 2
        else:
            out.append(squares[i]); i += 1
    out[0] |= 0x80
    return bytes(out)


def find(rom, squares):
    for h in range(HEAPS):
        for i in range(_count(rom, h)[0]):
            if O.column(rom, h << 4 | i) == list(squares):
                return h << 4 | i
    return None


def _move(rom: bytearray, h: int) -> None:
    """Move vanilla heap h to the build's room, with room for 16 columns (once)."""
    n, size = _count(rom, h)
    if size is None:
        return
    old = R.off(5, _heap(rom, h))
    OLD.setdefault(id(rom), {})[h] = (_heap(rom, h), size)
    # each column re-encoded on its own: the game's columns overlap (one reads on into the next one's bytes, the
    # heap's last into the next heap), so the bytes can't simply be copied
    body = b"".join(encode(column_of(rom, h << 4 | i)) for i in range(n))
    at = space.alloc(rom, "columns", bytes([n]) + body + b"\xFF" * (MAX_COLUMN * (16 - n))) + 1
    rom[O.COLUMN_DIRECTORY + 2 * h] = at & 0xFF
    rom[O.COLUMN_DIRECTORY + 2 * h + 1] = at >> 8
    if h == 0:                                   # (heap 0's old place: free for layouts 124-126; nothing reads
        rom[old:old + size] = b"\xFF" * size    #  into it - the cave layouts are before it. Other heaps' old
                                                 #  places stay: the heap before may read on into them)
    if h == 0:                                   # (the game sets the directory's first entry itself when it loads
        p = R.off(5, HEAP0_POINTER)              #  the overworld, from this pointer)
        R.expect(rom, p, bytes([0xD8, 0x9B]), "the first heap's pointer")
        rom[p], rom[p + 1] = at & 0xFF, at >> 8


# Layouts 124-126: RoomLayoutsOW (121 layouts, $9418) and the 3 cave layouts run on into heap 0's old place
# ($9BD8, 53 bytes) - a screen's layout number goes up to 127, so once heap 0 has moved, three more fit there.
NEW_LAYOUTS = (124, 125, 126)


def free_layouts(rom) -> int:
    """How many more layouts new_layout can make (heap 0 moved first, as new_layout does)."""
    _move(rom, 0)
    used = {rom[O.D + s] & 0x7F for s in range(128)}
    return sum(1 for x in NEW_LAYOUTS if x not in used and rom[O.LAYOUTS + 16 * x] == 0xFF)


def new_layout(rom: bytearray, codes) -> int:
    """A layout of its own (16 column codes) for a screen whose layout others share."""
    assert len(codes) == 16
    _move(rom, 0)
    used = {rom[O.D + s] & 0x7F for s in range(128)}
    n = next(x for x in NEW_LAYOUTS if x not in used and rom[O.LAYOUTS + 16 * x] == 0xFF)
    at = O.LAYOUTS + 16 * n
    R.expect(rom, at, b"\xFF" * 16, "a new layout's room")
    rom[at:at + 16] = bytes(codes)
    return n


def add(rom: bytearray, squares) -> int:
    """The code of a column with these 11 squares: an existing one, or a new one."""
    code = find(rom, squares)
    if code is not None:
        return code
    bank, lo, hi = space.REGIONS["columns"]
    for h in range(HEAPS):
        n, size = _count(rom, h)
        if n >= 16:
            continue
        if size is not None:                             # a vanilla heap: move it, with room for 16 columns
            _move(rom, h)
        start = R.off(5, _heap(rom, h))
        end = start
        seen = 0
        while seen < n or not rom[end] & 0x80 and rom[end] != 0xFF:      # past the heap's last column
            if rom[end] & 0x80:
                seen += 1
            end += 1
        col = encode(squares)
        assert all(b == 0xFF for b in rom[end:end + len(col)])
        rom[end:end + len(col)] = col
        rom[start - 1] = n + 1
        code = h << 4 | n
        assert O.column(rom, code) == list(squares)
        return code
    raise AssertionError("no heap has room for a column")


OLD = {}                                # {id(rom): {heap: (its old CPU address, its size)}} (moved vanilla heaps)


def free_old(rom: bytearray) -> int:
    """(2026-12-08: bank 5 is full) The moved heaps' old places, from heap 1 on, while the heap before moved too
    (nothing reads on into them then): one run, as space's "bank5h". Returns its size."""
    bank, clo, chi = space.REGIONS["columns"]
    old = {h: v for h, v in OLD.pop(id(rom), {}).items() if clo <= _heap(rom, h) < chi}   # (this ROM's moves only)
    k = 0
    while k + 1 in old:
        k += 1
    if k == 0:
        space.REGIONS["bank5h"] = (5, 0x8000, 0x8000)
        return 0
    lo, hi = old[1][0], old[k][0] + old[k][1]
    assert all(old[h][0] + old[h][1] == old[h + 1][0] for h in range(1, k)), "the old heaps not one run"
    rom[R.off(5, lo):R.off(5, hi)] = b"\xFF" * (hi - lo)
    space.REGIONS["bank5h"] = (5, lo, hi)
    return hi - lo


def trim(rom: bytearray) -> int:
    """(2026-12-08) The moved heaps packed tight, once the overworld has all its columns (before the markers): each
    was moved with room for 16 columns, most of it unused. Only when the region holds nothing but the heaps (else
    it is left as it is). Returns the bytes freed."""
    free_old(rom)
    bank, lo, hi = space.REGIONS["columns"]
    top = space.next_free(rom, "columns")
    heaps = {_heap(rom, h): h for h in range(HEAPS) if lo <= _heap(rom, h) < hi}
    spans, at = [], lo
    while at < top:                                      # count byte, columns, padding; heap after heap
        h = heaps.get(at + 1)
        if h is None:
            return 0
        n, start = rom[R.off(5, at)], R.off(5, at + 1)
        end, seen = start, 0
        while seen < n or not rom[end] & 0x80 and rom[end] != 0xFF:
            if rom[end] & 0x80:
                seen += 1
            end += 1
        spans.append((h, bytes(rom[R.off(5, at):end])))
        at += 1 + end - start
        while at < top and rom[R.off(5, at)] == 0xFF:
            at += 1
    before = [list(column_of(rom, h << 4 | i)) for h, _ in spans for i in range(rom[R.off(5, _heap(rom, h)) - 1])]
    rom[R.off(5, lo):R.off(5, top)] = b"\xFF" * (top - lo)
    at = lo
    for h, data in spans:
        rom[R.off(5, at):R.off(5, at) + len(data)] = data
        p = at + 1
        rom[O.COLUMN_DIRECTORY + 2 * h], rom[O.COLUMN_DIRECTORY + 2 * h + 1] = p & 0xFF, p >> 8
        if h == 0:
            q = R.off(5, HEAP0_POINTER)
            rom[q], rom[q + 1] = p & 0xFF, p >> 8
        at += len(data)
    after = [list(column_of(rom, h << 4 | i)) for h, _ in spans for i in range(rom[R.off(5, _heap(rom, h)) - 1])]
    assert before == after
    space._next[(id(rom), "columns")] = at              # (no column added after: the heaps have no room left)
    return top - at
