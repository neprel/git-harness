
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 acd6430: f9400b90     	ldr	x16, [x28, #0x10]
 acd6434: d10503f1     	sub	x17, sp, #0x140
 acd6438: eb10023f     	cmp	x17, x16
 acd643c: 540024e9     	b.ls	0xacd68d8 <crosscall2+0x35aa108>
 acd6440: d10703f4     	sub	x20, sp, #0x1c0
 acd6444: a93ffa9d     	stp	x29, x30, [x20, #-0x8]
 acd6448: 9100029f     	mov	sp, x20
 acd644c: d10023fd     	sub	x29, sp, #0x8
 acd6450: f900e7e0     	str	x0, [sp, #0x1c8]
 acd6454: b4001441     	cbz	x1, 0xacd66dc <crosscall2+0x35a9f0c>
 acd6458: a91c87e0     	stp	x0, x1, [sp, #0x1c8]
 acd645c: aa0103e2     	mov	x2, x1
 acd6460: aa0003e1     	mov	x1, x0
 acd6464: aa1f03e0     	mov	x0, xzr
 acd6468: 9724a9da     	bl	0x7600bd0 <.text+0x6ebd0>
 acd646c: f9005fe0     	str	x0, [sp, #0xb8]
 acd6470: a9080be1     	stp	x1, x2, [sp, #0x80]
 acd6474: a95c87e0     	ldp	x0, x1, [sp, #0x1c8]
 acd6478: 9727c0e6     	bl	0x76c6810 <_cgo_topofstack+0x9ff40>
 acd647c: d503201f     	nop
 acd6480: b4000101     	cbz	x1, 0xacd64a0 <crosscall2+0x35a9cd0>
 acd6484: 39800003     	ldrsb	x3, [x0]
 acd6488: d3401c63     	ubfx	x3, x3, #0, #8
 acd648c: 7101ec7f     	cmp	w3, #0x7b
 acd6490: 54000081     	b.ne	0xacd64a0 <crosscall2+0x35a9cd0>
 acd6494: a9480be1     	ldp	x1, x2, [sp, #0x80]
 acd6498: f9405fe0     	ldr	x0, [sp, #0xb8]
 acd649c: 14000037     	b	0xacd6578 <crosscall2+0x35a9da8>
 acd64a0: a95c87e0     	ldp	x0, x1, [sp, #0x1c8]
 acd64a4: 97271897     	bl	0x769c700 <_cgo_topofstack+0x75e30>
 acd64a8: b4000403     	cbz	x3, 0xacd6528 <crosscall2+0x35a9d58>
 acd64ac: a9127fff     	stp	xzr, xzr, [sp, #0x120]
 acd64b0: b4000043     	cbz	x3, 0xacd64b8 <crosscall2+0x35a9ce8>
 acd64b4: f9400463     	ldr	x3, [x3, #0x8]
 acd64b8: a91213e3     	stp	x3, x4, [sp, #0x120]
 acd64bc: 90fdd9c0     	adrp	x0, 0x680e000
 acd64c0: 91260c00     	add	x0, x0, #0x983
 acd64c4: d2800361     	mov	x1, #0x1b               // =27
 acd64c8: 910483e2     	add	x2, sp, #0x120
 acd64cc: b24003e3     	orr	x3, xzr, #0x1
 acd64d0: aa0303e4     	mov	x4, x3
 acd64d4: 972751ef     	bl	0x76aac90 <_cgo_topofstack+0x843c0>
 acd64d8: b50001c0     	cbnz	x0, 0xacd6510 <crosscall2+0x35a9d40>
 acd64dc: d503201f     	nop
 acd64e0: b27c03e0     	orr	x0, xzr, #0x10
 acd64e4: b000c801     	adrp	x1, 0xc5d7000
 acd64e8: 91070021     	add	x1, x1, #0x1c0
 acd64ec: b24003e2     	orr	x2, xzr, #0x1
 acd64f0: 97237c20     	bl	0x75b5570 <.text+0x23570>
 acd64f4: 90fdd9c3     	adrp	x3, 0x680e000
 acd64f8: 91260c63     	add	x3, x3, #0x983
 acd64fc: d2800364     	mov	x4, #0x1b               // =27
 acd6500: a9001003     	stp	x3, x4, [x0]
 acd6504: aa0003e1     	mov	x1, x0
 acd6508: 900116e0     	adrp	x0, 0xcfb2000
 acd650c: 9113c000     	add	x0, x0, #0x4f0
 acd6510: aa0103e2     	mov	x2, x1
 acd6514: aa0003e1     	mov	x1, x0
 acd6518: aa1f03e0     	mov	x0, xzr
 acd651c: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 acd6520: 910703ff     	add	sp, sp, #0x1c0
 acd6524: d65f03c0     	ret
 acd6528: d503201f     	nop
 acd652c: f1000c3f     	cmp	x1, #0x3
 acd6530: 5400024b     	b.lt	0xacd6578 <crosscall2+0x35a9da8>
 acd6534: 39800803     	ldrsb	x3, [x0, #0x2]
 acd6538: d3401c63     	ubfx	x3, x3, #0, #8
 acd653c: 79800004     	ldrsh	x4, [x0]
 acd6540: d3403c84     	ubfx	x4, x4, #0, #16
 acd6544: d2977de5     	mov	x5, #0xbbef             // =48111
 acd6548: 6b05009f     	cmp	w4, w5
 acd654c: 9a9f17e4     	cset	x4, eq
 acd6550: 7102fc7f     	cmp	w3, #0xbf
 acd6554: 9a9f17e3     	cset	x3, eq
 acd6558: 8a030083     	and	x3, x4, x3
 acd655c: 360000e3     	tbz	w3, #0x0, 0xacd6578 <crosscall2+0x35a9da8>
 acd6560: d1000c42     	sub	x2, x2, #0x3
 acd6564: cb0203e3     	neg	x3, x2
 acd6568: 937ffc63     	asr	x3, x3, #63
 acd656c: 92400463     	and	x3, x3, #0x3
 acd6570: 8b030000     	add	x0, x0, x3
 acd6574: d1000c21     	sub	x1, x1, #0x3
 acd6578: f90043e1     	str	x1, [sp, #0x80]
 acd657c: f9005fe0     	str	x0, [sp, #0xb8]
 acd6580: f90047e2     	str	x2, [sp, #0x88]
 acd6584: b27d03e0     	orr	x0, xzr, #0x8
 acd6588: 90009ea1     	adrp	x1, 0xc0aa000
 acd658c: 912d6021     	add	x1, x1, #0xb58
 acd6590: b24003e2     	orr	x2, xzr, #0x1
 acd6594: 97237b63     	bl	0x75b5320 <.text+0x23320>
 acd6598: f900dbe0     	str	x0, [sp, #0x1b0]
 acd659c: 900116e3     	adrp	x3, 0xcfb2000
 acd65a0: 9114c063     	add	x3, x3, #0x530
 acd65a4: 90014804     	adrp	x4, 0xd5d6000
 acd65a8: 91390084     	add	x4, x4, #0xe40
 acd65ac: a91913e3     	stp	x3, x4, [sp, #0x190]
 acd65b0: a9480be1     	ldp	x1, x2, [sp, #0x80]
 acd65b4: f0008003     	adrp	x3, 0xbcd9000
 acd65b8: 9103e063     	add	x3, x3, #0xf8
 acd65bc: aa0003e4     	mov	x4, x0
 acd65c0: 910643e5     	add	x5, sp, #0x190
 acd65c4: b24003e6     	orr	x6, xzr, #0x1
 acd65c8: aa0603e7     	mov	x7, x6
 acd65cc: f9405fe0     	ldr	x0, [sp, #0xb8]
 acd65d0: 972b6b20     	bl	0x77b1250 <crosscall2+0x84a80>
 acd65d4: b5000460     	cbnz	x0, 0xacd6660 <crosscall2+0x35a9e90>
 acd65d8: f940dbe5     	ldr	x5, [sp, #0x1b0]
 acd65dc: f94000a6     	ldr	x6, [x5]
 acd65e0: b4000406     	cbz	x6, 0xacd6660 <crosscall2+0x35a9e90>
 acd65e4: f94000c2     	ldr	x2, [x6]
 acd65e8: f9004fe2     	str	x2, [sp, #0x98]
 acd65ec: f100085f     	cmp	x2, #0x2
 acd65f0: 540000c8     	b.hi	0xacd6608 <crosscall2+0x35a9e38>
 acd65f4: 9103c3e3     	add	x3, sp, #0xf0
 acd65f8: a9007c7f     	stp	xzr, xzr, [x3]
 acd65fc: a9017c7f     	stp	xzr, xzr, [x3, #0x10]
 acd6600: 9103c3e0     	add	x0, sp, #0xf0
 acd6604: 14000006     	b	0xacd661c <crosscall2+0x35a9e4c>
 acd6608: 9000b640     	adrp	x0, 0xc39e000
 acd660c: 91192000     	add	x0, x0, #0x648
 acd6610: aa1f03e1     	mov	x1, xzr
 acd6614: 97252b73     	bl	0x76213e0 <.text+0x8f3e0>
 acd6618: f940dbe5     	ldr	x5, [sp, #0x1b0]
 acd661c: f90053e0     	str	x0, [sp, #0xa0]
 acd6620: f94000a1     	ldr	x1, [x5]
 acd6624: 9104c3e2     	add	x2, sp, #0x130
 acd6628: a9007c5f     	stp	xzr, xzr, [x2]
 acd662c: a9017c5f     	stp	xzr, xzr, [x2, #0x10]
 acd6630: a9027c5f     	stp	xzr, xzr, [x2, #0x20]
 acd6634: a9037c5f     	stp	xzr, xzr, [x2, #0x30]
 acd6638: a9047c5f     	stp	xzr, xzr, [x2, #0x40]
 acd663c: a9057c5f     	stp	xzr, xzr, [x2, #0x50]
 acd6640: 90009ea0     	adrp	x0, 0xc0aa000
 acd6644: 912d6000     	add	x0, x0, #0xb58
 acd6648: 9723888a     	bl	0x75b8870 <.text+0x26870>
 acd664c: aa1f03e0     	mov	x0, xzr
 acd6650: f9404fe1     	ldr	x1, [sp, #0x98]
 acd6654: aa1f03e2     	mov	x2, xzr
 acd6658: f94053e3     	ldr	x3, [sp, #0xa0]
 acd665c: 1400002c     	b	0xacd670c <crosscall2+0x35a9f3c>
 acd6660: a9117fff     	stp	xzr, xzr, [sp, #0x110]
 acd6664: b4000040     	cbz	x0, 0xacd666c <crosscall2+0x35a9e9c>
 acd6668: f9400400     	ldr	x0, [x0, #0x8]
 acd666c: a91107e0     	stp	x0, x1, [sp, #0x110]
 acd6670: f0fde0a0     	adrp	x0, 0x68ed000
 acd6674: 912f2800     	add	x0, x0, #0xbca
 acd6678: d2800741     	mov	x1, #0x3a               // =58
 acd667c: 910443e2     	add	x2, sp, #0x110
 acd6680: b24003e3     	orr	x3, xzr, #0x1
 acd6684: aa0303e4     	mov	x4, x3
 acd6688: 97275182     	bl	0x76aac90 <_cgo_topofstack+0x843c0>
 acd668c: b50001c0     	cbnz	x0, 0xacd66c4 <crosscall2+0x35a9ef4>
 acd6690: d503201f     	nop
 acd6694: b27c03e0     	orr	x0, xzr, #0x10
 acd6698: b000c801     	adrp	x1, 0xc5d7000
 acd669c: 91070021     	add	x1, x1, #0x1c0
 acd66a0: b24003e2     	orr	x2, xzr, #0x1
 acd66a4: 97237bb3     	bl	0x75b5570 <.text+0x23570>
 acd66a8: f0fde0a3     	adrp	x3, 0x68ed000
 acd66ac: 912f2863     	add	x3, x3, #0xbca
 acd66b0: d2800744     	mov	x4, #0x3a               // =58
 acd66b4: a9001003     	stp	x3, x4, [x0]
 acd66b8: aa0003e1     	mov	x1, x0
 acd66bc: 900116e0     	adrp	x0, 0xcfb2000
 acd66c0: 9113c000     	add	x0, x0, #0x4f0
 acd66c4: aa0103e2     	mov	x2, x1
 acd66c8: aa0003e1     	mov	x1, x0
 acd66cc: aa1f03e0     	mov	x0, xzr
 acd66d0: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 acd66d4: 910703ff     	add	sp, sp, #0x1c0
 acd66d8: d65f03c0     	ret
 acd66dc: aa1f03e0     	mov	x0, xzr
 acd66e0: aa1f03e1     	mov	x1, xzr
 acd66e4: aa1f03e2     	mov	x2, xzr
 acd66e8: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 acd66ec: 910703ff     	add	sp, sp, #0x1c0
 acd66f0: d65f03c0     	ret
 acd66f4: f9000045     	str	x5, [x2]
 acd66f8: 9104c3e0     	add	x0, sp, #0x130
 acd66fc: 97238879     	bl	0x75b88e0 <.text+0x268e0>
 acd6700: 39417be0     	ldrb	w0, [sp, #0x5e]
 acd6704: a94607e2     	ldp	x2, x1, [sp, #0x60]
 acd6708: f94053e3     	ldr	x3, [sp, #0xa0]
 acd670c: f9409be5     	ldr	x5, [sp, #0x130]
 acd6710: b4000585     	cbz	x5, 0xacd67c0 <crosscall2+0x35a9ff0>
 acd6714: a94018a5     	ldp	x5, x6, [x5]
 acd6718: 91000447     	add	x7, x2, #0x1
 acd671c: eb07003f     	cmp	x1, x7
 acd6720: 54000362     	b.hs	0xacd678c <crosscall2+0x35a9fbc>
 acd6724: f9003fe6     	str	x6, [sp, #0x78]
 acd6728: f9005be5     	str	x5, [sp, #0xb0]
 acd672c: 39017fe0     	strb	w0, [sp, #0x5f]
 acd6730: f10008ff     	cmp	x7, #0x2
 acd6734: 5400012c     	b.gt	0xacd6758 <crosscall2+0x35a9f88>
 acd6738: 37000100     	tbnz	w0, #0x0, 0xacd6758 <crosscall2+0x35a9f88>
 acd673c: b50000e2     	cbnz	x2, 0xacd6758 <crosscall2+0x35a9f88>
 acd6740: 910303e3     	add	x3, sp, #0xc0
 acd6744: a9007c7f     	stp	xzr, xzr, [x3]
 acd6748: a9017c7f     	stp	xzr, xzr, [x3, #0x10]
 acd674c: b27f03e1     	orr	x1, xzr, #0x2
 acd6750: b24003e0     	orr	x0, xzr, #0x1
 acd6754: 1400000e     	b	0xacd678c <crosscall2+0x35a9fbc>
 acd6758: aa0303e0     	mov	x0, x3
 acd675c: aa0103e2     	mov	x2, x1
 acd6760: b24003e3     	orr	x3, xzr, #0x1
 acd6764: 9000b644     	adrp	x4, 0xc39e000
 acd6768: 91192084     	add	x4, x4, #0x648
 acd676c: aa0703e1     	mov	x1, x7
 acd6770: 97252b50     	bl	0x76214b0 <.text+0x8f4b0>
 acd6774: f9405be5     	ldr	x5, [sp, #0xb0]
 acd6778: f9403fe6     	ldr	x6, [sp, #0x78]
 acd677c: aa0103e7     	mov	x7, x1
 acd6780: aa0003e3     	mov	x3, x0
 acd6784: aa0203e1     	mov	x1, x2
 acd6788: 39417fe0     	ldrb	w0, [sp, #0x5f]
 acd678c: f90053e3     	str	x3, [sp, #0xa0]
 acd6790: a90607e7     	stp	x7, x1, [sp, #0x60]
 acd6794: 39017be0     	strb	w0, [sp, #0x5e]
 acd6798: d10004e2     	sub	x2, x7, #0x1
 acd679c: 8b021062     	add	x2, x3, x2, lsl #4
 acd67a0: f9000446     	str	x6, [x2, #0x8]
 acd67a4: b002b27b     	adrp	x27, 0x10323000
 acd67a8: b947d364     	ldr	w4, [x27, #0x7d0]
 acd67ac: 34fffa44     	cbz	w4, 0xacd66f4 <crosscall2+0x35a9f24>
 acd67b0: f9400044     	ldr	x4, [x2]
 acd67b4: 9725406b     	bl	0x7626960 <_cgo_topofstack+0x90>
 acd67b8: a9001325     	stp	x5, x4, [x25]
 acd67bc: 17ffffce     	b	0xacd66f4 <crosscall2+0x35a9f24>
 acd67c0: f90033e2     	str	x2, [sp, #0x60]
 acd67c4: f900d7e3     	str	x3, [sp, #0x1a8]
 acd67c8: aa0303e0     	mov	x0, x3
 acd67cc: aa0103e3     	mov	x3, x1
 acd67d0: aa0203e1     	mov	x1, x2
 acd67d4: aa0303e2     	mov	x2, x3
 acd67d8: 9728348e     	bl	0x76e3a10 <_cgo_topofstack+0xbd140>
 acd67dc: f940d7e3     	ldr	x3, [sp, #0x1a8]
 acd67e0: f94033e0     	ldr	x0, [sp, #0x60]
 acd67e4: 14000005     	b	0xacd67f8 <crosscall2+0x35aa028>
 acd67e8: f940d3e4     	ldr	x4, [sp, #0x1a0]
 acd67ec: 91004083     	add	x3, x4, #0x10
 acd67f0: f9404be4     	ldr	x4, [sp, #0x90]
 acd67f4: d1000480     	sub	x0, x4, #0x1
 acd67f8: f100001f     	cmp	x0, #0x0
 acd67fc: 5400060d     	b.le	0xacd68bc <crosscall2+0x35aa0ec>
 acd6800: f9004be0     	str	x0, [sp, #0x90]
 acd6804: f900d3e3     	str	x3, [sp, #0x1a0]
 acd6808: a9400c62     	ldp	x2, x3, [x3]
 acd680c: f9003be3     	str	x3, [sp, #0x70]
 acd6810: f90057e2     	str	x2, [sp, #0xa8]
 acd6814: f940dbe4     	ldr	x4, [sp, #0x1b0]
 acd6818: f9400081     	ldr	x1, [x4]
 acd681c: 90009ea0     	adrp	x0, 0xc0aa000
 acd6820: 912d6000     	add	x0, x0, #0xb58
 acd6824: 9723144b     	bl	0x759b950 <.text+0x9950>
 acd6828: a9400c02     	ldp	x2, x3, [x0]
 acd682c: f9400804     	ldr	x4, [x0, #0x10]
 acd6830: f94057e0     	ldr	x0, [sp, #0xa8]
 acd6834: f9403be1     	ldr	x1, [sp, #0x70]
 acd6838: 975fdd4a     	bl	0x84cdd60 <crosscall2+0xda1590>
 acd683c: b4fffd60     	cbz	x0, 0xacd67e8 <crosscall2+0x35aa018>
 acd6840: a90e7fff     	stp	xzr, xzr, [sp, #0xe0]
 acd6844: b4000040     	cbz	x0, 0xacd684c <crosscall2+0x35aa07c>
 acd6848: f9400400     	ldr	x0, [x0, #0x8]
 acd684c: a90e07e0     	stp	x0, x1, [sp, #0xe0]
 acd6850: 90fdd260     	adrp	x0, 0x6722000
 acd6854: 9106d400     	add	x0, x0, #0x1b5
 acd6858: b27f0be1     	orr	x1, xzr, #0xe
 acd685c: 910383e2     	add	x2, sp, #0xe0
 acd6860: b24003e3     	orr	x3, xzr, #0x1
 acd6864: aa0303e4     	mov	x4, x3
 acd6868: 9727510a     	bl	0x76aac90 <_cgo_topofstack+0x843c0>
 acd686c: b50001c0     	cbnz	x0, 0xacd68a4 <crosscall2+0x35aa0d4>
 acd6870: d503201f     	nop
 acd6874: b27c03e0     	orr	x0, xzr, #0x10
 acd6878: b000c801     	adrp	x1, 0xc5d7000
 acd687c: 91070021     	add	x1, x1, #0x1c0
 acd6880: b24003e2     	orr	x2, xzr, #0x1
 acd6884: 97237b3b     	bl	0x75b5570 <.text+0x23570>
 acd6888: 90fdd263     	adrp	x3, 0x6722000
 acd688c: 9106d463     	add	x3, x3, #0x1b5
 acd6890: b27f0be4     	orr	x4, xzr, #0xe
 acd6894: a9001003     	stp	x3, x4, [x0]
 acd6898: aa0003e1     	mov	x1, x0
 acd689c: 900116e0     	adrp	x0, 0xcfb2000
 acd68a0: 9113c000     	add	x0, x0, #0x4f0
 acd68a4: aa0103e2     	mov	x2, x1
 acd68a8: aa0003e1     	mov	x1, x0
 acd68ac: aa1f03e0     	mov	x0, xzr
 acd68b0: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 acd68b4: 910703ff     	add	sp, sp, #0x1c0
 acd68b8: d65f03c0     	ret
 acd68bc: f940dbe3     	ldr	x3, [sp, #0x1b0]
 acd68c0: f9400060     	ldr	x0, [x3]
 acd68c4: aa1f03e1     	mov	x1, xzr
 acd68c8: aa1f03e2     	mov	x2, xzr
 acd68cc: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 acd68d0: 910703ff     	add	sp, sp, #0x1c0
 acd68d4: d65f03c0     	ret
 acd68d8: a90087e0     	stp	x0, x1, [sp, #0x8]
 acd68dc: aa1e03e3     	mov	x3, x30
 acd68e0: 97253848     	bl	0x7624a00 <.text+0x92a00>
 acd68e4: a94087e0     	ldp	x0, x1, [sp, #0x8]
 acd68e8: 17fffed2     	b	0xacd6430 <crosscall2+0x35a9c60>
 acd68ec: 00000000     	udf	#0x0
