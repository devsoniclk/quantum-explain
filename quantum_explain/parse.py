"""Minimal flat OpenQASM 2/3 reader: registers, gates, measurements, simple if()."""
from __future__ import annotations
import re
from dataclasses import dataclass, field
from typing import List, Tuple

Q = Tuple[str, int]


@dataclass
class Op:
    name: str
    qubits: List[Q]
    params: str = ""
    conditional: bool = False


@dataclass
class Circuit:
    registers: List[Tuple[str, int]] = field(default_factory=list)
    ops: List[Op] = field(default_factory=list)

    @property
    def n(self):
        return sum(s for _, s in self.registers)


DECL2 = re.compile(r"^qreg\s+(\w+)\s*\[\s*(\d+)\s*\]")
DECL3 = re.compile(r"^qubit\s*(?:\[\s*(\d+)\s*\])?\s+(\w+)")
GATE = re.compile(r"^(\w+)\s*(?:\(([^)]*)\))?\s+(.+)$")
MEAS2 = re.compile(r"^measure\s+(.+?)\s*->")
MEAS3 = re.compile(r"^\w+(?:\[[^\]]*\])?\s*=\s*measure\s+(.+)$")
IGNORE = ("OPENQASM", "include", "creg", "bit", "barrier", "gate ", "def ", "//")


def _qargs(s: str, regs) -> List[List[Q]]:
    out = []
    for a in s.split(","):
        a = a.strip()
        m = re.match(r"^(\w+)\s*\[\s*(\d+)\s*\]$", a)
        if m:
            out.append([(m.group(1), int(m.group(2)))])
        elif a in regs:
            out.append([(a, i) for i in range(regs[a])])
        elif a:
            raise ValueError(f"cannot read qubit argument '{a}'")
    return out


def parse(src: str) -> Circuit:
    c = Circuit()
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    for raw in src.replace("\n", " ").split(";"):
        line = raw.strip()
        if not line or line.startswith(IGNORE):
            continue
        regs = dict(c.registers)
        m = DECL2.match(line) or None
        if m:
            c.registers.append((m.group(1), int(m.group(2)))); continue
        m = DECL3.match(line)
        if m:
            c.registers.append((m.group(2), int(m.group(1) or 1))); continue
        cond = False
        mi = re.match(r"^if\s*\(.*?\)\s*(.+)$", line)
        if mi:
            cond, line = True, mi.group(1).strip()
        m = MEAS2.match(line) or MEAS3.match(line)
        if m:
            for qs in _qargs(m.group(1), regs):
                for q in qs:
                    c.ops.append(Op("measure", [q], conditional=cond))
            continue
        if line.startswith("reset"):
            for q in _qargs(line[5:], regs)[0]:
                c.ops.append(Op("reset", [q])); continue
            continue
        m = GATE.match(line)
        if not m:
            continue
        name, params, args = m.group(1), (m.group(2) or "").strip(), _qargs(m.group(3), regs)
        width = max(len(a) for a in args)
        for i in range(width):  # broadcast over whole registers
            c.ops.append(Op(name, [a[i] if len(a) > 1 else a[0] for a in args], params, cond))
    return c
