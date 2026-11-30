
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 84ce400: f9400b90     	ldr	x16, [x28, #0x10]
 84ce404: d11903f1     	sub	x17, sp, #0x640
 84ce408: eb10023f     	cmp	x17, x16
 84ce40c: 540019a9     	b.ls	0x84ce740 <crosscall2+0xda1f70>
 84ce410: d11b03f4     	sub	x20, sp, #0x6c0
 84ce414: a93ffa9d     	stp	x29, x30, [x20, #-0x8]
 84ce418: 9100029f     	mov	sp, x20
 84ce41c: d10023fd     	sub	x29, sp, #0x8
 84ce420: 912423e3     	add	x3, sp, #0x908
 84ce424: d2800124     	mov	x4, #0x9                // =9
 84ce428: a8817c7f     	stp	xzr, xzr, [x3], #0x10
 84ce42c: a8817c7f     	stp	xzr, xzr, [x3], #0x10
 84ce430: a8817c7f     	stp	xzr, xzr, [x3], #0x10
 84ce434: a8817c7f     	stp	xzr, xzr, [x3], #0x10
 84ce438: d1000484     	sub	x4, x4, #0x1
 84ce43c: b5ffff64     	cbnz	x4, 0x84ce428 <crosscall2+0xda1c58>
 84ce440: f9442fe1     	ldr	x1, [sp, #0x858]
 84ce444: 911963e2     	add	x2, sp, #0x658
 84ce448: a9007c5f     	stp	xzr, xzr, [x2]
 84ce44c: a9017c5f     	stp	xzr, xzr, [x2, #0x10]
 84ce450: a9027c5f     	stp	xzr, xzr, [x2, #0x20]
 84ce454: a9037c5f     	stp	xzr, xzr, [x2, #0x30]
 84ce458: a9047c5f     	stp	xzr, xzr, [x2, #0x40]
 84ce45c: a9057c5f     	stp	xzr, xzr, [x2, #0x50]
 84ce460: 9001dee0     	adrp	x0, 0xc0aa000
 84ce464: 912d6000     	add	x0, x0, #0xb58
 84ce468: 97c3a902     	bl	0x75b8870 <.text+0x26870>
 84ce46c: 14000003     	b	0x84ce478 <crosscall2+0xda1ca8>
 84ce470: 911963e0     	add	x0, sp, #0x658
 84ce474: 97c3a91b     	bl	0x75b88e0 <.text+0x268e0>
 84ce478: 911963fb     	add	x27, sp, #0x658
 84ce47c: a9400760     	ldp	x0, x1, [x27]
 84ce480: b4001480     	cbz	x0, 0x84ce710 <crosscall2+0xda1f40>
 84ce484: a9400800     	ldp	x0, x2, [x0]
 84ce488: f90147e0     	str	x0, [sp, #0x288]
 84ce48c: f9013be2     	str	x2, [sp, #0x270]
 84ce490: a9400820     	ldp	x0, x2, [x1]
 84ce494: f90133e2     	str	x2, [sp, #0x260]
 84ce498: f90143e0     	str	x0, [sp, #0x280]
 84ce49c: f9400820     	ldr	x0, [x1, #0x10]
 84ce4a0: f90137e0     	str	x0, [sp, #0x268]
 84ce4a4: 910fa3e0     	add	x0, sp, #0x3e8
 84ce4a8: a9007c1f     	stp	xzr, xzr, [x0]
 84ce4ac: a9017c1f     	stp	xzr, xzr, [x0, #0x10]
 84ce4b0: a9027c1f     	stp	xzr, xzr, [x0, #0x20]
 84ce4b4: 910a83e0     	add	x0, sp, #0x2a0
 84ce4b8: d28000a1     	mov	x1, #0x5                // =5
 84ce4bc: a8817c1f     	stp	xzr, xzr, [x0], #0x10
 84ce4c0: a8817c1f     	stp	xzr, xzr, [x0], #0x10
 84ce4c4: a8817c1f     	stp	xzr, xzr, [x0], #0x10
 84ce4c8: a8817c1f     	stp	xzr, xzr, [x0], #0x10
 84ce4cc: d1000421     	sub	x1, x1, #0x1
 84ce4d0: b5ffff61     	cbnz	x1, 0x84ce4bc <crosscall2+0xda1cec>
 84ce4d4: f900001f     	str	xzr, [x0]
 84ce4d8: b201c3e0     	mov	x0, #-0x7f7f7f7f7f7f7f80 // =-9187201950435737472
 84ce4dc: f90153e0     	str	x0, [sp, #0x2a0]
 84ce4e0: 910a83e0     	add	x0, sp, #0x2a0
 84ce4e4: f901ffe0     	str	x0, [sp, #0x3f8]
 84ce4e8: 97c5444e     	bl	0x761f620 <.text+0x8d620>
 84ce4ec: f901fbe0     	str	x0, [sp, #0x3f0]
 84ce4f0: 9001dee0     	adrp	x0, 0xc0aa000
 84ce4f4: 912d6000     	add	x0, x0, #0xb58
 84ce4f8: 910fa3e1     	add	x1, sp, #0x3e8
 84ce4fc: f94147e2     	ldr	x2, [sp, #0x288]
 84ce500: f9413be3     	ldr	x3, [sp, #0x270]
 84ce504: 97c33653     	bl	0x759be50 <.text+0x9e50>
 84ce508: f94133e1     	ldr	x1, [sp, #0x260]
 84ce50c: f94137e2     	ldr	x2, [sp, #0x268]
 84ce510: a9008801     	stp	x1, x2, [x0, #0x8]
 84ce514: b003f2bb     	adrp	x27, 0x10323000
 84ce518: b947d361     	ldr	w1, [x27, #0x7d0]
 84ce51c: 35000061     	cbnz	w1, 0x84ce528 <crosscall2+0xda1d58>
 84ce520: f94143e2     	ldr	x2, [sp, #0x280]
 84ce524: 14000005     	b	0x84ce538 <crosscall2+0xda1d68>
 84ce528: f9400001     	ldr	x1, [x0]
 84ce52c: 97c5610d     	bl	0x7626960 <_cgo_topofstack+0x90>
 84ce530: f94143e2     	ldr	x2, [sp, #0x280]
 84ce534: a9000722     	stp	x2, x1, [x25]
 84ce538: f9000002     	str	x2, [x0]
 84ce53c: 911063e1     	add	x1, sp, #0x418
 84ce540: d2800122     	mov	x2, #0x9                // =9
 84ce544: a8817c3f     	stp	xzr, xzr, [x1], #0x10
 84ce548: a8817c3f     	stp	xzr, xzr, [x1], #0x10
 84ce54c: a8817c3f     	stp	xzr, xzr, [x1], #0x10
 84ce550: a8817c3f     	stp	xzr, xzr, [x1], #0x10
 84ce554: d1000442     	sub	x2, x2, #0x1
 84ce558: b5ffff62     	cbnz	x2, 0x84ce544 <crosscall2+0xda1d74>
 84ce55c: 910fa3e0     	add	x0, sp, #0x3e8
 84ce560: 940014b8     	bl	0x84d3840 <crosscall2+0xda7070>
 84ce564: 911063e2     	add	x2, sp, #0x418
 84ce568: 910023e3     	add	x3, sp, #0x8
 84ce56c: d2800138     	mov	x24, #0x9               // =9
 84ce570: acc14470     	ldp	q16, q17, [x3], #0x20
 84ce574: ac814450     	stp	q16, q17, [x2], #0x20
 84ce578: acc14470     	ldp	q16, q17, [x3], #0x20
 84ce57c: ac814450     	stp	q16, q17, [x2], #0x20
 84ce580: d1000718     	sub	x24, x24, #0x1
 84ce584: b5ffff78     	cbnz	x24, 0x84ce570 <crosscall2+0xda1da0>
 84ce588: b5fff741     	cbnz	x1, 0x84ce470 <crosscall2+0xda1ca0>
 84ce58c: f9413be2     	ldr	x2, [sp, #0x270]
 84ce590: f1002c5f     	cmp	x2, #0xb
 84ce594: 54000a41     	b.ne	0x84ce6dc <crosscall2+0xda1f0c>
 84ce598: f94147e1     	ldr	x1, [sp, #0x288]
 84ce59c: f9400023     	ldr	x3, [x1]
 84ce5a0: d28cae04     	mov	x4, #0x6570             // =25968
 84ce5a4: f2adae44     	movk	x4, #0x6d72, lsl #16
 84ce5a8: f2ce6d24     	movk	x4, #0x7369, lsl #32
 84ce5ac: f2ed2e64     	movk	x4, #0x6973, lsl #48
 84ce5b0: eb04007f     	cmp	x3, x4
 84ce5b4: 54000961     	b.ne	0x84ce6e0 <crosscall2+0xda1f10>
 84ce5b8: 79401023     	ldrh	w3, [x1, #0x8]
 84ce5bc: d28dcde4     	mov	x4, #0x6e6f             // =28271
 84ce5c0: 6b04007f     	cmp	w3, w4
 84ce5c4: 540008e1     	b.ne	0x84ce6e0 <crosscall2+0xda1f10>
 84ce5c8: 39402823     	ldrb	w3, [x1, #0xa]
 84ce5cc: 7101cc7f     	cmp	w3, #0x73
 84ce5d0: 54000881     	b.ne	0x84ce6e0 <crosscall2+0xda1f10>
 84ce5d4: f9438be3     	ldr	x3, [sp, #0x710]
 84ce5d8: f94233e4     	ldr	x4, [sp, #0x460]
 84ce5dc: b40007c4     	cbz	x4, 0x84ce6d4 <crosscall2+0xda1f04>
 84ce5e0: f9014be3     	str	x3, [sp, #0x290]
 84ce5e4: f9014fe4     	str	x4, [sp, #0x298]
 84ce5e8: d2800900     	mov	x0, #0x48               // =72
 84ce5ec: f00224e1     	adrp	x1, 0xc96d000
 84ce5f0: 91154021     	add	x1, x1, #0x550
 84ce5f4: b24003e2     	orr	x2, xzr, #0x1
 84ce5f8: 97c3a032     	bl	0x75b66c0 <.text+0x246c0>
 84ce5fc: f9414be1     	ldr	x1, [sp, #0x290]
 84ce600: b4000241     	cbz	x1, 0x84ce648 <crosscall2+0xda1e78>
 84ce604: b003f2bb     	adrp	x27, 0x10323000
 84ce608: b947d363     	ldr	w3, [x27, #0x7d0]
 84ce60c: 34000123     	cbz	w3, 0x84ce630 <crosscall2+0xda1e60>
 84ce610: f9013fe0     	str	x0, [sp, #0x278]
 84ce614: aa0103e2     	mov	x2, x1
 84ce618: aa0003e1     	mov	x1, x0
 84ce61c: f00224e0     	adrp	x0, 0xc96d000
 84ce620: 91154000     	add	x0, x0, #0x550
 84ce624: 97c3a8df     	bl	0x75b89a0 <.text+0x269a0>
 84ce628: f9413fe0     	ldr	x0, [sp, #0x278]
 84ce62c: f9414be1     	ldr	x1, [sp, #0x290]
 84ce630: ad404430     	ldp	q16, q17, [x1]
 84ce634: ad004410     	stp	q16, q17, [x0]
 84ce638: ad414430     	ldp	q16, q17, [x1, #0x20]
 84ce63c: ad014410     	stp	q16, q17, [x0, #0x20]
 84ce640: f9402039     	ldr	x25, [x1, #0x40]
 84ce644: f9002019     	str	x25, [x0, #0x40]
 84ce648: f9414fe1     	ldr	x1, [sp, #0x298]
 84ce64c: a9400c22     	ldp	x2, x3, [x1]
 84ce650: b4000142     	cbz	x2, 0x84ce678 <crosscall2+0xda1ea8>
 84ce654: f9400824     	ldr	x4, [x1, #0x10]
 84ce658: a9009003     	stp	x3, x4, [x0, #0x8]
 84ce65c: b003f2bb     	adrp	x27, 0x10323000
 84ce660: b947d363     	ldr	w3, [x27, #0x7d0]
 84ce664: 34000083     	cbz	w3, 0x84ce674 <crosscall2+0xda1ea4>
 84ce668: f9400003     	ldr	x3, [x0]
 84ce66c: 97c560bd     	bl	0x7626960 <_cgo_topofstack+0x90>
 84ce670: a9000f22     	stp	x2, x3, [x25]
 84ce674: f9000002     	str	x2, [x0]
 84ce678: a9418c22     	ldp	x2, x3, [x1, #0x18]
 84ce67c: b4000142     	cbz	x2, 0x84ce6a4 <crosscall2+0xda1ed4>
 84ce680: f9401424     	ldr	x4, [x1, #0x28]
 84ce684: a9021003     	stp	x3, x4, [x0, #0x20]
 84ce688: b003f2bb     	adrp	x27, 0x10323000
 84ce68c: b947d363     	ldr	w3, [x27, #0x7d0]
 84ce690: 34000083     	cbz	w3, 0x84ce6a0 <crosscall2+0xda1ed0>
 84ce694: f9400c03     	ldr	x3, [x0, #0x18]
 84ce698: 97c560b2     	bl	0x7626960 <_cgo_topofstack+0x90>
 84ce69c: a9000f22     	stp	x2, x3, [x25]
 84ce6a0: f9000c02     	str	x2, [x0, #0x18]
 84ce6a4: a9430c22     	ldp	x2, x3, [x1, #0x30]
 84ce6a8: b4000142     	cbz	x2, 0x84ce6d0 <crosscall2+0xda1f00>
 84ce6ac: f9402021     	ldr	x1, [x1, #0x40]
 84ce6b0: a9038403     	stp	x3, x1, [x0, #0x38]
 84ce6b4: b003f2bb     	adrp	x27, 0x10323000
 84ce6b8: b947d361     	ldr	w1, [x27, #0x7d0]
 84ce6bc: 34000081     	cbz	w1, 0x84ce6cc <crosscall2+0xda1efc>
 84ce6c0: f9401801     	ldr	x1, [x0, #0x30]
 84ce6c4: 97c560a7     	bl	0x7626960 <_cgo_topofstack+0x90>
 84ce6c8: a9000722     	stp	x2, x1, [x25]
 84ce6cc: f9001802     	str	x2, [x0, #0x30]
 84ce6d0: aa0003e3     	mov	x3, x0
 84ce6d4: f9038be3     	str	x3, [sp, #0x710]
 84ce6d8: 17ffff66     	b	0x84ce470 <crosscall2+0xda1ca0>
 84ce6dc: f94147e1     	ldr	x1, [sp, #0x288]
 84ce6e0: 910023e3     	add	x3, sp, #0x8
 84ce6e4: 911063e4     	add	x4, sp, #0x418
 84ce6e8: d2800138     	mov	x24, #0x9               // =9
 84ce6ec: acc14490     	ldp	q16, q17, [x4], #0x20
 84ce6f0: ac814470     	stp	q16, q17, [x3], #0x20
 84ce6f4: acc14490     	ldp	q16, q17, [x4], #0x20
 84ce6f8: ac814470     	stp	q16, q17, [x3], #0x20
 84ce6fc: d1000718     	sub	x24, x24, #0x1
 84ce700: b5ffff78     	cbnz	x24, 0x84ce6ec <crosscall2+0xda1f1c>
 84ce704: 911b23e0     	add	x0, sp, #0x6c8
 84ce708: 97fffeae     	bl	0x84ce1c0 <crosscall2+0xda19f0>
 84ce70c: 17ffff59     	b	0x84ce470 <crosscall2+0xda1ca0>
 84ce710: 912423e0     	add	x0, sp, #0x908
 84ce714: 911b23e1     	add	x1, sp, #0x6c8
 84ce718: d2800138     	mov	x24, #0x9               // =9
 84ce71c: acc14430     	ldp	q16, q17, [x1], #0x20
 84ce720: ac814410     	stp	q16, q17, [x0], #0x20
 84ce724: acc14430     	ldp	q16, q17, [x1], #0x20
 84ce728: ac814410     	stp	q16, q17, [x0], #0x20
 84ce72c: d1000718     	sub	x24, x24, #0x1
 84ce730: b5ffff78     	cbnz	x24, 0x84ce71c <crosscall2+0xda1f4c>
 84ce734: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 84ce738: 911b03ff     	add	sp, sp, #0x6c0
 84ce73c: d65f03c0     	ret
 84ce740: aa1e03e3     	mov	x3, x30
 84ce744: 97c558af     	bl	0x7624a00 <.text+0x92a00>
 84ce748: 17ffff2e     	b	0x84ce400 <crosscall2+0xda1c30>
 84ce74c: 00000000     	udf	#0x0
