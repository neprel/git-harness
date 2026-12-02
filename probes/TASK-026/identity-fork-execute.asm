
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 a9f62f0: f9400b90     	ldr	x16, [x28, #0x10]
 a9f62f4: d10243f1     	sub	x17, sp, #0x90
 a9f62f8: eb10023f     	cmp	x17, x16
 a9f62fc: 54001289     	b.ls	0xa9f654c <crosscall2+0x32c9d7c>
 a9f6300: d10443f4     	sub	x20, sp, #0x110
 a9f6304: a93ffa9d     	stp	x29, x30, [x20, #-0x8]
 a9f6308: 9100029f     	mov	sp, x20
 a9f630c: d10023fd     	sub	x29, sp, #0x8
 a9f6310: f9400f42     	ldr	x2, [x26, #0x18]
 a9f6314: f90067e2     	str	x2, [sp, #0xc8]
 a9f6318: a9408740     	ldp	x0, x1, [x26, #0x8]
 a9f631c: 9733413d     	bl	0x76c6810 <_cgo_topofstack+0x9ff40>
 a9f6320: f9005fe0     	str	x0, [sp, #0xb8]
 a9f6324: f90053e1     	str	x1, [sp, #0xa0]
 a9f6328: aa0103e2     	mov	x2, x1
 a9f632c: aa0003e1     	mov	x1, x0
 a9f6330: f94067e0     	ldr	x0, [sp, #0xc8]
 a9f6334: 97fbf6cf     	bl	0xa8f3e70 <crosscall2+0x31c76a0>
 a9f6338: b5000722     	cbnz	x2, 0xa9f641c <crosscall2+0x32c9c4c>
 a9f633c: f94053e2     	ldr	x2, [sp, #0xa0]
 a9f6340: b4000442     	cbz	x2, 0xa9f63c8 <crosscall2+0x32c9bf8>
 a9f6344: f90057e1     	str	x1, [sp, #0xa8]
 a9f6348: f90063e0     	str	x0, [sp, #0xc0]
 a9f634c: 910363e3     	add	x3, sp, #0xd8
 a9f6350: a9007c7f     	stp	xzr, xzr, [x3]
 a9f6354: a9017c7f     	stp	xzr, xzr, [x3, #0x10]
 a9f6358: f9405fe0     	ldr	x0, [sp, #0xb8]
 a9f635c: aa0203e1     	mov	x1, x2
 a9f6360: 9730964c     	bl	0x761bc90 <.text+0x89c90>
 a9f6364: 9000cd42     	adrp	x2, 0xc39e000
 a9f6368: 91192042     	add	x2, x2, #0x648
 a9f636c: a90d83e2     	stp	x2, x0, [sp, #0xd8]
 a9f6370: f94063e0     	ldr	x0, [sp, #0xc0]
 a9f6374: f94057e1     	ldr	x1, [sp, #0xa8]
 a9f6378: 97309646     	bl	0x761bc90 <.text+0x89c90>
 a9f637c: 9000cd42     	adrp	x2, 0xc39e000
 a9f6380: 91192042     	add	x2, x2, #0x648
 a9f6384: a90e83e2     	stp	x2, x0, [sp, #0xe8]
 a9f6388: d0fdf880     	adrp	x0, 0x6908000
 a9f638c: 91008000     	add	x0, x0, #0x20
 a9f6390: b27a03e1     	orr	x1, xzr, #0x40
 a9f6394: 910363e2     	add	x2, sp, #0xd8
 a9f6398: b27f03e3     	orr	x3, xzr, #0x2
 a9f639c: aa0303e4     	mov	x4, x3
 a9f63a0: 9732dd08     	bl	0x76ad7c0 <_cgo_topofstack+0x86ef0>
 a9f63a4: d28000a2     	mov	x2, #0x5                // =5
 a9f63a8: aa0003e3     	mov	x3, x0
 a9f63ac: aa0103e4     	mov	x4, x1
 a9f63b0: aa1f03e5     	mov	x5, xzr
 a9f63b4: f94067e0     	ldr	x0, [sp, #0xc8]
 a9f63b8: b0fde2c1     	adrp	x1, 0x664f000
 a9f63bc: 9122a021     	add	x1, x1, #0x8a8
 a9f63c0: 97fbb158     	bl	0xa8e2920 <crosscall2+0x31b6150>
 a9f63c4: 1400005b     	b	0xa9f6530 <crosscall2+0x32c9d60>
 a9f63c8: a90fffff     	stp	xzr, xzr, [sp, #0xf8]
 a9f63cc: 97309631     	bl	0x761bc90 <.text+0x89c90>
 a9f63d0: 9000cd42     	adrp	x2, 0xc39e000
 a9f63d4: 91192042     	add	x2, x2, #0x648
 a9f63d8: a90f83e2     	stp	x2, x0, [sp, #0xf8]
 a9f63dc: b0fdf640     	adrp	x0, 0x68bf000
 a9f63e0: 91071000     	add	x0, x0, #0x1c4
 a9f63e4: b27c07e1     	orr	x1, xzr, #0x30
 a9f63e8: 9103e3e2     	add	x2, sp, #0xf8
 a9f63ec: b24003e3     	orr	x3, xzr, #0x1
 a9f63f0: aa0303e4     	mov	x4, x3
 a9f63f4: 9732dcf3     	bl	0x76ad7c0 <_cgo_topofstack+0x86ef0>
 a9f63f8: d28000a2     	mov	x2, #0x5                // =5
 a9f63fc: aa0003e3     	mov	x3, x0
 a9f6400: aa0103e4     	mov	x4, x1
 a9f6404: aa1f03e5     	mov	x5, xzr
 a9f6408: f94067e0     	ldr	x0, [sp, #0xc8]
 a9f640c: b0fde2c1     	adrp	x1, 0x664f000
 a9f6410: 9122a021     	add	x1, x1, #0x8a8
 a9f6414: 97fbb143     	bl	0xa8e2920 <crosscall2+0x31b6150>
 a9f6418: 14000046     	b	0xa9f6530 <crosscall2+0x32c9d60>
 a9f641c: f9006be3     	str	x3, [sp, #0xd0]
 a9f6420: f9005be2     	str	x2, [sp, #0xb0]
 a9f6424: b27c03e0     	orr	x0, xzr, #0x10
 a9f6428: f000cf81     	adrp	x1, 0xc3e9000
 a9f642c: 9119c021     	add	x1, x1, #0x670
 a9f6430: b24003e2     	orr	x2, xzr, #0x1
 a9f6434: 972efc4f     	bl	0x75b5570 <.text+0x23570>
 a9f6438: f9405be1     	ldr	x1, [sp, #0xb0]
 a9f643c: b4000061     	cbz	x1, 0xa9f6448 <crosscall2+0x32c9c78>
 a9f6440: f9400422     	ldr	x2, [x1, #0x8]
 a9f6444: 14000002     	b	0xa9f644c <crosscall2+0x32c9c7c>
 a9f6448: aa0103e2     	mov	x2, x1
 a9f644c: f9000002     	str	x2, [x0]
 a9f6450: b002c97b     	adrp	x27, 0x10323000
 a9f6454: b947d36b     	ldr	w11, [x27, #0x7d0]
 a9f6458: 3500006b     	cbnz	w11, 0xa9f6464 <crosscall2+0x32c9c94>
 a9f645c: f9406beb     	ldr	x11, [sp, #0xd0]
 a9f6460: 14000004     	b	0xa9f6470 <crosscall2+0x32c9ca0>
 a9f6464: 9730c13b     	bl	0x7626950 <_cgo_topofstack+0x80>
 a9f6468: f9406beb     	ldr	x11, [sp, #0xd0]
 a9f646c: f900032b     	str	x11, [x25]
 a9f6470: f900040b     	str	x11, [x0, #0x8]
 a9f6474: aa1f03e1     	mov	x1, xzr
 a9f6478: b27f03e2     	orr	x2, xzr, #0x2
 a9f647c: b27f03e3     	orr	x3, xzr, #0x2
 a9f6480: aa1f03e4     	mov	x4, xzr
 a9f6484: aa1f03e5     	mov	x5, xzr
 a9f6488: 90fdea26     	adrp	x6, 0x673a000
 a9f648c: 911ef0c6     	add	x6, x6, #0x7bc
 a9f6490: b2400fe7     	orr	x7, xzr, #0xf
 a9f6494: aa0003e8     	mov	x8, x0
 a9f6498: b24003e9     	orr	x9, xzr, #0x1
 a9f649c: aa0903ea     	mov	x10, x9
 a9f64a0: aa1f03e0     	mov	x0, xzr
 a9f64a4: 974c1de3     	bl	0x7cfdc30 <crosscall2+0x5d1460>
 a9f64a8: a90fffff     	stp	xzr, xzr, [sp, #0xf8]
 a9f64ac: f9405be0     	ldr	x0, [sp, #0xb0]
 a9f64b0: b4000060     	cbz	x0, 0xa9f64bc <crosscall2+0x32c9cec>
 a9f64b4: f9400402     	ldr	x2, [x0, #0x8]
 a9f64b8: 14000002     	b	0xa9f64c0 <crosscall2+0x32c9cf0>
 a9f64bc: aa0003e2     	mov	x2, x0
 a9f64c0: f9406be5     	ldr	x5, [sp, #0xd0]
 a9f64c4: a90f97e2     	stp	x2, x5, [sp, #0xf8]
 a9f64c8: b0fde540     	adrp	x0, 0x669f000
 a9f64cc: 91331c00     	add	x0, x0, #0xcc7
 a9f64d0: d2800121     	mov	x1, #0x9                // =9
 a9f64d4: 9103e3e2     	add	x2, sp, #0xf8
 a9f64d8: b24003e3     	orr	x3, xzr, #0x1
 a9f64dc: aa0303e4     	mov	x4, x3
 a9f64e0: 9732dcb8     	bl	0x76ad7c0 <_cgo_topofstack+0x86ef0>
 a9f64e4: d503201f     	nop
 a9f64e8: 910023e5     	add	x5, sp, #0x8
 a9f64ec: a9007cbf     	stp	xzr, xzr, [x5]
 a9f64f0: a9017cbf     	stp	xzr, xzr, [x5, #0x10]
 a9f64f4: a9027cbf     	stp	xzr, xzr, [x5, #0x20]
 a9f64f8: a9037cbf     	stp	xzr, xzr, [x5, #0x30]
 a9f64fc: a9047cbf     	stp	xzr, xzr, [x5, #0x40]
 a9f6500: a9057cbf     	stp	xzr, xzr, [x5, #0x50]
 a9f6504: a9067cbf     	stp	xzr, xzr, [x5, #0x60]
 a9f6508: a9077cbf     	stp	xzr, xzr, [x5, #0x70]
 a9f650c: f90040bf     	str	xzr, [x5, #0x80]
 a9f6510: b0fde2c5     	adrp	x5, 0x664f000
 a9f6514: 9122a0a5     	add	x5, x5, #0x8a8
 a9f6518: d28000a6     	mov	x6, #0x5                // =5
 a9f651c: a9009be5     	stp	x5, x6, [sp, #0x8]
 a9f6520: a90187e0     	stp	x0, x1, [sp, #0x18]
 a9f6524: f94067e0     	ldr	x0, [sp, #0xc8]
 a9f6528: aa1f03e1     	mov	x1, xzr
 a9f652c: 97fbb259     	bl	0xa8e2e90 <crosscall2+0x31b66c0>
 a9f6530: f0010640     	adrp	x0, 0xcac1000
 a9f6534: 91294000     	add	x0, x0, #0xa50
 a9f6538: b0005d41     	adrp	x1, 0xb59f000
 a9f653c: 91230021     	add	x1, x1, #0x8c0
 a9f6540: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 a9f6544: 910443ff     	add	sp, sp, #0x110
 a9f6548: d65f03c0     	ret
 a9f654c: aa1e03e3     	mov	x3, x30
 a9f6550: 9730b90c     	bl	0x7624980 <.text+0x92980>
 a9f6554: 17ffff67     	b	0xa9f62f0 <crosscall2+0x32c9b20>
		...
