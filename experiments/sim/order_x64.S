.intel_syntax noprefix
.macro HEAD name
.global \name
.type \name,@function
.p2align 6
\name:
  xor eax,eax
1:
.endm
.macro TAIL
  dec rsi
  jnz 1b
  ret
.endm
HEAD bad_order
  mov rdx,[rdi]
  imul rdx,rdx
  add rax,rdx
  mov rcx,[rdi+64]
  imul rcx,rcx
  add rax,rcx
  mov r8,[rdi+128]
  imul r8,r8
  add rax,r8
  mov r9,[rdi+192]
  imul r9,r9
  add rax,r9
TAIL
HEAD good_order
  mov rdx,[rdi]
  mov rcx,[rdi+64]
  mov r8,[rdi+128]
  mov r9,[rdi+192]
  imul rdx,rdx
  imul rcx,rcx
  imul r8,r8
  imul r9,r9
  add rax,rdx
  add rax,rcx
  add rax,r8
  add rax,r9
TAIL
.section .note.GNU-stack,"",@progbits
