```assembly
fld f6, 32(x2)
fld f2, 44(x3)
fmul.d f0, f2, f4
fsub.d f8, f2, f6
fdiv.d f0, f0, f6
fadd.d f6, f8, f2
```

假设浮点数之间的操作需要的时钟周期数：[数据在Data Cache； 指令在Instruction Cache的前提下]

+ Load：2 cycles
+ Add/Sub: 4 cycles
+ Mul: 7 cycles
+ Divide：20 cycles

其RISC-V的指令格式：

<img src="/home/san/.config/Typora/typora-user-images/image-20251229194814161.png" alt="image-20251229194814161" style="zoom:50%;" />







---

写 `isa.py`：把文本解析成 `Instruction(op, rd/rs1/rs2, imm)`

写 `state.py`：把 RS/FU/RegFile/RegTag/CDB/完成队列都存起来

写 `issue()`：先不执行，只检查 Q/V 和 f_tag 是否正确

写 `execute()`：倒计时 + 结果入完成队列

写 `writeback()`：广播更新 RS + 按 tag 写寄存器

加 `dump()`：每 cycle 输出表，肉眼对照依赖

