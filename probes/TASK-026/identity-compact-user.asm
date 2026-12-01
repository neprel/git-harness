
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 95e2d10: f9400b90     	ldr	x16, [x28, #0x10]
 95e2d14: eb3063ff     	cmp	sp, x16
 95e2d18: 54000389     	b.ls	0x95e2d88 <crosscall2+0x1eb65b8>
 95e2d1c: f81d0ffe     	str	x30, [sp, #-0x30]!
 95e2d20: f81f83fd     	stur	x29, [sp, #-0x8]
 95e2d24: d10023fd     	sub	x29, sp, #0x8
 95e2d28: b4000140     	cbz	x0, 0x95e2d50 <crosscall2+0x1eb6580>
 95e2d2c: a9459003     	ldp	x3, x4, [x0, #0x58]
 95e2d30: f001ce85     	adrp	x5, 0xcfb5000
 95e2d34: 912b40a5     	add	x5, x5, #0xad0
 95e2d38: eb05007f     	cmp	x3, x5
 95e2d3c: 54000040     	b.eq	0x95e2d44 <crosscall2+0x1eb6574>
 95e2d40: aa1f03e4     	mov	x4, xzr
 95e2d44: 54000061     	b.ne	0x95e2d50 <crosscall2+0x1eb6580>
 95e2d48: f9400083     	ldr	x3, [x4]
 95e2d4c: 14000002     	b	0x95e2d54 <crosscall2+0x1eb6584>
 95e2d50: aa1f03e3     	mov	x3, xzr
 95e2d54: b4000083     	cbz	x3, 0x95e2d64 <crosscall2+0x1eb6594>
 95e2d58: a9408460     	ldp	x0, x1, [x3, #0x8]
 95e2d5c: f9400c62     	ldr	x2, [x3, #0x18]
 95e2d60: 14000004     	b	0x95e2d70 <crosscall2+0x1eb65a0>
 95e2d64: aa1f03e2     	mov	x2, xzr
 95e2d68: aa1f03e1     	mov	x1, xzr
 95e2d6c: aa1f03e0     	mov	x0, xzr
 95e2d70: 97b93b20     	bl	0x84319f0 <crosscall2+0xd05220>
 95e2d74: f100001f     	cmp	x0, #0x0
 95e2d78: 9a9f07e0     	cset	x0, ne
 95e2d7c: f85f83fd     	ldur	x29, [sp, #-0x8]
 95e2d80: f84307fe     	ldr	x30, [sp], #0x30
 95e2d84: d65f03c0     	ret
 95e2d88: f90007e0     	str	x0, [sp, #0x8]
 95e2d8c: aa1e03e3     	mov	x3, x30
 95e2d90: 9781071c     	bl	0x7624a00 <.text+0x92a00>
 95e2d94: f94007e0     	ldr	x0, [sp, #0x8]
 95e2d98: 17ffffde     	b	0x95e2d10 <crosscall2+0x1eb6540>
 95e2d9c: 00000000     	udf	#0x0
 95e2da0: f9400b90     	ldr	x16, [x28, #0x10]
 95e2da4: eb3063ff     	cmp	sp, x16
 95e2da8: 540006a9     	b.ls	0x95e2e7c <crosscall2+0x1eb66ac>
 95e2dac: f81e0ffe     	str	x30, [sp, #-0x20]!
 95e2db0: f81f83fd     	stur	x29, [sp, #-0x8]
 95e2db4: d10023fd     	sub	x29, sp, #0x8
 95e2db8: f90017e0     	str	x0, [sp, #0x28]
 95e2dbc: b7f801c3     	tbnz	x3, #0x3f, 0x95e2df4 <crosscall2+0x1eb6624>
 95e2dc0: eb03003f     	cmp	x1, x3
 95e2dc4: 5400018d     	b.le	0x95e2df4 <crosscall2+0x1eb6624>
 95e2dc8: f90023e3     	str	x3, [sp, #0x40]
 95e2dcc: f90017e0     	str	x0, [sp, #0x28]
 95e2dd0: f8637800     	ldr	x0, [x0, x3, lsl #3]
 95e2dd4: 97ffffcf     	bl	0x95e2d10 <crosscall2+0x1eb6540>
 95e2dd8: 360000a0     	tbz	w0, #0x0, 0x95e2dec <crosscall2+0x1eb661c>
 95e2ddc: aa1f03e1     	mov	x1, xzr
 95e2de0: f94023e2     	ldr	x2, [sp, #0x40]
 95e2de4: f94017e3     	ldr	x3, [sp, #0x28]
 95e2de8: 1400000b     	b	0x95e2e14 <crosscall2+0x1eb6644>
 95e2dec: aa1f03e0     	mov	x0, xzr
 95e2df0: 14000005     	b	0x95e2e04 <crosscall2+0x1eb6634>
 95e2df4: aa1f03e0     	mov	x0, xzr
 95e2df8: f85f83fd     	ldur	x29, [sp, #-0x8]
 95e2dfc: f84207fe     	ldr	x30, [sp], #0x20
 95e2e00: d65f03c0     	ret
 95e2e04: f85f83fd     	ldur	x29, [sp, #-0x8]
 95e2e08: f84207fe     	ldr	x30, [sp], #0x20
 95e2e0c: d65f03c0     	ret
 95e2e10: 91000421     	add	x1, x1, #0x1
 95e2e14: eb01005f     	cmp	x2, x1
 95e2e18: 540002ed     	b.le	0x95e2e74 <crosscall2+0x1eb66a4>
 95e2e1c: f8617864     	ldr	x4, [x3, x1, lsl #3]
 95e2e20: b4000144     	cbz	x4, 0x95e2e48 <crosscall2+0x1eb6678>
 95e2e24: a9459885     	ldp	x5, x6, [x4, #0x58]
 95e2e28: 9001cea7     	adrp	x7, 0xcfb6000
 95e2e2c: 9114c0e7     	add	x7, x7, #0x530
 95e2e30: eb0700bf     	cmp	x5, x7
 95e2e34: 54000040     	b.eq	0x95e2e3c <crosscall2+0x1eb666c>
 95e2e38: aa1f03e6     	mov	x6, xzr
 95e2e3c: 540000a1     	b.ne	0x95e2e50 <crosscall2+0x1eb6680>
 95e2e40: f94000c5     	ldr	x5, [x6]
 95e2e44: 14000004     	b	0x95e2e54 <crosscall2+0x1eb6684>
 95e2e48: 9001cea7     	adrp	x7, 0xcfb6000
 95e2e4c: 9114c0e7     	add	x7, x7, #0x530
 95e2e50: aa1f03e5     	mov	x5, xzr
 95e2e54: b4fffde5     	cbz	x5, 0x95e2e10 <crosscall2+0x1eb6640>
 95e2e58: b4000064     	cbz	x4, 0x95e2e64 <crosscall2+0x1eb6694>
 95e2e5c: b9800c84     	ldrsw	x4, [x4, #0xc]
 95e2e60: 14000002     	b	0x95e2e68 <crosscall2+0x1eb6698>
 95e2e64: aa1f03e4     	mov	x4, xzr
 95e2e68: 71000c9f     	cmp	w4, #0x3
 95e2e6c: 54fffd21     	b.ne	0x95e2e10 <crosscall2+0x1eb6640>
 95e2e70: eb01005f     	cmp	x2, x1
 95e2e74: 9a9fd7e0     	cset	x0, gt
 95e2e78: 17ffffe3     	b	0x95e2e04 <crosscall2+0x1eb6634>
 95e2e7c: a90087e0     	stp	x0, x1, [sp, #0x8]
 95e2e80: a9018fe2     	stp	x2, x3, [sp, #0x18]
 95e2e84: aa1e03e3     	mov	x3, x30
 95e2e88: 978106de     	bl	0x7624a00 <.text+0x92a00>
 95e2e8c: a94087e0     	ldp	x0, x1, [sp, #0x8]
 95e2e90: a9418fe2     	ldp	x2, x3, [sp, #0x18]
 95e2e94: 17ffffc3     	b	0x95e2da0 <crosscall2+0x1eb65d0>
		...
