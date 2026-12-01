
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 abc6a00: f9400b90     	ldr	x16, [x28, #0x10]
 abc6a04: d10283f1     	sub	x17, sp, #0xa0
 abc6a08: eb10023f     	cmp	x17, x16
 abc6a0c: 54002349     	b.ls	0xabc6e74 <crosscall2+0x349a6a4>
 abc6a10: d10483f4     	sub	x20, sp, #0x120
 abc6a14: a93ffa9d     	stp	x29, x30, [x20, #-0x8]
 abc6a18: 9100029f     	mov	sp, x20
 abc6a1c: d10023fd     	sub	x29, sp, #0x8
 abc6a20: f90097e0     	str	x0, [sp, #0x128]
 abc6a24: 3904c3e1     	strb	w1, [sp, #0x130]
 abc6a28: 39014001     	strb	w1, [x0, #0x50]
 abc6a2c: f9400002     	ldr	x2, [x0]
 abc6a30: f9400042     	ldr	x2, [x2]
 abc6a34: f940b843     	ldr	x3, [x2, #0x170]
 abc6a38: a9439464     	ldp	x4, x5, [x3, #0x38]
 abc6a3c: f9002fe5     	str	x5, [sp, #0x58]
 abc6a40: f9004be4     	str	x4, [sp, #0x90]
 abc6a44: f9402463     	ldr	x3, [x3, #0x48]
 abc6a48: f90033e3     	str	x3, [sp, #0x60]
 abc6a4c: f9400042     	ldr	x2, [x2]
 abc6a50: b4000062     	cbz	x2, 0xabc6a5c <crosscall2+0x349a28c>
 abc6a54: a9401842     	ldp	x2, x6, [x2]
 abc6a58: 14000003     	b	0xabc6a64 <crosscall2+0x349a294>
 abc6a5c: aa1f03e6     	mov	x6, xzr
 abc6a60: aa1f03e2     	mov	x2, xzr
 abc6a64: aa0203e0     	mov	x0, x2
 abc6a68: aa0603e1     	mov	x1, x6
 abc6a6c: 97f35001     	bl	0xa89aa70 <crosscall2+0x316e2a0>
 abc6a70: f94097e2     	ldr	x2, [sp, #0x128]
 abc6a74: a901fc5f     	stp	xzr, xzr, [x2, #0x18]
 abc6a78: b002bafb     	adrp	x27, 0x10323000
 abc6a7c: b947d363     	ldr	w3, [x27, #0x7d0]
 abc6a80: 34000083     	cbz	w3, 0xabc6a90 <crosscall2+0x349a2c0>
 abc6a84: f9400845     	ldr	x5, [x2, #0x10]
 abc6a88: 97297fb2     	bl	0x7626950 <_cgo_topofstack+0x80>
 abc6a8c: f9000325     	str	x5, [x25]
 abc6a90: f90053e0     	str	x0, [sp, #0xa0]
 abc6a94: f900085f     	str	xzr, [x2, #0x10]
 abc6a98: a902fc5f     	stp	xzr, xzr, [x2, #0x28]
 abc6a9c: aa1f03e5     	mov	x5, xzr
 abc6aa0: f9402fe6     	ldr	x6, [sp, #0x58]
 abc6aa4: f9404be7     	ldr	x7, [sp, #0x90]
 abc6aa8: 14000002     	b	0xabc6ab0 <crosscall2+0x349a2e0>
 abc6aac: 910004a5     	add	x5, x5, #0x1
 abc6ab0: eb0600bf     	cmp	x5, x6
 abc6ab4: 540002ea     	b.ge	0xabc6b10 <crosscall2+0x349a340>
 abc6ab8: f86578e8     	ldr	x8, [x7, x5, lsl #3]
 abc6abc: b4ffff88     	cbz	x8, 0xabc6aac <crosscall2+0x349a2dc>
 abc6ac0: a945a909     	ldp	x9, x10, [x8, #0x58]
 abc6ac4: f0011f6b     	adrp	x11, 0xcfb5000
 abc6ac8: 912b416b     	add	x11, x11, #0xad0
 abc6acc: eb0b013f     	cmp	x9, x11
 abc6ad0: 54000040     	b.eq	0xabc6ad8 <crosscall2+0x349a308>
 abc6ad4: aa1f03ea     	mov	x10, xzr
 abc6ad8: 54fffea1     	b.ne	0xabc6aac <crosscall2+0x349a2dc>
 abc6adc: f9400149     	ldr	x9, [x10]
 abc6ae0: b4000069     	cbz	x9, 0xabc6aec <crosscall2+0x349a31c>
 abc6ae4: a94b312a     	ldp	x10, x12, [x9, #0xb0]
 abc6ae8: 14000003     	b	0xabc6af4 <crosscall2+0x349a324>
 abc6aec: aa1f03ec     	mov	x12, xzr
 abc6af0: aa1f03ea     	mov	x10, xzr
 abc6af4: d503201f     	nop
 abc6af8: aa1f03ed     	mov	x13, xzr
 abc6afc: d28deece     	mov	x14, #0x6f76            // =28534
 abc6b00: f2ac6d2e     	movk	x14, #0x6369, lsl #16
 abc6b04: f2cbecae     	movk	x14, #0x5f65, lsl #32
 abc6b08: f2eeae8e     	movk	x14, #0x7574, lsl #48
 abc6b0c: 14000036     	b	0xabc6be4 <crosscall2+0x349a414>
 abc6b10: a9411440     	ldp	x0, x5, [x2, #0x10]
 abc6b14: f9401046     	ldr	x6, [x2, #0x20]
 abc6b18: 910004a1     	add	x1, x5, #0x1
 abc6b1c: eb0100df     	cmp	x6, x1
 abc6b20: 54000202     	b.hs	0xabc6b60 <crosscall2+0x349a390>
 abc6b24: aa0603e2     	mov	x2, x6
 abc6b28: b24003e3     	orr	x3, xzr, #0x1
 abc6b2c: 900105a4     	adrp	x4, 0xcc7a000
 abc6b30: 912da084     	add	x4, x4, #0xb68
 abc6b34: 97296a5f     	bl	0x76214b0 <.text+0x8f4b0>
 abc6b38: f94097e5     	ldr	x5, [sp, #0x128]
 abc6b3c: f90010a2     	str	x2, [x5, #0x20]
 abc6b40: b002bafb     	adrp	x27, 0x10323000
 abc6b44: b947d366     	ldr	w6, [x27, #0x7d0]
 abc6b48: 34000086     	cbz	w6, 0xabc6b58 <crosscall2+0x349a388>
 abc6b4c: f94008a3     	ldr	x3, [x5, #0x10]
 abc6b50: 97297f84     	bl	0x7626960 <_cgo_topofstack+0x90>
 abc6b54: a9000f20     	stp	x0, x3, [x25]
 abc6b58: f90008a0     	str	x0, [x5, #0x10]
 abc6b5c: aa0503e2     	mov	x2, x5
 abc6b60: f9000c41     	str	x1, [x2, #0x18]
 abc6b64: 8b010823     	add	x3, x1, x1, lsl #2
 abc6b68: d37cec63     	lsl	x3, x3, #4
 abc6b6c: d1014063     	sub	x3, x3, #0x50
 abc6b70: 8b030001     	add	x1, x0, x3
 abc6b74: b002bafb     	adrp	x27, 0x10323000
 abc6b78: b947d363     	ldr	w3, [x27, #0x7d0]
 abc6b7c: 34000123     	cbz	w3, 0xabc6ba0 <crosscall2+0x349a3d0>
 abc6b80: f90063e1     	str	x1, [sp, #0xc0]
 abc6b84: 900105a0     	adrp	x0, 0xcc7a000
 abc6b88: 912da000     	add	x0, x0, #0xb68
 abc6b8c: f0005082     	adrp	x2, 0xb5d9000
 abc6b90: 91070042     	add	x2, x2, #0x1c0
 abc6b94: 9727c783     	bl	0x75b89a0 <.text+0x269a0>
 abc6b98: f94063e1     	ldr	x1, [sp, #0xc0]
 abc6b9c: f94097e2     	ldr	x2, [sp, #0x128]
 abc6ba0: f0005083     	adrp	x3, 0xb5d9000
 abc6ba4: 91070063     	add	x3, x3, #0x1c0
 abc6ba8: ad404470     	ldp	q16, q17, [x3]
 abc6bac: ad004430     	stp	q16, q17, [x1]
 abc6bb0: ad414470     	ldp	q16, q17, [x3, #0x20]
 abc6bb4: ad014430     	stp	q16, q17, [x1, #0x20]
 abc6bb8: 3dc01070     	ldr	q16, [x3, #0x40]
 abc6bbc: 3d801030     	str	q16, [x1, #0x40]
 abc6bc0: f9400c41     	ldr	x1, [x2, #0x18]
 abc6bc4: d1000421     	sub	x1, x1, #0x1
 abc6bc8: f9001441     	str	x1, [x2, #0x28]
 abc6bcc: aa0203e0     	mov	x0, x2
 abc6bd0: 94000344     	bl	0xabc78e0 <crosscall2+0x349b110>
 abc6bd4: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 abc6bd8: 910483ff     	add	sp, sp, #0x120
 abc6bdc: d65f03c0     	ret
 abc6be0: 910005ad     	add	x13, x13, #0x1
 abc6be4: eb0c01bf     	cmp	x13, x12
 abc6be8: 5400024a     	b.ge	0xabc6c30 <crosscall2+0x349a460>
 abc6bec: 8b0d114f     	add	x15, x10, x13, lsl #4
 abc6bf0: a94041ef     	ldp	x15, x16, [x15]
 abc6bf4: f1002a1f     	cmp	x16, #0xa
 abc6bf8: 54000181     	b.ne	0xabc6c28 <crosscall2+0x349a458>
 abc6bfc: f94001f0     	ldr	x16, [x15]
 abc6c00: 798011ef     	ldrsh	x15, [x15, #0x8]
 abc6c04: d3403def     	ubfx	x15, x15, #0, #16
 abc6c08: d28dce51     	mov	x17, #0x6e72            // =28274
 abc6c0c: 6b1101ff     	cmp	w15, w17
 abc6c10: 9a9f17ef     	cset	x15, eq
 abc6c14: eb0e021f     	cmp	x16, x14
 abc6c18: 9a9f17f0     	cset	x16, eq
 abc6c1c: 8a0f020f     	and	x15, x16, x15
 abc6c20: 3607fe0f     	tbz	w15, #0x0, 0xabc6be0 <crosscall2+0x349a410>
 abc6c24: 14000004     	b	0xabc6c34 <crosscall2+0x349a464>
 abc6c28: d28dce51     	mov	x17, #0x6e72            // =28274
 abc6c2c: 17ffffed     	b	0xabc6be0 <crosscall2+0x349a410>
 abc6c30: 9280000d     	mov	x13, #-0x1              // =-1
 abc6c34: b6fff3cd     	tbz	x13, #0x3f, 0xabc6aac <crosscall2+0x349a2dc>
 abc6c38: f9003fe5     	str	x5, [sp, #0x78]
 abc6c3c: f9004fe8     	str	x8, [sp, #0x98]
 abc6c40: aa0903e0     	mov	x0, x9
 abc6c44: 97a85f0b     	bl	0x95de870 <crosscall2+0x1eb20a0>
 abc6c48: f9005fe0     	str	x0, [sp, #0xb8]
 abc6c4c: f90043e1     	str	x1, [sp, #0x80]
 abc6c50: d503201f     	nop
 abc6c54: b0fe3262     	adrp	x2, 0x7213000
 abc6c58: 912ce042     	add	x2, x2, #0xb38
 abc6c5c: b24003e3     	orr	x3, xzr, #0x1
 abc6c60: b0fe3264     	adrp	x4, 0x7213000
 abc6c64: 912d0084     	add	x4, x4, #0xb40
 abc6c68: aa0303e5     	mov	x5, x3
 abc6c6c: 92800006     	mov	x6, #-0x1               // =-1
 abc6c70: 972bff78     	bl	0x76c6a50 <_cgo_topofstack+0xa0180>
 abc6c74: f101403f     	cmp	x1, #0x50
 abc6c78: 5400010d     	b.le	0xabc6c98 <crosscall2+0x349a4c8>
 abc6c7c: aa0003e1     	mov	x1, x0
 abc6c80: d28009a2     	mov	x2, #0x4d               // =77
 abc6c84: f0fdd3a3     	adrp	x3, 0x663d000
 abc6c88: 9112d063     	add	x3, x3, #0x4b4
 abc6c8c: b24007e4     	orr	x4, xzr, #0x3
 abc6c90: aa1f03e0     	mov	x0, xzr
 abc6c94: 9728e617     	bl	0x76004f0 <.text+0x6e4f0>
 abc6c98: f90037e1     	str	x1, [sp, #0x68]
 abc6c9c: f90057e0     	str	x0, [sp, #0xa8]
 abc6ca0: f9404be0     	ldr	x0, [sp, #0x90]
 abc6ca4: a9458be1     	ldp	x1, x2, [sp, #0x58]
 abc6ca8: f9403fe3     	ldr	x3, [sp, #0x78]
 abc6cac: f94053e4     	ldr	x4, [sp, #0xa0]
 abc6cb0: 94000078     	bl	0xabc6e90 <crosscall2+0x349a6c0>
 abc6cb4: f9005be0     	str	x0, [sp, #0xb0]
 abc6cb8: f9003be1     	str	x1, [sp, #0x70]
 abc6cbc: f94037e5     	ldr	x5, [sp, #0x68]
 abc6cc0: f10000bf     	cmp	x5, #0x0
 abc6cc4: b2400fe6     	orr	x6, xzr, #0xf
 abc6cc8: 9a8500c5     	csel	x5, x6, x5, eq
 abc6ccc: f90037e5     	str	x5, [sp, #0x68]
 abc6cd0: 90fddba6     	adrp	x6, 0x673a000
 abc6cd4: 912aa8c6     	add	x6, x6, #0xaaa
 abc6cd8: f94057e7     	ldr	x7, [sp, #0xa8]
 abc6cdc: 9a8700c6     	csel	x6, x6, x7, eq
 abc6ce0: f90057e6     	str	x6, [sp, #0xa8]
 abc6ce4: f9404fe7     	ldr	x7, [sp, #0x98]
 abc6ce8: f94008e8     	ldr	x8, [x7, #0x10]
 abc6cec: b4000068     	cbz	x8, 0xabc6cf8 <crosscall2+0x349a528>
 abc6cf0: f9400902     	ldr	x2, [x8, #0x10]
 abc6cf4: 14000002     	b	0xabc6cfc <crosscall2+0x349a52c>
 abc6cf8: aa1f03e2     	mov	x2, xzr
 abc6cfc: f90047e2     	str	x2, [sp, #0x88]
 abc6d00: aa0203e0     	mov	x0, x2
 abc6d04: 9733eecb     	bl	0x78c2830 <crosscall2+0x196060>
 abc6d08: 37000080     	tbnz	w0, #0x0, 0xabc6d18 <crosscall2+0x349a548>
 abc6d0c: aa1f03e1     	mov	x1, xzr
 abc6d10: aa1f03e0     	mov	x0, xzr
 abc6d14: 14000004     	b	0xabc6d24 <crosscall2+0x349a554>
 abc6d18: f94047e0     	ldr	x0, [sp, #0x88]
 abc6d1c: 9733ee85     	bl	0x78c2730 <crosscall2+0x195f60>
 abc6d20: 97fc699c     	bl	0xaae1390 <crosscall2+0x33b4bc0>
 abc6d24: 3944c3e2     	ldrb	w2, [sp, #0x130]
 abc6d28: 36000062     	tbz	w2, #0x0, 0xabc6d34 <crosscall2+0x349a564>
 abc6d2c: f9403fe5     	ldr	x5, [sp, #0x78]
 abc6d30: 14000009     	b	0xabc6d54 <crosscall2+0x349a584>
 abc6d34: f9403fe5     	ldr	x5, [sp, #0x78]
 abc6d38: f10000bf     	cmp	x5, #0x0
 abc6d3c: 540000cd     	b.le	0xabc6d54 <crosscall2+0x349a584>
 abc6d40: f9404fe6     	ldr	x6, [sp, #0x98]
 abc6d44: b9800cc6     	ldrsw	x6, [x6, #0xc]
 abc6d48: 710014df     	cmp	w6, #0x5
 abc6d4c: 9a9f17e6     	cset	x6, eq
 abc6d50: 14000002     	b	0xabc6d58 <crosscall2+0x349a588>
 abc6d54: aa1f03e6     	mov	x6, xzr
 abc6d58: 910323e7     	add	x7, sp, #0xc8
 abc6d5c: a9007cff     	stp	xzr, xzr, [x7]
 abc6d60: a9017cff     	stp	xzr, xzr, [x7, #0x10]
 abc6d64: a9027cff     	stp	xzr, xzr, [x7, #0x20]
 abc6d68: a9037cff     	stp	xzr, xzr, [x7, #0x30]
 abc6d6c: a9047cff     	stp	xzr, xzr, [x7, #0x40]
 abc6d70: f94057e8     	ldr	x8, [sp, #0xa8]
 abc6d74: a90ca3e5     	stp	x5, x8, [sp, #0xc8]
 abc6d78: f94037e8     	ldr	x8, [sp, #0x68]
 abc6d7c: f9405fe9     	ldr	x9, [sp, #0xb8]
 abc6d80: a90da7e8     	stp	x8, x9, [sp, #0xd8]
 abc6d84: f94043e8     	ldr	x8, [sp, #0x80]
 abc6d88: f9405be9     	ldr	x9, [sp, #0xb0]
 abc6d8c: a90ea7e8     	stp	x8, x9, [sp, #0xe8]
 abc6d90: f9403be8     	ldr	x8, [sp, #0x70]
 abc6d94: a90f83e8     	stp	x8, x0, [sp, #0xf8]
 abc6d98: f90087e1     	str	x1, [sp, #0x108]
 abc6d9c: 390443e6     	strb	w6, [sp, #0x110]
 abc6da0: f94097e0     	ldr	x0, [sp, #0x128]
 abc6da4: a9412006     	ldp	x6, x8, [x0, #0x10]
 abc6da8: f9401009     	ldr	x9, [x0, #0x20]
 abc6dac: 91000501     	add	x1, x8, #0x1
 abc6db0: eb01013f     	cmp	x9, x1
 abc6db4: 54000282     	b.hs	0xabc6e04 <crosscall2+0x349a634>
 abc6db8: aa0603e0     	mov	x0, x6
 abc6dbc: aa0903e2     	mov	x2, x9
 abc6dc0: b24003e3     	orr	x3, xzr, #0x1
 abc6dc4: 900105a4     	adrp	x4, 0xcc7a000
 abc6dc8: 912da084     	add	x4, x4, #0xb68
 abc6dcc: 972969b9     	bl	0x76214b0 <.text+0x8f4b0>
 abc6dd0: f94097e5     	ldr	x5, [sp, #0x128]
 abc6dd4: f90010a2     	str	x2, [x5, #0x20]
 abc6dd8: b002bafb     	adrp	x27, 0x10323000
 abc6ddc: b947d366     	ldr	w6, [x27, #0x7d0]
 abc6de0: 34000086     	cbz	w6, 0xabc6df0 <crosscall2+0x349a620>
 abc6de4: f94008a6     	ldr	x6, [x5, #0x10]
 abc6de8: 97297ede     	bl	0x7626960 <_cgo_topofstack+0x90>
 abc6dec: a9001b20     	stp	x0, x6, [x25]
 abc6df0: f90008a0     	str	x0, [x5, #0x10]
 abc6df4: f9403fe5     	ldr	x5, [sp, #0x78]
 abc6df8: 910323e7     	add	x7, sp, #0xc8
 abc6dfc: aa0003e6     	mov	x6, x0
 abc6e00: f94097e0     	ldr	x0, [sp, #0x128]
 abc6e04: f9000c01     	str	x1, [x0, #0x18]
 abc6e08: 8b010828     	add	x8, x1, x1, lsl #2
 abc6e0c: d37ced08     	lsl	x8, x8, #4
 abc6e10: d1014108     	sub	x8, x8, #0x50
 abc6e14: 8b0800c1     	add	x1, x6, x8
 abc6e18: b002bafb     	adrp	x27, 0x10323000
 abc6e1c: b947d366     	ldr	w6, [x27, #0x7d0]
 abc6e20: 34000126     	cbz	w6, 0xabc6e44 <crosscall2+0x349a674>
 abc6e24: f90063e1     	str	x1, [sp, #0xc0]
 abc6e28: 900105a0     	adrp	x0, 0xcc7a000
 abc6e2c: 912da000     	add	x0, x0, #0xb68
 abc6e30: aa0703e2     	mov	x2, x7
 abc6e34: 9727c6db     	bl	0x75b89a0 <.text+0x269a0>
 abc6e38: f94063e1     	ldr	x1, [sp, #0xc0]
 abc6e3c: f9403fe5     	ldr	x5, [sp, #0x78]
 abc6e40: 910323e7     	add	x7, sp, #0xc8
 abc6e44: ad4044f0     	ldp	q16, q17, [x7]
 abc6e48: ad004430     	stp	q16, q17, [x1]
 abc6e4c: ad4144f0     	ldp	q16, q17, [x7, #0x20]
 abc6e50: ad014430     	stp	q16, q17, [x1, #0x20]
 abc6e54: 3dc010f0     	ldr	q16, [x7, #0x40]
 abc6e58: 3d801030     	str	q16, [x1, #0x40]
 abc6e5c: f94097e2     	ldr	x2, [sp, #0x128]
 abc6e60: f9402fe6     	ldr	x6, [sp, #0x58]
 abc6e64: f9404be7     	ldr	x7, [sp, #0x90]
 abc6e68: f0011f6b     	adrp	x11, 0xcfb5000
 abc6e6c: 912b416b     	add	x11, x11, #0xad0
 abc6e70: 17ffff0f     	b	0xabc6aac <crosscall2+0x349a2dc>
 abc6e74: f90007e0     	str	x0, [sp, #0x8]
 abc6e78: 390043e1     	strb	w1, [sp, #0x10]
 abc6e7c: aa1e03e3     	mov	x3, x30
 abc6e80: 972976e0     	bl	0x7624a00 <.text+0x92a00>
 abc6e84: f94007e0     	ldr	x0, [sp, #0x8]
 abc6e88: 394043e1     	ldrb	w1, [sp, #0x10]
 abc6e8c: 17fffedd     	b	0xabc6a00 <crosscall2+0x349a230>
