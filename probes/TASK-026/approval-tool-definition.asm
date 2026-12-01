
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 9730a30: f9400b90     	ldr	x16, [x28, #0x10]
 9730a34: d10543f1     	sub	x17, sp, #0x150
 9730a38: eb10023f     	cmp	x17, x16
 9730a3c: 54002029     	b.ls	0x9730e40 <crosscall2+0x2004670>
 9730a40: d10743f4     	sub	x20, sp, #0x1d0
 9730a44: a93ffa9d     	stp	x29, x30, [x20, #-0x8]
 9730a48: 9100029f     	mov	sp, x20
 9730a4c: d10023fd     	sub	x29, sp, #0x8
 9730a50: f900efe0     	str	x0, [sp, #0x1d8]
 9730a54: 39414005     	ldrb	w5, [x0, #0x50]
 9730a58: 36000085     	tbz	w5, #0x0, 0x9730a68 <crosscall2+0x2004298>
 9730a5c: aa1f03e1     	mov	x1, xzr
 9730a60: aa1f03e2     	mov	x2, xzr
 9730a64: 1400000f     	b	0x9730aa0 <crosscall2+0x20042d0>
 9730a68: d0016365     	adrp	x5, 0xc39e000
 9730a6c: 911920a5     	add	x5, x5, #0x648
 9730a70: f000f2a6     	adrp	x6, 0xb587000
 9730a74: 912c00c6     	add	x6, x6, #0xb00
 9730a78: a91b9be5     	stp	x5, x6, [sp, #0x1b8]
 9730a7c: b0fe93c0     	adrp	x0, 0x69a9000
 9730a80: 9114c800     	add	x0, x0, #0x532
 9730a84: d2804601     	mov	x1, #0x230              // =560
 9730a88: 9106e3e2     	add	x2, sp, #0x1b8
 9730a8c: b24003e3     	orr	x3, xzr, #0x1
 9730a90: aa0303e4     	mov	x4, x3
 9730a94: 977df34b     	bl	0x76ad7c0 <_cgo_topofstack+0x86ef0>
 9730a98: aa0003e2     	mov	x2, x0
 9730a9c: f940efe0     	ldr	x0, [sp, #0x1d8]
 9730aa0: f90033e1     	str	x1, [sp, #0x60]
 9730aa4: f9004be2     	str	x2, [sp, #0x90]
 9730aa8: f9401003     	ldr	x3, [x0, #0x20]
 9730aac: b4000183     	cbz	x3, 0x9730adc <crosscall2+0x200430c>
 9730ab0: f9400463     	ldr	x3, [x3, #0x8]
 9730ab4: b4000143     	cbz	x3, 0x9730adc <crosscall2+0x200430c>
 9730ab8: 39400063     	ldrb	w3, [x3]
 9730abc: 360000a3     	tbz	w3, #0x0, 0x9730ad0 <crosscall2+0x2004300>
 9730ac0: d28020c3     	mov	x3, #0x106              // =262
 9730ac4: 90fe92c4     	adrp	x4, 0x6988000
 9730ac8: 91052484     	add	x4, x4, #0x149
 9730acc: 14000006     	b	0x9730ae4 <crosscall2+0x2004314>
 9730ad0: aa1f03e3     	mov	x3, xzr
 9730ad4: aa1f03e4     	mov	x4, xzr
 9730ad8: 14000003     	b	0x9730ae4 <crosscall2+0x2004314>
 9730adc: aa1f03e3     	mov	x3, xzr
 9730ae0: aa1f03e4     	mov	x4, xzr
 9730ae4: f9002fe3     	str	x3, [sp, #0x58]
 9730ae8: f90047e4     	str	x4, [sp, #0x88]
 9730aec: 910463e2     	add	x2, sp, #0x118
 9730af0: a9007c5f     	stp	xzr, xzr, [x2]
 9730af4: a9017c5f     	stp	xzr, xzr, [x2, #0x10]
 9730af8: a9027c5f     	stp	xzr, xzr, [x2, #0x20]
 9730afc: a9037c5f     	stp	xzr, xzr, [x2, #0x30]
 9730b00: a9047c5f     	stp	xzr, xzr, [x2, #0x40]
 9730b04: a9057c5f     	stp	xzr, xzr, [x2, #0x50]
 9730b08: 910283e0     	add	x0, sp, #0xa0
 9730b0c: a9007c1f     	stp	xzr, xzr, [x0]
 9730b10: a9017c1f     	stp	xzr, xzr, [x0, #0x10]
 9730b14: a9027c1f     	stp	xzr, xzr, [x0, #0x20]
 9730b18: a9037c1f     	stp	xzr, xzr, [x0, #0x30]
 9730b1c: a9047c1f     	stp	xzr, xzr, [x0, #0x40]
 9730b20: a9057c1f     	stp	xzr, xzr, [x0, #0x50]
 9730b24: a9067c1f     	stp	xzr, xzr, [x0, #0x60]
 9730b28: f900381f     	str	xzr, [x0, #0x70]
 9730b2c: b24003e3     	orr	x3, xzr, #0x1
 9730b30: 3902d3e3     	strb	w3, [sp, #0xb4]
 9730b34: 3902c3e3     	strb	w3, [sp, #0xb0]
 9730b38: 3902cfe3     	strb	w3, [sp, #0xb3]
 9730b3c: 90013921     	adrp	x1, 0xbe54000
 9730b40: 912de021     	add	x1, x1, #0xb78
 9730b44: 97cb96fb     	bl	0x8a16730 <crosscall2+0x12e9f60>
 9730b48: f9003fe0     	str	x0, [sp, #0x78]
 9730b4c: f940efe3     	ldr	x3, [sp, #0x1d8]
 9730b50: f9400c64     	ldr	x4, [x3, #0x18]
 9730b54: b40003c4     	cbz	x4, 0x9730bcc <crosscall2+0x20043fc>
 9730b58: f9403c88     	ldr	x8, [x4, #0x78]
 9730b5c: b4000388     	cbz	x8, 0x9730bcc <crosscall2+0x20043fc>
 9730b60: 39400108     	ldrb	w8, [x8]
 9730b64: 36000348     	tbz	w8, #0x0, 0x9730bcc <crosscall2+0x20043fc>
 9730b68: d0fe7ec1     	adrp	x1, 0x670a000
 9730b6c: 91217421     	add	x1, x1, #0x85d
 9730b70: d28001a2     	mov	x2, #0xd                // =13
 9730b74: f0fe79e3     	adrp	x3, 0x666f000
 9730b78: 911fdc63     	add	x3, x3, #0x7f7
 9730b7c: b2400be4     	orr	x4, xzr, #0x7
 9730b80: d0fe9325     	adrp	x5, 0x6996000
 9730b84: 912f74a5     	add	x5, x5, #0xbdd
 9730b88: d2802f26     	mov	x6, #0x179              // =377
 9730b8c: aa1f03e7     	mov	x7, xzr
 9730b90: 97cd4700     	bl	0x8a82790 <crosscall2+0x1355fc0>
 9730b94: f9403fe0     	ldr	x0, [sp, #0x78]
 9730b98: b0fe82c1     	adrp	x1, 0x6789000
 9730b9c: 91340421     	add	x1, x1, #0xd01
 9730ba0: d2800262     	mov	x2, #0x13               // =19
 9730ba4: b0fe7963     	adrp	x3, 0x665d000
 9730ba8: 910cf863     	add	x3, x3, #0x33e
 9730bac: b27f07e4     	orr	x4, xzr, #0x6
 9730bb0: b0fe92c5     	adrp	x5, 0x6989000
 9730bb4: 910b98a5     	add	x5, x5, #0x2e6
 9730bb8: d28021a6     	mov	x6, #0x10d              // =269
 9730bbc: aa1f03e7     	mov	x7, xzr
 9730bc0: 97cd46f4     	bl	0x8a82790 <crosscall2+0x1355fc0>
 9730bc4: f9403fe0     	ldr	x0, [sp, #0x78]
 9730bc8: f940efe3     	ldr	x3, [sp, #0x1d8]
 9730bcc: f9400c68     	ldr	x8, [x3, #0x18]
 9730bd0: b40002c8     	cbz	x8, 0x9730c28 <crosscall2+0x2004458>
 9730bd4: f9404509     	ldr	x9, [x8, #0x88]
 9730bd8: b4000289     	cbz	x9, 0x9730c28 <crosscall2+0x2004458>
 9730bdc: 39400129     	ldrb	w9, [x9]
 9730be0: 36000249     	tbz	w9, #0x0, 0x9730c28 <crosscall2+0x2004458>
 9730be4: f9406108     	ldr	x8, [x8, #0xc0]
 9730be8: b4000068     	cbz	x8, 0x9730bf4 <crosscall2+0x2004424>
 9730bec: 39400108     	ldrb	w8, [x8]
 9730bf0: 370001c8     	tbnz	w8, #0x0, 0x9730c28 <crosscall2+0x2004458>
 9730bf4: f0fe7ec1     	adrp	x1, 0x670b000
 9730bf8: 91314821     	add	x1, x1, #0xc52
 9730bfc: d28001a2     	mov	x2, #0xd                // =13
 9730c00: f0fe79e3     	adrp	x3, 0x666f000
 9730c04: 911fdc63     	add	x3, x3, #0x7f7
 9730c08: b2400be4     	orr	x4, xzr, #0x7
 9730c0c: 90fe8f05     	adrp	x5, 0x6910000
 9730c10: 913d04a5     	add	x5, x5, #0xf41
 9730c14: d2800846     	mov	x6, #0x42               // =66
 9730c18: aa1f03e7     	mov	x7, xzr
 9730c1c: 97cd46dd     	bl	0x8a82790 <crosscall2+0x1355fc0>
 9730c20: f9403fe0     	ldr	x0, [sp, #0x78]
 9730c24: f940efe3     	ldr	x3, [sp, #0x1d8]
 9730c28: f9400c68     	ldr	x8, [x3, #0x18]
 9730c2c: b4000248     	cbz	x8, 0x9730c74 <crosscall2+0x20044a4>
 9730c30: f9404d08     	ldr	x8, [x8, #0x98]
 9730c34: b4000208     	cbz	x8, 0x9730c74 <crosscall2+0x20044a4>
 9730c38: 39400108     	ldrb	w8, [x8]
 9730c3c: 360001c8     	tbz	w8, #0x0, 0x9730c74 <crosscall2+0x20044a4>
 9730c40: d0fe8681     	adrp	x1, 0x6802000
 9730c44: 91215021     	add	x1, x1, #0x854
 9730c48: d2800342     	mov	x2, #0x1a               // =26
 9730c4c: f0fe79e3     	adrp	x3, 0x666f000
 9730c50: 91201463     	add	x3, x3, #0x805
 9730c54: b2400be4     	orr	x4, xzr, #0x7
 9730c58: f0fe9325     	adrp	x5, 0x6997000
 9730c5c: 912b0ca5     	add	x5, x5, #0xac3
 9730c60: d2803046     	mov	x6, #0x182              // =386
 9730c64: aa1f03e7     	mov	x7, xzr
 9730c68: 97cd46ca     	bl	0x8a82790 <crosscall2+0x1355fc0>
 9730c6c: f9403fe0     	ldr	x0, [sp, #0x78]
 9730c70: f940efe3     	ldr	x3, [sp, #0x1d8]
 9730c74: f9400c68     	ldr	x8, [x3, #0x18]
 9730c78: b4000248     	cbz	x8, 0x9730cc0 <crosscall2+0x20044f0>
 9730c7c: f9405108     	ldr	x8, [x8, #0xa0]
 9730c80: b4000208     	cbz	x8, 0x9730cc0 <crosscall2+0x20044f0>
 9730c84: 39400108     	ldrb	w8, [x8]
 9730c88: 360001c8     	tbz	w8, #0x0, 0x9730cc0 <crosscall2+0x20044f0>
 9730c8c: 90fe7ac1     	adrp	x1, 0x6688000
 9730c90: 91006421     	add	x1, x1, #0x19
 9730c94: b27d03e2     	orr	x2, xzr, #0x8
 9730c98: f0fe79e3     	adrp	x3, 0x666f000
 9730c9c: 911fdc63     	add	x3, x3, #0x7f7
 9730ca0: b2400be4     	orr	x4, xzr, #0x7
 9730ca4: d0fe92c5     	adrp	x5, 0x698a000
 9730ca8: 910b54a5     	add	x5, x5, #0x2d5
 9730cac: d2802266     	mov	x6, #0x113              // =275
 9730cb0: aa1f03e7     	mov	x7, xzr
 9730cb4: 97cd46b7     	bl	0x8a82790 <crosscall2+0x1355fc0>
 9730cb8: f9403fe0     	ldr	x0, [sp, #0x78]
 9730cbc: f940efe3     	ldr	x3, [sp, #0x1d8]
 9730cc0: f9400c68     	ldr	x8, [x3, #0x18]
 9730cc4: b40002a8     	cbz	x8, 0x9730d18 <crosscall2+0x2004548>
 9730cc8: f9407109     	ldr	x9, [x8, #0xe0]
 9730ccc: b4000269     	cbz	x9, 0x9730d18 <crosscall2+0x2004548>
 9730cd0: 39400129     	ldrb	w9, [x9]
 9730cd4: 36000229     	tbz	w9, #0x0, 0x9730d18 <crosscall2+0x2004548>
 9730cd8: f9405d08     	ldr	x8, [x8, #0xb8]
 9730cdc: b4000068     	cbz	x8, 0x9730ce8 <crosscall2+0x2004518>
 9730ce0: 39400108     	ldrb	w8, [x8]
 9730ce4: 370001a8     	tbnz	w8, #0x0, 0x9730d18 <crosscall2+0x2004548>
 9730ce8: f0fe7f61     	adrp	x1, 0x671f000
 9730cec: 913a8421     	add	x1, x1, #0xea1
 9730cf0: d28001a2     	mov	x2, #0xd                // =13
 9730cf4: b0fe7963     	adrp	x3, 0x665d000
 9730cf8: 910cf863     	add	x3, x3, #0x33e
 9730cfc: b27f07e4     	orr	x4, xzr, #0x6
 9730d00: 90fe9165     	adrp	x5, 0x695c000
 9730d04: 9114b4a5     	add	x5, x5, #0x52d
 9730d08: d2800ec6     	mov	x6, #0x76               // =118
 9730d0c: aa1f03e7     	mov	x7, xzr
 9730d10: 97cd46a0     	bl	0x8a82790 <crosscall2+0x1355fc0>
 9730d14: f9403fe0     	ldr	x0, [sp, #0x78]
 9730d18: 97cd45a2     	bl	0x8a823a0 <crosscall2+0x1355bd0>
 9730d1c: f90043e0     	str	x0, [sp, #0x80]
 9730d20: f9002be1     	str	x1, [sp, #0x50]
 9730d24: f940efe2     	ldr	x2, [sp, #0x1d8]
 9730d28: f9400c43     	ldr	x3, [x2, #0x18]
 9730d2c: b4000063     	cbz	x3, 0x9730d38 <crosscall2+0x2004568>
 9730d30: a9431063     	ldp	x3, x4, [x3, #0x30]
 9730d34: 14000003     	b	0x9730d40 <crosscall2+0x2004570>
 9730d38: aa1f03e4     	mov	x4, xzr
 9730d3c: aa1f03e3     	mov	x3, xzr
 9730d40: f9003be3     	str	x3, [sp, #0x70]
 9730d44: f90027e4     	str	x4, [sp, #0x48]
 9730d48: 9105e3e3     	add	x3, sp, #0x178
 9730d4c: a9007c7f     	stp	xzr, xzr, [x3]
 9730d50: a9017c7f     	stp	xzr, xzr, [x3, #0x10]
 9730d54: a9027c7f     	stp	xzr, xzr, [x3, #0x20]
 9730d58: a9037c7f     	stp	xzr, xzr, [x3, #0x30]
 9730d5c: a9408440     	ldp	x0, x1, [x2, #0x8]
 9730d60: 977babcc     	bl	0x761bc90 <.text+0x89c90>
 9730d64: d0016362     	adrp	x2, 0xc39e000
 9730d68: 91192042     	add	x2, x2, #0x648
 9730d6c: a91783e2     	stp	x2, x0, [sp, #0x178]
 9730d70: f9403be0     	ldr	x0, [sp, #0x70]
 9730d74: f94027e1     	ldr	x1, [sp, #0x48]
 9730d78: 977babc6     	bl	0x761bc90 <.text+0x89c90>
 9730d7c: d0016362     	adrp	x2, 0xc39e000
 9730d80: 91192042     	add	x2, x2, #0x648
 9730d84: a91883e2     	stp	x2, x0, [sp, #0x188]
 9730d88: f9404be0     	ldr	x0, [sp, #0x90]
 9730d8c: f94033e1     	ldr	x1, [sp, #0x60]
 9730d90: 977babc0     	bl	0x761bc90 <.text+0x89c90>
 9730d94: d0016362     	adrp	x2, 0xc39e000
 9730d98: 91192042     	add	x2, x2, #0x648
 9730d9c: a91983e2     	stp	x2, x0, [sp, #0x198]
 9730da0: f94047e0     	ldr	x0, [sp, #0x88]
 9730da4: f9402fe1     	ldr	x1, [sp, #0x58]
 9730da8: 977babba     	bl	0x761bc90 <.text+0x89c90>
 9730dac: d0016362     	adrp	x2, 0xc39e000
 9730db0: 91192042     	add	x2, x2, #0x648
 9730db4: a91a83e2     	stp	x2, x0, [sp, #0x1a8]
 9730db8: f0fe9380     	adrp	x0, 0x69a3000
 9730dbc: 91168800     	add	x0, x0, #0x5a2
 9730dc0: d2803cc1     	mov	x1, #0x1e6              // =486
 9730dc4: 9105e3e2     	add	x2, sp, #0x178
 9730dc8: b27e03e3     	orr	x3, xzr, #0x4
 9730dcc: aa0303e4     	mov	x4, x3
 9730dd0: 977df27c     	bl	0x76ad7c0 <_cgo_topofstack+0x86ef0>
 9730dd4: f90037e1     	str	x1, [sp, #0x68]
 9730dd8: f9004fe0     	str	x0, [sp, #0x98]
 9730ddc: d001b8e0     	adrp	x0, 0xce4e000
 9730de0: 91388000     	add	x0, x0, #0xe20
 9730de4: 977a0fa7     	bl	0x75b4c80 <.text+0x22c80>
 9730de8: b0fe7d22     	adrp	x2, 0x66d5000
 9730dec: 9100bc42     	add	x2, x2, #0x2f
 9730df0: d2800163     	mov	x3, #0xb                // =11
 9730df4: a9008c02     	stp	x2, x3, [x0, #0x8]
 9730df8: f94037e2     	ldr	x2, [sp, #0x68]
 9730dfc: f9001002     	str	x2, [x0, #0x20]
 9730e00: f0035f9b     	adrp	x27, 0x10323000
 9730e04: b947d362     	ldr	w2, [x27, #0x7d0]
 9730e08: 35000082     	cbnz	w2, 0x9730e18 <crosscall2+0x2004648>
 9730e0c: f9404fe1     	ldr	x1, [sp, #0x98]
 9730e10: f94043e2     	ldr	x2, [sp, #0x80]
 9730e14: 14000005     	b	0x9730e28 <crosscall2+0x2004658>
 9730e18: 977bd6d2     	bl	0x7626960 <_cgo_topofstack+0x90>
 9730e1c: f9404fe1     	ldr	x1, [sp, #0x98]
 9730e20: f94043e2     	ldr	x2, [sp, #0x80]
 9730e24: a9000b21     	stp	x1, x2, [x25]
 9730e28: f9000c01     	str	x1, [x0, #0x18]
 9730e2c: f9402be1     	ldr	x1, [sp, #0x50]
 9730e30: a9028402     	stp	x2, x1, [x0, #0x28]
 9730e34: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 9730e38: 910743ff     	add	sp, sp, #0x1d0
 9730e3c: d65f03c0     	ret
 9730e40: f90007e0     	str	x0, [sp, #0x8]
 9730e44: aa1e03e3     	mov	x3, x30
 9730e48: 977bceee     	bl	0x7624a00 <.text+0x92a00>
 9730e4c: f94007e0     	ldr	x0, [sp, #0x8]
 9730e50: 17fffef8     	b	0x9730a30 <crosscall2+0x2004260>
		...
