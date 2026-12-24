// x0 = table, x1 = rounds. The two bodies hold the same instructions.
.macro HEAD name
.global \name
.type \name,%function
.p2align 6
\name:
  mov x9,#0
1:
.endm
.macro TAIL
  subs x1,x1,#1
  b.ne 1b
  mov x0,x9
  ret
.endm
// Every use waits right behind its load.
HEAD bad_order
  ldr x2,[x0]
  mul x2,x2,x2
  add x9,x9,x2
  ldr x3,[x0,#64]
  mul x3,x3,x3
  add x9,x9,x3
  ldr x4,[x0,#128]
  mul x4,x4,x4
  add x9,x9,x4
  ldr x5,[x0,#192]
  mul x5,x5,x5
  add x9,x9,x5
TAIL
// Loads first, so the waits overlap.
HEAD good_order
  ldr x2,[x0]
  ldr x3,[x0,#64]
  ldr x4,[x0,#128]
  ldr x5,[x0,#192]
  mul x2,x2,x2
  mul x3,x3,x3
  mul x4,x4,x4
  mul x5,x5,x5
  add x9,x9,x2
  add x9,x9,x3
  add x9,x9,x4
  add x9,x9,x5
TAIL
.section .note.GNU-stack,"",%progbits
