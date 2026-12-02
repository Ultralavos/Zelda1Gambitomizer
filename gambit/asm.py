"""A small 6502 assembler: bytes, labels, branches and absolute operands by label; two passes."""


ZP = {0xAD: 0xA5, 0x8D: 0x85, 0xAE: 0xA6, 0x8E: 0x86, 0xAC: 0xA4, 0x8C: 0x84, 0xCD: 0xC5, 0xEC: 0xE4, 0xCC: 0xC4,
      0xEE: 0xE6, 0xCE: 0xC6, 0x0E: 0x06, 0x2E: 0x26, 0x6D: 0x65, 0x0D: 0x05, 0xED: 0xE5, 0x2D: 0x25,
      0x4E: 0x46, 0x6E: 0x66, 0xBC: 0xB4, 0xBD: 0xB5, 0x9D: 0x95, 0xDD: 0xD5, 0x7D: 0x75}


class Asm:
    def __init__(self, org: int):
        self.org = org
        self.out = []                   # bytes, or ("rel", label) / ("lo"|"hi", label)
        self.labels = {}

    def b(self, *xs):
        self.out.extend(xs)
        return self

    def label(self, name):
        self.labels[name] = self.org + len(self.out)
        return self

    def br(self, op, name):
        """A branch (op) to a label."""
        self.out += [op, ("rel", name)]
        return self

    def abs(self, op, a):
        """op with an absolute operand: a number or a label (a number below $100: the zero page form, if op has one)."""
        if isinstance(a, int) and a < 0x100 and op in ZP:
            self.out += [ZP[op], a]
            return self
        if isinstance(a, str):
            self.out += [op, ("lo", a), ("hi", a)]
        else:
            self.out += [op, a & 0xFF, a >> 8]
        return self

    def bytes(self) -> bytes:
        res = bytearray()
        for i, x in enumerate(self.out):
            if isinstance(x, int):
                res.append(x)
                continue
            kind, name = x
            if name not in self.labels:     # (the first pass: labels not yet known)
                res.append(0)
                continue
            t = self.labels[name]
            if kind == "rel":
                d = t - (self.org + i + 1)
                assert -128 <= d <= 127, (name, d)
                res.append(d & 0xFF)
            else:
                res.append(t & 0xFF if kind == "lo" else t >> 8)
        return bytes(res)
