
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 abc6730: f9400b90     	ldr	x16, [x28, #0x10]
 abc6734: d10983f1     	sub	x17, sp, #0x260
 abc6738: eb10023f     	cmp	x17, x16
 abc673c: 54000c09     	b.ls	0xabc68bc <crosscall2+0x349a0ec>
 abc6740: d10b83f4     	sub	x20, sp, #0x2e0
 abc6744: a93ffa9d     	stp	x29, x30, [x20, #-0x8]
 abc6748: 9100029f     	mov	sp, x20
 abc674c: d10023fd     	sub	x29, sp, #0x8
 abc6750: 3600078a     	tbz	w10, #0x0, 0xabc6840 <crosscall2+0x349a070>
 abc6754: b0fde3c3     	adrp	x3, 0x683f000
 abc6758: 910cc063     	add	x3, x3, #0x330
 abc675c: b24013e4     	orr	x4, xzr, #0x1f
 abc6760: 910b03fb     	add	x27, sp, #0x2c0
 abc6764: a9001363     	stp	x3, x4, [x27]
 abc6768: 910023e3     	add	x3, sp, #0x8
 abc676c: 91400fe4     	add	x4, sp, #0x3, lsl #12   // =0x3000
 abc6770: 910c0084     	add	x4, x4, #0x300
 abc6774: d2800158     	mov	x24, #0xa               // =10
 abc6778: acc14490     	ldp	q16, q17, [x4], #0x20
 abc677c: ac814470     	stp	q16, q17, [x3], #0x20
 abc6780: acc14490     	ldp	q16, q17, [x4], #0x20
 abc6784: ac814470     	stp	q16, q17, [x3], #0x20
 abc6788: d1000718     	sub	x24, x24, #0x1
 abc678c: b5ffff78     	cbnz	x24, 0xabc6778 <crosscall2+0x3499fa8>
 abc6790: f9400099     	ldr	x25, [x4]
 abc6794: f9000079     	str	x25, [x3]
 abc6798: 910b03e0     	add	x0, sp, #0x2c0
 abc679c: b24003e1     	orr	x1, xzr, #0x1
 abc67a0: aa0103e2     	mov	x2, x1
 abc67a4: 9763c1c3     	bl	0x84b6eb0 <crosscall2+0xd8a6e0>
 abc67a8: f9016be0     	str	x0, [sp, #0x2d0]
 abc67ac: f90157e1     	str	x1, [sp, #0x2a8]
 abc67b0: b0fde7c3     	adrp	x3, 0x68bf000
 abc67b4: 91119063     	add	x3, x3, #0x464
 abc67b8: b27c07e4     	orr	x4, xzr, #0x30
 abc67bc: 910ac3fb     	add	x27, sp, #0x2b0
 abc67c0: a9001363     	stp	x3, x4, [x27]
 abc67c4: 910023e3     	add	x3, sp, #0x8
 abc67c8: 91400be4     	add	x4, sp, #0x2, lsl #12   // =0x2000
 abc67cc: 91052084     	add	x4, x4, #0x148
 abc67d0: d2800158     	mov	x24, #0xa               // =10
 abc67d4: acc14490     	ldp	q16, q17, [x4], #0x20
 abc67d8: ac814470     	stp	q16, q17, [x3], #0x20
 abc67dc: acc14490     	ldp	q16, q17, [x4], #0x20
 abc67e0: ac814470     	stp	q16, q17, [x3], #0x20
 abc67e4: d1000718     	sub	x24, x24, #0x1
 abc67e8: b5ffff78     	cbnz	x24, 0xabc67d4 <crosscall2+0x349a004>
 abc67ec: f9400099     	ldr	x25, [x4]
 abc67f0: f9000079     	str	x25, [x3]
 abc67f4: 910ac3e0     	add	x0, sp, #0x2b0
 abc67f8: b24003e1     	orr	x1, xzr, #0x1
 abc67fc: aa0103e2     	mov	x2, x1
 abc6800: 9763c1ac     	bl	0x84b6eb0 <crosscall2+0xd8a6e0>
 abc6804: f94157e2     	ldr	x2, [sp, #0x2a8]
 abc6808: b0fe3263     	adrp	x3, 0x7213000
 abc680c: 912ce063     	add	x3, x3, #0xb38
 abc6810: b24003e4     	orr	x4, xzr, #0x1
 abc6814: aa0003e5     	mov	x5, x0
 abc6818: aa0103e6     	mov	x6, x1
 abc681c: b0fdd3a7     	adrp	x7, 0x663b000
 abc6820: 912150e7     	add	x7, x7, #0x854
 abc6824: b27f03e8     	orr	x8, xzr, #0x2
 abc6828: aa1f03e0     	mov	x0, xzr
 abc682c: f9416be1     	ldr	x1, [sp, #0x2d0]
 abc6830: 9728e76c     	bl	0x76005e0 <.text+0x6e5e0>
 abc6834: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 abc6838: 910b83ff     	add	sp, sp, #0x2e0
 abc683c: d65f03c0     	ret
 abc6840: b0fdde23     	adrp	x3, 0x678b000
 abc6844: 913bb063     	add	x3, x3, #0xeec
 abc6848: d2800264     	mov	x4, #0x13               // =19
 abc684c: 910ac3fb     	add	x27, sp, #0x2b0
 abc6850: a9001363     	stp	x3, x4, [x27]
 abc6854: 910023e3     	add	x3, sp, #0x8
 abc6858: 91400fe4     	add	x4, sp, #0x3, lsl #12   // =0x3000
 abc685c: 910c0084     	add	x4, x4, #0x300
 abc6860: d2800158     	mov	x24, #0xa               // =10
 abc6864: acc14490     	ldp	q16, q17, [x4], #0x20
 abc6868: ac814470     	stp	q16, q17, [x3], #0x20
 abc686c: acc14490     	ldp	q16, q17, [x4], #0x20
 abc6870: ac814470     	stp	q16, q17, [x3], #0x20
 abc6874: d1000718     	sub	x24, x24, #0x1
 abc6878: b5ffff78     	cbnz	x24, 0xabc6864 <crosscall2+0x349a094>
 abc687c: f9400099     	ldr	x25, [x4]
 abc6880: f9000079     	str	x25, [x3]
 abc6884: 910ac3e0     	add	x0, sp, #0x2b0
 abc6888: b24003e1     	orr	x1, xzr, #0x1
 abc688c: aa0103e2     	mov	x2, x1
 abc6890: 9763c188     	bl	0x84b6eb0 <crosscall2+0xd8a6e0>
 abc6894: aa0103e2     	mov	x2, x1
 abc6898: b0fdd3a3     	adrp	x3, 0x663b000
 abc689c: 91215063     	add	x3, x3, #0x854
 abc68a0: b27f03e4     	orr	x4, xzr, #0x2
 abc68a4: aa0003e1     	mov	x1, x0
 abc68a8: aa1f03e0     	mov	x0, xzr
 abc68ac: 9728e711     	bl	0x76004f0 <.text+0x6e4f0>
 abc68b0: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 abc68b4: 910b83ff     	add	sp, sp, #0x2e0
 abc68b8: d65f03c0     	ret
 abc68bc: 910d23fb     	add	x27, sp, #0x348
 abc68c0: 9140477b     	add	x27, x27, #0x11, lsl #12 // =0x11000
 abc68c4: a9000760     	stp	x0, x1, [x27]
 abc68c8: 910d63fb     	add	x27, sp, #0x358
 abc68cc: 9140477b     	add	x27, x27, #0x11, lsl #12 // =0x11000
 abc68d0: a9000f62     	stp	x2, x3, [x27]
 abc68d4: 910da3fb     	add	x27, sp, #0x368
 abc68d8: 9140477b     	add	x27, x27, #0x11, lsl #12 // =0x11000
 abc68dc: a9001764     	stp	x4, x5, [x27]
 abc68e0: 910de3fb     	add	x27, sp, #0x378
 abc68e4: 9140477b     	add	x27, x27, #0x11, lsl #12 // =0x11000
 abc68e8: a9001f66     	stp	x6, x7, [x27]
 abc68ec: 910e23fb     	add	x27, sp, #0x388
 abc68f0: 9140477b     	add	x27, x27, #0x11, lsl #12 // =0x11000
 abc68f4: a9002768     	stp	x8, x9, [x27]
 abc68f8: 914047fb     	add	x27, sp, #0x11, lsl #12 // =0x11000
 abc68fc: 390e636a     	strb	w10, [x27, #0x398]
 abc6900: aa1e03e3     	mov	x3, x30
 abc6904: 9729783f     	bl	0x7624a00 <.text+0x92a00>
 abc6908: 910d23fb     	add	x27, sp, #0x348
 abc690c: 9140477b     	add	x27, x27, #0x11, lsl #12 // =0x11000
 abc6910: a9400760     	ldp	x0, x1, [x27]
 abc6914: 910d63fb     	add	x27, sp, #0x358
 abc6918: 9140477b     	add	x27, x27, #0x11, lsl #12 // =0x11000
 abc691c: a9400f62     	ldp	x2, x3, [x27]
 abc6920: 910da3fb     	add	x27, sp, #0x368
 abc6924: 9140477b     	add	x27, x27, #0x11, lsl #12 // =0x11000
 abc6928: a9401764     	ldp	x4, x5, [x27]
 abc692c: 910de3fb     	add	x27, sp, #0x378
 abc6930: 9140477b     	add	x27, x27, #0x11, lsl #12 // =0x11000
 abc6934: a9401f66     	ldp	x6, x7, [x27]
 abc6938: 910e23fb     	add	x27, sp, #0x388
 abc693c: 9140477b     	add	x27, x27, #0x11, lsl #12 // =0x11000
 abc6940: a9402768     	ldp	x8, x9, [x27]
 abc6944: 914047fb     	add	x27, sp, #0x11, lsl #12 // =0x11000
 abc6948: 394e636a     	ldrb	w10, [x27, #0x398]
 abc694c: 17ffff79     	b	0xabc6730 <crosscall2+0x3499f60>
 abc6950: b24003e0     	orr	x0, xzr, #0x1
 abc6954: d65f03c0     	ret
		...
 abc6960: f9400b90     	ldr	x16, [x28, #0x10]
 abc6964: eb3063ff     	cmp	sp, x16
 abc6968: 540002c9     	b.ls	0xabc69c0 <crosscall2+0x349a1f0>
 abc696c: f81d0ffe     	str	x30, [sp, #-0x30]!
 abc6970: f81f83fd     	stur	x29, [sp, #-0x8]
 abc6974: d10023fd     	sub	x29, sp, #0x8
 abc6978: a90387e0     	stp	x0, x1, [sp, #0x38]
 abc697c: a9048fe2     	stp	x2, x3, [sp, #0x48]
 abc6980: a90597e4     	stp	x4, x5, [sp, #0x58]
 abc6984: a9069fe6     	stp	x6, x7, [sp, #0x68]
 abc6988: a907a7e8     	stp	x8, x9, [sp, #0x78]
 abc698c: 390223ea     	strb	w10, [sp, #0x88]
 abc6990: f94023e3     	ldr	x3, [sp, #0x40]
 abc6994: b4000063     	cbz	x3, 0xabc69a0 <crosscall2+0x349a1d0>
 abc6998: f9402860     	ldr	x0, [x3, #0x50]
 abc699c: 14000002     	b	0xabc69a4 <crosscall2+0x349a1d4>
 abc69a0: aa1f03e0     	mov	x0, xzr
 abc69a4: 90fdd4c1     	adrp	x1, 0x665e000
 abc69a8: 91268021     	add	x1, x1, #0x9a0
 abc69ac: b27f07e2     	orr	x2, xzr, #0x6
 abc69b0: 97f3e238     	bl	0xa8bf290 <crosscall2+0x3192ac0>
 abc69b4: f85f83fd     	ldur	x29, [sp, #-0x8]
 abc69b8: f84307fe     	ldr	x30, [sp], #0x30
 abc69bc: d65f03c0     	ret
 abc69c0: a90087e0     	stp	x0, x1, [sp, #0x8]
 abc69c4: a9018fe2     	stp	x2, x3, [sp, #0x18]
 abc69c8: a90297e4     	stp	x4, x5, [sp, #0x28]
 abc69cc: a9039fe6     	stp	x6, x7, [sp, #0x38]
 abc69d0: a904a7e8     	stp	x8, x9, [sp, #0x48]
 abc69d4: 390163ea     	strb	w10, [sp, #0x58]
 abc69d8: aa1e03e3     	mov	x3, x30
 abc69dc: 97297809     	bl	0x7624a00 <.text+0x92a00>
 abc69e0: a94087e0     	ldp	x0, x1, [sp, #0x8]
 abc69e4: a9418fe2     	ldp	x2, x3, [sp, #0x18]
 abc69e8: a94297e4     	ldp	x4, x5, [sp, #0x28]
 abc69ec: a9439fe6     	ldp	x6, x7, [sp, #0x38]
 abc69f0: a944a7e8     	ldp	x8, x9, [sp, #0x48]
 abc69f4: 394163ea     	ldrb	w10, [sp, #0x58]
 abc69f8: 17ffffda     	b	0xabc6960 <crosscall2+0x349a190>
 abc69fc: 00000000     	udf	#0x0
