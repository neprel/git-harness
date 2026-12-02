
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 84d6e20: f9400b90     	ldr	x16, [x28, #0x10]
 84d6e24: eb3063ff     	cmp	sp, x16
 84d6e28: 54000389     	b.ls	0x84d6e98 <crosscall2+0xdaa6c8>
 84d6e2c: f81a0ffe     	str	x30, [sp, #-0x60]!
 84d6e30: f81f83fd     	stur	x29, [sp, #-0x8]
 84d6e34: d10023fd     	sub	x29, sp, #0x8
 84d6e38: 97c51556     	bl	0x761c390 <.text+0x8a390>
 84d6e3c: f9001fe0     	str	x0, [sp, #0x38]
 84d6e40: d503201f     	nop
 84d6e44: 10000361     	adr	x1, 0x84d6eb0 <crosscall2+0xdaa6e0>
 84d6e48: 9100c3e2     	add	x2, sp, #0x30
 84d6e4c: a9040be1     	stp	x1, x2, [sp, #0x40]
 84d6e50: f9002be0     	str	x0, [sp, #0x50]
 84d6e54: 910103e0     	add	x0, sp, #0x40
 84d6e58: f9001be0     	str	x0, [sp, #0x30]
 84d6e5c: f9401bfa     	ldr	x26, [sp, #0x30]
 84d6e60: f9400340     	ldr	x0, [x26]
 84d6e64: f00255a1     	adrp	x1, 0xcf8d000
 84d6e68: 9118a021     	add	x1, x1, #0x628
 84d6e6c: aa1f03e2     	mov	x2, xzr
 84d6e70: aa1f03e3     	mov	x3, xzr
 84d6e74: aa1f03e4     	mov	x4, xzr
 84d6e78: aa0003e5     	mov	x5, x0
 84d6e7c: f0025b40     	adrp	x0, 0xd041000
 84d6e80: 91358000     	add	x0, x0, #0xd60
 84d6e84: d63f00a0     	blr	x5
 84d6e88: f9401fe0     	ldr	x0, [sp, #0x38]
 84d6e8c: f85f83fd     	ldur	x29, [sp, #-0x8]
 84d6e90: f84607fe     	ldr	x30, [sp], #0x60
 84d6e94: d65f03c0     	ret
 84d6e98: aa1e03e3     	mov	x3, x30
 84d6e9c: 97c536d9     	bl	0x7624a00 <.text+0x92a00>
 84d6ea0: 17ffffe0     	b	0x84d6e20 <crosscall2+0xdaa650>
		...
 84d6eb0: f9400b90     	ldr	x16, [x28, #0x10]
 84d6eb4: d10483f1     	sub	x17, sp, #0x120
 84d6eb8: eb10023f     	cmp	x17, x16
 84d6ebc: 54001349     	b.ls	0x84d7124 <crosscall2+0xdaa954>
 84d6ec0: d10683f4     	sub	x20, sp, #0x1a0
 84d6ec4: a93ffa9d     	stp	x29, x30, [x20, #-0x8]
 84d6ec8: 9100029f     	mov	sp, x20
 84d6ecc: d10023fd     	sub	x29, sp, #0x8
 84d6ed0: f900dbe1     	str	x1, [sp, #0x1b0]
 84d6ed4: a91b8fe2     	stp	x2, x3, [sp, #0x1b8]
 84d6ed8: f900d7e0     	str	x0, [sp, #0x1a8]
 84d6edc: a9409744     	ldp	x4, x5, [x26, #0x8]
 84d6ee0: f9005be5     	str	x5, [sp, #0xb0]
 84d6ee4: f900cbe4     	str	x4, [sp, #0x190]
 84d6ee8: d37df066     	lsl	x6, x3, #3
 84d6eec: f90053e6     	str	x6, [sp, #0xa0]
 84d6ef0: aa1f03e7     	mov	x7, xzr
 84d6ef4: 14000004     	b	0x84d6f04 <crosscall2+0xdaa734>
 84d6ef8: f94047e1     	ldr	x1, [sp, #0x88]
 84d6efc: 91000427     	add	x7, x1, #0x1
 84d6f00: f940d7e0     	ldr	x0, [sp, #0x1a8]
 84d6f04: f90047e7     	str	x7, [sp, #0x88]
 84d6f08: f9407401     	ldr	x1, [x0, #0xe8]
 84d6f0c: f940dbe0     	ldr	x0, [sp, #0x1b0]
 84d6f10: d63f0020     	blr	x1
 84d6f14: f94047e1     	ldr	x1, [sp, #0x88]
 84d6f18: eb01001f     	cmp	x0, x1
 84d6f1c: 54000fed     	b.le	0x84d7118 <crosscall2+0xdaa948>
 84d6f20: f940d7e2     	ldr	x2, [sp, #0x1a8]
 84d6f24: f9403042     	ldr	x2, [x2, #0x60]
 84d6f28: f940dbe0     	ldr	x0, [sp, #0x1b0]
 84d6f2c: d63f0040     	blr	x2
 84d6f30: a91287e0     	stp	x0, x1, [sp, #0x128]
 84d6f34: a9138fe2     	stp	x2, x3, [sp, #0x138]
 84d6f38: a91497e4     	stp	x4, x5, [sp, #0x148]
 84d6f3c: a9159fe6     	stp	x6, x7, [sp, #0x158]
 84d6f40: a916a7e8     	stp	x8, x9, [sp, #0x168]
 84d6f44: a917afea     	stp	x10, x11, [sp, #0x178]
 84d6f48: 390623ec     	strb	w12, [sp, #0x188]
 84d6f4c: 9102e3e2     	add	x2, sp, #0xb8
 84d6f50: 9104a3e3     	add	x3, sp, #0x128
 84d6f54: ad404470     	ldp	q16, q17, [x3]
 84d6f58: ad004450     	stp	q16, q17, [x2]
 84d6f5c: ad414470     	ldp	q16, q17, [x3, #0x20]
 84d6f60: ad014450     	stp	q16, q17, [x2, #0x20]
 84d6f64: ad424470     	ldp	q16, q17, [x3, #0x40]
 84d6f68: ad024450     	stp	q16, q17, [x2, #0x40]
 84d6f6c: f9403079     	ldr	x25, [x3, #0x60]
 84d6f70: f9003059     	str	x25, [x2, #0x60]
 84d6f74: f940e3e0     	ldr	x0, [sp, #0x1c0]
 84d6f78: b50000a0     	cbnz	x0, 0x84d6f8c <crosscall2+0xdaa7bc>
 84d6f7c: aa1f03e2     	mov	x2, xzr
 84d6f80: aa1f03e1     	mov	x1, xzr
 84d6f84: aa1f03e3     	mov	x3, xzr
 84d6f88: 1400000a     	b	0x84d6fb0 <crosscall2+0xdaa7e0>
 84d6f8c: aa0003e1     	mov	x1, x0
 84d6f90: aa1f03e2     	mov	x2, xzr
 84d6f94: aa0103e3     	mov	x3, x1
 84d6f98: 9001f644     	adrp	x4, 0xc39e000
 84d6f9c: 91222084     	add	x4, x4, #0x888
 84d6fa0: aa1f03e0     	mov	x0, xzr
 84d6fa4: 97c52943     	bl	0x76214b0 <.text+0x8f4b0>
 84d6fa8: aa0103e3     	mov	x3, x1
 84d6fac: aa0003e1     	mov	x1, x0
 84d6fb0: a9090fe2     	stp	x2, x3, [sp, #0x90]
 84d6fb4: f90093e1     	str	x1, [sp, #0x120]
 84d6fb8: aa0103e0     	mov	x0, x1
 84d6fbc: f940dfe1     	ldr	x1, [sp, #0x1b8]
 84d6fc0: f94053e2     	ldr	x2, [sp, #0xa0]
 84d6fc4: 97c53f9f     	bl	0x7626e40 <_cgo_topofstack+0x570>
 84d6fc8: f9404fe3     	ldr	x3, [sp, #0x98]
 84d6fcc: 91000463     	add	x3, x3, #0x1
 84d6fd0: f9404be4     	ldr	x4, [sp, #0x90]
 84d6fd4: eb03009f     	cmp	x4, x3
 84d6fd8: 540000a3     	b.lo	0x84d6fec <crosscall2+0xdaa81c>
 84d6fdc: aa0303e1     	mov	x1, x3
 84d6fe0: f94093e0     	ldr	x0, [sp, #0x120]
 84d6fe4: aa0403e2     	mov	x2, x4
 84d6fe8: 14000008     	b	0x84d7008 <crosscall2+0xdaa838>
 84d6fec: f94093e0     	ldr	x0, [sp, #0x120]
 84d6ff0: aa0303e1     	mov	x1, x3
 84d6ff4: aa0403e2     	mov	x2, x4
 84d6ff8: b24003e3     	orr	x3, xzr, #0x1
 84d6ffc: 9001f644     	adrp	x4, 0xc39e000
 84d7000: 91222084     	add	x4, x4, #0x888
 84d7004: 97c5292b     	bl	0x76214b0 <.text+0x8f4b0>
 84d7008: f90057e0     	str	x0, [sp, #0xa8]
 84d700c: a9078be1     	stp	x1, x2, [sp, #0x78]
 84d7010: d100042d     	sub	x13, x1, #0x1
 84d7014: f94047ee     	ldr	x14, [sp, #0x88]
 84d7018: f82d780e     	str	x14, [x0, x13, lsl #3]
 84d701c: 394463ed     	ldrb	w13, [sp, #0x118]
 84d7020: 3700006d     	tbnz	w13, #0x0, 0x84d702c <crosscall2+0xdaa85c>
 84d7024: aa1f03e3     	mov	x3, xzr
 84d7028: 14000014     	b	0x84d7078 <crosscall2+0xdaa8a8>
 84d702c: a94e87e0     	ldp	x0, x1, [sp, #0xe8]
 84d7030: b0ff0b62     	adrp	x2, 0x6644000
 84d7034: 911edc42     	add	x2, x2, #0x7b7
 84d7038: b27e03e3     	orr	x3, xzr, #0x4
 84d703c: 97c64171     	bl	0x7667600 <_cgo_topofstack+0x40d30>
 84d7040: b40000a1     	cbz	x1, 0x84d7054 <crosscall2+0xdaa884>
 84d7044: f94057e0     	ldr	x0, [sp, #0xa8]
 84d7048: a9478be1     	ldp	x1, x2, [sp, #0x78]
 84d704c: aa1f03e3     	mov	x3, xzr
 84d7050: 1400000a     	b	0x84d7078 <crosscall2+0xdaa8a8>
 84d7054: a94d83e1     	ldp	x1, x0, [sp, #0xd8]
 84d7058: f9405c21     	ldr	x1, [x1, #0xb8]
 84d705c: d63f0020     	blr	x1
 84d7060: f100641f     	cmp	x0, #0x19
 84d7064: 9a9f17e1     	cset	x1, eq
 84d7068: f94057e0     	ldr	x0, [sp, #0xa8]
 84d706c: f94043e2     	ldr	x2, [sp, #0x80]
 84d7070: aa0103e3     	mov	x3, x1
 84d7074: f9403fe1     	ldr	x1, [sp, #0x78]
 84d7078: 36000183     	tbz	w3, #0x0, 0x84d70a8 <crosscall2+0xdaa8d8>
 84d707c: f940cbe5     	ldr	x5, [sp, #0x190]
 84d7080: f94000ba     	ldr	x26, [x5]
 84d7084: f9400345     	ldr	x5, [x26]
 84d7088: a94d9fe6     	ldp	x6, x7, [sp, #0xd8]
 84d708c: aa0103e3     	mov	x3, x1
 84d7090: aa0203e4     	mov	x4, x2
 84d7094: aa0703e1     	mov	x1, x7
 84d7098: aa0003e2     	mov	x2, x0
 84d709c: aa0603e0     	mov	x0, x6
 84d70a0: d63f00a0     	blr	x5
 84d70a4: 17ffff95     	b	0x84d6ef8 <crosscall2+0xdaa728>
 84d70a8: a94b87e0     	ldp	x0, x1, [sp, #0xb8]
 84d70ac: a94c8fe2     	ldp	x2, x3, [sp, #0xc8]
 84d70b0: a94d97e4     	ldp	x4, x5, [sp, #0xd8]
 84d70b4: a94e9fe6     	ldp	x6, x7, [sp, #0xe8]
 84d70b8: a94fa7e8     	ldp	x8, x9, [sp, #0xf8]
 84d70bc: a950afea     	ldp	x10, x11, [sp, #0x108]
 84d70c0: 394463ec     	ldrb	w12, [sp, #0x118]
 84d70c4: 97ffe77f     	bl	0x84d0ec0 <crosscall2+0xda46f0>
 84d70c8: b4fff181     	cbz	x1, 0x84d6ef8 <crosscall2+0xdaa728>
 84d70cc: aa0003e2     	mov	x2, x0
 84d70d0: aa0103e3     	mov	x3, x1
 84d70d4: 9001de60     	adrp	x0, 0xc0a3000
 84d70d8: 91248000     	add	x0, x0, #0x920
 84d70dc: f9405be1     	ldr	x1, [sp, #0xb0]
 84d70e0: 97c3135c     	bl	0x759be50 <.text+0x9e50>
 84d70e4: a94797e4     	ldp	x4, x5, [sp, #0x78]
 84d70e8: a9009404     	stp	x4, x5, [x0, #0x8]
 84d70ec: 9003f27b     	adrp	x27, 0x10323000
 84d70f0: b947d364     	ldr	w4, [x27, #0x7d0]
 84d70f4: 35000064     	cbnz	w4, 0x84d7100 <crosscall2+0xdaa930>
 84d70f8: f94057e2     	ldr	x2, [sp, #0xa8]
 84d70fc: 14000005     	b	0x84d7110 <crosscall2+0xdaa940>
 84d7100: f9400001     	ldr	x1, [x0]
 84d7104: 97c53e17     	bl	0x7626960 <_cgo_topofstack+0x90>
 84d7108: f94057e2     	ldr	x2, [sp, #0xa8]
 84d710c: a9000722     	stp	x2, x1, [x25]
 84d7110: f9000002     	str	x2, [x0]
 84d7114: 17ffff79     	b	0x84d6ef8 <crosscall2+0xdaa728>
 84d7118: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 84d711c: 910683ff     	add	sp, sp, #0x1a0
 84d7120: d65f03c0     	ret
 84d7124: a90087e0     	stp	x0, x1, [sp, #0x8]
 84d7128: a9018fe2     	stp	x2, x3, [sp, #0x18]
 84d712c: f90017e4     	str	x4, [sp, #0x28]
 84d7130: aa1e03e3     	mov	x3, x30
 84d7134: 97c53613     	bl	0x7624980 <.text+0x92980>
 84d7138: a94087e0     	ldp	x0, x1, [sp, #0x8]
 84d713c: a9418fe2     	ldp	x2, x3, [sp, #0x18]
 84d7140: f94017e4     	ldr	x4, [sp, #0x28]
 84d7144: 17ffff5b     	b	0x84d6eb0 <crosscall2+0xdaa6e0>
		...
