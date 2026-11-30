
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 acd68f0: f9400b90     	ldr	x16, [x28, #0x10]
 acd68f4: eb3063ff     	cmp	sp, x16
 acd68f8: 540075c9     	b.ls	0xacd77b0 <crosscall2+0x35aafe0>
 acd68fc: f81a0ffe     	str	x30, [sp, #-0x60]!
 acd6900: f81f83fd     	stur	x29, [sp, #-0x8]
 acd6904: d10023fd     	sub	x29, sp, #0x8
 acd6908: 9725e592     	bl	0x764ff50 <_cgo_topofstack+0x29680>
 acd690c: 97a2793d     	bl	0x9574e00 <crosscall2+0x1e48630>
 acd6910: d503201f     	nop
 acd6914: f0014e3b     	adrp	x27, 0xd69d000
 acd6918: f907bb7f     	str	xzr, [x27, #0xf70]
 acd691c: b002b27b     	adrp	x27, 0x10323000
 acd6920: b947d360     	ldr	w0, [x27, #0x7d0]
 acd6924: 340000a0     	cbz	w0, 0xacd6938 <crosscall2+0x35aa168>
 acd6928: f0014e3b     	adrp	x27, 0xd69d000
 acd692c: f947b767     	ldr	x7, [x27, #0xf68]
 acd6930: 97254008     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd6934: f9000327     	str	x7, [x25]
 acd6938: f0014e3b     	adrp	x27, 0xd69d000
 acd693c: f907b77f     	str	xzr, [x27, #0xf68]
 acd6940: 90014d5b     	adrp	x27, 0xd67e000
 acd6944: f9448360     	ldr	x0, [x27, #0x900]
 acd6948: 90011981     	adrp	x1, 0xd006000
 acd694c: 91044021     	add	x1, x1, #0x110
 acd6950: f0014e22     	adrp	x2, 0xd69d000
 acd6954: 913da042     	add	x2, x2, #0xf68
 acd6958: b0fdcbc3     	adrp	x3, 0x664f000
 acd695c: 91158063     	add	x3, x3, #0x560
 acd6960: d28000a4     	mov	x4, #0x5                // =5
 acd6964: 90fde105     	adrp	x5, 0x68f6000
 acd6968: 911348a5     	add	x5, x5, #0x4d2
 acd696c: b27e0fe6     	orr	x6, xzr, #0x3c
 acd6970: 9728c5c0     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd6974: d503201f     	nop
 acd6978: f0014e3b     	adrp	x27, 0xd69d000
 acd697c: f907bb7f     	str	xzr, [x27, #0xf70]
 acd6980: b002b27b     	adrp	x27, 0x10323000
 acd6984: b947d367     	ldr	w7, [x27, #0x7d0]
 acd6988: 340000a7     	cbz	w7, 0xacd699c <crosscall2+0x35aa1cc>
 acd698c: f0014e3b     	adrp	x27, 0xd69d000
 acd6990: f947b767     	ldr	x7, [x27, #0xf68]
 acd6994: 97253fef     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd6998: f9000327     	str	x7, [x25]
 acd699c: f0014e3b     	adrp	x27, 0xd69d000
 acd69a0: f907b77f     	str	xzr, [x27, #0xf68]
 acd69a4: 90014d5b     	adrp	x27, 0xd67e000
 acd69a8: f9448360     	ldr	x0, [x27, #0x900]
 acd69ac: 90011981     	adrp	x1, 0xd006000
 acd69b0: 91044021     	add	x1, x1, #0x110
 acd69b4: f0014e22     	adrp	x2, 0xd69d000
 acd69b8: 913da042     	add	x2, x2, #0xf68
 acd69bc: d0fe2a83     	adrp	x3, 0x7228000
 acd69c0: 91046063     	add	x3, x3, #0x118
 acd69c4: b24003e4     	orr	x4, xzr, #0x1
 acd69c8: b0fdd7e5     	adrp	x5, 0x67d3000
 acd69cc: 9116b0a5     	add	x5, x5, #0x5ac
 acd69d0: d28002e6     	mov	x6, #0x17               // =23
 acd69d4: 9728c5a7     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd69d8: d503201f     	nop
 acd69dc: f0014e3b     	adrp	x27, 0xd69d000
 acd69e0: f907bb7f     	str	xzr, [x27, #0xf70]
 acd69e4: b002b27b     	adrp	x27, 0x10323000
 acd69e8: b947d367     	ldr	w7, [x27, #0x7d0]
 acd69ec: 340000a7     	cbz	w7, 0xacd6a00 <crosscall2+0x35aa230>
 acd69f0: f0014e3b     	adrp	x27, 0xd69d000
 acd69f4: f947b767     	ldr	x7, [x27, #0xf68]
 acd69f8: 97253fd6     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd69fc: f9000327     	str	x7, [x25]
 acd6a00: f0014e3b     	adrp	x27, 0xd69d000
 acd6a04: f907b77f     	str	xzr, [x27, #0xf68]
 acd6a08: 90014d5b     	adrp	x27, 0xd67e000
 acd6a0c: f9448360     	ldr	x0, [x27, #0x900]
 acd6a10: 90011981     	adrp	x1, 0xd006000
 acd6a14: 91044021     	add	x1, x1, #0x110
 acd6a18: f0014e22     	adrp	x2, 0xd69d000
 acd6a1c: 913da042     	add	x2, x2, #0xf68
 acd6a20: f0fdcc23     	adrp	x3, 0x665d000
 acd6a24: 910ad063     	add	x3, x3, #0x2b4
 acd6a28: b27f07e4     	orr	x4, xzr, #0x6
 acd6a2c: 90fdd465     	adrp	x5, 0x6762000
 acd6a30: 912e94a5     	add	x5, x5, #0xba5
 acd6a34: d2800226     	mov	x6, #0x11               // =17
 acd6a38: 9728c58e     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd6a3c: d503201f     	nop
 acd6a40: f0014e3b     	adrp	x27, 0xd69d000
 acd6a44: f907a37f     	str	xzr, [x27, #0xf40]
 acd6a48: 90014d5b     	adrp	x27, 0xd67e000
 acd6a4c: f9448360     	ldr	x0, [x27, #0x900]
 acd6a50: 90011981     	adrp	x1, 0xd006000
 acd6a54: 9105c021     	add	x1, x1, #0x170
 acd6a58: f0014e22     	adrp	x2, 0xd69d000
 acd6a5c: 913d0042     	add	x2, x2, #0xf40
 acd6a60: f0fdd183     	adrp	x3, 0x6709000
 acd6a64: 913adc63     	add	x3, x3, #0xeb7
 acd6a68: d28001a4     	mov	x4, #0xd                // =13
 acd6a6c: d0fde1e5     	adrp	x5, 0x6914000
 acd6a70: 9122d0a5     	add	x5, x5, #0x8b4
 acd6a74: d2800886     	mov	x6, #0x44               // =68
 acd6a78: 9728c57e     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd6a7c: d503201f     	nop
 acd6a80: b27e03e7     	orr	x7, xzr, #0x4
 acd6a84: 90014e5b     	adrp	x27, 0xd69e000
 acd6a88: f9004767     	str	x7, [x27, #0x88]
 acd6a8c: b002b27b     	adrp	x27, 0x10323000
 acd6a90: b947d367     	ldr	w7, [x27, #0x7d0]
 acd6a94: 340000a7     	cbz	w7, 0xacd6aa8 <crosscall2+0x35aa2d8>
 acd6a98: 90014e5b     	adrp	x27, 0xd69e000
 acd6a9c: f9404367     	ldr	x7, [x27, #0x80]
 acd6aa0: 97253fac     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd6aa4: f9000327     	str	x7, [x25]
 acd6aa8: d0fdcb67     	adrp	x7, 0x6644000
 acd6aac: 91142ce7     	add	x7, x7, #0x50b
 acd6ab0: 90014e5b     	adrp	x27, 0xd69e000
 acd6ab4: f9004367     	str	x7, [x27, #0x80]
 acd6ab8: 90014d5b     	adrp	x27, 0xd67e000
 acd6abc: f9448360     	ldr	x0, [x27, #0x900]
 acd6ac0: 90011981     	adrp	x1, 0xd006000
 acd6ac4: 91044021     	add	x1, x1, #0x110
 acd6ac8: 90014e42     	adrp	x2, 0xd69e000
 acd6acc: 91020042     	add	x2, x2, #0x80
 acd6ad0: f0fdd183     	adrp	x3, 0x6709000
 acd6ad4: 913b1063     	add	x3, x3, #0xec4
 acd6ad8: d28001a4     	mov	x4, #0xd                // =13
 acd6adc: b0fde025     	adrp	x5, 0x68db000
 acd6ae0: 911150a5     	add	x5, x5, #0x454
 acd6ae4: d28006c6     	mov	x6, #0x36               // =54
 acd6ae8: 9728c562     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd6aec: d503201f     	nop
 acd6af0: b27e03e7     	orr	x7, xzr, #0x4
 acd6af4: 90014e5b     	adrp	x27, 0xd69e000
 acd6af8: f9004f67     	str	x7, [x27, #0x98]
 acd6afc: b002b27b     	adrp	x27, 0x10323000
 acd6b00: b947d367     	ldr	w7, [x27, #0x7d0]
 acd6b04: 340000a7     	cbz	w7, 0xacd6b18 <crosscall2+0x35aa348>
 acd6b08: 90014e5b     	adrp	x27, 0xd69e000
 acd6b0c: f9404b67     	ldr	x7, [x27, #0x90]
 acd6b10: 97253f90     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd6b14: f9000327     	str	x7, [x25]
 acd6b18: d0fdcb67     	adrp	x7, 0x6644000
 acd6b1c: 91142ce7     	add	x7, x7, #0x50b
 acd6b20: 90014e5b     	adrp	x27, 0xd69e000
 acd6b24: f9004b67     	str	x7, [x27, #0x90]
 acd6b28: 90014d5b     	adrp	x27, 0xd67e000
 acd6b2c: f9448360     	ldr	x0, [x27, #0x900]
 acd6b30: 90011981     	adrp	x1, 0xd006000
 acd6b34: 91044021     	add	x1, x1, #0x110
 acd6b38: 90014e42     	adrp	x2, 0xd69e000
 acd6b3c: 91024042     	add	x2, x2, #0x90
 acd6b40: d0fdd0c3     	adrp	x3, 0x66f0000
 acd6b44: 911e1863     	add	x3, x3, #0x786
 acd6b48: b27e07e4     	orr	x4, xzr, #0xc
 acd6b4c: 90fde4e5     	adrp	x5, 0x6972000
 acd6b50: 913d24a5     	add	x5, x5, #0xf49
 acd6b54: d2801566     	mov	x6, #0xab               // =171
 acd6b58: 9728c546     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd6b5c: d503201f     	nop
 acd6b60: 90014e5b     	adrp	x27, 0xd69e000
 acd6b64: f900577f     	str	xzr, [x27, #0xa8]
 acd6b68: b002b27b     	adrp	x27, 0x10323000
 acd6b6c: b947d367     	ldr	w7, [x27, #0x7d0]
 acd6b70: 340000a7     	cbz	w7, 0xacd6b84 <crosscall2+0x35aa3b4>
 acd6b74: 90014e5b     	adrp	x27, 0xd69e000
 acd6b78: f9405367     	ldr	x7, [x27, #0xa0]
 acd6b7c: 97253f75     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd6b80: f9000327     	str	x7, [x25]
 acd6b84: 90014e5b     	adrp	x27, 0xd69e000
 acd6b88: f900537f     	str	xzr, [x27, #0xa0]
 acd6b8c: 90014d5b     	adrp	x27, 0xd67e000
 acd6b90: f9448360     	ldr	x0, [x27, #0x900]
 acd6b94: 90011981     	adrp	x1, 0xd006000
 acd6b98: 91044021     	add	x1, x1, #0x110
 acd6b9c: 90014e42     	adrp	x2, 0xd69e000
 acd6ba0: 91028042     	add	x2, x2, #0xa0
 acd6ba4: d0fdcfe3     	adrp	x3, 0x66d4000
 acd6ba8: 9132fc63     	add	x3, x3, #0xcbf
 acd6bac: d2800164     	mov	x4, #0xb                // =11
 acd6bb0: 90fde485     	adrp	x5, 0x6966000
 acd6bb4: 912a70a5     	add	x5, x5, #0xa9c
 acd6bb8: d2801106     	mov	x6, #0x88               // =136
 acd6bbc: 9728c52d     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd6bc0: d503201f     	nop
 acd6bc4: 90014e5b     	adrp	x27, 0xd69e000
 acd6bc8: f900137f     	str	xzr, [x27, #0x20]
 acd6bcc: b002b27b     	adrp	x27, 0x10323000
 acd6bd0: b947d367     	ldr	w7, [x27, #0x7d0]
 acd6bd4: 340000a7     	cbz	w7, 0xacd6be8 <crosscall2+0x35aa418>
 acd6bd8: 90014e5b     	adrp	x27, 0xd69e000
 acd6bdc: f9400f67     	ldr	x7, [x27, #0x18]
 acd6be0: 97253f5c     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd6be4: f9000327     	str	x7, [x25]
 acd6be8: 90014e5b     	adrp	x27, 0xd69e000
 acd6bec: f9000f7f     	str	xzr, [x27, #0x18]
 acd6bf0: 90014d5b     	adrp	x27, 0xd67e000
 acd6bf4: f9448360     	ldr	x0, [x27, #0x900]
 acd6bf8: 90011981     	adrp	x1, 0xd006000
 acd6bfc: 91044021     	add	x1, x1, #0x110
 acd6c00: 90014e42     	adrp	x2, 0xd69e000
 acd6c04: 91006042     	add	x2, x2, #0x18
 acd6c08: b0fdcbc3     	adrp	x3, 0x664f000
 acd6c0c: 91162063     	add	x3, x3, #0x588
 acd6c10: d28000a4     	mov	x4, #0x5                // =5
 acd6c14: b0fddbc5     	adrp	x5, 0x684f000
 acd6c18: 910744a5     	add	x5, x5, #0x1d1
 acd6c1c: d2800426     	mov	x6, #0x21               // =33
 acd6c20: 9728c514     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd6c24: d503201f     	nop
 acd6c28: 90014e5b     	adrp	x27, 0xd69e000
 acd6c2c: f9001b7f     	str	xzr, [x27, #0x30]
 acd6c30: b002b27b     	adrp	x27, 0x10323000
 acd6c34: b947d367     	ldr	w7, [x27, #0x7d0]
 acd6c38: 340000a7     	cbz	w7, 0xacd6c4c <crosscall2+0x35aa47c>
 acd6c3c: 90014e5b     	adrp	x27, 0xd69e000
 acd6c40: f9401767     	ldr	x7, [x27, #0x28]
 acd6c44: 97253f43     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd6c48: f9000327     	str	x7, [x25]
 acd6c4c: 90014e5b     	adrp	x27, 0xd69e000
 acd6c50: f900177f     	str	xzr, [x27, #0x28]
 acd6c54: 90014d5b     	adrp	x27, 0xd67e000
 acd6c58: f9448360     	ldr	x0, [x27, #0x900]
 acd6c5c: 90011981     	adrp	x1, 0xd006000
 acd6c60: 91044021     	add	x1, x1, #0x110
 acd6c64: 90014e42     	adrp	x2, 0xd69e000
 acd6c68: 9100a042     	add	x2, x2, #0x28
 acd6c6c: f0fdcc23     	adrp	x3, 0x665d000
 acd6c70: 910b9063     	add	x3, x3, #0x2e4
 acd6c74: b27f07e4     	orr	x4, xzr, #0x6
 acd6c78: d0fde245     	adrp	x5, 0x6920000
 acd6c7c: 912aeca5     	add	x5, x5, #0xabb
 acd6c80: d2800906     	mov	x6, #0x48               // =72
 acd6c84: 9728c4fb     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd6c88: d503201f     	nop
 acd6c8c: f0014e3b     	adrp	x27, 0xd69d000
 acd6c90: f907af7f     	str	xzr, [x27, #0xf58]
 acd6c94: b002b27b     	adrp	x27, 0x10323000
 acd6c98: b947d367     	ldr	w7, [x27, #0x7d0]
 acd6c9c: 340000a7     	cbz	w7, 0xacd6cb0 <crosscall2+0x35aa4e0>
 acd6ca0: f0014e3b     	adrp	x27, 0xd69d000
 acd6ca4: f947ab67     	ldr	x7, [x27, #0xf50]
 acd6ca8: 97253f2a     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd6cac: f9000327     	str	x7, [x25]
 acd6cb0: f0014e3b     	adrp	x27, 0xd69d000
 acd6cb4: f907ab7f     	str	xzr, [x27, #0xf50]
 acd6cb8: 90014d5b     	adrp	x27, 0xd67e000
 acd6cbc: f9448360     	ldr	x0, [x27, #0x900]
 acd6cc0: 90011981     	adrp	x1, 0xd006000
 acd6cc4: 91044021     	add	x1, x1, #0x110
 acd6cc8: f0014e22     	adrp	x2, 0xd69d000
 acd6ccc: 913d4042     	add	x2, x2, #0xf50
 acd6cd0: b0fdcbc3     	adrp	x3, 0x664f000
 acd6cd4: 91163463     	add	x3, x3, #0x58d
 acd6cd8: d28000a4     	mov	x4, #0x5                // =5
 acd6cdc: b0fddbc5     	adrp	x5, 0x684f000
 acd6ce0: 9107c8a5     	add	x5, x5, #0x1f2
 acd6ce4: d2800426     	mov	x6, #0x21               // =33
 acd6ce8: 9728c4e2     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd6cec: d503201f     	nop
 acd6cf0: f0014e3b     	adrp	x27, 0xd69d000
 acd6cf4: f907cf7f     	str	xzr, [x27, #0xf98]
 acd6cf8: b002b27b     	adrp	x27, 0x10323000
 acd6cfc: b947d367     	ldr	w7, [x27, #0x7d0]
 acd6d00: 340000a7     	cbz	w7, 0xacd6d14 <crosscall2+0x35aa544>
 acd6d04: f0014e3b     	adrp	x27, 0xd69d000
 acd6d08: f947cb67     	ldr	x7, [x27, #0xf90]
 acd6d0c: 97253f11     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd6d10: f9000327     	str	x7, [x25]
 acd6d14: f0014e3b     	adrp	x27, 0xd69d000
 acd6d18: f907cb7f     	str	xzr, [x27, #0xf90]
 acd6d1c: 90014d5b     	adrp	x27, 0xd67e000
 acd6d20: f9448360     	ldr	x0, [x27, #0x900]
 acd6d24: 90011981     	adrp	x1, 0xd006000
 acd6d28: 91044021     	add	x1, x1, #0x110
 acd6d2c: f0014e22     	adrp	x2, 0xd69d000
 acd6d30: 913e4042     	add	x2, x2, #0xf90
 acd6d34: d0fdd0c3     	adrp	x3, 0x66f0000
 acd6d38: 911e4863     	add	x3, x3, #0x792
 acd6d3c: b27e07e4     	orr	x4, xzr, #0xc
 acd6d40: f0fddc85     	adrp	x5, 0x6869000
 acd6d44: 913b18a5     	add	x5, x5, #0xec6
 acd6d48: d2800486     	mov	x6, #0x24               // =36
 acd6d4c: 9728c4c9     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd6d50: d503201f     	nop
 acd6d54: f0014e3b     	adrp	x27, 0xd69d000
 acd6d58: f907cf7f     	str	xzr, [x27, #0xf98]
 acd6d5c: b002b27b     	adrp	x27, 0x10323000
 acd6d60: b947d367     	ldr	w7, [x27, #0x7d0]
 acd6d64: 340000a7     	cbz	w7, 0xacd6d78 <crosscall2+0x35aa5a8>
 acd6d68: f0014e3b     	adrp	x27, 0xd69d000
 acd6d6c: f947cb67     	ldr	x7, [x27, #0xf90]
 acd6d70: 97253ef8     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd6d74: f9000327     	str	x7, [x25]
 acd6d78: f0014e3b     	adrp	x27, 0xd69d000
 acd6d7c: f907cb7f     	str	xzr, [x27, #0xf90]
 acd6d80: 90014d5b     	adrp	x27, 0xd67e000
 acd6d84: f9448360     	ldr	x0, [x27, #0x900]
 acd6d88: 90011981     	adrp	x1, 0xd006000
 acd6d8c: 91044021     	add	x1, x1, #0x110
 acd6d90: f0014e22     	adrp	x2, 0xd69d000
 acd6d94: 913e4042     	add	x2, x2, #0xf90
 acd6d98: f0fdcc23     	adrp	x3, 0x665d000
 acd6d9c: 910ba863     	add	x3, x3, #0x2ea
 acd6da0: b27f07e4     	orr	x4, xzr, #0x6
 acd6da4: f0fdd865     	adrp	x5, 0x67e5000
 acd6da8: 913c08a5     	add	x5, x5, #0xf02
 acd6dac: b27d07e6     	orr	x6, xzr, #0x18
 acd6db0: 9728c4b0     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd6db4: d503201f     	nop
 acd6db8: f0014e3b     	adrp	x27, 0xd69d000
 acd6dbc: f907cf7f     	str	xzr, [x27, #0xf98]
 acd6dc0: b002b27b     	adrp	x27, 0x10323000
 acd6dc4: b947d367     	ldr	w7, [x27, #0x7d0]
 acd6dc8: 340000a7     	cbz	w7, 0xacd6ddc <crosscall2+0x35aa60c>
 acd6dcc: f0014e3b     	adrp	x27, 0xd69d000
 acd6dd0: f947cb67     	ldr	x7, [x27, #0xf90]
 acd6dd4: 97253edf     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd6dd8: f9000327     	str	x7, [x25]
 acd6ddc: f0014e3b     	adrp	x27, 0xd69d000
 acd6de0: f907cb7f     	str	xzr, [x27, #0xf90]
 acd6de4: 90014d5b     	adrp	x27, 0xd67e000
 acd6de8: f9448360     	ldr	x0, [x27, #0x900]
 acd6dec: 90011981     	adrp	x1, 0xd006000
 acd6df0: 91044021     	add	x1, x1, #0x110
 acd6df4: f0014e22     	adrp	x2, 0xd69d000
 acd6df8: 913e4042     	add	x2, x2, #0xf90
 acd6dfc: b0fe29e3     	adrp	x3, 0x7213000
 acd6e00: 912d4063     	add	x3, x3, #0xb50
 acd6e04: b24003e4     	orr	x4, xzr, #0x1
 acd6e08: f0fddac5     	adrp	x5, 0x6831000
 acd6e0c: 911110a5     	add	x5, x5, #0x444
 acd6e10: b27f0fe6     	orr	x6, xzr, #0x1e
 acd6e14: 9728c497     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd6e18: d503201f     	nop
 acd6e1c: f0014e3b     	adrp	x27, 0xd69d000
 acd6e20: 393ec37f     	strb	wzr, [x27, #0xfb0]
 acd6e24: 90014d5b     	adrp	x27, 0xd67e000
 acd6e28: f9448360     	ldr	x0, [x27, #0x900]
 acd6e2c: 90011981     	adrp	x1, 0xd006000
 acd6e30: 91038021     	add	x1, x1, #0xe0
 acd6e34: f0014e22     	adrp	x2, 0xd69d000
 acd6e38: 913ec042     	add	x2, x2, #0xfb0
 acd6e3c: b0fdcd83     	adrp	x3, 0x6687000
 acd6e40: 91026463     	add	x3, x3, #0x99
 acd6e44: b27d03e4     	orr	x4, xzr, #0x8
 acd6e48: 90fddce5     	adrp	x5, 0x6872000
 acd6e4c: 910f3ca5     	add	x5, x5, #0x3cf
 acd6e50: d28004a6     	mov	x6, #0x25               // =37
 acd6e54: 9728c487     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd6e58: d503201f     	nop
 acd6e5c: f0014e3b     	adrp	x27, 0xd69d000
 acd6e60: 393ec37f     	strb	wzr, [x27, #0xfb0]
 acd6e64: 90014d5b     	adrp	x27, 0xd67e000
 acd6e68: f9448360     	ldr	x0, [x27, #0x900]
 acd6e6c: 90011981     	adrp	x1, 0xd006000
 acd6e70: 91038021     	add	x1, x1, #0xe0
 acd6e74: f0014e22     	adrp	x2, 0xd69d000
 acd6e78: 913ec042     	add	x2, x2, #0xfb0
 acd6e7c: b0fe29e3     	adrp	x3, 0x7213000
 acd6e80: 912d6063     	add	x3, x3, #0xb58
 acd6e84: b24003e4     	orr	x4, xzr, #0x1
 acd6e88: f0fdd945     	adrp	x5, 0x6801000
 acd6e8c: 913090a5     	add	x5, x5, #0xc24
 acd6e90: d2800346     	mov	x6, #0x1a               // =26
 acd6e94: 9728c477     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd6e98: d503201f     	nop
 acd6e9c: f0014e3b     	adrp	x27, 0xd69d000
 acd6ea0: f907c77f     	str	xzr, [x27, #0xf88]
 acd6ea4: b002b27b     	adrp	x27, 0x10323000
 acd6ea8: b947d367     	ldr	w7, [x27, #0x7d0]
 acd6eac: 340000a7     	cbz	w7, 0xacd6ec0 <crosscall2+0x35aa6f0>
 acd6eb0: f0014e3b     	adrp	x27, 0xd69d000
 acd6eb4: f947c367     	ldr	x7, [x27, #0xf80]
 acd6eb8: 97253ea6     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd6ebc: f9000327     	str	x7, [x25]
 acd6ec0: f0014e3b     	adrp	x27, 0xd69d000
 acd6ec4: f907c37f     	str	xzr, [x27, #0xf80]
 acd6ec8: 90014d5b     	adrp	x27, 0xd67e000
 acd6ecc: f9448360     	ldr	x0, [x27, #0x900]
 acd6ed0: 90011981     	adrp	x1, 0xd006000
 acd6ed4: 91044021     	add	x1, x1, #0x110
 acd6ed8: f0014e22     	adrp	x2, 0xd69d000
 acd6edc: 913e0042     	add	x2, x2, #0xf80
 acd6ee0: 90fdd503     	adrp	x3, 0x6776000
 acd6ee4: 910c1863     	add	x3, x3, #0x306
 acd6ee8: d2800244     	mov	x4, #0x12               // =18
 acd6eec: 90fde105     	adrp	x5, 0x68f6000
 acd6ef0: 911438a5     	add	x5, x5, #0x50e
 acd6ef4: b27e0fe6     	orr	x6, xzr, #0x3c
 acd6ef8: 9728c45e     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd6efc: d503201f     	nop
 acd6f00: f0014e3b     	adrp	x27, 0xd69d000
 acd6f04: f907c77f     	str	xzr, [x27, #0xf88]
 acd6f08: b002b27b     	adrp	x27, 0x10323000
 acd6f0c: b947d367     	ldr	w7, [x27, #0x7d0]
 acd6f10: 340000a7     	cbz	w7, 0xacd6f24 <crosscall2+0x35aa754>
 acd6f14: f0014e3b     	adrp	x27, 0xd69d000
 acd6f18: f947c367     	ldr	x7, [x27, #0xf80]
 acd6f1c: 97253e8d     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd6f20: f9000327     	str	x7, [x25]
 acd6f24: f0014e3b     	adrp	x27, 0xd69d000
 acd6f28: f907c37f     	str	xzr, [x27, #0xf80]
 acd6f2c: 90014d5b     	adrp	x27, 0xd67e000
 acd6f30: f9448360     	ldr	x0, [x27, #0x900]
 acd6f34: 90011981     	adrp	x1, 0xd006000
 acd6f38: 91044021     	add	x1, x1, #0x110
 acd6f3c: f0014e22     	adrp	x2, 0xd69d000
 acd6f40: 913e0042     	add	x2, x2, #0xf80
 acd6f44: b0fe29e3     	adrp	x3, 0x7213000
 acd6f48: 912c6063     	add	x3, x3, #0xb18
 acd6f4c: b24003e4     	orr	x4, xzr, #0x1
 acd6f50: f0fddc85     	adrp	x5, 0x6869000
 acd6f54: 913ba8a5     	add	x5, x5, #0xeea
 acd6f58: d2800486     	mov	x6, #0x24               // =36
 acd6f5c: 9728c445     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd6f60: d503201f     	nop
 acd6f64: f0014e3b     	adrp	x27, 0xd69d000
 acd6f68: 393ec77f     	strb	wzr, [x27, #0xfb1]
 acd6f6c: 90014d5b     	adrp	x27, 0xd67e000
 acd6f70: f9448360     	ldr	x0, [x27, #0x900]
 acd6f74: 90011981     	adrp	x1, 0xd006000
 acd6f78: 91038021     	add	x1, x1, #0xe0
 acd6f7c: f0014e22     	adrp	x2, 0xd69d000
 acd6f80: 913ec442     	add	x2, x2, #0xfb1
 acd6f84: 90fdda23     	adrp	x3, 0x681a000
 acd6f88: 91228463     	add	x3, x3, #0x8a1
 acd6f8c: b27e0be4     	orr	x4, xzr, #0x1c
 acd6f90: 90fde0e5     	adrp	x5, 0x68f2000
 acd6f94: 9113eca5     	add	x5, x5, #0x4fb
 acd6f98: d2800766     	mov	x6, #0x3b               // =59
 acd6f9c: 9728c435     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd6fa0: d503201f     	nop
 acd6fa4: f0014e3b     	adrp	x27, 0xd69d000
 acd6fa8: 393ecb7f     	strb	wzr, [x27, #0xfb2]
 acd6fac: 90014d5b     	adrp	x27, 0xd67e000
 acd6fb0: f9448360     	ldr	x0, [x27, #0x900]
 acd6fb4: 90011981     	adrp	x1, 0xd006000
 acd6fb8: 91038021     	add	x1, x1, #0xe0
 acd6fbc: f0014e22     	adrp	x2, 0xd69d000
 acd6fc0: 913ec842     	add	x2, x2, #0xfb2
 acd6fc4: 90fdd743     	adrp	x3, 0x67be000
 acd6fc8: 91044c63     	add	x3, x3, #0x113
 acd6fcc: d28002c4     	mov	x4, #0x16               // =22
 acd6fd0: d0fde045     	adrp	x5, 0x68e0000
 acd6fd4: 910480a5     	add	x5, x5, #0x120
 acd6fd8: d28006e6     	mov	x6, #0x37               // =55
 acd6fdc: 9728c425     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd6fe0: 975fe58c     	bl	0x84d0610 <crosscall2+0xda3e40>
 acd6fe4: a904ffff     	stp	xzr, xzr, [sp, #0x48]
 acd6fe8: 9725132a     	bl	0x761bc90 <.text+0x89c90>
 acd6fec: 9000b647     	adrp	x7, 0xc39e000
 acd6ff0: 911920e7     	add	x7, x7, #0x648
 acd6ff4: a90483e7     	stp	x7, x0, [sp, #0x48]
 acd6ff8: b0fddf80     	adrp	x0, 0x68c7000
 acd6ffc: 913ad000     	add	x0, x0, #0xeb4
 acd7000: d2800641     	mov	x1, #0x32               // =50
 acd7004: 910123e2     	add	x2, sp, #0x48
 acd7008: b24003e3     	orr	x3, xzr, #0x1
 acd700c: aa0303e4     	mov	x4, x3
 acd7010: 972759ec     	bl	0x76ad7c0 <_cgo_topofstack+0x86ef0>
 acd7014: d0014e3b     	adrp	x27, 0xd69d000
 acd7018: f907e37f     	str	xzr, [x27, #0xfc0]
 acd701c: 9002b27b     	adrp	x27, 0x10323000
 acd7020: b947d367     	ldr	w7, [x27, #0x7d0]
 acd7024: 340000a7     	cbz	w7, 0xacd7038 <crosscall2+0x35aa868>
 acd7028: d0014e3b     	adrp	x27, 0xd69d000
 acd702c: f947df67     	ldr	x7, [x27, #0xfb8]
 acd7030: 97253e48     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd7034: f9000327     	str	x7, [x25]
 acd7038: d0014e3b     	adrp	x27, 0xd69d000
 acd703c: f907df7f     	str	xzr, [x27, #0xfb8]
 acd7040: f0014d3b     	adrp	x27, 0xd67e000
 acd7044: f9448367     	ldr	x7, [x27, #0x900]
 acd7048: d0014e22     	adrp	x2, 0xd69d000
 acd704c: 913ee042     	add	x2, x2, #0xfb8
 acd7050: b0fdcb63     	adrp	x3, 0x6644000
 acd7054: 91143c63     	add	x3, x3, #0x50f
 acd7058: b27e03e4     	orr	x4, xzr, #0x4
 acd705c: aa0003e5     	mov	x5, x0
 acd7060: aa0103e6     	mov	x6, x1
 acd7064: aa0703e0     	mov	x0, x7
 acd7068: f0011961     	adrp	x1, 0xd006000
 acd706c: 91044021     	add	x1, x1, #0x110
 acd7070: 9728c400     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd7074: d503201f     	nop
 acd7078: b002b25b     	adrp	x27, 0x10320000
 acd707c: 39112f7f     	strb	wzr, [x27, #0x44b]
 acd7080: f0014d3b     	adrp	x27, 0xd67e000
 acd7084: f9448360     	ldr	x0, [x27, #0x900]
 acd7088: f0011961     	adrp	x1, 0xd006000
 acd708c: 91038021     	add	x1, x1, #0xe0
 acd7090: b002b242     	adrp	x2, 0x10320000
 acd7094: 91112c42     	add	x2, x2, #0x44b
 acd7098: 90fdccc3     	adrp	x3, 0x666f000
 acd709c: 911e3863     	add	x3, x3, #0x78e
 acd70a0: b2400be4     	orr	x4, xzr, #0x7
 acd70a4: d0fddfa5     	adrp	x5, 0x68cd000
 acd70a8: 9111cca5     	add	x5, x5, #0x473
 acd70ac: d2800666     	mov	x6, #0x33               // =51
 acd70b0: 9728c3f0     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd70b4: f0014d3b     	adrp	x27, 0xd67e000
 acd70b8: f9448360     	ldr	x0, [x27, #0x900]
 acd70bc: d503201f     	nop
 acd70c0: f0011961     	adrp	x1, 0xd006000
 acd70c4: 91020021     	add	x1, x1, #0x80
 acd70c8: b0014da2     	adrp	x2, 0xd68c000
 acd70cc: 91110042     	add	x2, x2, #0x440
 acd70d0: 90fdccc3     	adrp	x3, 0x666f000
 acd70d4: 911e5463     	add	x3, x3, #0x795
 acd70d8: b2400be4     	orr	x4, xzr, #0x7
 acd70dc: 90fddea5     	adrp	x5, 0x68ab000
 acd70e0: 910c60a5     	add	x5, x5, #0x318
 acd70e4: d28005a6     	mov	x6, #0x2d               // =45
 acd70e8: 9728c3e2     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd70ec: d503201f     	nop
 acd70f0: 90014d9b     	adrp	x27, 0xd687000
 acd70f4: f903bf7f     	str	xzr, [x27, #0x778]
 acd70f8: 9002b27b     	adrp	x27, 0x10323000
 acd70fc: b947d367     	ldr	w7, [x27, #0x7d0]
 acd7100: 340000a7     	cbz	w7, 0xacd7114 <crosscall2+0x35aa944>
 acd7104: 90014d9b     	adrp	x27, 0xd687000
 acd7108: f943bb67     	ldr	x7, [x27, #0x770]
 acd710c: 97253e11     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd7110: f9000327     	str	x7, [x25]
 acd7114: 90014d9b     	adrp	x27, 0xd687000
 acd7118: f903bb7f     	str	xzr, [x27, #0x770]
 acd711c: f0014d3b     	adrp	x27, 0xd67e000
 acd7120: f9448360     	ldr	x0, [x27, #0x900]
 acd7124: f0011961     	adrp	x1, 0xd006000
 acd7128: 91044021     	add	x1, x1, #0x110
 acd712c: 90014d82     	adrp	x2, 0xd687000
 acd7130: 911dc042     	add	x2, x2, #0x770
 acd7134: 90fdcd83     	adrp	x3, 0x6687000
 acd7138: 91028463     	add	x3, x3, #0xa1
 acd713c: b27d03e4     	orr	x4, xzr, #0x8
 acd7140: d0fde3c5     	adrp	x5, 0x6951000
 acd7144: 911bb4a5     	add	x5, x5, #0x6ed
 acd7148: d2800d46     	mov	x6, #0x6a               // =106
 acd714c: 9728c3c9     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd7150: d503201f     	nop
 acd7154: f0014e3b     	adrp	x27, 0xd69e000
 acd7158: f9003f7f     	str	xzr, [x27, #0x78]
 acd715c: 9002b27b     	adrp	x27, 0x10323000
 acd7160: b947d367     	ldr	w7, [x27, #0x7d0]
 acd7164: 340000a7     	cbz	w7, 0xacd7178 <crosscall2+0x35aa9a8>
 acd7168: f0014e3b     	adrp	x27, 0xd69e000
 acd716c: f9403b67     	ldr	x7, [x27, #0x70]
 acd7170: 97253df8     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd7174: f9000327     	str	x7, [x25]
 acd7178: f0014e3b     	adrp	x27, 0xd69e000
 acd717c: f9003b7f     	str	xzr, [x27, #0x70]
 acd7180: f0014d3b     	adrp	x27, 0xd67e000
 acd7184: f9448360     	ldr	x0, [x27, #0x900]
 acd7188: f0011961     	adrp	x1, 0xd006000
 acd718c: 91044021     	add	x1, x1, #0x110
 acd7190: f0014e22     	adrp	x2, 0xd69e000
 acd7194: 9101c042     	add	x2, x2, #0x70
 acd7198: 90fdccc3     	adrp	x3, 0x666f000
 acd719c: 911e7063     	add	x3, x3, #0x79c
 acd71a0: b2400be4     	orr	x4, xzr, #0x7
 acd71a4: 90fde025     	adrp	x5, 0x68db000
 acd71a8: 911228a5     	add	x5, x5, #0x48a
 acd71ac: d28006c6     	mov	x6, #0x36               // =54
 acd71b0: 9728c3b0     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd71b4: d503201f     	nop
 acd71b8: b002b25b     	adrp	x27, 0x10320000
 acd71bc: 3911337f     	strb	wzr, [x27, #0x44c]
 acd71c0: f0014d3b     	adrp	x27, 0xd67e000
 acd71c4: f9448360     	ldr	x0, [x27, #0x900]
 acd71c8: f0011961     	adrp	x1, 0xd006000
 acd71cc: 91038021     	add	x1, x1, #0xe0
 acd71d0: b002b242     	adrp	x2, 0x10320000
 acd71d4: 91113042     	add	x2, x2, #0x44c
 acd71d8: b0fdcfe3     	adrp	x3, 0x66d4000
 acd71dc: 91332863     	add	x3, x3, #0xcca
 acd71e0: d2800164     	mov	x4, #0xb                // =11
 acd71e4: f0fddcc5     	adrp	x5, 0x6872000
 acd71e8: 910fd0a5     	add	x5, x5, #0x3f4
 acd71ec: d28004a6     	mov	x6, #0x25               // =37
 acd71f0: 9728c3a0     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd71f4: d503201f     	nop
 acd71f8: b002b25b     	adrp	x27, 0x10320000
 acd71fc: 3911377f     	strb	wzr, [x27, #0x44d]
 acd7200: f0014d3b     	adrp	x27, 0xd67e000
 acd7204: f9448360     	ldr	x0, [x27, #0x900]
 acd7208: f0011961     	adrp	x1, 0xd006000
 acd720c: 91038021     	add	x1, x1, #0xe0
 acd7210: b002b242     	adrp	x2, 0x10320000
 acd7214: 91113442     	add	x2, x2, #0x44d
 acd7218: b0fdd0c3     	adrp	x3, 0x66f0000
 acd721c: 911cf863     	add	x3, x3, #0x73e
 acd7220: b27e07e4     	orr	x4, xzr, #0xc
 acd7224: d0fde4c5     	adrp	x5, 0x6971000
 acd7228: 913378a5     	add	x5, x5, #0xcde
 acd722c: d28014e6     	mov	x6, #0xa7               // =167
 acd7230: 9728c390     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd7234: d503201f     	nop
 acd7238: f002b247     	adrp	x7, 0x10322000
 acd723c: 9120c0e7     	add	x7, x7, #0x830
 acd7240: 88dffce7     	ldar	w7, [x7]
 acd7244: 350000c7     	cbnz	w7, 0xacd725c <crosscall2+0x35aaa8c>
 acd7248: f002b240     	adrp	x0, 0x10322000
 acd724c: 9120c000     	add	x0, x0, #0x830
 acd7250: f0011b61     	adrp	x1, 0xd046000
 acd7254: 9114c021     	add	x1, x1, #0x530
 acd7258: 97256226     	bl	0x762faf0 <_cgo_topofstack+0x9220>
 acd725c: f0014d3b     	adrp	x27, 0xd67e000
 acd7260: f9448364     	ldr	x4, [x27, #0x900]
 acd7264: f9401481     	ldr	x1, [x4, #0x28]
 acd7268: f0009e00     	adrp	x0, 0xc09a000
 acd726c: 9102a000     	add	x0, x0, #0xa8
 acd7270: b0fdd0c2     	adrp	x2, 0x66f0000
 acd7274: 911cf842     	add	x2, x2, #0x73e
 acd7278: b27e07e3     	orr	x3, xzr, #0xc
 acd727c: 972311b5     	bl	0x759b950 <.text+0x9950>
 acd7280: f9400004     	ldr	x4, [x0]
 acd7284: b24003e5     	orr	x5, xzr, #0x1
 acd7288: 39014085     	strb	w5, [x4, #0x50]
 acd728c: d503201f     	nop
 acd7290: f0014e3b     	adrp	x27, 0xd69e000
 acd7294: 3902c37f     	strb	wzr, [x27, #0xb0]
 acd7298: f0014d3b     	adrp	x27, 0xd67e000
 acd729c: f9448360     	ldr	x0, [x27, #0x900]
 acd72a0: f0011961     	adrp	x1, 0xd006000
 acd72a4: 91038021     	add	x1, x1, #0xe0
 acd72a8: f0014e22     	adrp	x2, 0xd69e000
 acd72ac: 9102c042     	add	x2, x2, #0xb0
 acd72b0: f0fdd243     	adrp	x3, 0x6722000
 acd72b4: 9104dc63     	add	x3, x3, #0x137
 acd72b8: b27f0be4     	orr	x4, xzr, #0xe
 acd72bc: d0fde0a5     	adrp	x5, 0x68ed000
 acd72c0: 913010a5     	add	x5, x5, #0xc04
 acd72c4: d2800746     	mov	x6, #0x3a               // =58
 acd72c8: 9728c36a     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd72cc: d503201f     	nop
 acd72d0: f0014e3b     	adrp	x27, 0xd69e000
 acd72d4: f900637f     	str	xzr, [x27, #0xc0]
 acd72d8: 9002b27b     	adrp	x27, 0x10323000
 acd72dc: b947d364     	ldr	w4, [x27, #0x7d0]
 acd72e0: 340000a4     	cbz	w4, 0xacd72f4 <crosscall2+0x35aab24>
 acd72e4: f0014e3b     	adrp	x27, 0xd69e000
 acd72e8: f9405f67     	ldr	x7, [x27, #0xb8]
 acd72ec: 97253d99     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd72f0: f9000327     	str	x7, [x25]
 acd72f4: f0014e3b     	adrp	x27, 0xd69e000
 acd72f8: f9005f7f     	str	xzr, [x27, #0xb8]
 acd72fc: f0014d3b     	adrp	x27, 0xd67e000
 acd7300: f9448360     	ldr	x0, [x27, #0x900]
 acd7304: f0011961     	adrp	x1, 0xd006000
 acd7308: 91044021     	add	x1, x1, #0x110
 acd730c: f0014e22     	adrp	x2, 0xd69e000
 acd7310: 9102e042     	add	x2, x2, #0xb8
 acd7314: b0fdd583     	adrp	x3, 0x6788000
 acd7318: 913dfc63     	add	x3, x3, #0xf7f
 acd731c: d2800264     	mov	x4, #0x13               // =19
 acd7320: f0fddcc5     	adrp	x5, 0x6872000
 acd7324: 911064a5     	add	x5, x5, #0x419
 acd7328: d28004a6     	mov	x6, #0x25               // =37
 acd732c: 9728c351     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd7330: 90014e40     	adrp	x0, 0xd69f000
 acd7334: 912e8000     	add	x0, x0, #0xba0
 acd7338: 97fff776     	bl	0xacd5110 <crosscall2+0x35a8940>
 acd733c: f0014d3b     	adrp	x27, 0xd67e000
 acd7340: f9448360     	ldr	x0, [x27, #0x900]
 acd7344: d503201f     	nop
 acd7348: b0fdcfe1     	adrp	x1, 0x66d4000
 acd734c: 91335421     	add	x1, x1, #0xcd5
 acd7350: d2800162     	mov	x2, #0xb                // =11
 acd7354: b0fdcb63     	adrp	x3, 0x6644000
 acd7358: 9113fc63     	add	x3, x3, #0x4ff
 acd735c: b27e03e4     	orr	x4, xzr, #0x4
 acd7360: 9728c258     	bl	0x7707cc0 <_cgo_topofstack+0xe13f0>
 acd7364: d503201f     	nop
 acd7368: b2400fe7     	orr	x7, xzr, #0xf
 acd736c: 90014e5b     	adrp	x27, 0xd69f000
 acd7370: f906ab67     	str	x7, [x27, #0xd50]
 acd7374: 9002b27b     	adrp	x27, 0x10323000
 acd7378: b947d367     	ldr	w7, [x27, #0x7d0]
 acd737c: 340000a7     	cbz	w7, 0xacd7390 <crosscall2+0x35aabc0>
 acd7380: 90014e5b     	adrp	x27, 0xd69f000
 acd7384: f946a767     	ldr	x7, [x27, #0xd48]
 acd7388: 97253d72     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd738c: f9000327     	str	x7, [x25]
 acd7390: b0fdd307     	adrp	x7, 0x6738000
 acd7394: 911994e7     	add	x7, x7, #0x665
 acd7398: 90014e5b     	adrp	x27, 0xd69f000
 acd739c: f906a767     	str	x7, [x27, #0xd48]
 acd73a0: f0014d3b     	adrp	x27, 0xd67e000
 acd73a4: f9448360     	ldr	x0, [x27, #0x900]
 acd73a8: f0011961     	adrp	x1, 0xd006000
 acd73ac: 91044021     	add	x1, x1, #0x110
 acd73b0: 90014e42     	adrp	x2, 0xd69f000
 acd73b4: 91352042     	add	x2, x2, #0xd48
 acd73b8: b0fdd0c3     	adrp	x3, 0x66f0000
 acd73bc: 911cc863     	add	x3, x3, #0x732
 acd73c0: b27e07e4     	orr	x4, xzr, #0xc
 acd73c4: f0fde0e5     	adrp	x5, 0x68f6000
 acd73c8: 911528a5     	add	x5, x5, #0x54a
 acd73cc: b27e0fe6     	orr	x6, xzr, #0x3c
 acd73d0: 9728c328     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd73d4: d503201f     	nop
 acd73d8: b2400be7     	orr	x7, xzr, #0x7
 acd73dc: 90014e5b     	adrp	x27, 0xd69f000
 acd73e0: f906b367     	str	x7, [x27, #0xd60]
 acd73e4: 9002b27b     	adrp	x27, 0x10323000
 acd73e8: b947d367     	ldr	w7, [x27, #0x7d0]
 acd73ec: 340000a7     	cbz	w7, 0xacd7400 <crosscall2+0x35aac30>
 acd73f0: 90014e5b     	adrp	x27, 0xd69f000
 acd73f4: f946af67     	ldr	x7, [x27, #0xd58]
 acd73f8: 97253d56     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd73fc: f9000327     	str	x7, [x25]
 acd7400: 90fdccc7     	adrp	x7, 0x666f000
 acd7404: 911d04e7     	add	x7, x7, #0x741
 acd7408: 90014e5b     	adrp	x27, 0xd69f000
 acd740c: f906af67     	str	x7, [x27, #0xd58]
 acd7410: f0014d3b     	adrp	x27, 0xd67e000
 acd7414: f9448360     	ldr	x0, [x27, #0x900]
 acd7418: f0011961     	adrp	x1, 0xd006000
 acd741c: 91044021     	add	x1, x1, #0x110
 acd7420: 90014e42     	adrp	x2, 0xd69f000
 acd7424: 91356042     	add	x2, x2, #0xd58
 acd7428: d0fdcf03     	adrp	x3, 0x66b9000
 acd742c: 91101c63     	add	x3, x3, #0x407
 acd7430: d2800144     	mov	x4, #0xa                // =10
 acd7434: f0fde445     	adrp	x5, 0x6962000
 acd7438: 91081ca5     	add	x5, x5, #0x207
 acd743c: b27903e6     	orr	x6, xzr, #0x80
 acd7440: 9728c30c     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd7444: d503201f     	nop
 acd7448: d0014e3b     	adrp	x27, 0xd69d000
 acd744c: 393fc37f     	strb	wzr, [x27, #0xff0]
 acd7450: f0014d3b     	adrp	x27, 0xd67e000
 acd7454: f9448360     	ldr	x0, [x27, #0x900]
 acd7458: f0011961     	adrp	x1, 0xd006000
 acd745c: 91038021     	add	x1, x1, #0xe0
 acd7460: d0014e22     	adrp	x2, 0xd69d000
 acd7464: 913fc042     	add	x2, x2, #0xff0
 acd7468: d0fdcf03     	adrp	x3, 0x66b9000
 acd746c: 91104463     	add	x3, x3, #0x411
 acd7470: d2800144     	mov	x4, #0xa                // =10
 acd7474: 90fddb25     	adrp	x5, 0x683b000
 acd7478: 912348a5     	add	x5, x5, #0x8d2
 acd747c: b24013e6     	orr	x6, xzr, #0x1f
 acd7480: 9728c2fc     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd7484: 90fdcd80     	adrp	x0, 0x6687000
 acd7488: 9102a400     	add	x0, x0, #0xa9
 acd748c: b27d03e1     	orr	x1, xzr, #0x8
 acd7490: 97ff1774     	bl	0xac9d260 <crosscall2+0x3570a90>
 acd7494: d0fdd940     	adrp	x0, 0x6801000
 acd7498: 9130f800     	add	x0, x0, #0xc3e
 acd749c: d2800341     	mov	x1, #0x1a               // =26
 acd74a0: 97ff1770     	bl	0xac9d260 <crosscall2+0x3570a90>
 acd74a4: d0fdd6a0     	adrp	x0, 0x67ad000
 acd74a8: 910afc00     	add	x0, x0, #0x2bf
 acd74ac: d28002a1     	mov	x1, #0x15               // =21
 acd74b0: 97ff17a4     	bl	0xac9d340 <crosscall2+0x3570b70>
 acd74b4: d503201f     	nop
 acd74b8: 90014e5b     	adrp	x27, 0xd69f000
 acd74bc: 3935037f     	strb	wzr, [x27, #0xd40]
 acd74c0: f0014d3b     	adrp	x27, 0xd67e000
 acd74c4: f9448360     	ldr	x0, [x27, #0x900]
 acd74c8: f0011961     	adrp	x1, 0xd006000
 acd74cc: 91038021     	add	x1, x1, #0xe0
 acd74d0: 90014e42     	adrp	x2, 0xd69f000
 acd74d4: 91350042     	add	x2, x2, #0xd40
 acd74d8: f0fdd3a3     	adrp	x3, 0x674e000
 acd74dc: 91024463     	add	x3, x3, #0x91
 acd74e0: b27c03e4     	orr	x4, xzr, #0x10
 acd74e4: f0fdd9a5     	adrp	x5, 0x680e000
 acd74e8: 912678a5     	add	x5, x5, #0x99e
 acd74ec: d2800366     	mov	x6, #0x1b               // =27
 acd74f0: 9728c2e0     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd74f4: d503201f     	nop
 acd74f8: d0014e3b     	adrp	x27, 0xd69d000
 acd74fc: f907f77f     	str	xzr, [x27, #0xfe8]
 acd7500: 9002b27b     	adrp	x27, 0x10323000
 acd7504: b947d367     	ldr	w7, [x27, #0x7d0]
 acd7508: 340000a7     	cbz	w7, 0xacd751c <crosscall2+0x35aad4c>
 acd750c: d0014e3b     	adrp	x27, 0xd69d000
 acd7510: f947f367     	ldr	x7, [x27, #0xfe0]
 acd7514: 97253d0f     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd7518: f9000327     	str	x7, [x25]
 acd751c: d0014e3b     	adrp	x27, 0xd69d000
 acd7520: f907f37f     	str	xzr, [x27, #0xfe0]
 acd7524: f0014d3b     	adrp	x27, 0xd67e000
 acd7528: f9448360     	ldr	x0, [x27, #0x900]
 acd752c: f0011961     	adrp	x1, 0xd006000
 acd7530: 91044021     	add	x1, x1, #0x110
 acd7534: d0014e22     	adrp	x2, 0xd69d000
 acd7538: 913f8042     	add	x2, x2, #0xfe0
 acd753c: f0fdd3a3     	adrp	x3, 0x674e000
 acd7540: 91028463     	add	x3, x3, #0xa1
 acd7544: b27c03e4     	orr	x4, xzr, #0x10
 acd7548: d0fddfa5     	adrp	x5, 0x68cd000
 acd754c: 911298a5     	add	x5, x5, #0x4a6
 acd7550: d2800666     	mov	x6, #0x33               // =51
 acd7554: 9728c2c7     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd7558: d503201f     	nop
 acd755c: 90014d9b     	adrp	x27, 0xd687000
 acd7560: f903af7f     	str	xzr, [x27, #0x758]
 acd7564: 9002b27b     	adrp	x27, 0x10323000
 acd7568: b947d367     	ldr	w7, [x27, #0x7d0]
 acd756c: 340000a7     	cbz	w7, 0xacd7580 <crosscall2+0x35aadb0>
 acd7570: 90014d9b     	adrp	x27, 0xd687000
 acd7574: f943ab67     	ldr	x7, [x27, #0x750]
 acd7578: 97253cf6     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd757c: f9000327     	str	x7, [x25]
 acd7580: 90014d9b     	adrp	x27, 0xd687000
 acd7584: f903ab7f     	str	xzr, [x27, #0x750]
 acd7588: f0014d3b     	adrp	x27, 0xd67e000
 acd758c: f9448360     	ldr	x0, [x27, #0x900]
 acd7590: f0011961     	adrp	x1, 0xd006000
 acd7594: 91044021     	add	x1, x1, #0x110
 acd7598: 90014d82     	adrp	x2, 0xd687000
 acd759c: 911d4042     	add	x2, x2, #0x750
 acd75a0: 90fdcd83     	adrp	x3, 0x6687000
 acd75a4: 9102c463     	add	x3, x3, #0xb1
 acd75a8: b27d03e4     	orr	x4, xzr, #0x8
 acd75ac: d0fdd945     	adrp	x5, 0x6801000
 acd75b0: 913160a5     	add	x5, x5, #0xc58
 acd75b4: d2800346     	mov	x6, #0x1a               // =26
 acd75b8: 9728c2ae     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd75bc: d503201f     	nop
 acd75c0: 90014e5b     	adrp	x27, 0xd69f000
 acd75c4: f906837f     	str	xzr, [x27, #0xd00]
 acd75c8: 9002b27b     	adrp	x27, 0x10323000
 acd75cc: b947d367     	ldr	w7, [x27, #0x7d0]
 acd75d0: 340000a7     	cbz	w7, 0xacd75e4 <crosscall2+0x35aae14>
 acd75d4: 90014e5b     	adrp	x27, 0xd69f000
 acd75d8: f9467f67     	ldr	x7, [x27, #0xcf8]
 acd75dc: 97253cdd     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd75e0: f9000327     	str	x7, [x25]
 acd75e4: 90014e5b     	adrp	x27, 0xd69f000
 acd75e8: f9067f7f     	str	xzr, [x27, #0xcf8]
 acd75ec: f0014d3b     	adrp	x27, 0xd67e000
 acd75f0: f9448360     	ldr	x0, [x27, #0x900]
 acd75f4: f0011961     	adrp	x1, 0xd006000
 acd75f8: 91044021     	add	x1, x1, #0x110
 acd75fc: 90014e42     	adrp	x2, 0xd69f000
 acd7600: 9133e042     	add	x2, x2, #0xcf8
 acd7604: d0fdcf03     	adrp	x3, 0x66b9000
 acd7608: 91106c63     	add	x3, x3, #0x41b
 acd760c: d2800144     	mov	x4, #0xa                // =10
 acd7610: d0fddac5     	adrp	x5, 0x6831000
 acd7614: 911188a5     	add	x5, x5, #0x462
 acd7618: b27f0fe6     	orr	x6, xzr, #0x1e
 acd761c: 9728c295     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd7620: d503201f     	nop
 acd7624: 90014e5b     	adrp	x27, 0xd69f000
 acd7628: f906037f     	str	xzr, [x27, #0xc00]
 acd762c: 9002b27b     	adrp	x27, 0x10323000
 acd7630: b947d367     	ldr	w7, [x27, #0x7d0]
 acd7634: 340000a7     	cbz	w7, 0xacd7648 <crosscall2+0x35aae78>
 acd7638: 90014e5b     	adrp	x27, 0xd69f000
 acd763c: f945ff67     	ldr	x7, [x27, #0xbf8]
 acd7640: 97253cc4     	bl	0x7626950 <_cgo_topofstack+0x80>
 acd7644: f9000327     	str	x7, [x25]
 acd7648: 90014e5b     	adrp	x27, 0xd69f000
 acd764c: f905ff7f     	str	xzr, [x27, #0xbf8]
 acd7650: f0014d3b     	adrp	x27, 0xd67e000
 acd7654: f9448360     	ldr	x0, [x27, #0x900]
 acd7658: f0011961     	adrp	x1, 0xd006000
 acd765c: 91044021     	add	x1, x1, #0x110
 acd7660: 90014e42     	adrp	x2, 0xd69f000
 acd7664: 912fe042     	add	x2, x2, #0xbf8
 acd7668: b0fdd303     	adrp	x3, 0x6738000
 acd766c: 9118e063     	add	x3, x3, #0x638
 acd7670: b2400fe4     	orr	x4, xzr, #0xf
 acd7674: 90fde3a5     	adrp	x5, 0x694b000
 acd7678: 91272ca5     	add	x5, x5, #0x9cb
 acd767c: d2800c66     	mov	x6, #0x63               // =99
 acd7680: 9728c27c     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd7684: d503201f     	nop
 acd7688: 90014e5b     	adrp	x27, 0xd69f000
 acd768c: 3930637f     	strb	wzr, [x27, #0xc18]
 acd7690: f0014d3b     	adrp	x27, 0xd67e000
 acd7694: f9448360     	ldr	x0, [x27, #0x900]
 acd7698: f0011961     	adrp	x1, 0xd006000
 acd769c: 91038021     	add	x1, x1, #0xe0
 acd76a0: 90014e42     	adrp	x2, 0xd69f000
 acd76a4: 91306042     	add	x2, x2, #0xc18
 acd76a8: 90fddbc3     	adrp	x3, 0x684f000
 acd76ac: 9104b063     	add	x3, x3, #0x12c
 acd76b0: d2800424     	mov	x4, #0x21               // =33
 acd76b4: b0fddf25     	adrp	x5, 0x68bc000
 acd76b8: 912a50a5     	add	x5, x5, #0xa94
 acd76bc: b27c07e6     	orr	x6, xzr, #0x30
 acd76c0: 9728c26c     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd76c4: d503201f     	nop
 acd76c8: 90014e5b     	adrp	x27, 0xd69f000
 acd76cc: 393ba37f     	strb	wzr, [x27, #0xee8]
 acd76d0: f0014d3b     	adrp	x27, 0xd67e000
 acd76d4: f9448360     	ldr	x0, [x27, #0x900]
 acd76d8: f0011961     	adrp	x1, 0xd006000
 acd76dc: 91038021     	add	x1, x1, #0xe0
 acd76e0: 90014e42     	adrp	x2, 0xd69f000
 acd76e4: 913ba042     	add	x2, x2, #0xee8
 acd76e8: d0fdd183     	adrp	x3, 0x6709000
 acd76ec: 91393c63     	add	x3, x3, #0xe4f
 acd76f0: d28001a4     	mov	x4, #0xd                // =13
 acd76f4: d0fde1c5     	adrp	x5, 0x6911000
 acd76f8: 912120a5     	add	x5, x5, #0x848
 acd76fc: d2800866     	mov	x6, #0x43               // =67
 acd7700: 9728c25c     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd7704: d503201f     	nop
 acd7708: b24003e7     	orr	x7, xzr, #0x1
 acd770c: 90014e5b     	adrp	x27, 0xd69f000
 acd7710: 39333367     	strb	w7, [x27, #0xccc]
 acd7714: f0014d3b     	adrp	x27, 0xd67e000
 acd7718: f9448360     	ldr	x0, [x27, #0x900]
 acd771c: f0011961     	adrp	x1, 0xd006000
 acd7720: 91038021     	add	x1, x1, #0xe0
 acd7724: 90014e42     	adrp	x2, 0xd69f000
 acd7728: 91333042     	add	x2, x2, #0xccc
 acd772c: f0fdd4e3     	adrp	x3, 0x6776000
 acd7730: 910e1063     	add	x3, x3, #0x384
 acd7734: d2800244     	mov	x4, #0x12               // =18
 acd7738: 90fddbc5     	adrp	x5, 0x684f000
 acd773c: 91084ca5     	add	x5, x5, #0x213
 acd7740: d2800426     	mov	x6, #0x21               // =33
 acd7744: 9728c24b     	bl	0x7708070 <_cgo_topofstack+0xe17a0>
 acd7748: d503201f     	nop
 acd774c: f002b247     	adrp	x7, 0x10322000
 acd7750: 9120c0e7     	add	x7, x7, #0x830
 acd7754: 88dffce7     	ldar	w7, [x7]
 acd7758: 350000c7     	cbnz	w7, 0xacd7770 <crosscall2+0x35aafa0>
 acd775c: f002b240     	adrp	x0, 0x10322000
 acd7760: 9120c000     	add	x0, x0, #0x830
 acd7764: f0011b61     	adrp	x1, 0xd046000
 acd7768: 9114c021     	add	x1, x1, #0x530
 acd776c: 972560e1     	bl	0x762faf0 <_cgo_topofstack+0x9220>
 acd7770: f0014d3b     	adrp	x27, 0xd67e000
 acd7774: f9448364     	ldr	x4, [x27, #0x900]
 acd7778: f9401481     	ldr	x1, [x4, #0x28]
 acd777c: f0009e00     	adrp	x0, 0xc09a000
 acd7780: 9102a000     	add	x0, x0, #0xa8
 acd7784: f0fdd4e2     	adrp	x2, 0x6776000
 acd7788: 910e1042     	add	x2, x2, #0x384
 acd778c: d2800243     	mov	x3, #0x12               // =18
 acd7790: 97231070     	bl	0x759b950 <.text+0x9950>
 acd7794: f9400004     	ldr	x4, [x0]
 acd7798: b24003e5     	orr	x5, xzr, #0x1
 acd779c: 39014085     	strb	w5, [x4, #0x50]
 acd77a0: 97ffda00     	bl	0xaccdfa0 <crosscall2+0x35a17d0>
 acd77a4: f85f83fd     	ldur	x29, [sp, #-0x8]
 acd77a8: f84607fe     	ldr	x30, [sp], #0x60
 acd77ac: d65f03c0     	ret
 acd77b0: aa1e03e3     	mov	x3, x30
 acd77b4: 97253493     	bl	0x7624a00 <.text+0x92a00>
 acd77b8: 17fffc4e     	b	0xacd68f0 <crosscall2+0x35aa120>
 acd77bc: 00000000     	udf	#0x0
