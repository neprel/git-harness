
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 a9ec6c0: f9400b90     	ldr	x16, [x28, #0x10]
 a9ec6c4: d10543f1     	sub	x17, sp, #0x150
 a9ec6c8: eb10023f     	cmp	x17, x16
 a9ec6cc: 54001ba9     	b.ls	0xa9eca40 <crosscall2+0x32c0270>
 a9ec6d0: d10743f4     	sub	x20, sp, #0x1d0
 a9ec6d4: a93ffa9d     	stp	x29, x30, [x20, #-0x8]
 a9ec6d8: 9100029f     	mov	sp, x20
 a9ec6dc: d10023fd     	sub	x29, sp, #0x8
 a9ec6e0: f900efe0     	str	x0, [sp, #0x1d8]
 a9ec6e4: a91e0be1     	stp	x1, x2, [sp, #0x1e0]
 a9ec6e8: a9418003     	ldp	x3, x0, [x0, #0x18]
 a9ec6ec: f9404c63     	ldr	x3, [x3, #0x98]
 a9ec6f0: d63f0060     	blr	x3
 a9ec6f4: b5000360     	cbnz	x0, 0xa9ec760 <crosscall2+0x32bff90>
 a9ec6f8: f940efe0     	ldr	x0, [sp, #0x1d8]
 a9ec6fc: d28bc001     	mov	x1, #0x5e00             // =24064
 a9ec700: f2b65a01     	movk	x1, #0xb2d0, lsl #16
 a9ec704: 97fc354b     	bl	0xa8f9c30 <crosscall2+0x31cd460>
 a9ec708: f940efe0     	ldr	x0, [sp, #0x1d8]
 a9ec70c: 97fc6ded     	bl	0xa907ec0 <crosscall2+0x31db6f0>
 a9ec710: a94b0801     	ldp	x1, x2, [x0, #0xb0]
 a9ec714: b5000162     	cbnz	x2, 0xa9ec740 <crosscall2+0x32bff70>
 a9ec718: 900164fb     	adrp	x27, 0xd688000
 a9ec71c: 9136037b     	add	x27, x27, #0xd80
 a9ec720: a9401363     	ldp	x3, x4, [x27]
 a9ec724: d503201f     	nop
 a9ec728: f100009f     	cmp	x4, #0x0
 a9ec72c: d2800165     	mov	x5, #0xb                // =11
 a9ec730: 9a8400a2     	csel	x2, x5, x4, eq
 a9ec734: 90fde744     	adrp	x4, 0x66d4000
 a9ec738: 91324c84     	add	x4, x4, #0xc93
 a9ec73c: 9a830081     	csel	x1, x4, x3, eq
 a9ec740: f940efe0     	ldr	x0, [sp, #0x1d8]
 a9ec744: 97fc6fff     	bl	0xa908740 <crosscall2+0x31dbf70>
 a9ec748: aa1f03e3     	mov	x3, xzr
 a9ec74c: aa1f03e4     	mov	x4, xzr
 a9ec750: aa1f03e5     	mov	x5, xzr
 a9ec754: f940f7e6     	ldr	x6, [sp, #0x1e8]
 a9ec758: aa1f03e2     	mov	x2, xzr
 a9ec75c: 14000009     	b	0xa9ec780 <crosscall2+0x32bffb0>
 a9ec760: a95e07e0     	ldp	x0, x1, [sp, #0x1e0]
 a9ec764: aa1f03e2     	mov	x2, xzr
 a9ec768: aa1f03e3     	mov	x3, xzr
 a9ec76c: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 a9ec770: 910743ff     	add	sp, sp, #0x1d0
 a9ec774: d65f03c0     	ret
 a9ec778: 91038100     	add	x0, x8, #0xe0
 a9ec77c: d1000421     	sub	x1, x1, #0x1
 a9ec780: f90033e3     	str	x3, [sp, #0x60]
 a9ec784: f100003f     	cmp	x1, #0x0
 a9ec788: 54000b0d     	b.le	0xa9ec8e8 <crosscall2+0x32c0118>
 a9ec78c: 910363e7     	add	x7, sp, #0xd8
 a9ec790: aa0003e8     	mov	x8, x0
 a9ec794: b24007f8     	orr	x24, xzr, #0x3
 a9ec798: acc14410     	ldp	q16, q17, [x0], #0x20
 a9ec79c: ac8144f0     	stp	q16, q17, [x7], #0x20
 a9ec7a0: acc14410     	ldp	q16, q17, [x0], #0x20
 a9ec7a4: ac8144f0     	stp	q16, q17, [x7], #0x20
 a9ec7a8: d1000718     	sub	x24, x24, #0x1
 a9ec7ac: b5ffff78     	cbnz	x24, 0xa9ec798 <crosscall2+0x32bffc8>
 a9ec7b0: ad404410     	ldp	q16, q17, [x0]
 a9ec7b4: ad0044f0     	stp	q16, q17, [x7]
 a9ec7b8: a94d9fe0     	ldp	x0, x7, [sp, #0xd8]
 a9ec7bc: 394623e9     	ldrb	w9, [sp, #0x188]
 a9ec7c0: 3707fdc9     	tbnz	w9, #0x0, 0xa9ec778 <crosscall2+0x32bffa8>
 a9ec7c4: 394443e9     	ldrb	w9, [sp, #0x110]
 a9ec7c8: 360000a9     	tbz	w9, #0x0, 0xa9ec7dc <crosscall2+0x32c000c>
 a9ec7cc: f94087e9     	ldr	x9, [sp, #0x108]
 a9ec7d0: b5000069     	cbnz	x9, 0xa9ec7dc <crosscall2+0x32c000c>
 a9ec7d4: 394627e9     	ldrb	w9, [sp, #0x189]
 a9ec7d8: 3607fd09     	tbz	w9, #0x0, 0xa9ec778 <crosscall2+0x32bffa8>
 a9ec7dc: d503201f     	nop
 a9ec7e0: eb0700df     	cmp	x6, x7
 a9ec7e4: 54fffcac     	b.gt	0xa9ec778 <crosscall2+0x32bffa8>
 a9ec7e8: f9003fe1     	str	x1, [sp, #0x78]
 a9ec7ec: f900e3e8     	str	x8, [sp, #0x1c0]
 a9ec7f0: f90037e2     	str	x2, [sp, #0x68]
 a9ec7f4: f900dfe0     	str	x0, [sp, #0x1b8]
 a9ec7f8: f90043e5     	str	x5, [sp, #0x80]
 a9ec7fc: 39017fe4     	strb	w4, [sp, #0x5f]
 a9ec800: f9003be7     	str	x7, [sp, #0x70]
 a9ec804: f940f3e1     	ldr	x1, [sp, #0x1e0]
 a9ec808: aa0603e2     	mov	x2, x6
 a9ec80c: 972ec309     	bl	0x759d430 <.text+0xb430>
 a9ec810: 360005e0     	tbz	w0, #0x0, 0xa9ec8cc <crosscall2+0x32c00fc>
 a9ec814: f94033e5     	ldr	x5, [sp, #0x60]
 a9ec818: 910004a1     	add	x1, x5, #0x1
 a9ec81c: f94037e2     	ldr	x2, [sp, #0x68]
 a9ec820: eb01005f     	cmp	x2, x1
 a9ec824: 54000083     	b.lo	0xa9ec834 <crosscall2+0x32c0064>
 a9ec828: f94043e5     	ldr	x5, [sp, #0x80]
 a9ec82c: 39417fe0     	ldrb	w0, [sp, #0x5f]
 a9ec830: 14000013     	b	0xa9ec87c <crosscall2+0x32c00ac>
 a9ec834: f100083f     	cmp	x1, #0x2
 a9ec838: 5400014c     	b.gt	0xa9ec860 <crosscall2+0x32c0090>
 a9ec83c: 39417fe0     	ldrb	w0, [sp, #0x5f]
 a9ec840: 37000100     	tbnz	w0, #0x0, 0xa9ec860 <crosscall2+0x32c0090>
 a9ec844: b50000e5     	cbnz	x5, 0xa9ec860 <crosscall2+0x32c0090>
 a9ec848: 910223e5     	add	x5, sp, #0x88
 a9ec84c: a9007cbf     	stp	xzr, xzr, [x5]
 a9ec850: a9017cbf     	stp	xzr, xzr, [x5, #0x10]
 a9ec854: b27f03e2     	orr	x2, xzr, #0x2
 a9ec858: b24003e0     	orr	x0, xzr, #0x1
 a9ec85c: 14000008     	b	0xa9ec87c <crosscall2+0x32c00ac>
 a9ec860: f94043e0     	ldr	x0, [sp, #0x80]
 a9ec864: b24003e3     	orr	x3, xzr, #0x1
 a9ec868: d000cd84     	adrp	x4, 0xc39e000
 a9ec86c: 91192084     	add	x4, x4, #0x648
 a9ec870: 9730d310     	bl	0x76214b0 <.text+0x8f4b0>
 a9ec874: aa0003e5     	mov	x5, x0
 a9ec878: 39417fe0     	ldrb	w0, [sp, #0x5f]
 a9ec87c: d1000424     	sub	x4, x1, #0x1
 a9ec880: 8b0410a4     	add	x4, x5, x4, lsl #4
 a9ec884: f9403be6     	ldr	x6, [sp, #0x70]
 a9ec888: f9000486     	str	x6, [x4, #0x8]
 a9ec88c: f002c9bb     	adrp	x27, 0x10323000
 a9ec890: b947d366     	ldr	w6, [x27, #0x7d0]
 a9ec894: 35000066     	cbnz	w6, 0xa9ec8a0 <crosscall2+0x32c00d0>
 a9ec898: f940dfe7     	ldr	x7, [sp, #0x1b8]
 a9ec89c: 14000005     	b	0xa9ec8b0 <crosscall2+0x32c00e0>
 a9ec8a0: f9400086     	ldr	x6, [x4]
 a9ec8a4: 9730e82f     	bl	0x7626960 <_cgo_topofstack+0x90>
 a9ec8a8: f940dfe7     	ldr	x7, [sp, #0x1b8]
 a9ec8ac: a9001b27     	stp	x7, x6, [x25]
 a9ec8b0: f9000087     	str	x7, [x4]
 a9ec8b4: f940f7e6     	ldr	x6, [sp, #0x1e8]
 a9ec8b8: f940e3e8     	ldr	x8, [sp, #0x1c0]
 a9ec8bc: aa0103e3     	mov	x3, x1
 a9ec8c0: aa0003e4     	mov	x4, x0
 a9ec8c4: f9403fe1     	ldr	x1, [sp, #0x78]
 a9ec8c8: 17ffffac     	b	0xa9ec778 <crosscall2+0x32bffa8>
 a9ec8cc: f9403fe1     	ldr	x1, [sp, #0x78]
 a9ec8d0: f940f7e6     	ldr	x6, [sp, #0x1e8]
 a9ec8d4: f940e3e8     	ldr	x8, [sp, #0x1c0]
 a9ec8d8: a9460be3     	ldp	x3, x2, [sp, #0x60]
 a9ec8dc: 39417fe4     	ldrb	w4, [sp, #0x5f]
 a9ec8e0: f94043e5     	ldr	x5, [sp, #0x80]
 a9ec8e4: 17ffffa5     	b	0xa9ec778 <crosscall2+0x32bffa8>
 a9ec8e8: b4000663     	cbz	x3, 0xa9ec9b4 <crosscall2+0x32c01e4>
 a9ec8ec: f100047f     	cmp	x3, #0x1
 a9ec8f0: 54000560     	b.eq	0xa9ec99c <crosscall2+0x32c01cc>
 a9ec8f4: 9102a3e2     	add	x2, sp, #0xa8
 a9ec8f8: a9007c5f     	stp	xzr, xzr, [x2]
 a9ec8fc: a9017c5f     	stp	xzr, xzr, [x2, #0x10]
 a9ec900: f940f3e0     	ldr	x0, [sp, #0x1e0]
 a9ec904: aa0603e1     	mov	x1, x6
 a9ec908: 9730bce2     	bl	0x761bc90 <.text+0x89c90>
 a9ec90c: d000cd82     	adrp	x2, 0xc39e000
 a9ec910: 91192042     	add	x2, x2, #0x648
 a9ec914: a90a83e2     	stp	x2, x0, [sp, #0xa8]
 a9ec918: f94033e0     	ldr	x0, [sp, #0x60]
 a9ec91c: 9730bcc1     	bl	0x761bc20 <.text+0x89c20>
 a9ec920: d000cd82     	adrp	x2, 0xc39e000
 a9ec924: 91222042     	add	x2, x2, #0x888
 a9ec928: a90b83e2     	stp	x2, x0, [sp, #0xb8]
 a9ec92c: f0fdf5c0     	adrp	x0, 0x68a7000
 a9ec930: 91213c00     	add	x0, x0, #0x84f
 a9ec934: d2800581     	mov	x1, #0x2c               // =44
 a9ec938: 9102a3e2     	add	x2, sp, #0xa8
 a9ec93c: b27f03e3     	orr	x3, xzr, #0x2
 a9ec940: aa0303e4     	mov	x4, x3
 a9ec944: 9732f8d3     	bl	0x76aac90 <_cgo_topofstack+0x843c0>
 a9ec948: b50001c0     	cbnz	x0, 0xa9ec980 <crosscall2+0x32c01b0>
 a9ec94c: d503201f     	nop
 a9ec950: b27c03e0     	orr	x0, xzr, #0x10
 a9ec954: f000df41     	adrp	x1, 0xc5d7000
 a9ec958: 91070021     	add	x1, x1, #0x1c0
 a9ec95c: b24003e2     	orr	x2, xzr, #0x1
 a9ec960: 972f2304     	bl	0x75b5570 <.text+0x23570>
 a9ec964: f0fdf5c3     	adrp	x3, 0x68a7000
 a9ec968: 91213c63     	add	x3, x3, #0x84f
 a9ec96c: d2800584     	mov	x4, #0x2c               // =44
 a9ec970: a9001003     	stp	x3, x4, [x0]
 a9ec974: aa0003e1     	mov	x1, x0
 a9ec978: d0012e20     	adrp	x0, 0xcfb2000
 a9ec97c: 9113c000     	add	x0, x0, #0x4f0
 a9ec980: aa0003e2     	mov	x2, x0
 a9ec984: aa0103e3     	mov	x3, x1
 a9ec988: aa1f03e0     	mov	x0, xzr
 a9ec98c: aa1f03e1     	mov	x1, xzr
 a9ec990: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 a9ec994: 910743ff     	add	sp, sp, #0x1d0
 a9ec998: d65f03c0     	ret
 a9ec99c: a94004a0     	ldp	x0, x1, [x5]
 a9ec9a0: aa1f03e2     	mov	x2, xzr
 a9ec9a4: aa1f03e3     	mov	x3, xzr
 a9ec9a8: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 a9ec9ac: 910743ff     	add	sp, sp, #0x1d0
 a9ec9b0: d65f03c0     	ret
 a9ec9b4: a90cffff     	stp	xzr, xzr, [sp, #0xc8]
 a9ec9b8: f940f3e0     	ldr	x0, [sp, #0x1e0]
 a9ec9bc: aa0603e1     	mov	x1, x6
 a9ec9c0: 9730bcb4     	bl	0x761bc90 <.text+0x89c90>
 a9ec9c4: d000cd82     	adrp	x2, 0xc39e000
 a9ec9c8: 91192042     	add	x2, x2, #0x648
 a9ec9cc: a90c83e2     	stp	x2, x0, [sp, #0xc8]
 a9ec9d0: d0fdf040     	adrp	x0, 0x67f6000
 a9ec9d4: 91028000     	add	x0, x0, #0xa0
 a9ec9d8: d2800321     	mov	x1, #0x19               // =25
 a9ec9dc: 910323e2     	add	x2, sp, #0xc8
 a9ec9e0: b24003e3     	orr	x3, xzr, #0x1
 a9ec9e4: aa0303e4     	mov	x4, x3
 a9ec9e8: 9732f8aa     	bl	0x76aac90 <_cgo_topofstack+0x843c0>
 a9ec9ec: b50001c0     	cbnz	x0, 0xa9eca24 <crosscall2+0x32c0254>
 a9ec9f0: d503201f     	nop
 a9ec9f4: b27c03e0     	orr	x0, xzr, #0x10
 a9ec9f8: f000df41     	adrp	x1, 0xc5d7000
 a9ec9fc: 91070021     	add	x1, x1, #0x1c0
 a9eca00: b24003e2     	orr	x2, xzr, #0x1
 a9eca04: 972f22db     	bl	0x75b5570 <.text+0x23570>
 a9eca08: d0fdf043     	adrp	x3, 0x67f6000
 a9eca0c: 91028063     	add	x3, x3, #0xa0
 a9eca10: d2800324     	mov	x4, #0x19               // =25
 a9eca14: a9001003     	stp	x3, x4, [x0]
 a9eca18: aa0003e1     	mov	x1, x0
 a9eca1c: d0012e20     	adrp	x0, 0xcfb2000
 a9eca20: 9113c000     	add	x0, x0, #0x4f0
 a9eca24: aa0003e2     	mov	x2, x0
 a9eca28: aa0103e3     	mov	x3, x1
 a9eca2c: aa1f03e0     	mov	x0, xzr
 a9eca30: aa1f03e1     	mov	x1, xzr
 a9eca34: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 a9eca38: 910743ff     	add	sp, sp, #0x1d0
 a9eca3c: d65f03c0     	ret
 a9eca40: a90087e0     	stp	x0, x1, [sp, #0x8]
 a9eca44: f9000fe2     	str	x2, [sp, #0x18]
 a9eca48: aa1e03e3     	mov	x3, x30
 a9eca4c: 9730dfed     	bl	0x7624a00 <.text+0x92a00>
 a9eca50: a94087e0     	ldp	x0, x1, [sp, #0x8]
 a9eca54: f9400fe2     	ldr	x2, [sp, #0x18]
 a9eca58: 17ffff1a     	b	0xa9ec6c0 <crosscall2+0x32bfef0>
 a9eca5c: 00000000     	udf	#0x0
