
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 84cdd60: f9400b90     	ldr	x16, [x28, #0x10]
 84cdd64: d12143f1     	sub	x17, sp, #0x850
 84cdd68: eb10023f     	cmp	x17, x16
 84cdd6c: 54002129     	b.ls	0x84ce190 <crosscall2+0xda19c0>
 84cdd70: d12343f4     	sub	x20, sp, #0x8d0
 84cdd74: a93ffa9d     	stp	x29, x30, [x20, #-0x8]
 84cdd78: 9100029f     	mov	sp, x20
 84cdd7c: d10023fd     	sub	x29, sp, #0x8
 84cdd80: f9047fe4     	str	x4, [sp, #0x8f8]
 84cdd84: f90477e2     	str	x2, [sp, #0x8e8]
 84cdd88: f9047be3     	str	x3, [sp, #0x8f0]
 84cdd8c: f90473e1     	str	x1, [sp, #0x8e0]
 84cdd90: f9046fe0     	str	x0, [sp, #0x8d8]
 84cdd94: b0028d9b     	adrp	x27, 0xd67e000
 84cdd98: f946077a     	ldr	x26, [x27, #0xc08]
 84cdd9c: f9400340     	ldr	x0, [x26]
 84cdda0: d63f0000     	blr	x0
 84cdda4: aa0003e1     	mov	x1, x0
 84cdda8: f9446fe2     	ldr	x2, [sp, #0x8d8]
 84cddac: f94473e3     	ldr	x3, [sp, #0x8e0]
 84cddb0: d001dea0     	adrp	x0, 0xc0a3000
 84cddb4: 91248000     	add	x0, x0, #0x920
 84cddb8: 97c3377e     	bl	0x759bbb0 <.text+0x9bb0>
 84cddbc: a9400c02     	ldp	x2, x3, [x0]
 84cddc0: f9400800     	ldr	x0, [x0, #0x10]
 84cddc4: 360011a1     	tbz	w1, #0x0, 0x84cdff8 <crosscall2+0xda1828>
 84cddc8: f9012fe0     	str	x0, [sp, #0x258]
 84cddcc: f90257e2     	str	x2, [sp, #0x4a8]
 84cddd0: f9012be3     	str	x3, [sp, #0x250]
 84cddd4: 911903e0     	add	x0, sp, #0x640
 84cddd8: a9007c1f     	stp	xzr, xzr, [x0]
 84cdddc: a9017c1f     	stp	xzr, xzr, [x0, #0x10]
 84cdde0: a9027c1f     	stp	xzr, xzr, [x0, #0x20]
 84cdde4: 9113e3e0     	add	x0, sp, #0x4f8
 84cdde8: d28000a1     	mov	x1, #0x5                // =5
 84cddec: a8817c1f     	stp	xzr, xzr, [x0], #0x10
 84cddf0: a8817c1f     	stp	xzr, xzr, [x0], #0x10
 84cddf4: a8817c1f     	stp	xzr, xzr, [x0], #0x10
 84cddf8: a8817c1f     	stp	xzr, xzr, [x0], #0x10
 84cddfc: d1000421     	sub	x1, x1, #0x1
 84cde00: b5ffff61     	cbnz	x1, 0x84cddec <crosscall2+0xda161c>
 84cde04: f900001f     	str	xzr, [x0]
 84cde08: b201c3e0     	mov	x0, #-0x7f7f7f7f7f7f7f80 // =-9187201950435737472
 84cde0c: f9027fe0     	str	x0, [sp, #0x4f8]
 84cde10: 9113e3e0     	add	x0, sp, #0x4f8
 84cde14: f9032be0     	str	x0, [sp, #0x650]
 84cde18: 97c54602     	bl	0x761f620 <.text+0x8d620>
 84cde1c: f90327e0     	str	x0, [sp, #0x648]
 84cde20: b001dee0     	adrp	x0, 0xc0aa000
 84cde24: 912d6000     	add	x0, x0, #0xb58
 84cde28: 911903e1     	add	x1, sp, #0x640
 84cde2c: f9446fe2     	ldr	x2, [sp, #0x8d8]
 84cde30: f94473e3     	ldr	x3, [sp, #0x8e0]
 84cde34: 97c33807     	bl	0x759be50 <.text+0x9e50>
 84cde38: f9447be1     	ldr	x1, [sp, #0x8f0]
 84cde3c: f9447fe2     	ldr	x2, [sp, #0x8f8]
 84cde40: a9008801     	stp	x1, x2, [x0, #0x8]
 84cde44: d003f2bb     	adrp	x27, 0x10323000
 84cde48: b947d363     	ldr	w3, [x27, #0x7d0]
 84cde4c: 35000063     	cbnz	w3, 0x84cde58 <crosscall2+0xda1688>
 84cde50: f94477e4     	ldr	x4, [sp, #0x8e8]
 84cde54: 14000005     	b	0x84cde68 <crosscall2+0xda1698>
 84cde58: f9400003     	ldr	x3, [x0]
 84cde5c: 97c562c1     	bl	0x7626960 <_cgo_topofstack+0x90>
 84cde60: f94477e4     	ldr	x4, [sp, #0x8e8]
 84cde64: a9000f24     	stp	x4, x3, [x25]
 84cde68: f9000004     	str	x4, [x0]
 84cde6c: 911a03e1     	add	x1, sp, #0x680
 84cde70: d2800122     	mov	x2, #0x9                // =9
 84cde74: a8817c3f     	stp	xzr, xzr, [x1], #0x10
 84cde78: a8817c3f     	stp	xzr, xzr, [x1], #0x10
 84cde7c: a8817c3f     	stp	xzr, xzr, [x1], #0x10
 84cde80: a8817c3f     	stp	xzr, xzr, [x1], #0x10
 84cde84: d1000442     	sub	x2, x2, #0x1
 84cde88: b5ffff62     	cbnz	x2, 0x84cde74 <crosscall2+0xda16a4>
 84cde8c: 911903e0     	add	x0, sp, #0x640
 84cde90: 9400166c     	bl	0x84d3840 <crosscall2+0xda7070>
 84cde94: 911a03e3     	add	x3, sp, #0x680
 84cde98: 910023e4     	add	x4, sp, #0x8
 84cde9c: d2800138     	mov	x24, #0x9               // =9
 84cdea0: acc14490     	ldp	q16, q17, [x4], #0x20
 84cdea4: ac814470     	stp	q16, q17, [x3], #0x20
 84cdea8: acc14490     	ldp	q16, q17, [x4], #0x20
 84cdeac: ac814470     	stp	q16, q17, [x3], #0x20
 84cdeb0: d1000718     	sub	x24, x24, #0x1
 84cdeb4: b5ffff78     	cbnz	x24, 0x84cdea0 <crosscall2+0xda16d0>
 84cdeb8: 9109a3e3     	add	x3, sp, #0x268
 84cdebc: 911a03e4     	add	x4, sp, #0x680
 84cdec0: d2800138     	mov	x24, #0x9               // =9
 84cdec4: acc14490     	ldp	q16, q17, [x4], #0x20
 84cdec8: ac814470     	stp	q16, q17, [x3], #0x20
 84cdecc: acc14490     	ldp	q16, q17, [x4], #0x20
 84cded0: ac814470     	stp	q16, q17, [x3], #0x20
 84cded4: d1000718     	sub	x24, x24, #0x1
 84cded8: b5ffff78     	cbnz	x24, 0x84cdec4 <crosscall2+0xda16f4>
 84cdedc: b5000301     	cbnz	x1, 0x84cdf3c <crosscall2+0xda176c>
 84cdee0: 90025600     	adrp	x0, 0xcf8d000
 84cdee4: 9118a000     	add	x0, x0, #0x628
 84cdee8: 9109a3e1     	add	x1, sp, #0x268
 84cdeec: 97c38cdd     	bl	0x75b1260 <.text+0x1f260>
 84cdef0: d0028d9b     	adrp	x27, 0xd67f000
 84cdef4: f9417f66     	ldr	x6, [x27, #0x2f8]
 84cdef8: aa0003e1     	mov	x1, x0
 84cdefc: d2801322     	mov	x2, #0x99               // =153
 84cdf00: f94257e3     	ldr	x3, [sp, #0x4a8]
 84cdf04: f9412be4     	ldr	x4, [sp, #0x250]
 84cdf08: f9412fe5     	ldr	x5, [sp, #0x258]
 84cdf0c: 90025600     	adrp	x0, 0xcf8d000
 84cdf10: 9118a000     	add	x0, x0, #0x628
 84cdf14: 97c69333     	bl	0x7672be0 <_cgo_topofstack+0x4c310>
 84cdf18: b24003e3     	orr	x3, xzr, #0x1
 84cdf1c: 97c6c595     	bl	0x767f570 <_cgo_topofstack+0x58ca0>
 84cdf20: b4000ae0     	cbz	x0, 0x84ce07c <crosscall2+0xda18ac>
 84cdf24: b0028502     	adrp	x2, 0xd56e000
 84cdf28: 910b8042     	add	x2, x2, #0x2e0
 84cdf2c: c8dffc43     	ldar	x3, [x2]
 84cdf30: f9400064     	ldr	x4, [x3]
 84cdf34: b9401005     	ldr	w5, [x0, #0x10]
 84cdf38: 14000085     	b	0x84ce14c <crosscall2+0xda197c>
 84cdf3c: d0ff0b63     	adrp	x3, 0x663b000
 84cdf40: 91214863     	add	x3, x3, #0x852
 84cdf44: b27f03e4     	orr	x4, xzr, #0x2
 84cdf48: 97c7d8c6     	bl	0x76c4260 <_cgo_topofstack+0x9d990>
 84cdf4c: f90463e0     	str	x0, [sp, #0x8c0]
 84cdf50: f90133e1     	str	x1, [sp, #0x260]
 84cdf54: 911363e5     	add	x5, sp, #0x4d8
 84cdf58: a9007cbf     	stp	xzr, xzr, [x5]
 84cdf5c: a9017cbf     	stp	xzr, xzr, [x5, #0x10]
 84cdf60: f9446fe0     	ldr	x0, [sp, #0x8d8]
 84cdf64: f94473e1     	ldr	x1, [sp, #0x8e0]
 84cdf68: 97c5374a     	bl	0x761bc90 <.text+0x89c90>
 84cdf6c: b001f685     	adrp	x5, 0xc39e000
 84cdf70: 911920a5     	add	x5, x5, #0x648
 84cdf74: 911363fb     	add	x27, sp, #0x4d8
 84cdf78: a9000365     	stp	x5, x0, [x27]
 84cdf7c: f94463e0     	ldr	x0, [sp, #0x8c0]
 84cdf80: f94133e1     	ldr	x1, [sp, #0x260]
 84cdf84: 97c53743     	bl	0x761bc90 <.text+0x89c90>
 84cdf88: b001f685     	adrp	x5, 0xc39e000
 84cdf8c: 911920a5     	add	x5, x5, #0x648
 84cdf90: 9113a3fb     	add	x27, sp, #0x4e8
 84cdf94: a9000365     	stp	x5, x0, [x27]
 84cdf98: b0ff1bc0     	adrp	x0, 0x6846000
 84cdf9c: 9108b000     	add	x0, x0, #0x22c
 84cdfa0: b27b03e1     	orr	x1, xzr, #0x20
 84cdfa4: 911363e2     	add	x2, sp, #0x4d8
 84cdfa8: b27f03e3     	orr	x3, xzr, #0x2
 84cdfac: aa0303e4     	mov	x4, x3
 84cdfb0: 97c77338     	bl	0x76aac90 <_cgo_topofstack+0x843c0>
 84cdfb4: b50001c0     	cbnz	x0, 0x84cdfec <crosscall2+0xda181c>
 84cdfb8: d503201f     	nop
 84cdfbc: b27c03e0     	orr	x0, xzr, #0x10
 84cdfc0: d0020841     	adrp	x1, 0xc5d7000
 84cdfc4: 91070021     	add	x1, x1, #0x1c0
 84cdfc8: b24003e2     	orr	x2, xzr, #0x1
 84cdfcc: 97c39d69     	bl	0x75b5570 <.text+0x23570>
 84cdfd0: b0ff1bc3     	adrp	x3, 0x6846000
 84cdfd4: 9108b063     	add	x3, x3, #0x22c
 84cdfd8: b27b03e4     	orr	x4, xzr, #0x20
 84cdfdc: a9001003     	stp	x3, x4, [x0]
 84cdfe0: aa0003e1     	mov	x1, x0
 84cdfe4: b0025720     	adrp	x0, 0xcfb2000
 84cdfe8: 9113c000     	add	x0, x0, #0x4f0
 84cdfec: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 84cdff0: 912343ff     	add	sp, sp, #0x8d0
 84cdff4: d65f03c0     	ret
 84cdff8: 9119c3fb     	add	x27, sp, #0x670
 84cdffc: a9007f7f     	stp	xzr, xzr, [x27]
 84ce000: f9446fe0     	ldr	x0, [sp, #0x8d8]
 84ce004: f94473e1     	ldr	x1, [sp, #0x8e0]
 84ce008: 97c53722     	bl	0x761bc90 <.text+0x89c90>
 84ce00c: 9001f682     	adrp	x2, 0xc39e000
 84ce010: 91192042     	add	x2, x2, #0x648
 84ce014: 9119c3fb     	add	x27, sp, #0x670
 84ce018: a9000362     	stp	x2, x0, [x27]
 84ce01c: 90ff1540     	adrp	x0, 0x6776000
 84ce020: 91337800     	add	x0, x0, #0xcde
 84ce024: d2800241     	mov	x1, #0x12               // =18
 84ce028: 9119c3e2     	add	x2, sp, #0x670
 84ce02c: b24003e3     	orr	x3, xzr, #0x1
 84ce030: aa0303e4     	mov	x4, x3
 84ce034: 97c77317     	bl	0x76aac90 <_cgo_topofstack+0x843c0>
 84ce038: b50001c0     	cbnz	x0, 0x84ce070 <crosscall2+0xda18a0>
 84ce03c: d503201f     	nop
 84ce040: b27c03e0     	orr	x0, xzr, #0x10
 84ce044: b0020841     	adrp	x1, 0xc5d7000
 84ce048: 91070021     	add	x1, x1, #0x1c0
 84ce04c: b24003e2     	orr	x2, xzr, #0x1
 84ce050: 97c39d48     	bl	0x75b5570 <.text+0x23570>
 84ce054: 90ff1543     	adrp	x3, 0x6776000
 84ce058: 91337863     	add	x3, x3, #0xcde
 84ce05c: d2800244     	mov	x4, #0x12               // =18
 84ce060: a9001003     	stp	x3, x4, [x0]
 84ce064: aa0003e1     	mov	x1, x0
 84ce068: 90025720     	adrp	x0, 0xcfb2000
 84ce06c: 9113c000     	add	x0, x0, #0x4f0
 84ce070: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 84ce074: 912343ff     	add	sp, sp, #0x8d0
 84ce078: d65f03c0     	ret
 84ce07c: b40000a0     	cbz	x0, 0x84ce090 <crosscall2+0xda18c0>
 84ce080: f9400c02     	ldr	x2, [x0, #0x18]
 84ce084: aa0103e0     	mov	x0, x1
 84ce088: d63f0040     	blr	x2
 84ce08c: 360000c0     	tbz	w0, #0x0, 0x84ce0a4 <crosscall2+0xda18d4>
 84ce090: aa1f03e0     	mov	x0, xzr
 84ce094: aa1f03e1     	mov	x1, xzr
 84ce098: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 84ce09c: 912343ff     	add	sp, sp, #0x8d0
 84ce0a0: d65f03c0     	ret
 84ce0a4: 9112e3e2     	add	x2, sp, #0x4b8
 84ce0a8: a9007c5f     	stp	xzr, xzr, [x2]
 84ce0ac: a9017c5f     	stp	xzr, xzr, [x2, #0x10]
 84ce0b0: f9446fe0     	ldr	x0, [sp, #0x8d8]
 84ce0b4: f94473e1     	ldr	x1, [sp, #0x8e0]
 84ce0b8: 97c536f6     	bl	0x761bc90 <.text+0x89c90>
 84ce0bc: 9001f682     	adrp	x2, 0xc39e000
 84ce0c0: 91192042     	add	x2, x2, #0x648
 84ce0c4: 9112e3fb     	add	x27, sp, #0x4b8
 84ce0c8: a9000362     	stp	x2, x0, [x27]
 84ce0cc: f94477e0     	ldr	x0, [sp, #0x8e8]
 84ce0d0: f9447be1     	ldr	x1, [sp, #0x8f0]
 84ce0d4: f9447fe2     	ldr	x2, [sp, #0x8f8]
 84ce0d8: 97c53716     	bl	0x761bd30 <.text+0x89d30>
 84ce0dc: f0021b62     	adrp	x2, 0xc83d000
 84ce0e0: 910aa042     	add	x2, x2, #0x2a8
 84ce0e4: 911323fb     	add	x27, sp, #0x4c8
 84ce0e8: a9000362     	stp	x2, x0, [x27]
 84ce0ec: 90ff1bc0     	adrp	x0, 0x6846000
 84ce0f0: 9108b000     	add	x0, x0, #0x22c
 84ce0f4: b27b03e1     	orr	x1, xzr, #0x20
 84ce0f8: 9112e3e2     	add	x2, sp, #0x4b8
 84ce0fc: b27f03e3     	orr	x3, xzr, #0x2
 84ce100: aa0303e4     	mov	x4, x3
 84ce104: 97c772e3     	bl	0x76aac90 <_cgo_topofstack+0x843c0>
 84ce108: b50001c0     	cbnz	x0, 0x84ce140 <crosscall2+0xda1970>
 84ce10c: d503201f     	nop
 84ce110: b27c03e0     	orr	x0, xzr, #0x10
 84ce114: b0020841     	adrp	x1, 0xc5d7000
 84ce118: 91070021     	add	x1, x1, #0x1c0
 84ce11c: b24003e2     	orr	x2, xzr, #0x1
 84ce120: 97c39d14     	bl	0x75b5570 <.text+0x23570>
 84ce124: 90ff1bc3     	adrp	x3, 0x6846000
 84ce128: 9108b063     	add	x3, x3, #0x22c
 84ce12c: b27b03e4     	orr	x4, xzr, #0x20
 84ce130: a9001003     	stp	x3, x4, [x0]
 84ce134: aa0003e1     	mov	x1, x0
 84ce138: 90025720     	adrp	x0, 0xcfb2000
 84ce13c: 9113c000     	add	x0, x0, #0x4f0
 84ce140: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 84ce144: 912343ff     	add	sp, sp, #0x8d0
 84ce148: d65f03c0     	ret
 84ce14c: 8a0400a6     	and	x6, x5, x4
 84ce150: d37cecc6     	lsl	x6, x6, #4
 84ce154: 910020c6     	add	x6, x6, #0x8
 84ce158: f8666867     	ldr	x7, [x3, x6]
 84ce15c: 8b060066     	add	x6, x3, x6
 84ce160: eb07001f     	cmp	x0, x7
 84ce164: 54000120     	b.eq	0x84ce188 <crosscall2+0xda19b8>
 84ce168: 910004a5     	add	x5, x5, #0x1
 84ce16c: b5ffff07     	cbnz	x7, 0x84ce14c <crosscall2+0xda197c>
 84ce170: f9025be1     	str	x1, [sp, #0x4b0]
 84ce174: aa0003e1     	mov	x1, x0
 84ce178: aa0203e0     	mov	x0, x2
 84ce17c: 97c38ced     	bl	0x75b1530 <.text+0x1f530>
 84ce180: f9425be1     	ldr	x1, [sp, #0x4b0]
 84ce184: 17ffffbe     	b	0x84ce07c <crosscall2+0xda18ac>
 84ce188: f94004c0     	ldr	x0, [x6, #0x8]
 84ce18c: 17ffffbc     	b	0x84ce07c <crosscall2+0xda18ac>
 84ce190: a90087e0     	stp	x0, x1, [sp, #0x8]
 84ce194: a9018fe2     	stp	x2, x3, [sp, #0x18]
 84ce198: f90017e4     	str	x4, [sp, #0x28]
 84ce19c: aa1e03e3     	mov	x3, x30
 84ce1a0: 97c55a18     	bl	0x7624a00 <.text+0x92a00>
 84ce1a4: a94087e0     	ldp	x0, x1, [sp, #0x8]
 84ce1a8: a9418fe2     	ldp	x2, x3, [sp, #0x18]
 84ce1ac: f94017e4     	ldr	x4, [sp, #0x28]
 84ce1b0: 17fffeec     	b	0x84cdd60 <crosscall2+0xda1590>
		...
