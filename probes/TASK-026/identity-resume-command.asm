
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 a9ec580: b0fde380     	adrp	x0, 0x665d000
 a9ec584: 910ba800     	add	x0, x0, #0x2ea
 a9ec588: b27f07e1     	orr	x1, xzr, #0x6
 a9ec58c: d65f03c0     	ret
 a9ec590: f9400b90     	ldr	x16, [x28, #0x10]
 a9ec594: eb3063ff     	cmp	sp, x16
 a9ec598: 540002c9     	b.ls	0xa9ec5f0 <crosscall2+0x32bfe20>
 a9ec59c: f81c0ffe     	str	x30, [sp, #-0x40]!
 a9ec5a0: f81f83fd     	stur	x29, [sp, #-0x8]
 a9ec5a4: d10023fd     	sub	x29, sp, #0x8
 a9ec5a8: b27b03e0     	orr	x0, xzr, #0x20
 a9ec5ac: b000a7a1     	adrp	x1, 0xbee1000
 a9ec5b0: 9105e021     	add	x1, x1, #0x178
 a9ec5b4: b24003e2     	orr	x2, xzr, #0x1
 a9ec5b8: 972f25ae     	bl	0x75b5c70 <.text+0x23c70>
 a9ec5bc: d0fde383     	adrp	x3, 0x665e000
 a9ec5c0: 91266863     	add	x3, x3, #0x99a
 a9ec5c4: b27f07e4     	orr	x4, xzr, #0x6
 a9ec5c8: a9001003     	stp	x3, x4, [x0]
 a9ec5cc: 90fde823     	adrp	x3, 0x66f0000
 a9ec5d0: 911e4863     	add	x3, x3, #0x792
 a9ec5d4: b27e07e4     	orr	x4, xzr, #0xc
 a9ec5d8: a9011003     	stp	x3, x4, [x0, #0x10]
 a9ec5dc: b27f03e1     	orr	x1, xzr, #0x2
 a9ec5e0: aa0103e2     	mov	x2, x1
 a9ec5e4: f85f83fd     	ldur	x29, [sp, #-0x8]
 a9ec5e8: f84407fe     	ldr	x30, [sp], #0x40
 a9ec5ec: d65f03c0     	ret
 a9ec5f0: aa1e03e3     	mov	x3, x30
 a9ec5f4: 9730e103     	bl	0x7624a00 <.text+0x92a00>
 a9ec5f8: 17ffffe6     	b	0xa9ec590 <crosscall2+0x32bfdc0>
 a9ec5fc: 00000000     	udf	#0x0
 a9ec600: b0fdf400     	adrp	x0, 0x686d000
 a9ec604: 911dc800     	add	x0, x0, #0x772
 a9ec608: d2800481     	mov	x1, #0x24               // =36
 a9ec60c: d65f03c0     	ret
 a9ec610: f9400b90     	ldr	x16, [x28, #0x10]
 a9ec614: eb3063ff     	cmp	sp, x16
 a9ec618: 54000469     	b.ls	0xa9ec6a4 <crosscall2+0x32bfed4>
 a9ec61c: f81b0ffe     	str	x30, [sp, #-0x50]!
 a9ec620: f81f83fd     	stur	x29, [sp, #-0x8]
 a9ec624: d10023fd     	sub	x29, sp, #0x8
 a9ec628: f90037e2     	str	x2, [sp, #0x68]
 a9ec62c: f90033e1     	str	x1, [sp, #0x60]
 a9ec630: aa0203e0     	mov	x0, x2
 a9ec634: aa0303e1     	mov	x1, x3
 a9ec638: 97336876     	bl	0x76c6810 <_cgo_topofstack+0x9ff40>
 a9ec63c: a90383e1     	stp	x1, x0, [sp, #0x38]
 a9ec640: b27b03e0     	orr	x0, xzr, #0x20
 a9ec644: b000f441     	adrp	x1, 0xc875000
 a9ec648: 911d8021     	add	x1, x1, #0x760
 a9ec64c: b24003e2     	orr	x2, xzr, #0x1
 a9ec650: 972f2588     	bl	0x75b5c70 <.text+0x23c70>
 a9ec654: d503201f     	nop
 a9ec658: 1004fec2     	adr	x2, 0xa9f6630 <crosscall2+0x32c9e60>
 a9ec65c: f9000002     	str	x2, [x0]
 a9ec660: f9401fe2     	ldr	x2, [sp, #0x38]
 a9ec664: f9000802     	str	x2, [x0, #0x10]
 a9ec668: f002c9bb     	adrp	x27, 0x10323000
 a9ec66c: b947d362     	ldr	w2, [x27, #0x7d0]
 a9ec670: 35000082     	cbnz	w2, 0xa9ec680 <crosscall2+0x32bfeb0>
 a9ec674: f94023e1     	ldr	x1, [sp, #0x40]
 a9ec678: f94033e2     	ldr	x2, [sp, #0x60]
 a9ec67c: 14000005     	b	0xa9ec690 <crosscall2+0x32bfec0>
 a9ec680: 9730e8b8     	bl	0x7626960 <_cgo_topofstack+0x90>
 a9ec684: f94023e1     	ldr	x1, [sp, #0x40]
 a9ec688: f94033e2     	ldr	x2, [sp, #0x60]
 a9ec68c: a9000b21     	stp	x1, x2, [x25]
 a9ec690: f9000401     	str	x1, [x0, #0x8]
 a9ec694: f9000c02     	str	x2, [x0, #0x18]
 a9ec698: f85f83fd     	ldur	x29, [sp, #-0x8]
 a9ec69c: f84507fe     	ldr	x30, [sp], #0x50
 a9ec6a0: d65f03c0     	ret
 a9ec6a4: a90087e0     	stp	x0, x1, [sp, #0x8]
 a9ec6a8: a9018fe2     	stp	x2, x3, [sp, #0x18]
 a9ec6ac: aa1e03e3     	mov	x3, x30
 a9ec6b0: 9730e0d4     	bl	0x7624a00 <.text+0x92a00>
 a9ec6b4: a94087e0     	ldp	x0, x1, [sp, #0x8]
 a9ec6b8: a9418fe2     	ldp	x2, x3, [sp, #0x18]
 a9ec6bc: 17ffffd5     	b	0xa9ec610 <crosscall2+0x32bfe40>
