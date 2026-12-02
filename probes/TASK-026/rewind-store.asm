
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 a8f3b60: f9400b90     	ldr	x16, [x28, #0x10]
 a8f3b64: d10103f1     	sub	x17, sp, #0x40
 a8f3b68: eb10023f     	cmp	x17, x16
 a8f3b6c: 540016e9     	b.ls	0xa8f3e48 <crosscall2+0x31c7678>
 a8f3b70: f8140ffe     	str	x30, [sp, #-0xc0]!
 a8f3b74: f81f83fd     	stur	x29, [sp, #-0x8]
 a8f3b78: d10023fd     	sub	x29, sp, #0x8
 a8f3b7c: f9005bff     	str	xzr, [sp, #0xb0]
 a8f3b80: 39017fff     	strb	wzr, [sp, #0x5f]
 a8f3b84: a9077fff     	stp	xzr, xzr, [sp, #0x70]
 a8f3b88: 3980001b     	ldrsb	x27, [x0]
 a8f3b8c: 910c2003     	add	x3, x0, #0x308
 a8f3b90: b002d17b     	adrp	x27, 0x10320000
 a8f3b94: 39516364     	ldrb	w4, [x27, #0x458]
 a8f3b98: 360000e4     	tbz	w4, #0x0, 0xa8f3bb4 <crosscall2+0x31c73e4>
 a8f3b9c: b24003e4     	orr	x4, xzr, #0x1
 a8f3ba0: 2a1f03fb     	mov	w27, wzr
 a8f3ba4: 88fbfc64     	casal	w27, w4, [x3]
 a8f3ba8: 6b1f037f     	cmp	w27, wzr
 a8f3bac: 9a9f17e5     	cset	x5, eq
 a8f3bb0: 14000008     	b	0xa8f3bd0 <crosscall2+0x31c7400>
 a8f3bb4: b24003e4     	orr	x4, xzr, #0x1
 a8f3bb8: 885ffc7b     	ldaxr	w27, [x3]
 a8f3bbc: 6b1f037f     	cmp	w27, wzr
 a8f3bc0: 54000061     	b.ne	0xa8f3bcc <crosscall2+0x31c73fc>
 a8f3bc4: 881bfc64     	stlxr	w27, w4, [x3]
 a8f3bc8: b5ffff9b     	cbnz	x27, 0xa8f3bb8 <crosscall2+0x31c73e8>
 a8f3bcc: 9a9f17e5     	cset	x5, eq
 a8f3bd0: a90c87e0     	stp	x0, x1, [sp, #0xc8]
 a8f3bd4: 390363e2     	strb	w2, [sp, #0xd8]
 a8f3bd8: 37000085     	tbnz	w5, #0x0, 0xa8f3be8 <crosscall2+0x31c7418>
 a8f3bdc: 910c2000     	add	x0, x0, #0x308
 a8f3be0: 9734ec84     	bl	0x762edf0 <_cgo_topofstack+0x8520>
 a8f3be4: f94067e0     	ldr	x0, [sp, #0xc8]
 a8f3be8: 910c2001     	add	x1, x0, #0x308
 a8f3bec: d503201f     	nop
 a8f3bf0: 1035b802     	adr	x2, 0xa95f2f0 <crosscall2+0x3232b20>
 a8f3bf4: a90a07e2     	stp	x2, x1, [sp, #0xa0]
 a8f3bf8: 910283e1     	add	x1, sp, #0xa0
 a8f3bfc: f9005be1     	str	x1, [sp, #0xb0]
 a8f3c00: b24003e1     	orr	x1, xzr, #0x1
 a8f3c04: 39017fe1     	strb	w1, [sp, #0x5f]
 a8f3c08: 97fff74a     	bl	0xa8f1930 <crosscall2+0x31c5160>
 a8f3c0c: b50003e1     	cbnz	x1, 0xa8f3c88 <crosscall2+0x31c74b8>
 a8f3c10: f0fdf640     	adrp	x0, 0x67be000
 a8f3c14: 91367c00     	add	x0, x0, #0xd9f
 a8f3c18: d28002c1     	mov	x1, #0x16               // =22
 a8f3c1c: aa1f03e2     	mov	x2, xzr
 a8f3c20: aa1f03e3     	mov	x3, xzr
 a8f3c24: aa1f03e4     	mov	x4, xzr
 a8f3c28: 9736dc1a     	bl	0x76aac90 <_cgo_topofstack+0x843c0>
 a8f3c2c: b50001c0     	cbnz	x0, 0xa8f3c64 <crosscall2+0x31c7494>
 a8f3c30: d503201f     	nop
 a8f3c34: b27c03e0     	orr	x0, xzr, #0x10
 a8f3c38: 9000e721     	adrp	x1, 0xc5d7000
 a8f3c3c: 91070021     	add	x1, x1, #0x1c0
 a8f3c40: b24003e2     	orr	x2, xzr, #0x1
 a8f3c44: 9733064b     	bl	0x75b5570 <.text+0x23570>
 a8f3c48: f0fdf643     	adrp	x3, 0x67be000
 a8f3c4c: 91367c63     	add	x3, x3, #0xd9f
 a8f3c50: d28002c4     	mov	x4, #0x16               // =22
 a8f3c54: a9001003     	stp	x3, x4, [x0]
 a8f3c58: aa0003e1     	mov	x1, x0
 a8f3c5c: f00135e0     	adrp	x0, 0xcfb2000
 a8f3c60: 9113c000     	add	x0, x0, #0x4f0
 a8f3c64: a90707e0     	stp	x0, x1, [sp, #0x70]
 a8f3c68: 39017fff     	strb	wzr, [sp, #0x5f]
 a8f3c6c: f9405bfa     	ldr	x26, [sp, #0xb0]
 a8f3c70: f9400340     	ldr	x0, [x26]
 a8f3c74: d63f0000     	blr	x0
 a8f3c78: a94707e0     	ldp	x0, x1, [sp, #0x70]
 a8f3c7c: f85f83fd     	ldur	x29, [sp, #-0x8]
 a8f3c80: f84c07fe     	ldr	x30, [sp], #0xc0
 a8f3c84: d65f03c0     	ret
 a8f3c88: f90033e1     	str	x1, [sp, #0x60]
 a8f3c8c: f90043e0     	str	x0, [sp, #0x80]
 a8f3c90: b27c07e0     	orr	x0, xzr, #0x30
 a8f3c94: d000d7a1     	adrp	x1, 0xc3e9000
 a8f3c98: 911c0021     	add	x1, x1, #0x700
 a8f3c9c: b24003e2     	orr	x2, xzr, #0x1
 a8f3ca0: 973308c4     	bl	0x75b5fb0 <.text+0x23fb0>
 a8f3ca4: f9004fe0     	str	x0, [sp, #0x98]
 a8f3ca8: f94043e0     	ldr	x0, [sp, #0x80]
 a8f3cac: f94033e1     	ldr	x1, [sp, #0x60]
 a8f3cb0: 97349ff8     	bl	0x761bc90 <.text+0x89c90>
 a8f3cb4: f000d543     	adrp	x3, 0xc39e000
 a8f3cb8: 91192063     	add	x3, x3, #0x648
 a8f3cbc: f9404fe4     	ldr	x4, [sp, #0x98]
 a8f3cc0: f9000083     	str	x3, [x4]
 a8f3cc4: 394363e3     	ldrb	w3, [sp, #0xd8]
 a8f3cc8: aa0303e5     	mov	x5, x3
 a8f3ccc: 90fe4dc6     	adrp	x6, 0x72ab000
 a8f3cd0: 911800c6     	add	x6, x6, #0x600
 a8f3cd4: 8b050cc5     	add	x5, x6, x5, lsl #3
 a8f3cd8: f9004be5     	str	x5, [sp, #0x90]
 a8f3cdc: 9002d19b     	adrp	x27, 0x10323000
 a8f3ce0: b947d366     	ldr	w6, [x27, #0x7d0]
 a8f3ce4: 34000086     	cbz	w6, 0xa8f3cf4 <crosscall2+0x31c7524>
 a8f3ce8: f9400481     	ldr	x1, [x4, #0x8]
 a8f3cec: 9734cb1d     	bl	0x7626960 <_cgo_topofstack+0x90>
 a8f3cf0: a9000720     	stp	x0, x1, [x25]
 a8f3cf4: f9000480     	str	x0, [x4, #0x8]
 a8f3cf8: f9406be0     	ldr	x0, [sp, #0xd0]
 a8f3cfc: 97349fc9     	bl	0x761bc20 <.text+0x89c20>
 a8f3d00: f000d541     	adrp	x1, 0xc39e000
 a8f3d04: 91222021     	add	x1, x1, #0x888
 a8f3d08: f9404fe8     	ldr	x8, [sp, #0x98]
 a8f3d0c: f9000901     	str	x1, [x8, #0x10]
 a8f3d10: 9002d19b     	adrp	x27, 0x10323000
 a8f3d14: b947d361     	ldr	w1, [x27, #0x7d0]
 a8f3d18: 340000c1     	cbz	w1, 0xa8f3d30 <crosscall2+0x31c7560>
 a8f3d1c: f9400d0b     	ldr	x11, [x8, #0x18]
 a8f3d20: f940150c     	ldr	x12, [x8, #0x28]
 a8f3d24: 9734cb13     	bl	0x7626970 <_cgo_topofstack+0xa0>
 a8f3d28: a9002f20     	stp	x0, x11, [x25]
 a8f3d2c: f9000b2c     	str	x12, [x25, #0x10]
 a8f3d30: f000d54b     	adrp	x11, 0xc39e000
 a8f3d34: 9129216b     	add	x11, x11, #0xa48
 a8f3d38: a901ad00     	stp	x0, x11, [x8, #0x18]
 a8f3d3c: f9404beb     	ldr	x11, [sp, #0x90]
 a8f3d40: f900150b     	str	x11, [x8, #0x28]
 a8f3d44: d503201f     	nop
 a8f3d48: aa1f03e0     	mov	x0, xzr
 a8f3d4c: aa1f03e1     	mov	x1, xzr
 a8f3d50: b27f03e2     	orr	x2, xzr, #0x2
 a8f3d54: aa1f03e3     	mov	x3, xzr
 a8f3d58: aa1f03e4     	mov	x4, xzr
 a8f3d5c: aa1f03e5     	mov	x5, xzr
 a8f3d60: f0fdffc6     	adrp	x6, 0x68ee000
 a8f3d64: 910888c6     	add	x6, x6, #0x222
 a8f3d68: d2800747     	mov	x7, #0x3a               // =58
 a8f3d6c: b24007e9     	orr	x9, xzr, #0x3
 a8f3d70: aa0903ea     	mov	x10, x9
 a8f3d74: 975027af     	bl	0x7cfdc30 <crosscall2+0x5d1460>
 a8f3d78: f94067eb     	ldr	x11, [sp, #0xc8]
 a8f3d7c: a941816b     	ldp	x11, x0, [x11, #0x18]
 a8f3d80: f940c16b     	ldr	x11, [x11, #0x180]
 a8f3d84: f94043e1     	ldr	x1, [sp, #0x80]
 a8f3d88: f94033e2     	ldr	x2, [sp, #0x60]
 a8f3d8c: f9406be3     	ldr	x3, [sp, #0xd0]
 a8f3d90: 394363e4     	ldrb	w4, [sp, #0xd8]
 a8f3d94: d63f0160     	blr	x11
 a8f3d98: b4000280     	cbz	x0, 0xa8f3de8 <crosscall2+0x31c7618>
 a8f3d9c: f90047e1     	str	x1, [sp, #0x88]
 a8f3da0: f90037e0     	str	x0, [sp, #0x68]
 a8f3da4: f94067e0     	ldr	x0, [sp, #0xc8]
 a8f3da8: f94043e1     	ldr	x1, [sp, #0x80]
 a8f3dac: f94033e2     	ldr	x2, [sp, #0x60]
 a8f3db0: 97ffefc0     	bl	0xa8efcb0 <crosscall2+0x31c34e0>
 a8f3db4: f94067e0     	ldr	x0, [sp, #0xc8]
 a8f3db8: 940056fa     	bl	0xa9099a0 <crosscall2+0x31dd1d0>
 a8f3dbc: f94037e3     	ldr	x3, [sp, #0x68]
 a8f3dc0: f94047e4     	ldr	x4, [sp, #0x88]
 a8f3dc4: a90713e3     	stp	x3, x4, [sp, #0x70]
 a8f3dc8: 39017fff     	strb	wzr, [sp, #0x5f]
 a8f3dcc: f9405bfa     	ldr	x26, [sp, #0xb0]
 a8f3dd0: f9400343     	ldr	x3, [x26]
 a8f3dd4: d63f0060     	blr	x3
 a8f3dd8: a94707e0     	ldp	x0, x1, [sp, #0x70]
 a8f3ddc: f85f83fd     	ldur	x29, [sp, #-0x8]
 a8f3de0: f84c07fe     	ldr	x30, [sp], #0xc0
 a8f3de4: d65f03c0     	ret
 a8f3de8: f94067e0     	ldr	x0, [sp, #0xc8]
 a8f3dec: 97fff7a1     	bl	0xa8f1c70 <crosscall2+0x31c54a0>
 a8f3df0: a94c87e0     	ldp	x0, x1, [sp, #0xc8]
 a8f3df4: 940085d3     	bl	0xa915540 <crosscall2+0x31e8d70>
 a8f3df8: f94067e0     	ldr	x0, [sp, #0xc8]
 a8f3dfc: 940056e9     	bl	0xa9099a0 <crosscall2+0x31dd1d0>
 a8f3e00: f94067e0     	ldr	x0, [sp, #0xc8]
 a8f3e04: f94043e1     	ldr	x1, [sp, #0x80]
 a8f3e08: f94033e2     	ldr	x2, [sp, #0x60]
 a8f3e0c: 97ffefa9     	bl	0xa8efcb0 <crosscall2+0x31c34e0>
 a8f3e10: a9077fff     	stp	xzr, xzr, [sp, #0x70]
 a8f3e14: 39017fff     	strb	wzr, [sp, #0x5f]
 a8f3e18: f9405bfa     	ldr	x26, [sp, #0xb0]
 a8f3e1c: f9400341     	ldr	x1, [x26]
 a8f3e20: d63f0020     	blr	x1
 a8f3e24: a94707e0     	ldp	x0, x1, [sp, #0x70]
 a8f3e28: f85f83fd     	ldur	x29, [sp, #-0x8]
 a8f3e2c: f84c07fe     	ldr	x30, [sp], #0xc0
 a8f3e30: d65f03c0     	ret
 a8f3e34: 9733b537     	bl	0x75e1310 <.text+0x4f310>
 a8f3e38: a94707e0     	ldp	x0, x1, [sp, #0x70]
 a8f3e3c: f85f83fd     	ldur	x29, [sp, #-0x8]
 a8f3e40: f84c07fe     	ldr	x30, [sp], #0xc0
 a8f3e44: d65f03c0     	ret
 a8f3e48: a90087e0     	stp	x0, x1, [sp, #0x8]
 a8f3e4c: 390063e2     	strb	w2, [sp, #0x18]
 a8f3e50: aa1e03e3     	mov	x3, x30
 a8f3e54: 9734c2eb     	bl	0x7624a00 <.text+0x92a00>
 a8f3e58: a94087e0     	ldp	x0, x1, [sp, #0x8]
 a8f3e5c: 394063e2     	ldrb	w2, [sp, #0x18]
 a8f3e60: 17ffff40     	b	0xa8f3b60 <crosscall2+0x31c7390>
		...
