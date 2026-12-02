
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 9bc3510: f9400b90     	ldr	x16, [x28, #0x10]
 9bc3514: eb3063ff     	cmp	sp, x16
 9bc3518: 54000169     	b.ls	0x9bc3544 <crosscall2+0x2496d74>
 9bc351c: f81d0ffe     	str	x30, [sp, #-0x30]!
 9bc3520: f81f83fd     	stur	x29, [sp, #-0x8]
 9bc3524: d10023fd     	sub	x29, sp, #0x8
 9bc3528: a9550404     	ldp	x4, x1, [x0, #0x150]
 9bc352c: a9560c02     	ldp	x2, x3, [x0, #0x160]
 9bc3530: aa0403e0     	mov	x0, x4
 9bc3534: 9789f823     	bl	0x7e415c0 <crosscall2+0x714df0>
 9bc3538: f85f83fd     	ldur	x29, [sp, #-0x8]
 9bc353c: f84307fe     	ldr	x30, [sp], #0x30
 9bc3540: d65f03c0     	ret
 9bc3544: f90007e0     	str	x0, [sp, #0x8]
 9bc3548: aa1e03e3     	mov	x3, x30
 9bc354c: 9769852d     	bl	0x7624a00 <.text+0x92a00>
 9bc3550: f94007e0     	ldr	x0, [sp, #0x8]
 9bc3554: 17ffffef     	b	0x9bc3510 <crosscall2+0x2496d40>
		...
