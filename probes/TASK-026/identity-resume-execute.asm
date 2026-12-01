
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 a9f6630: f9400b90     	ldr	x16, [x28, #0x10]
 a9f6634: d10303f1     	sub	x17, sp, #0xc0
 a9f6638: eb10023f     	cmp	x17, x16
 a9f663c: 54000909     	b.ls	0xa9f675c <crosscall2+0x32c9f8c>
 a9f6640: d10503f4     	sub	x20, sp, #0x140
 a9f6644: a93ffa9d     	stp	x29, x30, [x20, #-0x8]
 a9f6648: 9100029f     	mov	sp, x20
 a9f664c: d10023fd     	sub	x29, sp, #0x8
 a9f6650: a9408b41     	ldp	x1, x2, [x26, #0x8]
 a9f6654: b4000762     	cbz	x2, 0xa9f6740 <crosscall2+0x32c9f70>
 a9f6658: f9400f40     	ldr	x0, [x26, #0x18]
 a9f665c: f90057e0     	str	x0, [sp, #0xa8]
 a9f6660: 97ffd818     	bl	0xa9ec6c0 <crosscall2+0x32bfef0>
 a9f6664: b4000542     	cbz	x2, 0xa9f670c <crosscall2+0x32c9f3c>
 a9f6668: f9400c41     	ldr	x1, [x2, #0x18]
 a9f666c: aa0303e0     	mov	x0, x3
 a9f6670: d63f0020     	blr	x1
 a9f6674: 9102c3e2     	add	x2, sp, #0xb0
 a9f6678: a9007c5f     	stp	xzr, xzr, [x2]
 a9f667c: a9017c5f     	stp	xzr, xzr, [x2, #0x10]
 a9f6680: a9027c5f     	stp	xzr, xzr, [x2, #0x20]
 a9f6684: a9037c5f     	stp	xzr, xzr, [x2, #0x30]
 a9f6688: a9047c5f     	stp	xzr, xzr, [x2, #0x40]
 a9f668c: a9057c5f     	stp	xzr, xzr, [x2, #0x50]
 a9f6690: a9067c5f     	stp	xzr, xzr, [x2, #0x60]
 a9f6694: a9077c5f     	stp	xzr, xzr, [x2, #0x70]
 a9f6698: f900405f     	str	xzr, [x2, #0x80]
 a9f669c: d0fde3c3     	adrp	x3, 0x6670000
 a9f66a0: 913d9863     	add	x3, x3, #0xf66
 a9f66a4: b2400be4     	orr	x4, xzr, #0x7
 a9f66a8: a90b13e3     	stp	x3, x4, [sp, #0xb0]
 a9f66ac: a90c07e0     	stp	x0, x1, [sp, #0xc0]
 a9f66b0: b24003e1     	orr	x1, xzr, #0x1
 a9f66b4: 3903e3e1     	strb	w1, [sp, #0xf8]
 a9f66b8: 910023e1     	add	x1, sp, #0x8
 a9f66bc: ad404450     	ldp	q16, q17, [x2]
 a9f66c0: ad004430     	stp	q16, q17, [x1]
 a9f66c4: ad414450     	ldp	q16, q17, [x2, #0x20]
 a9f66c8: ad014430     	stp	q16, q17, [x1, #0x20]
 a9f66cc: ad424450     	ldp	q16, q17, [x2, #0x40]
 a9f66d0: ad024430     	stp	q16, q17, [x1, #0x40]
 a9f66d4: ad434450     	ldp	q16, q17, [x2, #0x60]
 a9f66d8: ad034430     	stp	q16, q17, [x1, #0x60]
 a9f66dc: f9404059     	ldr	x25, [x2, #0x80]
 a9f66e0: f9004039     	str	x25, [x1, #0x80]
 a9f66e4: f94057e0     	ldr	x0, [sp, #0xa8]
 a9f66e8: aa1f03e1     	mov	x1, xzr
 a9f66ec: 97fbb1e9     	bl	0xa8e2e90 <crosscall2+0x31b66c0>
 a9f66f0: f0010640     	adrp	x0, 0xcac1000
 a9f66f4: 91294000     	add	x0, x0, #0xa50
 a9f66f8: b002c981     	adrp	x1, 0x10327000
 a9f66fc: 91100021     	add	x1, x1, #0x400
 a9f6700: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 a9f6704: 910503ff     	add	sp, sp, #0x140
 a9f6708: d65f03c0     	ret
 a9f670c: d503201f     	nop
 a9f6710: aa0103e2     	mov	x2, x1
 a9f6714: aa1f03e3     	mov	x3, xzr
 a9f6718: aa0003e1     	mov	x1, x0
 a9f671c: f94057e0     	ldr	x0, [sp, #0xa8]
 a9f6720: 97fbd9e8     	bl	0xa8ecec0 <crosscall2+0x31c06f0>
 a9f6724: f0010640     	adrp	x0, 0xcac1000
 a9f6728: 91294000     	add	x0, x0, #0xa50
 a9f672c: b002c981     	adrp	x1, 0x10327000
 a9f6730: 91100021     	add	x1, x1, #0x400
 a9f6734: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 a9f6738: 910503ff     	add	sp, sp, #0x140
 a9f673c: d65f03c0     	ret
 a9f6740: f0010640     	adrp	x0, 0xcac1000
 a9f6744: 91294000     	add	x0, x0, #0xa50
 a9f6748: 90fe41a1     	adrp	x1, 0x722a000
 a9f674c: 91380021     	add	x1, x1, #0xe00
 a9f6750: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 a9f6754: 910503ff     	add	sp, sp, #0x140
 a9f6758: d65f03c0     	ret
 a9f675c: aa1e03e3     	mov	x3, x30
 a9f6760: 9730b888     	bl	0x7624980 <.text+0x92980>
 a9f6764: 17ffffb3     	b	0xa9f6630 <crosscall2+0x32c9e60>
		...
