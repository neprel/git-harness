
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 a8d45b0: f9400b90     	ldr	x16, [x28, #0x10]
 a8d45b4: d11e83f1     	sub	x17, sp, #0x7a0
 a8d45b8: eb10023f     	cmp	x17, x16
 a8d45bc: 54002f89     	b.ls	0xa8d4bac <crosscall2+0x31a83dc>
 a8d45c0: d12083f4     	sub	x20, sp, #0x820
 a8d45c4: a93ffa9d     	stp	x29, x30, [x20, #-0x8]
 a8d45c8: 9100029f     	mov	sp, x20
 a8d45cc: d10023fd     	sub	x29, sp, #0x8
 a8d45d0: b4000061     	cbz	x1, 0xa8d45dc <crosscall2+0x31a7e0c>
 a8d45d4: f9400023     	ldr	x3, [x1]
 a8d45d8: 14000002     	b	0xa8d45e0 <crosscall2+0x31a7e10>
 a8d45dc: aa1f03e3     	mov	x3, xzr
 a8d45e0: b40003a3     	cbz	x3, 0xa8d4654 <crosscall2+0x31a7e84>
 a8d45e4: f90417e0     	str	x0, [sp, #0x828]
 a8d45e8: f9041be1     	str	x1, [sp, #0x830]
 a8d45ec: b4000061     	cbz	x1, 0xa8d45f8 <crosscall2+0x31a7e28>
 a8d45f0: f9400023     	ldr	x3, [x1]
 a8d45f4: 14000002     	b	0xa8d45fc <crosscall2+0x31a7e2c>
 a8d45f8: aa1f03e3     	mov	x3, xzr
 a8d45fc: d000bea0     	adrp	x0, 0xc0aa000
 a8d4600: 912d6000     	add	x0, x0, #0xb58
 a8d4604: aa0303e1     	mov	x1, x3
 a8d4608: aa1f03e2     	mov	x2, xzr
 a8d460c: 97351f75     	bl	0x761c3e0 <.text+0x8a3e0>
 a8d4610: f9026fe0     	str	x0, [sp, #0x4d8]
 a8d4614: 911ea3e2     	add	x2, sp, #0x7a8
 a8d4618: a9007c5f     	stp	xzr, xzr, [x2]
 a8d461c: a9017c5f     	stp	xzr, xzr, [x2, #0x10]
 a8d4620: a9027c5f     	stp	xzr, xzr, [x2, #0x20]
 a8d4624: a9037c5f     	stp	xzr, xzr, [x2, #0x30]
 a8d4628: a9047c5f     	stp	xzr, xzr, [x2, #0x40]
 a8d462c: a9057c5f     	stp	xzr, xzr, [x2, #0x50]
 a8d4630: d000bea0     	adrp	x0, 0xc0aa000
 a8d4634: 912d6000     	add	x0, x0, #0xb58
 a8d4638: f9441be1     	ldr	x1, [sp, #0x830]
 a8d463c: 9733908d     	bl	0x75b8870 <.text+0x26870>
 a8d4640: aa1f03e0     	mov	x0, xzr
 a8d4644: aa1f03e1     	mov	x1, xzr
 a8d4648: aa1f03e2     	mov	x2, xzr
 a8d464c: aa1f03e3     	mov	x3, xzr
 a8d4650: 1400000e     	b	0xa8d4688 <crosscall2+0x31a7eb8>
 a8d4654: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 a8d4658: 912083ff     	add	sp, sp, #0x820
 a8d465c: d65f03c0     	ret
 a8d4660: f9025fe3     	str	x3, [sp, #0x4b8]
 a8d4664: f9025be6     	str	x6, [sp, #0x4b0]
 a8d4668: f9027fe2     	str	x2, [sp, #0x4f8]
 a8d466c: 39123fe4     	strb	w4, [sp, #0x48f]
 a8d4670: 911ea3e0     	add	x0, sp, #0x7a8
 a8d4674: 9733909b     	bl	0x75b88e0 <.text+0x268e0>
 a8d4678: 39523fe0     	ldrb	w0, [sp, #0x48f]
 a8d467c: f9425be1     	ldr	x1, [sp, #0x4b0]
 a8d4680: f9427fe2     	ldr	x2, [sp, #0x4f8]
 a8d4684: f9425fe3     	ldr	x3, [sp, #0x4b8]
 a8d4688: f9025be1     	str	x1, [sp, #0x4b0]
 a8d468c: f9027fe2     	str	x2, [sp, #0x4f8]
 a8d4690: 911ea3fb     	add	x27, sp, #0x7a8
 a8d4694: a9401b65     	ldp	x5, x6, [x27]
 a8d4698: b4000a45     	cbz	x5, 0xa8d47e0 <crosscall2+0x31a8010>
 a8d469c: f9025fe3     	str	x3, [sp, #0x4b8]
 a8d46a0: 39123fe0     	strb	w0, [sp, #0x48f]
 a8d46a4: a94004a0     	ldp	x0, x1, [x5]
 a8d46a8: f90257e1     	str	x1, [sp, #0x4a8]
 a8d46ac: f9027be0     	str	x0, [sp, #0x4f0]
 a8d46b0: a9400cc2     	ldp	x2, x3, [x6]
 a8d46b4: f90273e2     	str	x2, [sp, #0x4e0]
 a8d46b8: f9024be3     	str	x3, [sp, #0x490]
 a8d46bc: f94008c4     	ldr	x4, [x6, #0x10]
 a8d46c0: f9024fe4     	str	x4, [sp, #0x498]
 a8d46c4: 976fe5a7     	bl	0x84cdd60 <crosscall2+0xda1590>
 a8d46c8: b40005c0     	cbz	x0, 0xa8d4780 <crosscall2+0x31a7fb0>
 a8d46cc: f9425be5     	ldr	x5, [sp, #0x4b0]
 a8d46d0: 910004a6     	add	x6, x5, #0x1
 a8d46d4: f9425fe2     	ldr	x2, [sp, #0x4b8]
 a8d46d8: eb06005f     	cmp	x2, x6
 a8d46dc: 540000a3     	b.lo	0xa8d46f0 <crosscall2+0x31a7f20>
 a8d46e0: f9427fe2     	ldr	x2, [sp, #0x4f8]
 a8d46e4: f9425fe3     	ldr	x3, [sp, #0x4b8]
 a8d46e8: 39523fe4     	ldrb	w4, [sp, #0x48f]
 a8d46ec: 1400001a     	b	0xa8d4754 <crosscall2+0x31a7f84>
 a8d46f0: f90287e1     	str	x1, [sp, #0x508]
 a8d46f4: f90267e0     	str	x0, [sp, #0x4c8]
 a8d46f8: f10008df     	cmp	x6, #0x2
 a8d46fc: 5400014c     	b.gt	0xa8d4724 <crosscall2+0x31a7f54>
 a8d4700: 39523fe3     	ldrb	w3, [sp, #0x48f]
 a8d4704: 37000103     	tbnz	w3, #0x0, 0xa8d4724 <crosscall2+0x31a7f54>
 a8d4708: b50000e5     	cbnz	x5, 0xa8d4724 <crosscall2+0x31a7f54>
 a8d470c: 911dc3e2     	add	x2, sp, #0x770
 a8d4710: a9007c5f     	stp	xzr, xzr, [x2]
 a8d4714: a9017c5f     	stp	xzr, xzr, [x2, #0x10]
 a8d4718: b27f03e3     	orr	x3, xzr, #0x2
 a8d471c: b24003e4     	orr	x4, xzr, #0x1
 a8d4720: 1400000d     	b	0xa8d4754 <crosscall2+0x31a7f84>
 a8d4724: f9427fe0     	ldr	x0, [sp, #0x4f8]
 a8d4728: aa0603e1     	mov	x1, x6
 a8d472c: b24003e3     	orr	x3, xzr, #0x1
 a8d4730: 9000e244     	adrp	x4, 0xc51c000
 a8d4734: 913e6084     	add	x4, x4, #0xf98
 a8d4738: 9735335e     	bl	0x76214b0 <.text+0x8f4b0>
 a8d473c: aa0103e6     	mov	x6, x1
 a8d4740: aa0203e3     	mov	x3, x2
 a8d4744: 39523fe4     	ldrb	w4, [sp, #0x48f]
 a8d4748: f94287e1     	ldr	x1, [sp, #0x508]
 a8d474c: aa0003e2     	mov	x2, x0
 a8d4750: f94267e0     	ldr	x0, [sp, #0x4c8]
 a8d4754: d10004c5     	sub	x5, x6, #0x1
 a8d4758: 8b051045     	add	x5, x2, x5, lsl #4
 a8d475c: f90000a0     	str	x0, [x5]
 a8d4760: f002d27b     	adrp	x27, 0x10323000
 a8d4764: b947d367     	ldr	w7, [x27, #0x7d0]
 a8d4768: 34000087     	cbz	w7, 0xa8d4778 <crosscall2+0x31a7fa8>
 a8d476c: f94004a7     	ldr	x7, [x5, #0x8]
 a8d4770: 9735487c     	bl	0x7626960 <_cgo_topofstack+0x90>
 a8d4774: a9001f21     	stp	x1, x7, [x25]
 a8d4778: f90004a1     	str	x1, [x5, #0x8]
 a8d477c: 17ffffb9     	b	0xa8d4660 <crosscall2+0x31a7e90>
 a8d4780: d000bea0     	adrp	x0, 0xc0aa000
 a8d4784: 912d6000     	add	x0, x0, #0xb58
 a8d4788: f9426fe1     	ldr	x1, [sp, #0x4d8]
 a8d478c: f9427be2     	ldr	x2, [sp, #0x4f0]
 a8d4790: f94257e3     	ldr	x3, [sp, #0x4a8]
 a8d4794: 97331daf     	bl	0x759be50 <.text+0x9e50>
 a8d4798: f9424be4     	ldr	x4, [sp, #0x490]
 a8d479c: f9424fe5     	ldr	x5, [sp, #0x498]
 a8d47a0: a9009404     	stp	x4, x5, [x0, #0x8]
 a8d47a4: f002d27b     	adrp	x27, 0x10323000
 a8d47a8: b947d364     	ldr	w4, [x27, #0x7d0]
 a8d47ac: 35000064     	cbnz	w4, 0xa8d47b8 <crosscall2+0x31a7fe8>
 a8d47b0: f94273e2     	ldr	x2, [sp, #0x4e0]
 a8d47b4: 14000005     	b	0xa8d47c8 <crosscall2+0x31a7ff8>
 a8d47b8: f9400001     	ldr	x1, [x0]
 a8d47bc: 97354869     	bl	0x7626960 <_cgo_topofstack+0x90>
 a8d47c0: f94273e2     	ldr	x2, [sp, #0x4e0]
 a8d47c4: a9000722     	stp	x2, x1, [x25]
 a8d47c8: f9000002     	str	x2, [x0]
 a8d47cc: 39523fe4     	ldrb	w4, [sp, #0x48f]
 a8d47d0: f9425fe3     	ldr	x3, [sp, #0x4b8]
 a8d47d4: f9425be6     	ldr	x6, [sp, #0x4b0]
 a8d47d8: f9427fe2     	ldr	x2, [sp, #0x4f8]
 a8d47dc: 17ffffa1     	b	0xa8d4660 <crosscall2+0x31a7e90>
 a8d47e0: aa1f03e4     	mov	x4, xzr
 a8d47e4: 14000007     	b	0xa8d4800 <crosscall2+0x31a8030>
 a8d47e8: aa0203e5     	mov	x5, x2
 a8d47ec: f9400046     	ldr	x6, [x2]
 a8d47f0: f10000df     	cmp	x6, #0x0
 a8d47f4: 9a840484     	cinc	x4, x4, ne
 a8d47f8: 910040a2     	add	x2, x5, #0x10
 a8d47fc: d1000421     	sub	x1, x1, #0x1
 a8d4800: f100003f     	cmp	x1, #0x0
 a8d4804: 54ffff2c     	b.gt	0xa8d47e8 <crosscall2+0x31a8018>
 a8d4808: b40001c4     	cbz	x4, 0xa8d4840 <crosscall2+0x31a8070>
 a8d480c: f90253e4     	str	x4, [sp, #0x4a0]
 a8d4810: 9000e240     	adrp	x0, 0xc51c000
 a8d4814: 913e6000     	add	x0, x0, #0xf98
 a8d4818: aa1f03e1     	mov	x1, xzr
 a8d481c: aa0403e2     	mov	x2, x4
 a8d4820: 973532f0     	bl	0x76213e0 <.text+0x8f3e0>
 a8d4824: f94253e3     	ldr	x3, [sp, #0x4a0]
 a8d4828: f903d3e3     	str	x3, [sp, #0x7a0]
 a8d482c: 911e43fb     	add	x27, sp, #0x790
 a8d4830: a9007f60     	stp	x0, xzr, [x27]
 a8d4834: f9427fe3     	ldr	x3, [sp, #0x4f8]
 a8d4838: f9425be4     	ldr	x4, [sp, #0x4b0]
 a8d483c: 140000b4     	b	0xa8d4b0c <crosscall2+0x31a833c>
 a8d4840: aa1f03e0     	mov	x0, xzr
 a8d4844: aa1f03e1     	mov	x1, xzr
 a8d4848: b4000220     	cbz	x0, 0xa8d488c <crosscall2+0x31a80bc>
 a8d484c: 3980001b     	ldrsb	x27, [x0]
 a8d4850: b0013703     	adrp	x3, 0xcfb5000
 a8d4854: 91294063     	add	x3, x3, #0xa50
 a8d4858: eb03001f     	cmp	x0, x3
 a8d485c: 540014a1     	b.ne	0xa8d4af0 <crosscall2+0x31a8320>
 a8d4860: aa0103e0     	mov	x0, x1
 a8d4864: 973563db     	bl	0x762d7d0 <_cgo_topofstack+0x6f00>
 a8d4868: d28002c2     	mov	x2, #0x16               // =22
 a8d486c: aa0003e3     	mov	x3, x0
 a8d4870: aa0103e4     	mov	x4, x1
 a8d4874: aa1f03e5     	mov	x5, xzr
 a8d4878: aa1f03e6     	mov	x6, xzr
 a8d487c: f94417e0     	ldr	x0, [sp, #0x828]
 a8d4880: d0fdf741     	adrp	x1, 0x67be000
 a8d4884: 9135cc21     	add	x1, x1, #0xd73
 a8d4888: 940036ae     	bl	0xa8e2340 <crosscall2+0x31b5b70>
 a8d488c: f94417e1     	ldr	x1, [sp, #0x828]
 a8d4890: 3980003b     	ldrsb	x27, [x1]
 a8d4894: 91004022     	add	x2, x1, #0x10
 a8d4898: 9002d27b     	adrp	x27, 0x10320000
 a8d489c: 39516363     	ldrb	w3, [x27, #0x458]
 a8d48a0: 360000e3     	tbz	w3, #0x0, 0xa8d48bc <crosscall2+0x31a80ec>
 a8d48a4: b24003e3     	orr	x3, xzr, #0x1
 a8d48a8: 2a1f03fb     	mov	w27, wzr
 a8d48ac: 88fbfc43     	casal	w27, w3, [x2]
 a8d48b0: 6b1f037f     	cmp	w27, wzr
 a8d48b4: 9a9f17e4     	cset	x4, eq
 a8d48b8: 14000008     	b	0xa8d48d8 <crosscall2+0x31a8108>
 a8d48bc: b24003e3     	orr	x3, xzr, #0x1
 a8d48c0: 885ffc5b     	ldaxr	w27, [x2]
 a8d48c4: 6b1f037f     	cmp	w27, wzr
 a8d48c8: 54000061     	b.ne	0xa8d48d4 <crosscall2+0x31a8104>
 a8d48cc: 881bfc43     	stlxr	w27, w3, [x2]
 a8d48d0: b5ffff9b     	cbnz	x27, 0xa8d48c0 <crosscall2+0x31a80f0>
 a8d48d4: 9a9f17e4     	cset	x4, eq
 a8d48d8: f90297e2     	str	x2, [sp, #0x528]
 a8d48dc: 91004020     	add	x0, x1, #0x10
 a8d48e0: f90277e0     	str	x0, [sp, #0x4e8]
 a8d48e4: 37000044     	tbnz	w4, #0x0, 0xa8d48ec <crosscall2+0x31a811c>
 a8d48e8: 97356942     	bl	0x762edf0 <_cgo_topofstack+0x8520>
 a8d48ec: b00135c0     	adrp	x0, 0xcf8d000
 a8d48f0: 9118a000     	add	x0, x0, #0x628
 a8d48f4: 973380e3     	bl	0x75b4c80 <.text+0x22c80>
 a8d48f8: f9040be0     	str	x0, [sp, #0x810]
 a8d48fc: f94417e1     	ldr	x1, [sp, #0x828]
 a8d4900: f9402c22     	ldr	x2, [x1, #0x58]
 a8d4904: f9400042     	ldr	x2, [x2]
 a8d4908: 3980005b     	ldrsb	x27, [x2]
 a8d490c: f002d27b     	adrp	x27, 0x10323000
 a8d4910: b947d363     	ldr	w3, [x27, #0x7d0]
 a8d4914: 34000183     	cbz	w3, 0xa8d4944 <crosscall2+0x31a8174>
 a8d4918: f90293e2     	str	x2, [sp, #0x520]
 a8d491c: f940c803     	ldr	x3, [x0, #0x190]
 a8d4920: 97354810     	bl	0x7626960 <_cgo_topofstack+0x90>
 a8d4924: f9426fe4     	ldr	x4, [sp, #0x4d8]
 a8d4928: a9000f24     	stp	x4, x3, [x25]
 a8d492c: aa0003e1     	mov	x1, x0
 a8d4930: b00135c0     	adrp	x0, 0xcf8d000
 a8d4934: 9118a000     	add	x0, x0, #0x628
 a8d4938: 9733901a     	bl	0x75b89a0 <.text+0x269a0>
 a8d493c: f9440be0     	ldr	x0, [sp, #0x810]
 a8d4940: f94293e2     	ldr	x2, [sp, #0x520]
 a8d4944: aa0003e1     	mov	x1, x0
 a8d4948: d2800138     	mov	x24, #0x9               // =9
 a8d494c: acc14450     	ldp	q16, q17, [x2], #0x20
 a8d4950: ac814410     	stp	q16, q17, [x0], #0x20
 a8d4954: acc14450     	ldp	q16, q17, [x2], #0x20
 a8d4958: ac814410     	stp	q16, q17, [x0], #0x20
 a8d495c: d1000718     	sub	x24, x24, #0x1
 a8d4960: b5ffff78     	cbnz	x24, 0xa8d494c <crosscall2+0x31a817c>
 a8d4964: f9426fe0     	ldr	x0, [sp, #0x4d8]
 a8d4968: f900c820     	str	x0, [x1, #0x190]
 a8d496c: 910023e0     	add	x0, sp, #0x8
 a8d4970: d2800138     	mov	x24, #0x9               // =9
 a8d4974: acc14430     	ldp	q16, q17, [x1], #0x20
 a8d4978: ac814410     	stp	q16, q17, [x0], #0x20
 a8d497c: acc14430     	ldp	q16, q17, [x1], #0x20
 a8d4980: ac814410     	stp	q16, q17, [x0], #0x20
 a8d4984: d1000718     	sub	x24, x24, #0x1
 a8d4988: b5ffff78     	cbnz	x24, 0xa8d4974 <crosscall2+0x31a81a4>
 a8d498c: 976fe69d     	bl	0x84ce400 <crosscall2+0xda1c30>
 a8d4990: 9114c3e2     	add	x2, sp, #0x530
 a8d4994: 910923e0     	add	x0, sp, #0x248
 a8d4998: d2800138     	mov	x24, #0x9               // =9
 a8d499c: acc14410     	ldp	q16, q17, [x0], #0x20
 a8d49a0: ac814450     	stp	q16, q17, [x2], #0x20
 a8d49a4: acc14410     	ldp	q16, q17, [x0], #0x20
 a8d49a8: ac814450     	stp	q16, q17, [x2], #0x20
 a8d49ac: d1000718     	sub	x24, x24, #0x1
 a8d49b0: b5ffff78     	cbnz	x24, 0xa8d499c <crosscall2+0x31a81cc>
 a8d49b4: f002d27b     	adrp	x27, 0x10323000
 a8d49b8: b947d360     	ldr	w0, [x27, #0x7d0]
 a8d49bc: 340000c0     	cbz	w0, 0xa8d49d4 <crosscall2+0x31a8204>
 a8d49c0: b00135c0     	adrp	x0, 0xcf8d000
 a8d49c4: 9118a000     	add	x0, x0, #0x628
 a8d49c8: f9440be1     	ldr	x1, [sp, #0x810]
 a8d49cc: 9114c3e2     	add	x2, sp, #0x530
 a8d49d0: 97338ff4     	bl	0x75b89a0 <.text+0x269a0>
 a8d49d4: f9440be1     	ldr	x1, [sp, #0x810]
 a8d49d8: 9114c3e2     	add	x2, sp, #0x530
 a8d49dc: d2800138     	mov	x24, #0x9               // =9
 a8d49e0: acc14450     	ldp	q16, q17, [x2], #0x20
 a8d49e4: ac814430     	stp	q16, q17, [x1], #0x20
 a8d49e8: acc14450     	ldp	q16, q17, [x2], #0x20
 a8d49ec: ac814430     	stp	q16, q17, [x1], #0x20
 a8d49f0: d1000718     	sub	x24, x24, #0x1
 a8d49f4: b5ffff78     	cbnz	x24, 0xa8d49e0 <crosscall2+0x31a8210>
 a8d49f8: d503201f     	nop
 a8d49fc: 90012720     	adrp	x0, 0xcdb8000
 a8d4a00: 913b6000     	add	x0, x0, #0xed8
 a8d4a04: 9733809f     	bl	0x75b4c80 <.text+0x22c80>
 a8d4a08: f94417e1     	ldr	x1, [sp, #0x828]
 a8d4a0c: f9402c22     	ldr	x2, [x1, #0x58]
 a8d4a10: 3980005b     	ldrsb	x27, [x2]
 a8d4a14: f002d27b     	adrp	x27, 0x10323000
 a8d4a18: b947d363     	ldr	w3, [x27, #0x7d0]
 a8d4a1c: 34000203     	cbz	w3, 0xa8d4a5c <crosscall2+0x31a828c>
 a8d4a20: f90407e0     	str	x0, [sp, #0x808]
 a8d4a24: f9028fe2     	str	x2, [sp, #0x518]
 a8d4a28: f9400003     	ldr	x3, [x0]
 a8d4a2c: f9402c24     	ldr	x4, [x1, #0x58]
 a8d4a30: 973547d4     	bl	0x7626980 <_cgo_topofstack+0xb0>
 a8d4a34: f9440be5     	ldr	x5, [sp, #0x810]
 a8d4a38: a9000f25     	stp	x5, x3, [x25]
 a8d4a3c: a9011320     	stp	x0, x4, [x25, #0x10]
 a8d4a40: aa0003e1     	mov	x1, x0
 a8d4a44: 90012720     	adrp	x0, 0xcdb8000
 a8d4a48: 913b6000     	add	x0, x0, #0xed8
 a8d4a4c: 97338fd5     	bl	0x75b89a0 <.text+0x269a0>
 a8d4a50: f94407e0     	ldr	x0, [sp, #0x808]
 a8d4a54: f94417e1     	ldr	x1, [sp, #0x828]
 a8d4a58: f9428fe2     	ldr	x2, [sp, #0x518]
 a8d4a5c: aa0003e3     	mov	x3, x0
 a8d4a60: d2800178     	mov	x24, #0xb               // =11
 a8d4a64: acc14450     	ldp	q16, q17, [x2], #0x20
 a8d4a68: ac814410     	stp	q16, q17, [x0], #0x20
 a8d4a6c: acc14450     	ldp	q16, q17, [x2], #0x20
 a8d4a70: ac814410     	stp	q16, q17, [x0], #0x20
 a8d4a74: d1000718     	sub	x24, x24, #0x1
 a8d4a78: b5ffff78     	cbnz	x24, 0xa8d4a64 <crosscall2+0x31a8294>
 a8d4a7c: 3dc00050     	ldr	q16, [x2]
 a8d4a80: 3d800010     	str	q16, [x0]
 a8d4a84: f9400859     	ldr	x25, [x2, #0x10]
 a8d4a88: f9000819     	str	x25, [x0, #0x10]
 a8d4a8c: f9440be2     	ldr	x2, [sp, #0x810]
 a8d4a90: f9000062     	str	x2, [x3]
 a8d4a94: f9002c23     	str	x3, [x1, #0x58]
 a8d4a98: d503201f     	nop
 a8d4a9c: d503201f     	nop
 a8d4aa0: 9002d27b     	adrp	x27, 0x10320000
 a8d4aa4: 39516362     	ldrb	w2, [x27, #0x458]
 a8d4aa8: 360000c2     	tbz	w2, #0x0, 0xa8d4ac0 <crosscall2+0x31a82f0>
 a8d4aac: 92800002     	mov	x2, #-0x1               // =-1
 a8d4ab0: f94297e3     	ldr	x3, [sp, #0x528]
 a8d4ab4: b8e20061     	ldaddal	w2, w1, [x3]
 a8d4ab8: 8b020021     	add	x1, x1, x2
 a8d4abc: 14000007     	b	0xa8d4ad8 <crosscall2+0x31a8308>
 a8d4ac0: 92800002     	mov	x2, #-0x1               // =-1
 a8d4ac4: f94297e3     	ldr	x3, [sp, #0x528]
 a8d4ac8: 885ffc61     	ldaxr	w1, [x3]
 a8d4acc: 8b020021     	add	x1, x1, x2
 a8d4ad0: 881bfc61     	stlxr	w27, w1, [x3]
 a8d4ad4: b5ffffbb     	cbnz	x27, 0xa8d4ac8 <crosscall2+0x31a82f8>
 a8d4ad8: 34000061     	cbz	w1, 0xa8d4ae4 <crosscall2+0x31a8314>
 a8d4adc: f94277e0     	ldr	x0, [sp, #0x4e8]
 a8d4ae0: 973569a0     	bl	0x762f160 <_cgo_topofstack+0x8890>
 a8d4ae4: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 a8d4ae8: 912083ff     	add	sp, sp, #0x820
 a8d4aec: d65f03c0     	ret
 a8d4af0: 900097e1     	adrp	x1, 0xbbd0000
 a8d4af4: 9105a021     	add	x1, x1, #0x168
 a8d4af8: 9000e242     	adrp	x2, 0xc51c000
 a8d4afc: 913e6042     	add	x2, x2, #0xf98
 a8d4b00: 9733718c     	bl	0x75b1130 <.text+0x1f130>
 a8d4b04: 91004063     	add	x3, x3, #0x10
 a8d4b08: d1000484     	sub	x4, x4, #0x1
 a8d4b0c: f100009f     	cmp	x4, #0x0
 a8d4b10: 5400046d     	b.le	0xa8d4b9c <crosscall2+0x31a83cc>
 a8d4b14: a9401865     	ldp	x5, x6, [x3]
 a8d4b18: b4ffff65     	cbz	x5, 0xa8d4b04 <crosscall2+0x31a8334>
 a8d4b1c: 911e43fb     	add	x27, sp, #0x790
 a8d4b20: a9401f60     	ldp	x0, x7, [x27]
 a8d4b24: 910004e1     	add	x1, x7, #0x1
 a8d4b28: f943d3e2     	ldr	x2, [sp, #0x7a0]
 a8d4b2c: eb01005f     	cmp	x2, x1
 a8d4b30: 540001e2     	b.hs	0xa8d4b6c <crosscall2+0x31a839c>
 a8d4b34: f9026be4     	str	x4, [sp, #0x4d0]
 a8d4b38: f9028be3     	str	x3, [sp, #0x510]
 a8d4b3c: f90283e6     	str	x6, [sp, #0x500]
 a8d4b40: f90263e5     	str	x5, [sp, #0x4c0]
 a8d4b44: b24003e3     	orr	x3, xzr, #0x1
 a8d4b48: 9000e244     	adrp	x4, 0xc51c000
 a8d4b4c: 913e6084     	add	x4, x4, #0xf98
 a8d4b50: 97353258     	bl	0x76214b0 <.text+0x8f4b0>
 a8d4b54: f903d3e2     	str	x2, [sp, #0x7a0]
 a8d4b58: f903cbe0     	str	x0, [sp, #0x790]
 a8d4b5c: f9428be3     	ldr	x3, [sp, #0x510]
 a8d4b60: f9426be4     	ldr	x4, [sp, #0x4d0]
 a8d4b64: f94263e5     	ldr	x5, [sp, #0x4c0]
 a8d4b68: f94283e6     	ldr	x6, [sp, #0x500]
 a8d4b6c: f903cfe1     	str	x1, [sp, #0x798]
 a8d4b70: d1000427     	sub	x7, x1, #0x1
 a8d4b74: 8b071007     	add	x7, x0, x7, lsl #4
 a8d4b78: f90000e5     	str	x5, [x7]
 a8d4b7c: f002d27b     	adrp	x27, 0x10323000
 a8d4b80: b947d365     	ldr	w5, [x27, #0x7d0]
 a8d4b84: 34000085     	cbz	w5, 0xa8d4b94 <crosscall2+0x31a83c4>
 a8d4b88: f94004e5     	ldr	x5, [x7, #0x8]
 a8d4b8c: 97354775     	bl	0x7626960 <_cgo_topofstack+0x90>
 a8d4b90: a9001726     	stp	x6, x5, [x25]
 a8d4b94: f90004e6     	str	x6, [x7, #0x8]
 a8d4b98: 17ffffdb     	b	0xa8d4b04 <crosscall2+0x31a8334>
 a8d4b9c: b0013700     	adrp	x0, 0xcfb5000
 a8d4ba0: 91294000     	add	x0, x0, #0xa50
 a8d4ba4: 911e43e1     	add	x1, sp, #0x790
 a8d4ba8: 17ffff28     	b	0xa8d4848 <crosscall2+0x31a8078>
 a8d4bac: a90087e0     	stp	x0, x1, [sp, #0x8]
 a8d4bb0: aa1e03e3     	mov	x3, x30
 a8d4bb4: 97353f93     	bl	0x7624a00 <.text+0x92a00>
 a8d4bb8: a94087e0     	ldp	x0, x1, [sp, #0x8]
 a8d4bbc: 17fffe7d     	b	0xa8d45b0 <crosscall2+0x31a7de0>
