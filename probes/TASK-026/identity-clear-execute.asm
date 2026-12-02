
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 a9f5920: f9400b90     	ldr	x16, [x28, #0x10]
 a9f5924: eb3063ff     	cmp	sp, x16
 a9f5928: 54000269     	b.ls	0xa9f5974 <crosscall2+0x32c91a4>
 a9f592c: f81d0ffe     	str	x30, [sp, #-0x30]!
 a9f5930: f81f83fd     	stur	x29, [sp, #-0x8]
 a9f5934: d10023fd     	sub	x29, sp, #0x8
 a9f5938: f9400740     	ldr	x0, [x26, #0x8]
 a9f593c: f90013e0     	str	x0, [sp, #0x20]
 a9f5940: 97fbdc70     	bl	0xa8ecb00 <crosscall2+0x31c0330>
 a9f5944: b50000a0     	cbnz	x0, 0xa9f5958 <crosscall2+0x32c9188>
 a9f5948: f94013e0     	ldr	x0, [sp, #0x20]
 a9f594c: aa1f03e1     	mov	x1, xzr
 a9f5950: aa1f03e2     	mov	x2, xzr
 a9f5954: 97fb9c8f     	bl	0xa8dcb90 <crosscall2+0x31b03c0>
 a9f5958: 90010660     	adrp	x0, 0xcac1000
 a9f595c: 91294000     	add	x0, x0, #0xa50
 a9f5960: d0005d41     	adrp	x1, 0xb59f000
 a9f5964: 91228021     	add	x1, x1, #0x8a0
 a9f5968: f85f83fd     	ldur	x29, [sp, #-0x8]
 a9f596c: f84307fe     	ldr	x30, [sp], #0x30
 a9f5970: d65f03c0     	ret
 a9f5974: aa1e03e3     	mov	x3, x30
 a9f5978: 9730bc02     	bl	0x7624980 <.text+0x92980>
 a9f597c: 17ffffe9     	b	0xa9f5920 <crosscall2+0x32c9150>
