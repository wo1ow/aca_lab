from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Tuple
from isa import Reg, Instruction


# CDB 广播内容：谁(tag)广播了什么(value)，对应哪条指令(inst_id)
CDBItem = Tuple[str, float, int]


# ----------------------------
# Reservation Station entry
# ----------------------------
@dataclass(slots=True)
class RSEntry:
    """
    Tomasulo RS 条目（既支持 FP 算术，也支持 load）。
    - 对 FP3：用 Vj/Vk 或 Qj/Qk
    - 对 fld：用 base + imm 计算 addr（这里 base 来自 x_regs，不做 rename）
    """
    name: str
    busy: bool = False
    op: str = ""
    inst_id: int = -1

    # Operand latches (FP ops)
    Vj: Optional[float] = None
    Vk: Optional[float] = None
    Qj: Optional[str] = None  # tag waited by src1
    Qk: Optional[str] = None  # tag waited by src2

    # Load fields
    base: Optional[Reg] = None  # should be x-reg
    imm: int = 0
    addr: Optional[int] = None  # computed effective address

    # Dest tag (normally equals RS name)
    dest_tag: str = ""

    # Execution bookkeeping
    started: bool = False
    remaining: int = 0

    def reset(self) -> None:
        self.busy = False
        self.op = ""
        self.inst_id = -1
        self.Vj = None
        self.Vk = None
        self.Qj = None
        self.Qk = None
        self.base = None
        self.imm = 0
        self.addr = None
        self.dest_tag = ""
        self.started = False
        self.remaining = 0


# ----------------------------
# Functional Unit state
# ----------------------------
@dataclass(slots=True)
class FU:
    """
    功能单元：一次只执行一个 RS。
    结果先放在 FU 里，执行结束后转入 completed 队列，等待 CDB 广播。
    """
    name: str
    busy: bool = False

    rs_name: Optional[str] = None
    inst_id: int = -1
    remaining: int = 0

    # when remaining hits 0:
    result_ready: bool = False
    result_tag: Optional[str] = None
    result_val: Optional[float] = None

    def reset(self) -> None:
        self.busy = False
        self.rs_name = None
        self.inst_id = -1
        self.remaining = 0
        self.result_ready = False
        self.result_tag = None
        self.result_val = None


# ----------------------------
# Whole machine state container
# ----------------------------
@dataclass
class MachineState:
    cycle: int = 0
    pc: int = 0

    # Integer regs for address base (x regs)
    x_regs: List[int] = field(default_factory=lambda: [0] * 32)

    # FP regs + tag table (rename map)
    f_regs: List[float] = field(default_factory=lambda: [0.0] * 32)
    f_tag: List[Optional[str]] = field(default_factory=lambda: [None] * 32)

    # Simplified memory: address -> float (double). 你也可以换成 bytearray
    mem: Dict[int, float] = field(default_factory=dict)

    # RS pools
    rs_load: List[RSEntry] = field(default_factory=list)
    rs_add: List[RSEntry] = field(default_factory=list)  # fadd/fsub
    rs_mul: List[RSEntry] = field(default_factory=list)  # fmul
    rs_div: List[RSEntry] = field(default_factory=list)  # fdiv

    # FU pools
    fu_load: List[FU] = field(default_factory=list)
    fu_add: List[FU] = field(default_factory=list)
    fu_mul: List[FU] = field(default_factory=list)
    fu_div: List[FU] = field(default_factory=list)

    # Completed results waiting for CDB (tag, value, inst_id)
    completed: List[CDBItem] = field(default_factory=list)

    # (Optional) last CDB broadcast for debug
    last_cdb: Optional[CDBItem] = None


# ----------------------------
# Initializer (factory)
# ----------------------------
def make_state(cfg) -> MachineState:
    """
    cfg 里需要这些字段：
      n_load_rs, n_add_rs, n_mul_rs, n_div_rs
      n_load_fu, n_add_fu, n_mul_fu, n_div_fu
    """
    st = MachineState()

    st.rs_load = [RSEntry(name=f"L{i}") for i in range(cfg.n_load_rs)]
    st.rs_add  = [RSEntry(name=f"A{i}") for i in range(cfg.n_add_rs)]
    st.rs_mul  = [RSEntry(name=f"M{i}") for i in range(cfg.n_mul_rs)]
    st.rs_div  = [RSEntry(name=f"D{i}") for i in range(cfg.n_div_rs)]

    st.fu_load = [FU(name=f"LFU{i}") for i in range(cfg.n_load_fu)]
    st.fu_add  = [FU(name=f"AFU{i}") for i in range(cfg.n_add_fu)]
    st.fu_mul  = [FU(name=f"MFU{i}") for i in range(cfg.n_mul_fu)]
    st.fu_div  = [FU(name=f"DFU{i}") for i in range(cfg.n_div_fu)]

    return st

