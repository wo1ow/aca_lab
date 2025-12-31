from isa import *

lines = [
    "fld f6, 32(x2)",
    "fld f2, 44(x3)",
    "fmul.d f0, f2, f4",
    "fsub.d f8, f2, f6",
    "fdiv.d f0, f0, f6",
    "fadd.d f6, f8, f2",
]
prog = parse_program(lines)
for ins in prog:
    print(ins.iid, ins.op, ins.rd, ins.rs1, ins.rs2, ins.imm)

