
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 a9ec190: 90fde2c0     	adrp	x0, 0x6644000
 a9ec194: 913f2c00     	add	x0, x0, #0xfcb
 a9ec198: b27e03e1     	orr	x1, xzr, #0x4
 a9ec19c: d65f03c0     	ret
 a9ec1a0: b0fdfb20     	adrp	x0, 0x6951000
 a9ec1a4: 9132e400     	add	x0, x0, #0xcb9
 a9ec1a8: d2800d41     	mov	x1, #0x6a               // =106
 a9ec1ac: d65f03c0     	ret
 a9ec1b0: f9400b90     	ldr	x16, [x28, #0x10]
 a9ec1b4: eb3063ff     	cmp	sp, x16
 a9ec1b8: 54000249     	b.ls	0xa9ec200 <crosscall2+0x32bfa30>
 a9ec1bc: f81c0ffe     	str	x30, [sp, #-0x40]!
 a9ec1c0: f81f83fd     	stur	x29, [sp, #-0x8]
 a9ec1c4: d10023fd     	sub	x29, sp, #0x8
 a9ec1c8: b27c03e0     	orr	x0, xzr, #0x10
 a9ec1cc: f000a781     	adrp	x1, 0xbedf000
 a9ec1d0: 9117a021     	add	x1, x1, #0x5e8
 a9ec1d4: b24003e2     	orr	x2, xzr, #0x1
 a9ec1d8: 972f24e6     	bl	0x75b5570 <.text+0x23570>
 a9ec1dc: b0fde383     	adrp	x3, 0x665d000
 a9ec1e0: 91362063     	add	x3, x3, #0xd88
 a9ec1e4: b27f07e4     	orr	x4, xzr, #0x6
 a9ec1e8: a9001003     	stp	x3, x4, [x0]
 a9ec1ec: b24003e1     	orr	x1, xzr, #0x1
 a9ec1f0: aa0103e2     	mov	x2, x1
 a9ec1f4: f85f83fd     	ldur	x29, [sp, #-0x8]
 a9ec1f8: f84407fe     	ldr	x30, [sp], #0x40
 a9ec1fc: d65f03c0     	ret
 a9ec200: aa1e03e3     	mov	x3, x30
 a9ec204: 9730e1ff     	bl	0x7624a00 <.text+0x92a00>
 a9ec208: 17ffffea     	b	0xa9ec1b0 <crosscall2+0x32bf9e0>
 a9ec20c: 00000000     	udf	#0x0
 a9ec210: f0fde300     	adrp	x0, 0x664f000
 a9ec214: 9122a000     	add	x0, x0, #0x8a8
 a9ec218: d28000a1     	mov	x1, #0x5                // =5
 a9ec21c: d65f03c0     	ret
 a9ec220: f9400b90     	ldr	x16, [x28, #0x10]
 a9ec224: eb3063ff     	cmp	sp, x16
 a9ec228: 540003a9     	b.ls	0xa9ec29c <crosscall2+0x32bfacc>
 a9ec22c: f81c0ffe     	str	x30, [sp, #-0x40]!
 a9ec230: f81f83fd     	stur	x29, [sp, #-0x8]
 a9ec234: d10023fd     	sub	x29, sp, #0x8
 a9ec238: f9002be1     	str	x1, [sp, #0x50]
 a9ec23c: a9058fe2     	stp	x2, x3, [sp, #0x58]
 a9ec240: b27b03e0     	orr	x0, xzr, #0x20
 a9ec244: b000f441     	adrp	x1, 0xc875000
 a9ec248: 911d8021     	add	x1, x1, #0x760
 a9ec24c: b24003e2     	orr	x2, xzr, #0x1
 a9ec250: 972f2688     	bl	0x75b5c70 <.text+0x23c70>
 a9ec254: d503201f     	nop
 a9ec258: 100504c3     	adr	x3, 0xa9f62f0 <crosscall2+0x32c9b20>
 a9ec25c: f9000003     	str	x3, [x0]
 a9ec260: f94033e3     	ldr	x3, [sp, #0x60]
 a9ec264: f9000803     	str	x3, [x0, #0x10]
 a9ec268: f002c9bb     	adrp	x27, 0x10323000
 a9ec26c: b947d363     	ldr	w3, [x27, #0x7d0]
 a9ec270: 35000063     	cbnz	w3, 0xa9ec27c <crosscall2+0x32bfaac>
 a9ec274: a94507e2     	ldp	x2, x1, [sp, #0x50]
 a9ec278: 14000004     	b	0xa9ec288 <crosscall2+0x32bfab8>
 a9ec27c: 9730e9b9     	bl	0x7626960 <_cgo_topofstack+0x90>
 a9ec280: a94507e2     	ldp	x2, x1, [sp, #0x50]
 a9ec284: a9000b21     	stp	x1, x2, [x25]
 a9ec288: f9000401     	str	x1, [x0, #0x8]
 a9ec28c: f9000c02     	str	x2, [x0, #0x18]
 a9ec290: f85f83fd     	ldur	x29, [sp, #-0x8]
 a9ec294: f84407fe     	ldr	x30, [sp], #0x40
 a9ec298: d65f03c0     	ret
 a9ec29c: a90087e0     	stp	x0, x1, [sp, #0x8]
 a9ec2a0: a9018fe2     	stp	x2, x3, [sp, #0x18]
 a9ec2a4: aa1e03e3     	mov	x3, x30
 a9ec2a8: 9730e1d6     	bl	0x7624a00 <.text+0x92a00>
 a9ec2ac: a94087e0     	ldp	x0, x1, [sp, #0x8]
 a9ec2b0: a9418fe2     	ldp	x2, x3, [sp, #0x18]
 a9ec2b4: 17ffffdb     	b	0xa9ec220 <crosscall2+0x32bfa50>
		...
