
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 a8d5250: f9400b90     	ldr	x16, [x28, #0x10]
 a8d5254: eb3063ff     	cmp	sp, x16
 a8d5258: 54000809     	b.ls	0xa8d5358 <crosscall2+0x31a8b88>
 a8d525c: f8180ffe     	str	x30, [sp, #-0x80]!
 a8d5260: f81f83fd     	stur	x29, [sp, #-0x8]
 a8d5264: d10023fd     	sub	x29, sp, #0x8
 a8d5268: f9016be1     	str	x1, [sp, #0x2d0]
 a8d526c: f9016fe2     	str	x2, [sp, #0x2d8]
 a8d5270: 910223e3     	add	x3, sp, #0x88
 a8d5274: d2800124     	mov	x4, #0x9                // =9
 a8d5278: a8817c7f     	stp	xzr, xzr, [x3], #0x10
 a8d527c: a8817c7f     	stp	xzr, xzr, [x3], #0x10
 a8d5280: a8817c7f     	stp	xzr, xzr, [x3], #0x10
 a8d5284: a8817c7f     	stp	xzr, xzr, [x3], #0x10
 a8d5288: d1000484     	sub	x4, x4, #0x1
 a8d528c: b5ffff64     	cbnz	x4, 0xa8d5278 <crosscall2+0x31a8aa8>
 a8d5290: a9418003     	ldp	x3, x0, [x0, #0x18]
 a8d5294: f9409063     	ldr	x3, [x3, #0x120]
 a8d5298: d63f0060     	blr	x3
 a8d529c: b40001c3     	cbz	x3, 0xa8d52d4 <crosscall2+0x31a8b04>
 a8d52a0: 910223e2     	add	x2, sp, #0x88
 a8d52a4: d2800125     	mov	x5, #0x9                // =9
 a8d52a8: a8817c5f     	stp	xzr, xzr, [x2], #0x10
 a8d52ac: a8817c5f     	stp	xzr, xzr, [x2], #0x10
 a8d52b0: a8817c5f     	stp	xzr, xzr, [x2], #0x10
 a8d52b4: a8817c5f     	stp	xzr, xzr, [x2], #0x10
 a8d52b8: d10004a5     	sub	x5, x5, #0x1
 a8d52bc: b5ffff65     	cbnz	x5, 0xa8d52a8 <crosscall2+0x31a8ad8>
 a8d52c0: aa0303e0     	mov	x0, x3
 a8d52c4: aa0403e1     	mov	x1, x4
 a8d52c8: f85f83fd     	ldur	x29, [sp, #-0x8]
 a8d52cc: f84807fe     	ldr	x30, [sp], #0x80
 a8d52d0: d65f03c0     	ret
 a8d52d4: a90503e2     	stp	x2, x0, [sp, #0x50]
 a8d52d8: f90027e1     	str	x1, [sp, #0x48]
 a8d52dc: 900135c0     	adrp	x0, 0xcf8d000
 a8d52e0: 9118a000     	add	x0, x0, #0x628
 a8d52e4: 97337e67     	bl	0x75b4c80 <.text+0x22c80>
 a8d52e8: f9003be0     	str	x0, [sp, #0x70]
 a8d52ec: d503201f     	nop
 a8d52f0: b00136e1     	adrp	x1, 0xcfb2000
 a8d52f4: 9114c021     	add	x1, x1, #0x530
 a8d52f8: b0016802     	adrp	x2, 0xd5d6000
 a8d52fc: 91390042     	add	x2, x2, #0xe40
 a8d5300: a9060be1     	stp	x1, x2, [sp, #0x60]
 a8d5304: a9448be1     	ldp	x1, x2, [sp, #0x48]
 a8d5308: 9000aca3     	adrp	x3, 0xbe69000
 a8d530c: 91002063     	add	x3, x3, #0x8
 a8d5310: aa0003e4     	mov	x4, x0
 a8d5314: 910183e5     	add	x5, sp, #0x60
 a8d5318: b24003e6     	orr	x6, xzr, #0x1
 a8d531c: aa0603e7     	mov	x7, x6
 a8d5320: f9402fe0     	ldr	x0, [sp, #0x58]
 a8d5324: 973b6fcb     	bl	0x77b1250 <crosscall2+0x84a80>
 a8d5328: 910223e2     	add	x2, sp, #0x88
 a8d532c: f9403be3     	ldr	x3, [sp, #0x70]
 a8d5330: d2800138     	mov	x24, #0x9               // =9
 a8d5334: acc14470     	ldp	q16, q17, [x3], #0x20
 a8d5338: ac814450     	stp	q16, q17, [x2], #0x20
 a8d533c: acc14470     	ldp	q16, q17, [x3], #0x20
 a8d5340: ac814450     	stp	q16, q17, [x2], #0x20
 a8d5344: d1000718     	sub	x24, x24, #0x1
 a8d5348: b5ffff78     	cbnz	x24, 0xa8d5334 <crosscall2+0x31a8b64>
 a8d534c: f85f83fd     	ldur	x29, [sp, #-0x8]
 a8d5350: f84807fe     	ldr	x30, [sp], #0x80
 a8d5354: d65f03c0     	ret
 a8d5358: 910923fb     	add	x27, sp, #0x248
 a8d535c: a9000760     	stp	x0, x1, [x27]
 a8d5360: f9012fe2     	str	x2, [sp, #0x258]
 a8d5364: aa1e03e3     	mov	x3, x30
 a8d5368: 97353da6     	bl	0x7624a00 <.text+0x92a00>
 a8d536c: 910923fb     	add	x27, sp, #0x248
 a8d5370: a9400760     	ldp	x0, x1, [x27]
 a8d5374: f9412fe2     	ldr	x2, [sp, #0x258]
 a8d5378: 17ffffb6     	b	0xa8d5250 <crosscall2+0x31a8a80>
 a8d537c: 00000000     	udf	#0x0
