"""A small 6502 assembler: bytes, labels, branches and absolute operands by label; two passes."""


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
        """op with an absolute operand: a number or a label."""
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
