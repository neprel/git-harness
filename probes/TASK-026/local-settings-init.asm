
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 a8d1a90: f9400b90     	ldr	x16, [x28, #0x10]
 a8d1a94: d10303f1     	sub	x17, sp, #0xc0
 a8d1a98: eb10023f     	cmp	x17, x16
 a8d1a9c: 540045c9     	b.ls	0xa8d2354 <crosscall2+0x31a5b84>
 a8d1aa0: d10503f4     	sub	x20, sp, #0x140
 a8d1aa4: a93ffa9d     	stp	x29, x30, [x20, #-0x8]
 a8d1aa8: 9100029f     	mov	sp, x20
 a8d1aac: d10023fd     	sub	x29, sp, #0x8
 a8d1ab0: f900a7e0     	str	x0, [sp, #0x148]
 a8d1ab4: 390583e3     	strb	w3, [sp, #0x160]
 a8d1ab8: f900b7e4     	str	x4, [sp, #0x168]
 a8d1abc: a9150be1     	stp	x1, x2, [sp, #0x150]
 a8d1ac0: 94001e7c     	bl	0xa8d94b0 <crosscall2+0x31acce0>
 a8d1ac4: b40004a0     	cbz	x0, 0xa8d1b58 <crosscall2+0x31a5388>
 a8d1ac8: f9004fe0     	str	x0, [sp, #0x98]
 a8d1acc: f90063e1     	str	x1, [sp, #0xc0]
 a8d1ad0: b27c03e0     	orr	x0, xzr, #0x10
 a8d1ad4: 9000d8c1     	adrp	x1, 0xc3e9000
 a8d1ad8: 9119c021     	add	x1, x1, #0x670
 a8d1adc: b24003e2     	orr	x2, xzr, #0x1
 a8d1ae0: 97338ea4     	bl	0x75b5570 <.text+0x23570>
 a8d1ae4: f9404fe1     	ldr	x1, [sp, #0x98]
 a8d1ae8: b4000061     	cbz	x1, 0xa8d1af4 <crosscall2+0x31a5324>
 a8d1aec: f940042b     	ldr	x11, [x1, #0x8]
 a8d1af0: 14000002     	b	0xa8d1af8 <crosscall2+0x31a5328>
 a8d1af4: aa0103eb     	mov	x11, x1
 a8d1af8: f900000b     	str	x11, [x0]
 a8d1afc: d002d29b     	adrp	x27, 0x10323000
 a8d1b00: b947d36b     	ldr	w11, [x27, #0x7d0]
 a8d1b04: 3500006b     	cbnz	w11, 0xa8d1b10 <crosscall2+0x31a5340>
 a8d1b08: f94063eb     	ldr	x11, [sp, #0xc0]
 a8d1b0c: 14000004     	b	0xa8d1b1c <crosscall2+0x31a534c>
 a8d1b10: 97355390     	bl	0x7626950 <_cgo_topofstack+0x80>
 a8d1b14: f94063eb     	ldr	x11, [sp, #0xc0]
 a8d1b18: f900032b     	str	x11, [x25]
 a8d1b1c: f900040b     	str	x11, [x0, #0x8]
 a8d1b20: d503201f     	nop
 a8d1b24: aa1f03e1     	mov	x1, xzr
 a8d1b28: b27f03e2     	orr	x2, xzr, #0x2
 a8d1b2c: b27f03e3     	orr	x3, xzr, #0x2
 a8d1b30: aa1f03e4     	mov	x4, xzr
 a8d1b34: aa1f03e5     	mov	x5, xzr
 a8d1b38: b0fdfcc6     	adrp	x6, 0x686a000
 a8d1b3c: 913238c6     	add	x6, x6, #0xc8e
 a8d1b40: d2800487     	mov	x7, #0x24               // =36
 a8d1b44: aa0003e8     	mov	x8, x0
 a8d1b48: b24003e9     	orr	x9, xzr, #0x1
 a8d1b4c: aa0903ea     	mov	x10, x9
 a8d1b50: aa1f03e0     	mov	x0, xzr
 a8d1b54: 9750b037     	bl	0x7cfdc30 <crosscall2+0x5d1460>
 a8d1b58: a95487e0     	ldp	x0, x1, [sp, #0x148]
 a8d1b5c: f940afe2     	ldr	x2, [sp, #0x158]
 a8d1b60: 94000d34     	bl	0xa8d5030 <crosscall2+0x31a8860>
 a8d1b64: f9003fe0     	str	x0, [sp, #0x78]
 a8d1b68: f90077e1     	str	x1, [sp, #0xe8]
 a8d1b6c: 394583e2     	ldrb	w2, [sp, #0x160]
 a8d1b70: 360007a2     	tbz	w2, #0x0, 0xa8d1c64 <crosscall2+0x31a5494>
 a8d1b74: f940a7e2     	ldr	x2, [sp, #0x148]
 a8d1b78: 3980005b     	ldrsb	x27, [x2]
 a8d1b7c: 91004043     	add	x3, x2, #0x10
 a8d1b80: f002d27b     	adrp	x27, 0x10320000
 a8d1b84: 39516364     	ldrb	w4, [x27, #0x458]
 a8d1b88: 360000e4     	tbz	w4, #0x0, 0xa8d1ba4 <crosscall2+0x31a53d4>
 a8d1b8c: b24003e4     	orr	x4, xzr, #0x1
 a8d1b90: 2a1f03fb     	mov	w27, wzr
 a8d1b94: 88fbfc64     	casal	w27, w4, [x3]
 a8d1b98: 6b1f037f     	cmp	w27, wzr
 a8d1b9c: 9a9f17e5     	cset	x5, eq
 a8d1ba0: 14000008     	b	0xa8d1bc0 <crosscall2+0x31a53f0>
 a8d1ba4: b24003e4     	orr	x4, xzr, #0x1
 a8d1ba8: 885ffc7b     	ldaxr	w27, [x3]
 a8d1bac: 6b1f037f     	cmp	w27, wzr
 a8d1bb0: 54000061     	b.ne	0xa8d1bbc <crosscall2+0x31a53ec>
 a8d1bb4: 881bfc64     	stlxr	w27, w4, [x3]
 a8d1bb8: b5ffff9b     	cbnz	x27, 0xa8d1ba8 <crosscall2+0x31a53d8>
 a8d1bbc: 9a9f17e5     	cset	x5, eq
 a8d1bc0: f90093e3     	str	x3, [sp, #0x120]
 a8d1bc4: 91004044     	add	x4, x2, #0x10
 a8d1bc8: f9006fe4     	str	x4, [sp, #0xd8]
 a8d1bcc: 37000065     	tbnz	w5, #0x0, 0xa8d1bd8 <crosscall2+0x31a5408>
 a8d1bd0: aa0403e0     	mov	x0, x4
 a8d1bd4: 97357487     	bl	0x762edf0 <_cgo_topofstack+0x8520>
 a8d1bd8: b000d660     	adrp	x0, 0xc39e000
 a8d1bdc: 91292000     	add	x0, x0, #0xa48
 a8d1be0: 97338c28     	bl	0x75b4c80 <.text+0x22c80>
 a8d1be4: f940a7e1     	ldr	x1, [sp, #0x148]
 a8d1be8: f9402c22     	ldr	x2, [x1, #0x58]
 a8d1bec: f9400042     	ldr	x2, [x2]
 a8d1bf0: 3980005b     	ldrsb	x27, [x2]
 a8d1bf4: d002d29b     	adrp	x27, 0x10323000
 a8d1bf8: b947d363     	ldr	w3, [x27, #0x7d0]
 a8d1bfc: 34000083     	cbz	w3, 0xa8d1c0c <crosscall2+0x31a543c>
 a8d1c00: f940c043     	ldr	x3, [x2, #0x180]
 a8d1c04: 97355357     	bl	0x7626960 <_cgo_topofstack+0x90>
 a8d1c08: a9000f20     	stp	x0, x3, [x25]
 a8d1c0c: f900c040     	str	x0, [x2, #0x180]
 a8d1c10: d503201f     	nop
 a8d1c14: d503201f     	nop
 a8d1c18: f002d27b     	adrp	x27, 0x10320000
 a8d1c1c: 39516363     	ldrb	w3, [x27, #0x458]
 a8d1c20: 360000c3     	tbz	w3, #0x0, 0xa8d1c38 <crosscall2+0x31a5468>
 a8d1c24: 92800003     	mov	x3, #-0x1               // =-1
 a8d1c28: f94093e4     	ldr	x4, [sp, #0x120]
 a8d1c2c: b8e30085     	ldaddal	w3, w5, [x4]
 a8d1c30: 8b0300a5     	add	x5, x5, x3
 a8d1c34: 14000007     	b	0xa8d1c50 <crosscall2+0x31a5480>
 a8d1c38: 92800003     	mov	x3, #-0x1               // =-1
 a8d1c3c: f94093e4     	ldr	x4, [sp, #0x120]
 a8d1c40: 885ffc85     	ldaxr	w5, [x4]
 a8d1c44: 8b0300a5     	add	x5, x5, x3
 a8d1c48: 881bfc85     	stlxr	w27, w5, [x4]
 a8d1c4c: b5ffffbb     	cbnz	x27, 0xa8d1c40 <crosscall2+0x31a5470>
 a8d1c50: 34000085     	cbz	w5, 0xa8d1c60 <crosscall2+0x31a5490>
 a8d1c54: f9406fe0     	ldr	x0, [sp, #0xd8]
 a8d1c58: aa0503e1     	mov	x1, x5
 a8d1c5c: 97357541     	bl	0x762f160 <_cgo_topofstack+0x8890>
 a8d1c60: f9403fe0     	ldr	x0, [sp, #0x78]
 a8d1c64: b4001280     	cbz	x0, 0xa8d1eb4 <crosscall2+0x31a56e4>
 a8d1c68: b27c03e0     	orr	x0, xzr, #0x10
 a8d1c6c: 9000d8c1     	adrp	x1, 0xc3e9000
 a8d1c70: 9119c021     	add	x1, x1, #0x670
 a8d1c74: b24003e2     	orr	x2, xzr, #0x1
 a8d1c78: 97338e3e     	bl	0x75b5570 <.text+0x23570>
 a8d1c7c: f9403fe1     	ldr	x1, [sp, #0x78]
 a8d1c80: b4000061     	cbz	x1, 0xa8d1c8c <crosscall2+0x31a54bc>
 a8d1c84: f940042b     	ldr	x11, [x1, #0x8]
 a8d1c88: 14000002     	b	0xa8d1c90 <crosscall2+0x31a54c0>
 a8d1c8c: aa0103eb     	mov	x11, x1
 a8d1c90: f900000b     	str	x11, [x0]
 a8d1c94: d002d29b     	adrp	x27, 0x10323000
 a8d1c98: b947d36b     	ldr	w11, [x27, #0x7d0]
 a8d1c9c: 3500006b     	cbnz	w11, 0xa8d1ca8 <crosscall2+0x31a54d8>
 a8d1ca0: f94077eb     	ldr	x11, [sp, #0xe8]
 a8d1ca4: 14000004     	b	0xa8d1cb4 <crosscall2+0x31a54e4>
 a8d1ca8: 9735532a     	bl	0x7626950 <_cgo_topofstack+0x80>
 a8d1cac: f94077eb     	ldr	x11, [sp, #0xe8]
 a8d1cb0: f900032b     	str	x11, [x25]
 a8d1cb4: f900040b     	str	x11, [x0, #0x8]
 a8d1cb8: aa1f03e1     	mov	x1, xzr
 a8d1cbc: b27f03e2     	orr	x2, xzr, #0x2
 a8d1cc0: b27f03e3     	orr	x3, xzr, #0x2
 a8d1cc4: aa1f03e4     	mov	x4, xzr
 a8d1cc8: aa1f03e5     	mov	x5, xzr
 a8d1ccc: f0fdff26     	adrp	x6, 0x68b8000
 a8d1cd0: 910314c6     	add	x6, x6, #0xc5
 a8d1cd4: d28005e7     	mov	x7, #0x2f               // =47
 a8d1cd8: aa0003e8     	mov	x8, x0
 a8d1cdc: b24003e9     	orr	x9, xzr, #0x1
 a8d1ce0: aa0903ea     	mov	x10, x9
 a8d1ce4: aa1f03e0     	mov	x0, xzr
 a8d1ce8: 9750afd2     	bl	0x7cfdc30 <crosscall2+0x5d1460>
 a8d1cec: f940a7eb     	ldr	x11, [sp, #0x148]
 a8d1cf0: 3980017b     	ldrsb	x27, [x11]
 a8d1cf4: 9100416c     	add	x12, x11, #0x10
 a8d1cf8: f002d27b     	adrp	x27, 0x10320000
 a8d1cfc: 3951636d     	ldrb	w13, [x27, #0x458]
 a8d1d00: 360000ed     	tbz	w13, #0x0, 0xa8d1d1c <crosscall2+0x31a554c>
 a8d1d04: b24003e1     	orr	x1, xzr, #0x1
 a8d1d08: 2a1f03fb     	mov	w27, wzr
 a8d1d0c: 88fbfd81     	casal	w27, w1, [x12]
 a8d1d10: 6b1f037f     	cmp	w27, wzr
 a8d1d14: 9a9f17e2     	cset	x2, eq
 a8d1d18: 14000008     	b	0xa8d1d38 <crosscall2+0x31a5568>
 a8d1d1c: b24003e1     	orr	x1, xzr, #0x1
 a8d1d20: 885ffd9b     	ldaxr	w27, [x12]
 a8d1d24: 6b1f037f     	cmp	w27, wzr
 a8d1d28: 54000061     	b.ne	0xa8d1d34 <crosscall2+0x31a5564>
 a8d1d2c: 881bfd81     	stlxr	w27, w1, [x12]
 a8d1d30: b5ffff9b     	cbnz	x27, 0xa8d1d20 <crosscall2+0x31a5550>
 a8d1d34: 9a9f17e2     	cset	x2, eq
 a8d1d38: f90093ec     	str	x12, [sp, #0x120]
 a8d1d3c: 91004160     	add	x0, x11, #0x10
 a8d1d40: f9006be0     	str	x0, [sp, #0xd0]
 a8d1d44: 37000042     	tbnz	w2, #0x0, 0xa8d1d4c <crosscall2+0x31a557c>
 a8d1d48: 9735742a     	bl	0x762edf0 <_cgo_topofstack+0x8520>
 a8d1d4c: f0012720     	adrp	x0, 0xcdb8000
 a8d1d50: 913b6000     	add	x0, x0, #0xed8
 a8d1d54: 97338bcb     	bl	0x75b4c80 <.text+0x22c80>
 a8d1d58: f9009be0     	str	x0, [sp, #0x130]
 a8d1d5c: f940a7e1     	ldr	x1, [sp, #0x148]
 a8d1d60: f9402c22     	ldr	x2, [x1, #0x58]
 a8d1d64: 3980005b     	ldrsb	x27, [x2]
 a8d1d68: d002d29b     	adrp	x27, 0x10323000
 a8d1d6c: b947d363     	ldr	w3, [x27, #0x7d0]
 a8d1d70: 34000123     	cbz	w3, 0xa8d1d94 <crosscall2+0x31a55c4>
 a8d1d74: f9008fe2     	str	x2, [sp, #0x118]
 a8d1d78: aa0003e1     	mov	x1, x0
 a8d1d7c: f0012720     	adrp	x0, 0xcdb8000
 a8d1d80: 913b6000     	add	x0, x0, #0xed8
 a8d1d84: 97339b07     	bl	0x75b89a0 <.text+0x269a0>
 a8d1d88: f9409be0     	ldr	x0, [sp, #0x130]
 a8d1d8c: f940a7e1     	ldr	x1, [sp, #0x148]
 a8d1d90: f9408fe2     	ldr	x2, [sp, #0x118]
 a8d1d94: d2800178     	mov	x24, #0xb               // =11
 a8d1d98: acc14450     	ldp	q16, q17, [x2], #0x20
 a8d1d9c: ac814410     	stp	q16, q17, [x0], #0x20
 a8d1da0: acc14450     	ldp	q16, q17, [x2], #0x20
 a8d1da4: ac814410     	stp	q16, q17, [x0], #0x20
 a8d1da8: d1000718     	sub	x24, x24, #0x1
 a8d1dac: b5ffff78     	cbnz	x24, 0xa8d1d98 <crosscall2+0x31a55c8>
 a8d1db0: 3dc00050     	ldr	q16, [x2]
 a8d1db4: 3d800010     	str	q16, [x0]
 a8d1db8: f9400859     	ldr	x25, [x2, #0x10]
 a8d1dbc: f9000819     	str	x25, [x0, #0x10]
 a8d1dc0: a9418021     	ldp	x1, x0, [x1, #0x18]
 a8d1dc4: f9402021     	ldr	x1, [x1, #0x40]
 a8d1dc8: d63f0020     	blr	x1
 a8d1dcc: f9004be1     	str	x1, [sp, #0x90]
 a8d1dd0: f9008be0     	str	x0, [sp, #0x110]
 a8d1dd4: f9403fe1     	ldr	x1, [sp, #0x78]
 a8d1dd8: f9400c21     	ldr	x1, [x1, #0x18]
 a8d1ddc: f94077e0     	ldr	x0, [sp, #0xe8]
 a8d1de0: d63f0020     	blr	x1
 a8d1de4: f90087e0     	str	x0, [sp, #0x108]
 a8d1de8: f90047e1     	str	x1, [sp, #0x88]
 a8d1dec: b27b03e0     	orr	x0, xzr, #0x20
 a8d1df0: b000f3c1     	adrp	x1, 0xc74a000
 a8d1df4: 91076021     	add	x1, x1, #0x1d8
 a8d1df8: b24003e2     	orr	x2, xzr, #0x1
 a8d1dfc: 97338f9d     	bl	0x75b5c70 <.text+0x23c70>
 a8d1e00: f9404be1     	ldr	x1, [sp, #0x90]
 a8d1e04: f9000401     	str	x1, [x0, #0x8]
 a8d1e08: d002d29b     	adrp	x27, 0x10323000
 a8d1e0c: b947d361     	ldr	w1, [x27, #0x7d0]
 a8d1e10: 350000a1     	cbnz	w1, 0xa8d1e24 <crosscall2+0x31a5654>
 a8d1e14: f9409be2     	ldr	x2, [sp, #0x130]
 a8d1e18: f940a7e4     	ldr	x4, [sp, #0x148]
 a8d1e1c: a9509be7     	ldp	x7, x6, [sp, #0x108]
 a8d1e20: 1400000a     	b	0xa8d1e48 <crosscall2+0x31a5678>
 a8d1e24: f9409be2     	ldr	x2, [sp, #0x130]
 a8d1e28: f9403443     	ldr	x3, [x2, #0x68]
 a8d1e2c: f940a7e4     	ldr	x4, [sp, #0x148]
 a8d1e30: f9402c85     	ldr	x5, [x4, #0x58]
 a8d1e34: 973552db     	bl	0x76269a0 <_cgo_topofstack+0xd0>
 a8d1e38: a9509be7     	ldp	x7, x6, [sp, #0x108]
 a8d1e3c: a9001f26     	stp	x6, x7, [x25]
 a8d1e40: a9010f20     	stp	x0, x3, [x25, #0x10]
 a8d1e44: a9021722     	stp	x2, x5, [x25, #0x20]
 a8d1e48: f9000006     	str	x6, [x0]
 a8d1e4c: f94047e3     	ldr	x3, [sp, #0x88]
 a8d1e50: a9010c07     	stp	x7, x3, [x0, #0x10]
 a8d1e54: f9003440     	str	x0, [x2, #0x68]
 a8d1e58: f9002c82     	str	x2, [x4, #0x58]
 a8d1e5c: d503201f     	nop
 a8d1e60: d503201f     	nop
 a8d1e64: f002d27b     	adrp	x27, 0x10320000
 a8d1e68: 39516362     	ldrb	w2, [x27, #0x458]
 a8d1e6c: 360000c2     	tbz	w2, #0x0, 0xa8d1e84 <crosscall2+0x31a56b4>
 a8d1e70: 92800002     	mov	x2, #-0x1               // =-1
 a8d1e74: f94093e3     	ldr	x3, [sp, #0x120]
 a8d1e78: b8e20061     	ldaddal	w2, w1, [x3]
 a8d1e7c: 8b020021     	add	x1, x1, x2
 a8d1e80: 14000007     	b	0xa8d1e9c <crosscall2+0x31a56cc>
 a8d1e84: 92800002     	mov	x2, #-0x1               // =-1
 a8d1e88: f94093e3     	ldr	x3, [sp, #0x120]
 a8d1e8c: 885ffc61     	ldaxr	w1, [x3]
 a8d1e90: 8b020021     	add	x1, x1, x2
 a8d1e94: 881bfc61     	stlxr	w27, w1, [x3]
 a8d1e98: b5ffffbb     	cbnz	x27, 0xa8d1e8c <crosscall2+0x31a56bc>
 a8d1e9c: 34000081     	cbz	w1, 0xa8d1eac <crosscall2+0x31a56dc>
 a8d1ea0: f9406be0     	ldr	x0, [sp, #0xd0]
 a8d1ea4: 973574af     	bl	0x762f160 <_cgo_topofstack+0x8890>
 a8d1ea8: f940a7e4     	ldr	x4, [sp, #0x148]
 a8d1eac: aa0403e0     	mov	x0, x4
 a8d1eb0: 9400debc     	bl	0xa9099a0 <crosscall2+0x31dd1d0>
 a8d1eb4: f940a7e2     	ldr	x2, [sp, #0x148]
 a8d1eb8: a9428440     	ldp	x0, x1, [x2, #0x28]
 a8d1ebc: f9003be0     	str	x0, [sp, #0x70]
 a8d1ec0: f90073e1     	str	x1, [sp, #0xe0]
 a8d1ec4: 9755dbd3     	bl	0x7e48e10 <crosscall2+0x71c640>
 a8d1ec8: b40004e4     	cbz	x4, 0xa8d1f64 <crosscall2+0x31a5794>
 a8d1ecc: f90053e5     	str	x5, [sp, #0xa0]
 a8d1ed0: f9002fe4     	str	x4, [sp, #0x58]
 a8d1ed4: b27c03e0     	orr	x0, xzr, #0x10
 a8d1ed8: 9000d8c1     	adrp	x1, 0xc3e9000
 a8d1edc: 9119c021     	add	x1, x1, #0x670
 a8d1ee0: b24003e2     	orr	x2, xzr, #0x1
 a8d1ee4: 97338da3     	bl	0x75b5570 <.text+0x23570>
 a8d1ee8: f9402fe1     	ldr	x1, [sp, #0x58]
 a8d1eec: b4000061     	cbz	x1, 0xa8d1ef8 <crosscall2+0x31a5728>
 a8d1ef0: f9400424     	ldr	x4, [x1, #0x8]
 a8d1ef4: 14000002     	b	0xa8d1efc <crosscall2+0x31a572c>
 a8d1ef8: aa0103e4     	mov	x4, x1
 a8d1efc: f9000004     	str	x4, [x0]
 a8d1f00: d002d29b     	adrp	x27, 0x10323000
 a8d1f04: b947d36b     	ldr	w11, [x27, #0x7d0]
 a8d1f08: 3500006b     	cbnz	w11, 0xa8d1f14 <crosscall2+0x31a5744>
 a8d1f0c: f94053eb     	ldr	x11, [sp, #0xa0]
 a8d1f10: 14000004     	b	0xa8d1f20 <crosscall2+0x31a5750>
 a8d1f14: 9735528f     	bl	0x7626950 <_cgo_topofstack+0x80>
 a8d1f18: f94053eb     	ldr	x11, [sp, #0xa0]
 a8d1f1c: f900032b     	str	x11, [x25]
 a8d1f20: f900040b     	str	x11, [x0, #0x8]
 a8d1f24: aa1f03e1     	mov	x1, xzr
 a8d1f28: b27f03e2     	orr	x2, xzr, #0x2
 a8d1f2c: b27f03e3     	orr	x3, xzr, #0x2
 a8d1f30: aa1f03e4     	mov	x4, xzr
 a8d1f34: aa1f03e5     	mov	x5, xzr
 a8d1f38: b0fdfcc6     	adrp	x6, 0x686a000
 a8d1f3c: 9132c8c6     	add	x6, x6, #0xcb2
 a8d1f40: d2800487     	mov	x7, #0x24               // =36
 a8d1f44: aa0003e8     	mov	x8, x0
 a8d1f48: b24003e9     	orr	x9, xzr, #0x1
 a8d1f4c: aa0903ea     	mov	x10, x9
 a8d1f50: aa1f03e0     	mov	x0, xzr
 a8d1f54: 9750af37     	bl	0x7cfdc30 <crosscall2+0x5d1460>
 a8d1f58: aa1f03e0     	mov	x0, xzr
 a8d1f5c: aa1f03e1     	mov	x1, xzr
 a8d1f60: 14000002     	b	0xa8d1f68 <crosscall2+0x31a5798>
 a8d1f64: 9755bd97     	bl	0x7e415c0 <crosscall2+0x714df0>
 a8d1f68: f940a7e2     	ldr	x2, [sp, #0x148]
 a8d1f6c: 91004043     	add	x3, x2, #0x10
 a8d1f70: f002d27b     	adrp	x27, 0x10320000
 a8d1f74: 39516364     	ldrb	w4, [x27, #0x458]
 a8d1f78: 360000e4     	tbz	w4, #0x0, 0xa8d1f94 <crosscall2+0x31a57c4>
 a8d1f7c: b24003e4     	orr	x4, xzr, #0x1
 a8d1f80: 2a1f03fb     	mov	w27, wzr
 a8d1f84: 88fbfc64     	casal	w27, w4, [x3]
 a8d1f88: 6b1f037f     	cmp	w27, wzr
 a8d1f8c: 9a9f17e5     	cset	x5, eq
 a8d1f90: 14000008     	b	0xa8d1fb0 <crosscall2+0x31a57e0>
 a8d1f94: b24003e4     	orr	x4, xzr, #0x1
 a8d1f98: 885ffc7b     	ldaxr	w27, [x3]
 a8d1f9c: 6b1f037f     	cmp	w27, wzr
 a8d1fa0: 54000061     	b.ne	0xa8d1fac <crosscall2+0x31a57dc>
 a8d1fa4: 881bfc64     	stlxr	w27, w4, [x3]
 a8d1fa8: b5ffff9b     	cbnz	x27, 0xa8d1f98 <crosscall2+0x31a57c8>
 a8d1fac: 9a9f17e5     	cset	x5, eq
 a8d1fb0: f90093e3     	str	x3, [sp, #0x120]
 a8d1fb4: f9007be0     	str	x0, [sp, #0xf0]
 a8d1fb8: f90043e1     	str	x1, [sp, #0x80]
 a8d1fbc: 91004044     	add	x4, x2, #0x10
 a8d1fc0: f90067e4     	str	x4, [sp, #0xc8]
 a8d1fc4: 37000065     	tbnz	w5, #0x0, 0xa8d1fd0 <crosscall2+0x31a5800>
 a8d1fc8: aa0403e0     	mov	x0, x4
 a8d1fcc: 97357389     	bl	0x762edf0 <_cgo_topofstack+0x8520>
 a8d1fd0: f0012720     	adrp	x0, 0xcdb8000
 a8d1fd4: 913b6000     	add	x0, x0, #0xed8
 a8d1fd8: 97338b2a     	bl	0x75b4c80 <.text+0x22c80>
 a8d1fdc: f940a7e1     	ldr	x1, [sp, #0x148]
 a8d1fe0: f9402c22     	ldr	x2, [x1, #0x58]
 a8d1fe4: 3980005b     	ldrsb	x27, [x2]
 a8d1fe8: d002d29b     	adrp	x27, 0x10323000
 a8d1fec: b947d363     	ldr	w3, [x27, #0x7d0]
 a8d1ff0: 34000203     	cbz	w3, 0xa8d2030 <crosscall2+0x31a5860>
 a8d1ff4: f90097e0     	str	x0, [sp, #0x128]
 a8d1ff8: f9008fe2     	str	x2, [sp, #0x118]
 a8d1ffc: f9407c03     	ldr	x3, [x0, #0xf8]
 a8d2000: f9402c24     	ldr	x4, [x1, #0x58]
 a8d2004: 9735525f     	bl	0x7626980 <_cgo_topofstack+0xb0>
 a8d2008: f9407be5     	ldr	x5, [sp, #0xf0]
 a8d200c: a9000f25     	stp	x5, x3, [x25]
 a8d2010: a9011320     	stp	x0, x4, [x25, #0x10]
 a8d2014: aa0003e1     	mov	x1, x0
 a8d2018: d0012720     	adrp	x0, 0xcdb8000
 a8d201c: 913b6000     	add	x0, x0, #0xed8
 a8d2020: 97339a60     	bl	0x75b89a0 <.text+0x269a0>
 a8d2024: f94097e0     	ldr	x0, [sp, #0x128]
 a8d2028: f940a7e1     	ldr	x1, [sp, #0x148]
 a8d202c: f9408fe2     	ldr	x2, [sp, #0x118]
 a8d2030: aa0003e3     	mov	x3, x0
 a8d2034: d2800178     	mov	x24, #0xb               // =11
 a8d2038: acc14450     	ldp	q16, q17, [x2], #0x20
 a8d203c: ac814410     	stp	q16, q17, [x0], #0x20
 a8d2040: acc14450     	ldp	q16, q17, [x2], #0x20
 a8d2044: ac814410     	stp	q16, q17, [x0], #0x20
 a8d2048: d1000718     	sub	x24, x24, #0x1
 a8d204c: b5ffff78     	cbnz	x24, 0xa8d2038 <crosscall2+0x31a5868>
 a8d2050: 3dc00050     	ldr	q16, [x2]
 a8d2054: 3d800010     	str	q16, [x0]
 a8d2058: f9400859     	ldr	x25, [x2, #0x10]
 a8d205c: f9000819     	str	x25, [x0, #0x10]
 a8d2060: f9407be4     	ldr	x4, [sp, #0xf0]
 a8d2064: f94043e5     	ldr	x5, [sp, #0x80]
 a8d2068: a90f9464     	stp	x4, x5, [x3, #0xf8]
 a8d206c: f9002c23     	str	x3, [x1, #0x58]
 a8d2070: d503201f     	nop
 a8d2074: d503201f     	nop
 a8d2078: d002d27b     	adrp	x27, 0x10320000
 a8d207c: 39516366     	ldrb	w6, [x27, #0x458]
 a8d2080: 360000c6     	tbz	w6, #0x0, 0xa8d2098 <crosscall2+0x31a58c8>
 a8d2084: 92800006     	mov	x6, #-0x1               // =-1
 a8d2088: f94093e7     	ldr	x7, [sp, #0x120]
 a8d208c: b8e600e8     	ldaddal	w6, w8, [x7]
 a8d2090: 8b060108     	add	x8, x8, x6
 a8d2094: 14000007     	b	0xa8d20b0 <crosscall2+0x31a58e0>
 a8d2098: 92800006     	mov	x6, #-0x1               // =-1
 a8d209c: f94093e7     	ldr	x7, [sp, #0x120]
 a8d20a0: 885ffce8     	ldaxr	w8, [x7]
 a8d20a4: 8b060108     	add	x8, x8, x6
 a8d20a8: 881bfce8     	stlxr	w27, w8, [x7]
 a8d20ac: b5ffffbb     	cbnz	x27, 0xa8d20a0 <crosscall2+0x31a58d0>
 a8d20b0: 34000088     	cbz	w8, 0xa8d20c0 <crosscall2+0x31a58f0>
 a8d20b4: f94067e0     	ldr	x0, [sp, #0xc8]
 a8d20b8: aa0803e1     	mov	x1, x8
 a8d20bc: 97357429     	bl	0x762f160 <_cgo_topofstack+0x8890>
 a8d20c0: a95507e0     	ldp	x0, x1, [sp, #0x150]
 a8d20c4: f9403be2     	ldr	x2, [sp, #0x70]
 a8d20c8: f94073e3     	ldr	x3, [sp, #0xe0]
 a8d20cc: 9787c7c1     	bl	0x8ac3fd0 <crosscall2+0x1397800>
 a8d20d0: b5000141     	cbnz	x1, 0xa8d20f8 <crosscall2+0x31a5928>
 a8d20d4: b4000060     	cbz	x0, 0xa8d20e0 <crosscall2+0x31a5910>
 a8d20d8: f9400801     	ldr	x1, [x0, #0x10]
 a8d20dc: 14000002     	b	0xa8d20e4 <crosscall2+0x31a5914>
 a8d20e0: aa1f03e1     	mov	x1, xzr
 a8d20e4: f940a7e0     	ldr	x0, [sp, #0x148]
 a8d20e8: f9407be2     	ldr	x2, [sp, #0xf0]
 a8d20ec: f94043e3     	ldr	x3, [sp, #0x80]
 a8d20f0: 940000a4     	bl	0xa8d2380 <crosscall2+0x31a5bb0>
 a8d20f4: 14000023     	b	0xa8d2180 <crosscall2+0x31a59b0>
 a8d20f8: f90057e2     	str	x2, [sp, #0xa8]
 a8d20fc: f90033e1     	str	x1, [sp, #0x60]
 a8d2100: b27c03e0     	orr	x0, xzr, #0x10
 a8d2104: f000d8a1     	adrp	x1, 0xc3e9000
 a8d2108: 9119c021     	add	x1, x1, #0x670
 a8d210c: b24003e2     	orr	x2, xzr, #0x1
 a8d2110: 97338d18     	bl	0x75b5570 <.text+0x23570>
 a8d2114: f94033e1     	ldr	x1, [sp, #0x60]
 a8d2118: b4000041     	cbz	x1, 0xa8d2120 <crosscall2+0x31a5950>
 a8d211c: f9400421     	ldr	x1, [x1, #0x8]
 a8d2120: f9000001     	str	x1, [x0]
 a8d2124: b002d29b     	adrp	x27, 0x10323000
 a8d2128: b947d36b     	ldr	w11, [x27, #0x7d0]
 a8d212c: 3500006b     	cbnz	w11, 0xa8d2138 <crosscall2+0x31a5968>
 a8d2130: f94057eb     	ldr	x11, [sp, #0xa8]
 a8d2134: 14000004     	b	0xa8d2144 <crosscall2+0x31a5974>
 a8d2138: 97355206     	bl	0x7626950 <_cgo_topofstack+0x80>
 a8d213c: f94057eb     	ldr	x11, [sp, #0xa8]
 a8d2140: f900032b     	str	x11, [x25]
 a8d2144: f900040b     	str	x11, [x0, #0x8]
 a8d2148: d503201f     	nop
 a8d214c: aa1f03e1     	mov	x1, xzr
 a8d2150: b27f03e2     	orr	x2, xzr, #0x2
 a8d2154: aa1f03e3     	mov	x3, xzr
 a8d2158: aa1f03e4     	mov	x4, xzr
 a8d215c: aa1f03e5     	mov	x5, xzr
 a8d2160: 90fe01a6     	adrp	x6, 0x6906000
 a8d2164: 911280c6     	add	x6, x6, #0x4a0
 a8d2168: b27a03e7     	orr	x7, xzr, #0x40
 a8d216c: aa0003e8     	mov	x8, x0
 a8d2170: b24003e9     	orr	x9, xzr, #0x1
 a8d2174: aa0903ea     	mov	x10, x9
 a8d2178: aa1f03e0     	mov	x0, xzr
 a8d217c: 9750aead     	bl	0x7cfdc30 <crosscall2+0x5d1460>
 a8d2180: f940a7e0     	ldr	x0, [sp, #0x148]
 a8d2184: f940b7e1     	ldr	x1, [sp, #0x168]
 a8d2188: 9400090a     	bl	0xa8d45b0 <crosscall2+0x31a7de0>
 a8d218c: a95487e0     	ldp	x0, x1, [sp, #0x148]
 a8d2190: f940afe2     	ldr	x2, [sp, #0x158]
 a8d2194: 94001383     	bl	0xa8d6fa0 <crosscall2+0x31aa7d0>
 a8d2198: a95487e0     	ldp	x0, x1, [sp, #0x148]
 a8d219c: f940afe2     	ldr	x2, [sp, #0x158]
 a8d21a0: 94001dac     	bl	0xa8d9850 <crosscall2+0x31ad080>
 a8d21a4: d503201f     	nop
 a8d21a8: d503201f     	nop
 a8d21ac: d002d27b     	adrp	x27, 0x10320000
 a8d21b0: 39516362     	ldrb	w2, [x27, #0x458]
 a8d21b4: 36000102     	tbz	w2, #0x0, 0xa8d21d4 <crosscall2+0x31a5a04>
 a8d21b8: b24003e3     	orr	x3, xzr, #0x1
 a8d21bc: f94093e4     	ldr	x4, [sp, #0x120]
 a8d21c0: 2a1f03fb     	mov	w27, wzr
 a8d21c4: 88fbfc83     	casal	w27, w3, [x4]
 a8d21c8: 6b1f037f     	cmp	w27, wzr
 a8d21cc: 9a9f17e5     	cset	x5, eq
 a8d21d0: 14000009     	b	0xa8d21f4 <crosscall2+0x31a5a24>
 a8d21d4: b24003e3     	orr	x3, xzr, #0x1
 a8d21d8: f94093e4     	ldr	x4, [sp, #0x120]
 a8d21dc: 885ffc9b     	ldaxr	w27, [x4]
 a8d21e0: 6b1f037f     	cmp	w27, wzr
 a8d21e4: 54000061     	b.ne	0xa8d21f0 <crosscall2+0x31a5a20>
 a8d21e8: 881bfc83     	stlxr	w27, w3, [x4]
 a8d21ec: b5ffff9b     	cbnz	x27, 0xa8d21dc <crosscall2+0x31a5a0c>
 a8d21f0: 9a9f17e5     	cset	x5, eq
 a8d21f4: 37000085     	tbnz	w5, #0x0, 0xa8d2204 <crosscall2+0x31a5a34>
 a8d21f8: f94067e0     	ldr	x0, [sp, #0xc8]
 a8d21fc: 973572fd     	bl	0x762edf0 <_cgo_topofstack+0x8520>
 a8d2200: f94093e4     	ldr	x4, [sp, #0x120]
 a8d2204: f940a7e3     	ldr	x3, [sp, #0x148]
 a8d2208: f9402c63     	ldr	x3, [x3, #0x58]
 a8d220c: f9400063     	ldr	x3, [x3]
 a8d2210: a9439865     	ldp	x5, x6, [x3, #0x38]
 a8d2214: f9402467     	ldr	x7, [x3, #0x48]
 a8d2218: d503201f     	nop
 a8d221c: d503201f     	nop
 a8d2220: d002d27b     	adrp	x27, 0x10320000
 a8d2224: 39516368     	ldrb	w8, [x27, #0x458]
 a8d2228: 360000a8     	tbz	w8, #0x0, 0xa8d223c <crosscall2+0x31a5a6c>
 a8d222c: 92800008     	mov	x8, #-0x1               // =-1
 a8d2230: b8e80081     	ldaddal	w8, w1, [x4]
 a8d2234: 8b080021     	add	x1, x1, x8
 a8d2238: 14000006     	b	0xa8d2250 <crosscall2+0x31a5a80>
 a8d223c: 92800008     	mov	x8, #-0x1               // =-1
 a8d2240: 885ffc81     	ldaxr	w1, [x4]
 a8d2244: 8b080021     	add	x1, x1, x8
 a8d2248: 881bfc81     	stlxr	w27, w1, [x4]
 a8d224c: b5ffffbb     	cbnz	x27, 0xa8d2240 <crosscall2+0x31a5a70>
 a8d2250: f9005be5     	str	x5, [sp, #0xb0]
 a8d2254: f90083e3     	str	x3, [sp, #0x100]
 a8d2258: f9005fe7     	str	x7, [sp, #0xb8]
 a8d225c: f90037e6     	str	x6, [sp, #0x68]
 a8d2260: 34000061     	cbz	w1, 0xa8d226c <crosscall2+0x31a5a9c>
 a8d2264: f94067e0     	ldr	x0, [sp, #0xc8]
 a8d2268: 973573be     	bl	0x762f160 <_cgo_topofstack+0x8890>
 a8d226c: b27b03e0     	orr	x0, xzr, #0x20
 a8d2270: d000b061     	adrp	x1, 0xbee0000
 a8d2274: 913e0021     	add	x1, x1, #0xf80
 a8d2278: b24003e2     	orr	x2, xzr, #0x1
 a8d227c: 97338e7d     	bl	0x75b5c70 <.text+0x23c70>
 a8d2280: d000acc3     	adrp	x3, 0xbe6c000
 a8d2284: 91114063     	add	x3, x3, #0x450
 a8d2288: f9000003     	str	x3, [x0]
 a8d228c: b002d29b     	adrp	x27, 0x10323000
 a8d2290: b947d363     	ldr	w3, [x27, #0x7d0]
 a8d2294: 35000063     	cbnz	w3, 0xa8d22a0 <crosscall2+0x31a5ad0>
 a8d2298: f9405fe2     	ldr	x2, [sp, #0xb8]
 a8d229c: 14000004     	b	0xa8d22ac <crosscall2+0x31a5adc>
 a8d22a0: 973551ac     	bl	0x7626950 <_cgo_topofstack+0x80>
 a8d22a4: f9405fe2     	ldr	x2, [sp, #0xb8]
 a8d22a8: f9000322     	str	x2, [x25]
 a8d22ac: f9007fe0     	str	x0, [sp, #0xf8]
 a8d22b0: f9000402     	str	x2, [x0, #0x8]
 a8d22b4: f9405be0     	ldr	x0, [sp, #0xb0]
 a8d22b8: f94037e1     	ldr	x1, [sp, #0x68]
 a8d22bc: 97352675     	bl	0x761bc90 <.text+0x89c90>
 a8d22c0: d000dc42     	adrp	x2, 0xc45c000
 a8d22c4: 91140042     	add	x2, x2, #0x500
 a8d22c8: f9407fe8     	ldr	x8, [sp, #0xf8]
 a8d22cc: f9000902     	str	x2, [x8, #0x10]
 a8d22d0: b002d29b     	adrp	x27, 0x10323000
 a8d22d4: b947d362     	ldr	w2, [x27, #0x7d0]
 a8d22d8: 34000082     	cbz	w2, 0xa8d22e8 <crosscall2+0x31a5b18>
 a8d22dc: f9400d0b     	ldr	x11, [x8, #0x18]
 a8d22e0: 973551a0     	bl	0x7626960 <_cgo_topofstack+0x90>
 a8d22e4: a9002f20     	stp	x0, x11, [x25]
 a8d22e8: f9000d00     	str	x0, [x8, #0x18]
 a8d22ec: d503201f     	nop
 a8d22f0: aa1f03e0     	mov	x0, xzr
 a8d22f4: aa1f03e1     	mov	x1, xzr
 a8d22f8: b27f03e2     	orr	x2, xzr, #0x2
 a8d22fc: aa1f03e3     	mov	x3, xzr
 a8d2300: aa1f03e4     	mov	x4, xzr
 a8d2304: aa1f03e5     	mov	x5, xzr
 a8d2308: 90fe0126     	adrp	x6, 0x68f6000
 a8d230c: 9135f8c6     	add	x6, x6, #0xd7e
 a8d2310: b27e0fe7     	orr	x7, xzr, #0x3c
 a8d2314: aa0203e9     	mov	x9, x2
 a8d2318: aa0203ea     	mov	x10, x2
 a8d231c: 9750ae45     	bl	0x7cfdc30 <crosscall2+0x5d1460>
 a8d2320: 90fdf280     	adrp	x0, 0x6722000
 a8d2324: 91069c00     	add	x0, x0, #0x1a7
 a8d2328: b27f0be1     	orr	x1, xzr, #0xe
 a8d232c: 97371ca5     	bl	0x76995c0 <_cgo_topofstack+0x72cf0>
 a8d2330: f100003f     	cmp	x1, #0x0
 a8d2334: 9a9f07e1     	cset	x1, ne
 a8d2338: f94083e0     	ldr	x0, [sp, #0x100]
 a8d233c: 97b29d71     	bl	0x9579900 <crosscall2+0x1e4d130>
 a8d2340: aa1f03e0     	mov	x0, xzr
 a8d2344: aa1f03e1     	mov	x1, xzr
 a8d2348: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 a8d234c: 910503ff     	add	sp, sp, #0x140
 a8d2350: d65f03c0     	ret
 a8d2354: a90087e0     	stp	x0, x1, [sp, #0x8]
 a8d2358: f9000fe2     	str	x2, [sp, #0x18]
 a8d235c: 390083e3     	strb	w3, [sp, #0x20]
 a8d2360: f90017e4     	str	x4, [sp, #0x28]
 a8d2364: aa1e03e3     	mov	x3, x30
 a8d2368: 973549a6     	bl	0x7624a00 <.text+0x92a00>
 a8d236c: a94087e0     	ldp	x0, x1, [sp, #0x8]
 a8d2370: f9400fe2     	ldr	x2, [sp, #0x18]
 a8d2374: 394083e3     	ldrb	w3, [sp, #0x20]
 a8d2378: f94017e4     	ldr	x4, [sp, #0x28]
 a8d237c: 17fffdc5     	b	0xa8d1a90 <crosscall2+0x31a52c0>
