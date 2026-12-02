
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 abc79b0: f9400b90     	ldr	x16, [x28, #0x10]
 abc79b4: d10303f1     	sub	x17, sp, #0xc0
 abc79b8: eb10023f     	cmp	x17, x16
 abc79bc: 54002929     	b.ls	0xabc7ee0 <crosscall2+0x349b710>
 abc79c0: d10503f4     	sub	x20, sp, #0x140
 abc79c4: a93ffa9d     	stp	x29, x30, [x20, #-0x8]
 abc79c8: 9100029f     	mov	sp, x20
 abc79cc: d10023fd     	sub	x29, sp, #0x8
 abc79d0: a91a33eb     	stp	x11, x12, [sp, #0x1a0]
 abc79d4: a91487e0     	stp	x0, x1, [sp, #0x148]
 abc79d8: a9158fe2     	stp	x2, x3, [sp, #0x158]
 abc79dc: a91697e4     	stp	x4, x5, [sp, #0x168]
 abc79e0: a9179fe6     	stp	x6, x7, [sp, #0x178]
 abc79e4: a918a7e8     	stp	x8, x9, [sp, #0x188]
 abc79e8: 390663ea     	strb	w10, [sp, #0x198]
 abc79ec: 9101c3e1     	add	x1, sp, #0x70
 abc79f0: a9007c3f     	stp	xzr, xzr, [x1]
 abc79f4: a9017c3f     	stp	xzr, xzr, [x1, #0x10]
 abc79f8: a9027c3f     	stp	xzr, xzr, [x1, #0x20]
 abc79fc: a9037c3f     	stp	xzr, xzr, [x1, #0x30]
 abc7a00: a9047c3f     	stp	xzr, xzr, [x1, #0x40]
 abc7a04: f900283f     	str	xzr, [x1, #0x50]
 abc7a08: f0011660     	adrp	x0, 0xce96000
 abc7a0c: 91052000     	add	x0, x0, #0x148
 abc7a10: 9727b49c     	bl	0x75b4c80 <.text+0x22c80>
 abc7a14: f9009be0     	str	x0, [sp, #0x130]
 abc7a18: f940abe1     	ldr	x1, [sp, #0x150]
 abc7a1c: 9002bafb     	adrp	x27, 0x10323000
 abc7a20: b947d362     	ldr	w2, [x27, #0x7d0]
 abc7a24: 34000102     	cbz	w2, 0xabc7a44 <crosscall2+0x349b274>
 abc7a28: f90097e1     	str	x1, [sp, #0x128]
 abc7a2c: aa0003e1     	mov	x1, x0
 abc7a30: 910523e2     	add	x2, sp, #0x148
 abc7a34: f0011660     	adrp	x0, 0xce96000
 abc7a38: 91052000     	add	x0, x0, #0x148
 abc7a3c: 9727c3d9     	bl	0x75b89a0 <.text+0x269a0>
 abc7a40: a95283e1     	ldp	x1, x0, [sp, #0x128]
 abc7a44: 910523e4     	add	x4, sp, #0x148
 abc7a48: ad404490     	ldp	q16, q17, [x4]
 abc7a4c: ad004410     	stp	q16, q17, [x0]
 abc7a50: ad414490     	ldp	q16, q17, [x4, #0x20]
 abc7a54: ad014410     	stp	q16, q17, [x0, #0x20]
 abc7a58: 3dc01090     	ldr	q16, [x4, #0x40]
 abc7a5c: 3d801010     	str	q16, [x0, #0x40]
 abc7a60: f9402899     	ldr	x25, [x4, #0x50]
 abc7a64: f9002819     	str	x25, [x0, #0x50]
 abc7a68: b4000061     	cbz	x1, 0xabc7a74 <crosscall2+0x349b2a4>
 abc7a6c: f9402824     	ldr	x4, [x1, #0x50]
 abc7a70: 14000002     	b	0xabc7a78 <crosscall2+0x349b2a8>
 abc7a74: aa1f03e4     	mov	x4, xzr
 abc7a78: aa0403e0     	mov	x0, x4
 abc7a7c: aa1f03e1     	mov	x1, xzr
 abc7a80: a95a0fe2     	ldp	x2, x3, [sp, #0x1a0]
 abc7a84: 97eec2bb     	bl	0xa778570 <crosscall2+0x304bda0>
 abc7a88: f9409be4     	ldr	x4, [sp, #0x130]
 abc7a8c: a9410c82     	ldp	x2, x3, [x4, #0x10]
 abc7a90: f1001c3f     	cmp	x1, #0x7
 abc7a94: 54000c8c     	b.gt	0xabc7c24 <crosscall2+0x349b454>
 abc7a98: f100143f     	cmp	x1, #0x5
 abc7a9c: 540005a1     	b.ne	0xabc7b50 <crosscall2+0x349b380>
 abc7aa0: b940000c     	ldr	w12, [x0]
 abc7aa4: d28ca96d     	mov	x13, #0x654b            // =25931
 abc7aa8: f2aaaf2d     	movk	x13, #0x5579, lsl #16
 abc7aac: 6b0d019f     	cmp	w12, w13
 abc7ab0: 54001ec1     	b.ne	0xabc7e88 <crosscall2+0x349b6b8>
 abc7ab4: 3940100c     	ldrb	w12, [x0, #0x4]
 abc7ab8: 7101c19f     	cmp	w12, #0x70
 abc7abc: 54001e61     	b.ne	0xabc7e88 <crosscall2+0x349b6b8>
 abc7ac0: a9400480     	ldp	x0, x1, [x4]
 abc7ac4: a942148b     	ldp	x11, x5, [x4, #0x20]
 abc7ac8: a9431c86     	ldp	x6, x7, [x4, #0x30]
 abc7acc: a9442488     	ldp	x8, x9, [x4, #0x40]
 abc7ad0: 3941408a     	ldrb	w10, [x4, #0x50]
 abc7ad4: aa0b03e4     	mov	x4, x11
 abc7ad8: 97ffff32     	bl	0xabc77a0 <crosscall2+0x349afd0>
 abc7adc: f9409beb     	ldr	x11, [sp, #0x130]
 abc7ae0: f940156c     	ldr	x12, [x11, #0x28]
 abc7ae4: f100019f     	cmp	x12, #0x0
 abc7ae8: 5400006d     	b.le	0xabc7af4 <crosscall2+0x349b324>
 abc7aec: d100058c     	sub	x12, x12, #0x1
 abc7af0: f900156c     	str	x12, [x11, #0x28]
 abc7af4: f9401d6c     	ldr	x12, [x11, #0x38]
 abc7af8: d503201f     	nop
 abc7afc: f100019f     	cmp	x12, #0x0
 abc7b00: 5400004d     	b.le	0xabc7b08 <crosscall2+0x349b338>
 abc7b04: 9acc0c00     	sdiv	x0, x0, x12
 abc7b08: a942b56c     	ldp	x12, x13, [x11, #0x28]
 abc7b0c: f100001f     	cmp	x0, #0x0
 abc7b10: b24003ee     	orr	x14, xzr, #0x1
 abc7b14: 9a80d1ce     	csel	x14, x14, x0, le
 abc7b18: eb0c01bf     	cmp	x13, x12
 abc7b1c: 5400006d     	b.le	0xabc7b28 <crosscall2+0x349b358>
 abc7b20: f900196c     	str	x12, [x11, #0x30]
 abc7b24: 14000007     	b	0xabc7b40 <crosscall2+0x349b370>
 abc7b28: 8b0d01cd     	add	x13, x14, x13
 abc7b2c: eb0d019f     	cmp	x12, x13
 abc7b30: 5400008b     	b.lt	0xabc7b40 <crosscall2+0x349b370>
 abc7b34: cb0e018c     	sub	x12, x12, x14
 abc7b38: 9100058c     	add	x12, x12, #0x1
 abc7b3c: f900196c     	str	x12, [x11, #0x30]
 abc7b40: f940196c     	ldr	x12, [x11, #0x30]
 abc7b44: b6f81a4c     	tbz	x12, #0x3f, 0xabc7e8c <crosscall2+0x349b6bc>
 abc7b48: f900197f     	str	xzr, [x11, #0x30]
 abc7b4c: 140000d0     	b	0xabc7e8c <crosscall2+0x349b6bc>
 abc7b50: f1001c3f     	cmp	x1, #0x7
 abc7b54: 540019a1     	b.ne	0xabc7e88 <crosscall2+0x349b6b8>
 abc7b58: b940000c     	ldr	w12, [x0]
 abc7b5c: d28ca96d     	mov	x13, #0x654b            // =25931
 abc7b60: f2a88f2d     	movk	x13, #0x4479, lsl #16
 abc7b64: 6b0d019f     	cmp	w12, w13
 abc7b68: 54001901     	b.ne	0xabc7e88 <crosscall2+0x349b6b8>
 abc7b6c: 7940080c     	ldrh	w12, [x0, #0x4]
 abc7b70: d28eeded     	mov	x13, #0x776f            // =30575
 abc7b74: 6b0d019f     	cmp	w12, w13
 abc7b78: 54001881     	b.ne	0xabc7e88 <crosscall2+0x349b6b8>
 abc7b7c: 3940180c     	ldrb	w12, [x0, #0x6]
 abc7b80: 7101b99f     	cmp	w12, #0x6e
 abc7b84: 54001821     	b.ne	0xabc7e88 <crosscall2+0x349b6b8>
 abc7b88: f90037e3     	str	x3, [sp, #0x68]
 abc7b8c: a9400480     	ldp	x0, x1, [x4]
 abc7b90: a942148b     	ldp	x11, x5, [x4, #0x20]
 abc7b94: a9431c86     	ldp	x6, x7, [x4, #0x30]
 abc7b98: a9442488     	ldp	x8, x9, [x4, #0x40]
 abc7b9c: 3941408a     	ldrb	w10, [x4, #0x50]
 abc7ba0: aa0b03e4     	mov	x4, x11
 abc7ba4: 97fffeff     	bl	0xabc77a0 <crosscall2+0x349afd0>
 abc7ba8: f9409beb     	ldr	x11, [sp, #0x130]
 abc7bac: f940156c     	ldr	x12, [x11, #0x28]
 abc7bb0: f94037ed     	ldr	x13, [sp, #0x68]
 abc7bb4: d10005ad     	sub	x13, x13, #0x1
 abc7bb8: eb0d019f     	cmp	x12, x13
 abc7bbc: 5400006a     	b.ge	0xabc7bc8 <crosscall2+0x349b3f8>
 abc7bc0: 9100058c     	add	x12, x12, #0x1
 abc7bc4: f900156c     	str	x12, [x11, #0x28]
 abc7bc8: f9401d6c     	ldr	x12, [x11, #0x38]
 abc7bcc: d503201f     	nop
 abc7bd0: f100019f     	cmp	x12, #0x0
 abc7bd4: 5400004d     	b.le	0xabc7bdc <crosscall2+0x349b40c>
 abc7bd8: 9acc0c00     	sdiv	x0, x0, x12
 abc7bdc: a942b56c     	ldp	x12, x13, [x11, #0x28]
 abc7be0: f100001f     	cmp	x0, #0x0
 abc7be4: b24003ee     	orr	x14, xzr, #0x1
 abc7be8: 9a80d1ce     	csel	x14, x14, x0, le
 abc7bec: eb0c01bf     	cmp	x13, x12
 abc7bf0: 5400006d     	b.le	0xabc7bfc <crosscall2+0x349b42c>
 abc7bf4: f900196c     	str	x12, [x11, #0x30]
 abc7bf8: 14000007     	b	0xabc7c14 <crosscall2+0x349b444>
 abc7bfc: 8b0d01cd     	add	x13, x14, x13
 abc7c00: eb0d019f     	cmp	x12, x13
 abc7c04: 5400008b     	b.lt	0xabc7c14 <crosscall2+0x349b444>
 abc7c08: cb0e018c     	sub	x12, x12, x14
 abc7c0c: 9100058c     	add	x12, x12, #0x1
 abc7c10: f900196c     	str	x12, [x11, #0x30]
 abc7c14: f940196c     	ldr	x12, [x11, #0x30]
 abc7c18: b6f813ac     	tbz	x12, #0x3f, 0xabc7e8c <crosscall2+0x349b6bc>
 abc7c1c: f900197f     	str	xzr, [x11, #0x30]
 abc7c20: 1400009b     	b	0xabc7e8c <crosscall2+0x349b6bc>
 abc7c24: f100203f     	cmp	x1, #0x8
 abc7c28: 54000ee1     	b.ne	0xabc7e04 <crosscall2+0x349b634>
 abc7c2c: f940000c     	ldr	x12, [x0]
 abc7c30: d28ca96d     	mov	x13, #0x654b            // =25931
 abc7c34: f2a8af2d     	movk	x13, #0x4579, lsl #16
 abc7c38: f2ce8dcd     	movk	x13, #0x746e, lsl #32
 abc7c3c: f2ee4cad     	movk	x13, #0x7265, lsl #48
 abc7c40: eb0d019f     	cmp	x12, x13
 abc7c44: 54001221     	b.ne	0xabc7e88 <crosscall2+0x349b6b8>
 abc7c48: b4000da3     	cbz	x3, 0xabc7dfc <crosscall2+0x349b62c>
 abc7c4c: f940148c     	ldr	x12, [x4, #0x28]
 abc7c50: eb03019f     	cmp	x12, x3
 abc7c54: 54000d4a     	b.ge	0xabc7dfc <crosscall2+0x349b62c>
 abc7c58: 54001402     	b.hs	0xabc7ed8 <crosscall2+0x349b708>
 abc7c5c: 8b0c098c     	add	x12, x12, x12, lsl #2
 abc7c60: 8b0c104c     	add	x12, x2, x12, lsl #4
 abc7c64: f940018d     	ldr	x13, [x12]
 abc7c68: 3941218e     	ldrb	w14, [x12, #0x48]
 abc7c6c: 910323ef     	add	x15, sp, #0xc8
 abc7c70: ad404590     	ldp	q16, q17, [x12]
 abc7c74: ad0045f0     	stp	q16, q17, [x15]
 abc7c78: ad414590     	ldp	q16, q17, [x12, #0x20]
 abc7c7c: ad0145f0     	stp	q16, q17, [x15, #0x20]
 abc7c80: 3dc01190     	ldr	q16, [x12, #0x40]
 abc7c84: 3d8011f0     	str	q16, [x15, #0x40]
 abc7c88: 3700092e     	tbnz	w14, #0x0, 0xabc7dac <crosscall2+0x349b5dc>
 abc7c8c: b10005bf     	cmn	x13, #0x1
 abc7c90: 54000640     	b.eq	0xabc7d58 <crosscall2+0x349b588>
 abc7c94: 9101c3e1     	add	x1, sp, #0x70
 abc7c98: ad404490     	ldp	q16, q17, [x4]
 abc7c9c: ad004430     	stp	q16, q17, [x1]
 abc7ca0: ad414490     	ldp	q16, q17, [x4, #0x20]
 abc7ca4: ad014430     	stp	q16, q17, [x1, #0x20]
 abc7ca8: 3dc01090     	ldr	q16, [x4, #0x40]
 abc7cac: 3d801030     	str	q16, [x1, #0x40]
 abc7cb0: f9402899     	ldr	x25, [x4, #0x50]
 abc7cb4: f9002839     	str	x25, [x1, #0x50]
 abc7cb8: 9000e580     	adrp	x0, 0xc877000
 abc7cbc: 91358000     	add	x0, x0, #0xd60
 abc7cc0: 9727b3f0     	bl	0x75b4c80 <.text+0x22c80>
 abc7cc4: d503201f     	nop
 abc7cc8: 10321541     	adr	x1, 0xac2bf70 <crosscall2+0x34ff7a0>
 abc7ccc: f9000001     	str	x1, [x0]
 abc7cd0: 91002001     	add	x1, x0, #0x8
 abc7cd4: 9002bafb     	adrp	x27, 0x10323000
 abc7cd8: b947d362     	ldr	w2, [x27, #0x7d0]
 abc7cdc: 34000162     	cbz	w2, 0xabc7d08 <crosscall2+0x349b538>
 abc7ce0: a91183e1     	stp	x1, x0, [sp, #0x118]
 abc7ce4: f9402c03     	ldr	x3, [x0, #0x58]
 abc7ce8: 97297b1e     	bl	0x7626960 <_cgo_topofstack+0x90>
 abc7cec: f9409be4     	ldr	x4, [sp, #0x130]
 abc7cf0: a9000f24     	stp	x4, x3, [x25]
 abc7cf4: f0010580     	adrp	x0, 0xcc7a000
 abc7cf8: 912da000     	add	x0, x0, #0xb68
 abc7cfc: 910323e2     	add	x2, sp, #0xc8
 abc7d00: 9727c328     	bl	0x75b89a0 <.text+0x269a0>
 abc7d04: a95183e1     	ldp	x1, x0, [sp, #0x118]
 abc7d08: 910323ec     	add	x12, sp, #0xc8
 abc7d0c: ad404590     	ldp	q16, q17, [x12]
 abc7d10: ad004430     	stp	q16, q17, [x1]
 abc7d14: ad414590     	ldp	q16, q17, [x12, #0x20]
 abc7d18: ad014430     	stp	q16, q17, [x1, #0x20]
 abc7d1c: 3dc01190     	ldr	q16, [x12, #0x40]
 abc7d20: 3d801030     	str	q16, [x1, #0x40]
 abc7d24: f9409bec     	ldr	x12, [sp, #0x130]
 abc7d28: f9002c0c     	str	x12, [x0, #0x58]
 abc7d2c: a94707ec     	ldp	x12, x1, [sp, #0x70]
 abc7d30: a9480fe2     	ldp	x2, x3, [sp, #0x80]
 abc7d34: a94917e4     	ldp	x4, x5, [sp, #0x90]
 abc7d38: a94a1fe6     	ldp	x6, x7, [sp, #0xa0]
 abc7d3c: a94b27e8     	ldp	x8, x9, [sp, #0xb0]
 abc7d40: 394303ea     	ldrb	w10, [sp, #0xc0]
 abc7d44: aa0003eb     	mov	x11, x0
 abc7d48: aa0c03e0     	mov	x0, x12
 abc7d4c: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 abc7d50: 910503ff     	add	sp, sp, #0x140
 abc7d54: d65f03c0     	ret
 abc7d58: a9400480     	ldp	x0, x1, [x4]
 abc7d5c: a9410c82     	ldp	x2, x3, [x4, #0x10]
 abc7d60: a942148c     	ldp	x12, x5, [x4, #0x20]
 abc7d64: a9431c86     	ldp	x6, x7, [x4, #0x30]
 abc7d68: a9442488     	ldp	x8, x9, [x4, #0x40]
 abc7d6c: 3941408a     	ldrb	w10, [x4, #0x50]
 abc7d70: 9101c3ed     	add	x13, sp, #0x70
 abc7d74: ad404490     	ldp	q16, q17, [x4]
 abc7d78: ad0045b0     	stp	q16, q17, [x13]
 abc7d7c: ad414490     	ldp	q16, q17, [x4, #0x20]
 abc7d80: ad0145b0     	stp	q16, q17, [x13, #0x20]
 abc7d84: 3dc01090     	ldr	q16, [x4, #0x40]
 abc7d88: 3d8011b0     	str	q16, [x13, #0x40]
 abc7d8c: f9402899     	ldr	x25, [x4, #0x50]
 abc7d90: f90029b9     	str	x25, [x13, #0x50]
 abc7d94: aa0c03e4     	mov	x4, x12
 abc7d98: f001240b     	adrp	x11, 0xd04a000
 abc7d9c: 913d016b     	add	x11, x11, #0xf40
 abc7da0: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 abc7da4: 910503ff     	add	sp, sp, #0x140
 abc7da8: d65f03c0     	ret
 abc7dac: a9400480     	ldp	x0, x1, [x4]
 abc7db0: a9410c82     	ldp	x2, x3, [x4, #0x10]
 abc7db4: a942148c     	ldp	x12, x5, [x4, #0x20]
 abc7db8: a9431c86     	ldp	x6, x7, [x4, #0x30]
 abc7dbc: a9442488     	ldp	x8, x9, [x4, #0x40]
 abc7dc0: 3941408a     	ldrb	w10, [x4, #0x50]
 abc7dc4: 9101c3ed     	add	x13, sp, #0x70
 abc7dc8: ad404490     	ldp	q16, q17, [x4]
 abc7dcc: ad0045b0     	stp	q16, q17, [x13]
 abc7dd0: ad414490     	ldp	q16, q17, [x4, #0x20]
 abc7dd4: ad0145b0     	stp	q16, q17, [x13, #0x20]
 abc7dd8: 3dc01090     	ldr	q16, [x4, #0x40]
 abc7ddc: 3d8011b0     	str	q16, [x13, #0x40]
 abc7de0: f9402899     	ldr	x25, [x4, #0x50]
 abc7de4: f90029b9     	str	x25, [x13, #0x50]
 abc7de8: aa0c03e4     	mov	x4, x12
 abc7dec: aa1f03eb     	mov	x11, xzr
 abc7df0: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 abc7df4: 910503ff     	add	sp, sp, #0x140
 abc7df8: d65f03c0     	ret
 abc7dfc: aa0403eb     	mov	x11, x4
 abc7e00: 14000023     	b	0xabc7e8c <crosscall2+0x349b6bc>
 abc7e04: f100243f     	cmp	x1, #0x9
 abc7e08: 54000401     	b.ne	0xabc7e88 <crosscall2+0x349b6b8>
 abc7e0c: f940000c     	ldr	x12, [x0]
 abc7e10: d28ca96d     	mov	x13, #0x654b            // =25931
 abc7e14: f2a8af2d     	movk	x13, #0x4579, lsl #16
 abc7e18: f2cc6e6d     	movk	x13, #0x6373, lsl #32
 abc7e1c: f2ee0c2d     	movk	x13, #0x7061, lsl #48
 abc7e20: eb0d019f     	cmp	x12, x13
 abc7e24: 54000321     	b.ne	0xabc7e88 <crosscall2+0x349b6b8>
 abc7e28: 3940200c     	ldrb	w12, [x0, #0x8]
 abc7e2c: 7101959f     	cmp	w12, #0x65
 abc7e30: 540002c1     	b.ne	0xabc7e88 <crosscall2+0x349b6b8>
 abc7e34: a9400480     	ldp	x0, x1, [x4]
 abc7e38: a9410c82     	ldp	x2, x3, [x4, #0x10]
 abc7e3c: a942148c     	ldp	x12, x5, [x4, #0x20]
 abc7e40: a9431c86     	ldp	x6, x7, [x4, #0x30]
 abc7e44: a9442488     	ldp	x8, x9, [x4, #0x40]
 abc7e48: 3941408a     	ldrb	w10, [x4, #0x50]
 abc7e4c: 9101c3ed     	add	x13, sp, #0x70
 abc7e50: ad404490     	ldp	q16, q17, [x4]
 abc7e54: ad0045b0     	stp	q16, q17, [x13]
 abc7e58: ad414490     	ldp	q16, q17, [x4, #0x20]
 abc7e5c: ad0145b0     	stp	q16, q17, [x13, #0x20]
 abc7e60: 3dc01090     	ldr	q16, [x4, #0x40]
 abc7e64: 3d8011b0     	str	q16, [x13, #0x40]
 abc7e68: f9402899     	ldr	x25, [x4, #0x50]
 abc7e6c: f90029b9     	str	x25, [x13, #0x50]
 abc7e70: aa0c03e4     	mov	x4, x12
 abc7e74: f001240b     	adrp	x11, 0xd04a000
 abc7e78: 913ce16b     	add	x11, x11, #0xf38
 abc7e7c: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 abc7e80: 910503ff     	add	sp, sp, #0x140
 abc7e84: d65f03c0     	ret
 abc7e88: aa0403eb     	mov	x11, x4
 abc7e8c: a9400560     	ldp	x0, x1, [x11]
 abc7e90: a9410d62     	ldp	x2, x3, [x11, #0x10]
 abc7e94: a9421564     	ldp	x4, x5, [x11, #0x20]
 abc7e98: a9431d66     	ldp	x6, x7, [x11, #0x30]
 abc7e9c: a9442568     	ldp	x8, x9, [x11, #0x40]
 abc7ea0: 3941416a     	ldrb	w10, [x11, #0x50]
 abc7ea4: 9101c3ec     	add	x12, sp, #0x70
 abc7ea8: ad404570     	ldp	q16, q17, [x11]
 abc7eac: ad004590     	stp	q16, q17, [x12]
 abc7eb0: ad414570     	ldp	q16, q17, [x11, #0x20]
 abc7eb4: ad014590     	stp	q16, q17, [x12, #0x20]
 abc7eb8: 3dc01170     	ldr	q16, [x11, #0x40]
 abc7ebc: 3d801190     	str	q16, [x12, #0x40]
 abc7ec0: f9402979     	ldr	x25, [x11, #0x50]
 abc7ec4: f9002999     	str	x25, [x12, #0x50]
 abc7ec8: aa1f03eb     	mov	x11, xzr
 abc7ecc: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 abc7ed0: 910503ff     	add	sp, sp, #0x140
 abc7ed4: d65f03c0     	ret
 abc7ed8: 97297b56     	bl	0x7626c30 <_cgo_topofstack+0x360>
 abc7edc: d503201f     	nop
 abc7ee0: a90087e0     	stp	x0, x1, [sp, #0x8]
 abc7ee4: a9018fe2     	stp	x2, x3, [sp, #0x18]
 abc7ee8: a90297e4     	stp	x4, x5, [sp, #0x28]
 abc7eec: a9039fe6     	stp	x6, x7, [sp, #0x38]
 abc7ef0: a904a7e8     	stp	x8, x9, [sp, #0x48]
 abc7ef4: 390163ea     	strb	w10, [sp, #0x58]
 abc7ef8: a90633eb     	stp	x11, x12, [sp, #0x60]
 abc7efc: aa1e03e3     	mov	x3, x30
 abc7f00: 972972c0     	bl	0x7624a00 <.text+0x92a00>
 abc7f04: a94087e0     	ldp	x0, x1, [sp, #0x8]
 abc7f08: a9418fe2     	ldp	x2, x3, [sp, #0x18]
 abc7f0c: a94297e4     	ldp	x4, x5, [sp, #0x28]
 abc7f10: a9439fe6     	ldp	x6, x7, [sp, #0x38]
 abc7f14: a944a7e8     	ldp	x8, x9, [sp, #0x48]
 abc7f18: 394163ea     	ldrb	w10, [sp, #0x58]
 abc7f1c: a94633eb     	ldp	x11, x12, [sp, #0x60]
 abc7f20: 17fffea4     	b	0xabc79b0 <crosscall2+0x349b1e0>
		...
