
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 a9eb320: b0fde320     	adrp	x0, 0x6650000
 a9eb324: 910af000     	add	x0, x0, #0x2bc
 a9eb328: d28000a1     	mov	x1, #0x5                // =5
 a9eb32c: d65f03c0     	ret
 a9eb330: d0fdf480     	adrp	x0, 0x687d000
 a9eb334: 910ba000     	add	x0, x0, #0x2e8
 a9eb338: d28004c1     	mov	x1, #0x26               // =38
 a9eb33c: d65f03c0     	ret
 a9eb340: f9400b90     	ldr	x16, [x28, #0x10]
 a9eb344: eb3063ff     	cmp	sp, x16
 a9eb348: 54000249     	b.ls	0xa9eb390 <crosscall2+0x32bebc0>
 a9eb34c: f81c0ffe     	str	x30, [sp, #-0x40]!
 a9eb350: f81f83fd     	stur	x29, [sp, #-0x8]
 a9eb354: d10023fd     	sub	x29, sp, #0x8
 a9eb358: b27c03e0     	orr	x0, xzr, #0x10
 a9eb35c: 9000a7a1     	adrp	x1, 0xbedf000
 a9eb360: 9117a021     	add	x1, x1, #0x5e8
 a9eb364: b24003e2     	orr	x2, xzr, #0x1
 a9eb368: 972f2882     	bl	0x75b5570 <.text+0x23570>
 a9eb36c: d0fde283     	adrp	x3, 0x663d000
 a9eb370: 91194863     	add	x3, x3, #0x652
 a9eb374: b24007e4     	orr	x4, xzr, #0x3
 a9eb378: a9001003     	stp	x3, x4, [x0]
 a9eb37c: b24003e1     	orr	x1, xzr, #0x1
 a9eb380: aa0103e2     	mov	x2, x1
 a9eb384: f85f83fd     	ldur	x29, [sp, #-0x8]
 a9eb388: f84407fe     	ldr	x30, [sp], #0x40
 a9eb38c: d65f03c0     	ret
 a9eb390: aa1e03e3     	mov	x3, x30
 a9eb394: 9730e59b     	bl	0x7624a00 <.text+0x92a00>
 a9eb398: 17ffffea     	b	0xa9eb340 <crosscall2+0x32beb70>
 a9eb39c: 00000000     	udf	#0x0
 a9eb3a0: f9400b90     	ldr	x16, [x28, #0x10]
 a9eb3a4: eb3063ff     	cmp	sp, x16
 a9eb3a8: 54000329     	b.ls	0xa9eb40c <crosscall2+0x32bec3c>
 a9eb3ac: f81c0ffe     	str	x30, [sp, #-0x40]!
 a9eb3b0: f81f83fd     	stur	x29, [sp, #-0x8]
 a9eb3b4: d10023fd     	sub	x29, sp, #0x8
 a9eb3b8: f9002be1     	str	x1, [sp, #0x50]
 a9eb3bc: b27c03e0     	orr	x0, xzr, #0x10
 a9eb3c0: f000e521     	adrp	x1, 0xc692000
 a9eb3c4: 912aa021     	add	x1, x1, #0xaa8
 a9eb3c8: b24003e2     	orr	x2, xzr, #0x1
 a9eb3cc: 972f2869     	bl	0x75b5570 <.text+0x23570>
 a9eb3d0: d503201f     	nop
 a9eb3d4: 10052a63     	adr	x3, 0xa9f5920 <crosscall2+0x32c9150>
 a9eb3d8: f9000003     	str	x3, [x0]
 a9eb3dc: 9002c9db     	adrp	x27, 0x10323000
 a9eb3e0: b947d363     	ldr	w3, [x27, #0x7d0]
 a9eb3e4: 35000063     	cbnz	w3, 0xa9eb3f0 <crosscall2+0x32bec20>
 a9eb3e8: f9402be1     	ldr	x1, [sp, #0x50]
 a9eb3ec: 14000004     	b	0xa9eb3fc <crosscall2+0x32bec2c>
 a9eb3f0: 9730ed58     	bl	0x7626950 <_cgo_topofstack+0x80>
 a9eb3f4: f9402be1     	ldr	x1, [sp, #0x50]
 a9eb3f8: f9000321     	str	x1, [x25]
 a9eb3fc: f9000401     	str	x1, [x0, #0x8]
 a9eb400: f85f83fd     	ldur	x29, [sp, #-0x8]
 a9eb404: f84407fe     	ldr	x30, [sp], #0x40
 a9eb408: d65f03c0     	ret
 a9eb40c: a90087e0     	stp	x0, x1, [sp, #0x8]
 a9eb410: a9018fe2     	stp	x2, x3, [sp, #0x18]
 a9eb414: aa1e03e3     	mov	x3, x30
 a9eb418: 9730e57a     	bl	0x7624a00 <.text+0x92a00>
 a9eb41c: a94087e0     	ldp	x0, x1, [sp, #0x8]
 a9eb420: a9418fe2     	ldp	x2, x3, [sp, #0x18]
 a9eb424: 17ffffdf     	b	0xa9eb3a0 <crosscall2+0x32bebd0>
		...
