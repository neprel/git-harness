
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 a9f44f0: d0fde340     	adrp	x0, 0x665e000
 a9f44f4: 91268000     	add	x0, x0, #0x9a0
 a9f44f8: b27f07e1     	orr	x1, xzr, #0x6
 a9f44fc: d65f03c0     	ret
 a9f4500: f9400b90     	ldr	x16, [x28, #0x10]
 a9f4504: eb3063ff     	cmp	sp, x16
 a9f4508: 54000249     	b.ls	0xa9f4550 <crosscall2+0x32c7d80>
 a9f450c: f81c0ffe     	str	x30, [sp, #-0x40]!
 a9f4510: f81f83fd     	stur	x29, [sp, #-0x8]
 a9f4514: d10023fd     	sub	x29, sp, #0x8
 a9f4518: b27c03e0     	orr	x0, xzr, #0x10
 a9f451c: f000a741     	adrp	x1, 0xbedf000
 a9f4520: 9117a021     	add	x1, x1, #0x5e8
 a9f4524: b24003e2     	orr	x2, xzr, #0x1
 a9f4528: 972f0412     	bl	0x75b5570 <.text+0x23570>
 a9f452c: 90fde283     	adrp	x3, 0x6644000
 a9f4530: 9113bc63     	add	x3, x3, #0x4ef
 a9f4534: b27e03e4     	orr	x4, xzr, #0x4
 a9f4538: a9001003     	stp	x3, x4, [x0]
 a9f453c: b24003e1     	orr	x1, xzr, #0x1
 a9f4540: aa0103e2     	mov	x2, x1
 a9f4544: f85f83fd     	ldur	x29, [sp, #-0x8]
 a9f4548: f84407fe     	ldr	x30, [sp], #0x40
 a9f454c: d65f03c0     	ret
 a9f4550: aa1e03e3     	mov	x3, x30
 a9f4554: 9730c12b     	bl	0x7624a00 <.text+0x92a00>
 a9f4558: 17ffffea     	b	0xa9f4500 <crosscall2+0x32c7d30>
 a9f455c: 00000000     	udf	#0x0
 a9f4560: f0fde3c0     	adrp	x0, 0x666f000
 a9f4564: 913e6000     	add	x0, x0, #0xf98
 a9f4568: b2400be1     	orr	x1, xzr, #0x7
 a9f456c: d65f03c0     	ret
 a9f4570: f0fdf4e0     	adrp	x0, 0x6893000
 a9f4574: 91121800     	add	x0, x0, #0x486
 a9f4578: d2800521     	mov	x1, #0x29               // =41
 a9f457c: d65f03c0     	ret
 a9f4580: d00132a0     	adrp	x0, 0xd04a000
 a9f4584: 91340000     	add	x0, x0, #0xd00
 a9f4588: d65f03c0     	ret
 a9f458c: 00000000     	udf	#0x0
