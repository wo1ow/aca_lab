from __future__ import annotations
from dataclasses import dataclass
import re
from typing import Optional, List


# ----------------------------
# Register reference
# ----------------------------
@dataclass(frozen=True, slots=True)
class Reg:
    kind: str   # "x" or "f"
    idx: int    # 0..31

    def __post_init__(self) -> None:
        if self.kind not in ("x", "f"):
            raise ValueError(f"bad reg kind: {self.kind}")
        if not (0 <= self.idx <= 31):
            raise ValueError(f"reg idx out of range: {self.idx}")

    @property
    def is_x(self) -> bool:
        return self.kind == "x"

    @property
    def is_f(self) -> bool:
        return self.kind == "f"

    def __str__(self) -> str:
        return f"{self.kind}{self.idx}"


# ----------------------------
# Instruction IR
# ----------------------------
@dataclass
class Instruction:
    op: str
    rd: Optional[Reg] = None
    rs1: Optional[Reg] = None
    rs2: Optional[Reg] = None
    imm: int = 0

    # Debug / trace
    iid: int = -1
    raw: str = ""

    # Timeline (optional but handy)
    issue: Optional[int] = None
    exec_start: Optional[int] = None
    exec_end: Optional[int] = None
    wb: Optional[int] = None


# ----------------------------
# Regexes
# ----------------------------
_FP_RE = re.compile(r"f(\d+)$", re.IGNORECASE)
_X_RE  = re.compile(r"x(\d+)$", re.IGNORECASE)

# address like: -8(x2), 32(x10)
_ADDR_RE = re.compile(r"(-?\d+)\((x\d+)\)$", re.IGNORECASE)

# fp3 like: fadd.d f6, f8, f2
_FP3_RE = re.compile(r"(fadd\.d|fsub\.d|fmul\.d|fdiv\.d)\s+(.+)$", re.IGNORECASE)


# ----------------------------
# Helpers
# ----------------------------
def parse_reg(tok: str) -> Reg:
    t = tok.strip().lower()
    m = _FP_RE.fullmatch(t)      # "f16" -> m.group(0) = "f16"; m.group(1) = "16"
    if m:
        return Reg("f", int(m.group(1)))
    m = _X_RE.fullmatch(t)
    if m:
        return Reg("x", int(m.group(1)))
    raise ValueError(f"bad reg token: {tok!r}")


def parse_program(lines: List[str]) -> List[Instruction]:
    prog: List[Instruction] = []
    iid = 0

    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue

        s = line.strip()

        # ----------------------------
        # fld fD, imm(xB)
        # ----------------------------
        if s.lower().startswith("fld"):
            parts = s.split(None, 1)        # parts = ["fld", "fD, imm(xB)"]
            if len(parts) != 2:
                raise ValueError(f"bad fld syntax: {raw}")

            _, rest = parts
            if "," not in rest:
                raise ValueError(f"bad fld syntax (missing comma): {raw}")

            rd_s, addr_s = [t.strip() for t in rest.split(",", 1)]
            rd = parse_reg(rd_s)
            if not rd.is_f:
                raise ValueError(f"fld dst must be fp reg, got {rd_s}")

            addr_s2 = addr_s.replace(" ", "")
            m = _ADDR_RE.fullmatch(addr_s2)
            if not m:
                raise ValueError(f"bad fld addr: {addr_s}")

            imm = int(m.group(1))
            base = parse_reg(m.group(2))
            if not base.is_x:
                raise ValueError(f"fld base must be x reg, got {m.group(2)}")

            prog.append(
                Instruction(op="fld", rd=rd, rs1=base, imm=imm, iid=iid, raw=line)
            )
            iid += 1
            continue

        # ----------------------------
        # fadd.d/fsub.d/fmul.d/fdiv.d fD, fA, fB
        # ----------------------------
        m = _FP3_RE.fullmatch(s.strip())
        if m:
            op = m.group(1).lower()
            regs_str = m.group(2)
            regs = [t.strip() for t in regs_str.split(",")]
            if len(regs) != 3:
                raise ValueError(f"bad {op} syntax: {raw}")

            rd = parse_reg(regs[0])
            rs1 = parse_reg(regs[1])
            rs2 = parse_reg(regs[2])

            # 必须是 fp 寄存器
            if not (rd.is_f and rs1.is_f and rs2.is_f):
                raise ValueError(f"{op} expects fp regs, got: {regs}")

            prog.append(
                Instruction(op=op, rd=rd, rs1=rs1, rs2=rs2, iid=iid, raw=line)
            )
            iid += 1
            continue

        raise ValueError(f"unknown line: {raw}")

    return prog

