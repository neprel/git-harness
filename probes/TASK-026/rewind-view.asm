
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 abc7f30: f9400b90     	ldr	x16, [x28, #0x10]
 abc7f34: d289ee1b     	mov	x27, #0x4f70            // =20336
 abc7f38: f2a0009b     	movk	x27, #0x4, lsl #16
 abc7f3c: eb3b63f1     	subs	x17, sp, x27
 abc7f40: 54008863     	b.lo	0xabc904c <crosscall2+0x349c87c>
 abc7f44: eb10023f     	cmp	x17, x16
 abc7f48: 54008829     	b.ls	0xabc904c <crosscall2+0x349c87c>
 abc7f4c: d13fc3f4     	sub	x20, sp, #0xff0
 abc7f50: d1411294     	sub	x20, x20, #0x44, lsl #12 // =0x44000
 abc7f54: a93ffa9d     	stp	x29, x30, [x20, #-0x8]
 abc7f58: 9100029f     	mov	sp, x20
 abc7f5c: d10023fd     	sub	x29, sp, #0x8
 abc7f60: 9101c3fb     	add	x27, sp, #0x70
 abc7f64: 9141177b     	add	x27, x27, #0x45, lsl #12 // =0x45000
 abc7f68: a9000760     	stp	x0, x1, [x27]
 abc7f6c: 910203fb     	add	x27, sp, #0x80
 abc7f70: 9141177b     	add	x27, x27, #0x45, lsl #12 // =0x45000
 abc7f74: a9000f62     	stp	x2, x3, [x27]
 abc7f78: 910243fb     	add	x27, sp, #0x90
 abc7f7c: 9141177b     	add	x27, x27, #0x45, lsl #12 // =0x45000
 abc7f80: a9001764     	stp	x4, x5, [x27]
 abc7f84: 910283fb     	add	x27, sp, #0xa0
 abc7f88: 9141177b     	add	x27, x27, #0x45, lsl #12 // =0x45000
 abc7f8c: a9001f66     	stp	x6, x7, [x27]
 abc7f90: 9102c3fb     	add	x27, sp, #0xb0
 abc7f94: 9141177b     	add	x27, x27, #0x45, lsl #12 // =0x45000
 abc7f98: a9002768     	stp	x8, x9, [x27]
 abc7f9c: 914117fb     	add	x27, sp, #0x45, lsl #12 // =0x45000
 abc7fa0: 3903036a     	strb	w10, [x27, #0xc0]
 abc7fa4: 914113e2     	add	x2, sp, #0x44, lsl #12  // =0x44000
 abc7fa8: 913fe042     	add	x2, x2, #0xff8
 abc7fac: a9007c5f     	stp	xzr, xzr, [x2]
 abc7fb0: a9017c5f     	stp	xzr, xzr, [x2, #0x10]
 abc7fb4: a9027c5f     	stp	xzr, xzr, [x2, #0x20]
 abc7fb8: a9037c5f     	stp	xzr, xzr, [x2, #0x30]
 abc7fbc: a9047c5f     	stp	xzr, xzr, [x2, #0x40]
 abc7fc0: a9057c5f     	stp	xzr, xzr, [x2, #0x50]
 abc7fc4: a9067c5f     	stp	xzr, xzr, [x2, #0x60]
 abc7fc8: f900385f     	str	xzr, [x2, #0x70]
 abc7fcc: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc7fd0: f9683b62     	ldr	x2, [x27, #0x5070]
 abc7fd4: f9400042     	ldr	x2, [x2]
 abc7fd8: b40000a2     	cbz	x2, 0xabc7fec <crosscall2+0x349b81c>
 abc7fdc: f9400042     	ldr	x2, [x2]
 abc7fe0: b4000062     	cbz	x2, 0xabc7fec <crosscall2+0x349b81c>
 abc7fe4: a9400440     	ldp	x0, x1, [x2]
 abc7fe8: 14000003     	b	0xabc7ff4 <crosscall2+0x349b824>
 abc7fec: aa1f03e1     	mov	x1, xzr
 abc7ff0: aa1f03e0     	mov	x0, xzr
 abc7ff4: 97f34a9f     	bl	0xa89aa70 <crosscall2+0x316e2a0>
 abc7ff8: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc7ffc: f913e360     	str	x0, [x27, #0x27c0]
 abc8000: d0011660     	adrp	x0, 0xce96000
 abc8004: 91052000     	add	x0, x0, #0x148
 abc8008: 914117e1     	add	x1, sp, #0x45, lsl #12  // =0x45000
 abc800c: 9101c021     	add	x1, x1, #0x70
 abc8010: 9727a494     	bl	0x75b1260 <.text+0x1f260>
 abc8014: 9140cfe2     	add	x2, sp, #0x33, lsl #12  // =0x33000
 abc8018: 91302042     	add	x2, x2, #0xc08
 abc801c: d28089c3     	mov	x3, #0x44e              // =1102
 abc8020: a8817c5f     	stp	xzr, xzr, [x2], #0x10
 abc8024: a8817c5f     	stp	xzr, xzr, [x2], #0x10
 abc8028: a8817c5f     	stp	xzr, xzr, [x2], #0x10
 abc802c: a8817c5f     	stp	xzr, xzr, [x2], #0x10
 abc8030: d1000463     	sub	x3, x3, #0x1
 abc8034: b5ffff63     	cbnz	x3, 0xabc8020 <crosscall2+0x349b850>
 abc8038: a9007c5f     	stp	xzr, xzr, [x2]
 abc803c: f900085f     	str	xzr, [x2, #0x10]
 abc8040: d0012262     	adrp	x2, 0xd016000
 abc8044: 9103a042     	add	x2, x2, #0xe8
 abc8048: 913023fb     	add	x27, sp, #0xc08
 abc804c: 9140cf7b     	add	x27, x27, #0x33, lsl #12 // =0x33000
 abc8050: a9000362     	stp	x2, x0, [x27]
 abc8054: 9140cfe2     	add	x2, sp, #0x33, lsl #12  // =0x33000
 abc8058: 91306042     	add	x2, x2, #0xc18
 abc805c: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8060: f953e363     	ldr	x3, [x27, #0x27c0]
 abc8064: aa0303e0     	mov	x0, x3
 abc8068: d28089b8     	mov	x24, #0x44d             // =1101
 abc806c: acc14470     	ldp	q16, q17, [x3], #0x20
 abc8070: ac814450     	stp	q16, q17, [x2], #0x20
 abc8074: acc14470     	ldp	q16, q17, [x3], #0x20
 abc8078: ac814450     	stp	q16, q17, [x2], #0x20
 abc807c: d1000718     	sub	x24, x24, #0x1
 abc8080: b5ffff78     	cbnz	x24, 0xabc806c <crosscall2+0x349b89c>
 abc8084: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc8088: f9684762     	ldr	x2, [x27, #0x5088]
 abc808c: b4000502     	cbz	x2, 0xabc812c <crosscall2+0x349b95c>
 abc8090: 9101c3fb     	add	x27, sp, #0x70
 abc8094: 9141177b     	add	x27, x27, #0x45, lsl #12 // =0x45000
 abc8098: a9400760     	ldp	x0, x1, [x27]
 abc809c: 910203fb     	add	x27, sp, #0x80
 abc80a0: 9141177b     	add	x27, x27, #0x45, lsl #12 // =0x45000
 abc80a4: a9400f62     	ldp	x2, x3, [x27]
 abc80a8: 910243fb     	add	x27, sp, #0x90
 abc80ac: 9141177b     	add	x27, x27, #0x45, lsl #12 // =0x45000
 abc80b0: a9401764     	ldp	x4, x5, [x27]
 abc80b4: 910283fb     	add	x27, sp, #0xa0
 abc80b8: 9141177b     	add	x27, x27, #0x45, lsl #12 // =0x45000
 abc80bc: a9401f66     	ldp	x6, x7, [x27]
 abc80c0: 9102c3fb     	add	x27, sp, #0xb0
 abc80c4: 9141177b     	add	x27, x27, #0x45, lsl #12 // =0x45000
 abc80c8: a9402768     	ldp	x8, x9, [x27]
 abc80cc: 914117fb     	add	x27, sp, #0x45, lsl #12 // =0x45000
 abc80d0: 3943036a     	ldrb	w10, [x27, #0xc0]
 abc80d4: 97fffdb3     	bl	0xabc77a0 <crosscall2+0x349afd0>
 abc80d8: 910283fb     	add	x27, sp, #0xa0
 abc80dc: 9141177b     	add	x27, x27, #0x45, lsl #12 // =0x45000
 abc80e0: a940336b     	ldp	x11, x12, [x27]
 abc80e4: b4007b0c     	cbz	x12, 0xabc9044 <crosscall2+0x349c874>
 abc80e8: 9acc0c05     	sdiv	x5, x0, x12
 abc80ec: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc80f0: f9684766     	ldr	x6, [x27, #0x5088]
 abc80f4: f10000bf     	cmp	x5, #0x0
 abc80f8: b24003e4     	orr	x4, xzr, #0x1
 abc80fc: 9a85d085     	csel	x5, x4, x5, le
 abc8100: 8b0b00a5     	add	x5, x5, x11
 abc8104: eb0500df     	cmp	x6, x5
 abc8108: 9a85b0c5     	csel	x5, x6, x5, lt
 abc810c: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8110: f913cf65     	str	x5, [x27, #0x2798]
 abc8114: aa1f03e0     	mov	x0, xzr
 abc8118: aa1f03e1     	mov	x1, xzr
 abc811c: aa1f03e2     	mov	x2, xzr
 abc8120: aa1f03e3     	mov	x3, xzr
 abc8124: aa1f03e6     	mov	x6, xzr
 abc8128: 14000068     	b	0xabc82c8 <crosscall2+0x349baf8>
 abc812c: d283cc03     	mov	x3, #0x1e60             // =7776
 abc8130: 8b000063     	add	x3, x3, x0
 abc8134: 90fde364     	adrp	x4, 0x6834000
 abc8138: 91337884     	add	x4, x4, #0xcde
 abc813c: b27f0fe5     	orr	x5, xzr, #0x1e
 abc8140: 913f03fb     	add	x27, sp, #0xfc0
 abc8144: 9141137b     	add	x27, x27, #0x44, lsl #12 // =0x44000
 abc8148: a9001764     	stp	x4, x5, [x27]
 abc814c: 91408be4     	add	x4, sp, #0x22, lsl #12  // =0x22000
 abc8150: 911f8084     	add	x4, x4, #0x7e0
 abc8154: d2800158     	mov	x24, #0xa               // =10
 abc8158: acc14470     	ldp	q16, q17, [x3], #0x20
 abc815c: ac814490     	stp	q16, q17, [x4], #0x20
 abc8160: acc14470     	ldp	q16, q17, [x3], #0x20
 abc8164: ac814490     	stp	q16, q17, [x4], #0x20
 abc8168: d1000718     	sub	x24, x24, #0x1
 abc816c: b5ffff78     	cbnz	x24, 0xabc8158 <crosscall2+0x349b988>
 abc8170: f9400079     	ldr	x25, [x3]
 abc8174: f9000099     	str	x25, [x4]
 abc8178: 910023e3     	add	x3, sp, #0x8
 abc817c: 91408be4     	add	x4, sp, #0x22, lsl #12  // =0x22000
 abc8180: 911f8084     	add	x4, x4, #0x7e0
 abc8184: d2800158     	mov	x24, #0xa               // =10
 abc8188: acc14490     	ldp	q16, q17, [x4], #0x20
 abc818c: ac814470     	stp	q16, q17, [x3], #0x20
 abc8190: acc14490     	ldp	q16, q17, [x4], #0x20
 abc8194: ac814470     	stp	q16, q17, [x3], #0x20
 abc8198: d1000718     	sub	x24, x24, #0x1
 abc819c: b5ffff78     	cbnz	x24, 0xabc8188 <crosscall2+0x349b9b8>
 abc81a0: f9400099     	ldr	x25, [x4]
 abc81a4: f9000079     	str	x25, [x3]
 abc81a8: 914113e0     	add	x0, sp, #0x44, lsl #12  // =0x44000
 abc81ac: 913f0000     	add	x0, x0, #0xfc0
 abc81b0: b24003e1     	orr	x1, xzr, #0x1
 abc81b4: aa0103e2     	mov	x2, x1
 abc81b8: 9763bb3e     	bl	0x84b6eb0 <crosscall2+0xd8a6e0>
 abc81bc: 91408be3     	add	x3, sp, #0x22, lsl #12  // =0x22000
 abc81c0: 911f8063     	add	x3, x3, #0x7e0
 abc81c4: 9140cfe4     	add	x4, sp, #0x33, lsl #12  // =0x33000
 abc81c8: 91302084     	add	x4, x4, #0xc08
 abc81cc: d28089d8     	mov	x24, #0x44e             // =1102
 abc81d0: acc14490     	ldp	q16, q17, [x4], #0x20
 abc81d4: ac814470     	stp	q16, q17, [x3], #0x20
 abc81d8: acc14490     	ldp	q16, q17, [x4], #0x20
 abc81dc: ac814470     	stp	q16, q17, [x3], #0x20
 abc81e0: d1000718     	sub	x24, x24, #0x1
 abc81e4: b5ffff78     	cbnz	x24, 0xabc81d0 <crosscall2+0x349ba00>
 abc81e8: 3dc00090     	ldr	q16, [x4]
 abc81ec: 3d800070     	str	q16, [x3]
 abc81f0: f9400899     	ldr	x25, [x4, #0x10]
 abc81f4: f9000879     	str	x25, [x3, #0x10]
 abc81f8: b27f03e2     	orr	x2, xzr, #0x2
 abc81fc: aa0003e3     	mov	x3, x0
 abc8200: aa0103e4     	mov	x4, x1
 abc8204: aa1f03e0     	mov	x0, xzr
 abc8208: f0fdd381     	adrp	x1, 0x663b000
 abc820c: 91217821     	add	x1, x1, #0x85e
 abc8210: 9728e0b8     	bl	0x76004f0 <.text+0x6e4f0>
 abc8214: 912d43fb     	add	x27, sp, #0xb50
 abc8218: 9140cf7b     	add	x27, x27, #0x33, lsl #12 // =0x33000
 abc821c: a9000760     	stp	x0, x1, [x27]
 abc8220: 910023e3     	add	x3, sp, #0x8
 abc8224: 91408be4     	add	x4, sp, #0x22, lsl #12  // =0x22000
 abc8228: 911f8084     	add	x4, x4, #0x7e0
 abc822c: d28089d8     	mov	x24, #0x44e             // =1102
 abc8230: acc14490     	ldp	q16, q17, [x4], #0x20
 abc8234: ac814470     	stp	q16, q17, [x3], #0x20
 abc8238: acc14490     	ldp	q16, q17, [x4], #0x20
 abc823c: ac814470     	stp	q16, q17, [x3], #0x20
 abc8240: d1000718     	sub	x24, x24, #0x1
 abc8244: b5ffff78     	cbnz	x24, 0xabc8230 <crosscall2+0x349ba60>
 abc8248: 3dc00090     	ldr	q16, [x4]
 abc824c: 3d800070     	str	q16, [x3]
 abc8250: f9400899     	ldr	x25, [x4, #0x10]
 abc8254: f9000879     	str	x25, [x3, #0x10]
 abc8258: 97f3e272     	bl	0xa8c0c20 <crosscall2+0x3194450>
 abc825c: 914113e3     	add	x3, sp, #0x44, lsl #12  // =0x44000
 abc8260: 913fe063     	add	x3, x3, #0xff8
 abc8264: a9007c7f     	stp	xzr, xzr, [x3]
 abc8268: a9017c7f     	stp	xzr, xzr, [x3, #0x10]
 abc826c: a9027c7f     	stp	xzr, xzr, [x3, #0x20]
 abc8270: a9037c7f     	stp	xzr, xzr, [x3, #0x30]
 abc8274: a9047c7f     	stp	xzr, xzr, [x3, #0x40]
 abc8278: a9057c7f     	stp	xzr, xzr, [x3, #0x50]
 abc827c: a9067c7f     	stp	xzr, xzr, [x3, #0x60]
 abc8280: f900387f     	str	xzr, [x3, #0x70]
 abc8284: 913fe3fb     	add	x27, sp, #0xff8
 abc8288: 9141137b     	add	x27, x27, #0x44, lsl #12 // =0x44000
 abc828c: a9000760     	stp	x0, x1, [x27]
 abc8290: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 abc8294: d289fe1b     	mov	x27, #0x4ff0            // =20464
 abc8298: f2a0009b     	movk	x27, #0x4, lsl #16
 abc829c: 8b3b63ff     	add	sp, sp, x27
 abc82a0: d65f03c0     	ret
 abc82a4: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc82a8: f953cb67     	ldr	x7, [x27, #0x2790]
 abc82ac: 910004eb     	add	x11, x7, #0x1
 abc82b0: b24003e4     	orr	x4, xzr, #0x1
 abc82b4: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc82b8: f953cf65     	ldr	x5, [x27, #0x2798]
 abc82bc: aa0103e3     	mov	x3, x1
 abc82c0: 91408bfb     	add	x27, sp, #0x22, lsl #12 // =0x22000
 abc82c4: 395d9b61     	ldrb	w1, [x27, #0x766]
 abc82c8: eb05017f     	cmp	x11, x5
 abc82cc: 54005d8a     	b.ge	0xabc8e7c <crosscall2+0x349c6ac>
 abc82d0: 910203fb     	add	x27, sp, #0x80
 abc82d4: 9141177b     	add	x27, x27, #0x45, lsl #12 // =0x45000
 abc82d8: a9402367     	ldp	x7, x8, [x27]
 abc82dc: eb08017f     	cmp	x11, x8
 abc82e0: 54006b02     	b.hs	0xabc9040 <crosscall2+0x349c870>
 abc82e4: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc82e8: f913cb6b     	str	x11, [x27, #0x2790]
 abc82ec: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc82f0: f913c363     	str	x3, [x27, #0x2780]
 abc82f4: 91408bfb     	add	x27, sp, #0x22, lsl #12 // =0x22000
 abc82f8: 391d9f60     	strb	w0, [x27, #0x767]
 abc82fc: 91408bfb     	add	x27, sp, #0x22, lsl #12 // =0x22000
 abc8300: 391d9b61     	strb	w1, [x27, #0x766]
 abc8304: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8308: f913c762     	str	x2, [x27, #0x2788]
 abc830c: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8310: f913ef66     	str	x6, [x27, #0x27d8]
 abc8314: 8b0b0968     	add	x8, x11, x11, lsl #2
 abc8318: 8b0810e7     	add	x7, x7, x8, lsl #4
 abc831c: 9140cfe8     	add	x8, sp, #0x33, lsl #12  // =0x33000
 abc8320: 912de108     	add	x8, x8, #0xb78
 abc8324: ad4044f0     	ldp	q16, q17, [x7]
 abc8328: ad004510     	stp	q16, q17, [x8]
 abc832c: ad4144f0     	ldp	q16, q17, [x7, #0x20]
 abc8330: ad014510     	stp	q16, q17, [x8, #0x20]
 abc8334: 3dc010f0     	ldr	q16, [x7, #0x40]
 abc8338: 3d801110     	str	q16, [x8, #0x40]
 abc833c: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc8340: f9684f67     	ldr	x7, [x27, #0x5098]
 abc8344: eb07017f     	cmp	x11, x7
 abc8348: 54000a81     	b.ne	0xabc8498 <crosscall2+0x349bcc8>
 abc834c: d286f603     	mov	x3, #0x37b0             // =14256
 abc8350: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8354: f953e364     	ldr	x4, [x27, #0x27c0]
 abc8358: 8b040063     	add	x3, x3, x4
 abc835c: 91408be5     	add	x5, sp, #0x22, lsl #12  // =0x22000
 abc8360: 911f80a5     	add	x5, x5, #0x7e0
 abc8364: d2800158     	mov	x24, #0xa               // =10
 abc8368: acc14470     	ldp	q16, q17, [x3], #0x20
 abc836c: ac8144b0     	stp	q16, q17, [x5], #0x20
 abc8370: acc14470     	ldp	q16, q17, [x3], #0x20
 abc8374: ac8144b0     	stp	q16, q17, [x5], #0x20
 abc8378: d1000718     	sub	x24, x24, #0x1
 abc837c: b5ffff78     	cbnz	x24, 0xabc8368 <crosscall2+0x349bb98>
 abc8380: f9400079     	ldr	x25, [x3]
 abc8384: f90000b9     	str	x25, [x5]
 abc8388: d286a503     	mov	x3, #0x3528             // =13608
 abc838c: 8b040063     	add	x3, x3, x4
 abc8390: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc8394: f927f363     	str	x3, [x27, #0x4fe0]
 abc8398: 910023e3     	add	x3, sp, #0x8
 abc839c: 91408be4     	add	x4, sp, #0x22, lsl #12  // =0x22000
 abc83a0: 911f8084     	add	x4, x4, #0x7e0
 abc83a4: d2800158     	mov	x24, #0xa               // =10
 abc83a8: acc14490     	ldp	q16, q17, [x4], #0x20
 abc83ac: ac814470     	stp	q16, q17, [x3], #0x20
 abc83b0: acc14490     	ldp	q16, q17, [x4], #0x20
 abc83b4: ac814470     	stp	q16, q17, [x3], #0x20
 abc83b8: d1000718     	sub	x24, x24, #0x1
 abc83bc: b5ffff78     	cbnz	x24, 0xabc83a8 <crosscall2+0x349bbd8>
 abc83c0: f9400099     	ldr	x25, [x4]
 abc83c4: f9000079     	str	x25, [x3]
 abc83c8: aa1f03e0     	mov	x0, xzr
 abc83cc: aa1f03e1     	mov	x1, xzr
 abc83d0: aa1f03e2     	mov	x2, xzr
 abc83d4: 9763bab7     	bl	0x84b6eb0 <crosscall2+0xd8a6e0>
 abc83d8: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc83dc: f913e760     	str	x0, [x27, #0x27c8]
 abc83e0: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc83e4: f913bb61     	str	x1, [x27, #0x2770]
 abc83e8: 913f03fb     	add	x27, sp, #0xfc0
 abc83ec: 9141137b     	add	x27, x27, #0x44, lsl #12 // =0x44000
 abc83f0: a9007f7f     	stp	xzr, xzr, [x27]
 abc83f4: 912e03fb     	add	x27, sp, #0xb80
 abc83f8: 9140cf7b     	add	x27, x27, #0x33, lsl #12 // =0x33000
 abc83fc: a9401363     	ldp	x3, x4, [x27]
 abc8400: 913f03fb     	add	x27, sp, #0xfc0
 abc8404: 9141137b     	add	x27, x27, #0x44, lsl #12 // =0x44000
 abc8408: a9001363     	stp	x3, x4, [x27]
 abc840c: 91408be3     	add	x3, sp, #0x22, lsl #12  // =0x22000
 abc8410: 911f8063     	add	x3, x3, #0x7e0
 abc8414: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc8418: f967f364     	ldr	x4, [x27, #0x4fe0]
 abc841c: d2800158     	mov	x24, #0xa               // =10
 abc8420: acc14490     	ldp	q16, q17, [x4], #0x20
 abc8424: ac814470     	stp	q16, q17, [x3], #0x20
 abc8428: acc14490     	ldp	q16, q17, [x4], #0x20
 abc842c: ac814470     	stp	q16, q17, [x3], #0x20
 abc8430: d1000718     	sub	x24, x24, #0x1
 abc8434: b5ffff78     	cbnz	x24, 0xabc8420 <crosscall2+0x349bc50>
 abc8438: f9400099     	ldr	x25, [x4]
 abc843c: f9000079     	str	x25, [x3]
 abc8440: 910023e3     	add	x3, sp, #0x8
 abc8444: 91408be4     	add	x4, sp, #0x22, lsl #12  // =0x22000
 abc8448: 911f8084     	add	x4, x4, #0x7e0
 abc844c: d2800158     	mov	x24, #0xa               // =10
 abc8450: acc14490     	ldp	q16, q17, [x4], #0x20
 abc8454: ac814470     	stp	q16, q17, [x3], #0x20
 abc8458: acc14490     	ldp	q16, q17, [x4], #0x20
 abc845c: ac814470     	stp	q16, q17, [x3], #0x20
 abc8460: d1000718     	sub	x24, x24, #0x1
 abc8464: b5ffff78     	cbnz	x24, 0xabc8450 <crosscall2+0x349bc80>
 abc8468: f9400099     	ldr	x25, [x4]
 abc846c: f9000079     	str	x25, [x3]
 abc8470: 914113e0     	add	x0, sp, #0x44, lsl #12  // =0x44000
 abc8474: 913f0000     	add	x0, x0, #0xfc0
 abc8478: b24003e1     	orr	x1, xzr, #0x1
 abc847c: aa0103e2     	mov	x2, x1
 abc8480: 9763ba8c     	bl	0x84b6eb0 <crosscall2+0xd8a6e0>
 abc8484: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8488: f953bb62     	ldr	x2, [x27, #0x2770]
 abc848c: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8490: f953e763     	ldr	x3, [x27, #0x27c8]
 abc8494: 1400002d     	b	0xabc8548 <crosscall2+0x349bd78>
 abc8498: d2865403     	mov	x3, #0x32a0             // =12960
 abc849c: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc84a0: f953e365     	ldr	x5, [x27, #0x27c0]
 abc84a4: 8b050063     	add	x3, x3, x5
 abc84a8: 913f03fb     	add	x27, sp, #0xfc0
 abc84ac: 9141137b     	add	x27, x27, #0x44, lsl #12 // =0x44000
 abc84b0: a9007f7f     	stp	xzr, xzr, [x27]
 abc84b4: 912e03fb     	add	x27, sp, #0xb80
 abc84b8: 9140cf7b     	add	x27, x27, #0x33, lsl #12 // =0x33000
 abc84bc: a9401b65     	ldp	x5, x6, [x27]
 abc84c0: 913f03fb     	add	x27, sp, #0xfc0
 abc84c4: 9141137b     	add	x27, x27, #0x44, lsl #12 // =0x44000
 abc84c8: a9001b65     	stp	x5, x6, [x27]
 abc84cc: 91408be5     	add	x5, sp, #0x22, lsl #12  // =0x22000
 abc84d0: 911f80a5     	add	x5, x5, #0x7e0
 abc84d4: d2800158     	mov	x24, #0xa               // =10
 abc84d8: acc14470     	ldp	q16, q17, [x3], #0x20
 abc84dc: ac8144b0     	stp	q16, q17, [x5], #0x20
 abc84e0: acc14470     	ldp	q16, q17, [x3], #0x20
 abc84e4: ac8144b0     	stp	q16, q17, [x5], #0x20
 abc84e8: d1000718     	sub	x24, x24, #0x1
 abc84ec: b5ffff78     	cbnz	x24, 0xabc84d8 <crosscall2+0x349bd08>
 abc84f0: f9400079     	ldr	x25, [x3]
 abc84f4: f90000b9     	str	x25, [x5]
 abc84f8: 910023e3     	add	x3, sp, #0x8
 abc84fc: 91408be5     	add	x5, sp, #0x22, lsl #12  // =0x22000
 abc8500: 911f80a5     	add	x5, x5, #0x7e0
 abc8504: d2800158     	mov	x24, #0xa               // =10
 abc8508: acc144b0     	ldp	q16, q17, [x5], #0x20
 abc850c: ac814470     	stp	q16, q17, [x3], #0x20
 abc8510: acc144b0     	ldp	q16, q17, [x5], #0x20
 abc8514: ac814470     	stp	q16, q17, [x3], #0x20
 abc8518: d1000718     	sub	x24, x24, #0x1
 abc851c: b5ffff78     	cbnz	x24, 0xabc8508 <crosscall2+0x349bd38>
 abc8520: f94000b9     	ldr	x25, [x5]
 abc8524: f9000079     	str	x25, [x3]
 abc8528: 914113e0     	add	x0, sp, #0x44, lsl #12  // =0x44000
 abc852c: 913f0000     	add	x0, x0, #0xfc0
 abc8530: aa0403e1     	mov	x1, x4
 abc8534: aa0103e2     	mov	x2, x1
 abc8538: 9763ba5e     	bl	0x84b6eb0 <crosscall2+0xd8a6e0>
 abc853c: b27f03e2     	orr	x2, xzr, #0x2
 abc8540: f0fdd383     	adrp	x3, 0x663b000
 abc8544: 91217863     	add	x3, x3, #0x85e
 abc8548: 9140cffb     	add	x27, sp, #0x33, lsl #12 // =0x33000
 abc854c: 396f0364     	ldrb	w4, [x27, #0xbc0]
 abc8550: 36000644     	tbz	w4, #0x0, 0xabc8618 <crosscall2+0x349be48>
 abc8554: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8558: f913bb62     	str	x2, [x27, #0x2770]
 abc855c: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8560: f913e763     	str	x3, [x27, #0x27c8]
 abc8564: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8568: f953e363     	ldr	x3, [x27, #0x27c0]
 abc856c: d2967d04     	mov	x4, #0xb3e8             // =46056
 abc8570: 8b040063     	add	x3, x3, x4
 abc8574: 913f03fb     	add	x27, sp, #0xfc0
 abc8578: 9141137b     	add	x27, x27, #0x44, lsl #12 // =0x44000
 abc857c: a9007f7f     	stp	xzr, xzr, [x27]
 abc8580: 912e03fb     	add	x27, sp, #0xb80
 abc8584: 9140cf7b     	add	x27, x27, #0x33, lsl #12 // =0x33000
 abc8588: a9401764     	ldp	x4, x5, [x27]
 abc858c: 913f03fb     	add	x27, sp, #0xfc0
 abc8590: 9141137b     	add	x27, x27, #0x44, lsl #12 // =0x44000
 abc8594: a9001764     	stp	x4, x5, [x27]
 abc8598: 91408be4     	add	x4, sp, #0x22, lsl #12  // =0x22000
 abc859c: 911f8084     	add	x4, x4, #0x7e0
 abc85a0: d2800158     	mov	x24, #0xa               // =10
 abc85a4: acc14470     	ldp	q16, q17, [x3], #0x20
 abc85a8: ac814490     	stp	q16, q17, [x4], #0x20
 abc85ac: acc14470     	ldp	q16, q17, [x3], #0x20
 abc85b0: ac814490     	stp	q16, q17, [x4], #0x20
 abc85b4: d1000718     	sub	x24, x24, #0x1
 abc85b8: b5ffff78     	cbnz	x24, 0xabc85a4 <crosscall2+0x349bdd4>
 abc85bc: f9400079     	ldr	x25, [x3]
 abc85c0: f9000099     	str	x25, [x4]
 abc85c4: 910023e3     	add	x3, sp, #0x8
 abc85c8: 91408be4     	add	x4, sp, #0x22, lsl #12  // =0x22000
 abc85cc: 911f8084     	add	x4, x4, #0x7e0
 abc85d0: d2800158     	mov	x24, #0xa               // =10
 abc85d4: acc14490     	ldp	q16, q17, [x4], #0x20
 abc85d8: ac814470     	stp	q16, q17, [x3], #0x20
 abc85dc: acc14490     	ldp	q16, q17, [x4], #0x20
 abc85e0: ac814470     	stp	q16, q17, [x3], #0x20
 abc85e4: d1000718     	sub	x24, x24, #0x1
 abc85e8: b5ffff78     	cbnz	x24, 0xabc85d4 <crosscall2+0x349be04>
 abc85ec: f9400099     	ldr	x25, [x4]
 abc85f0: f9000079     	str	x25, [x3]
 abc85f4: 914113e0     	add	x0, sp, #0x44, lsl #12  // =0x44000
 abc85f8: 913f0000     	add	x0, x0, #0xfc0
 abc85fc: b24003e1     	orr	x1, xzr, #0x1
 abc8600: aa0103e2     	mov	x2, x1
 abc8604: 9763ba2b     	bl	0x84b6eb0 <crosscall2+0xd8a6e0>
 abc8608: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc860c: f953bb62     	ldr	x2, [x27, #0x2770]
 abc8610: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8614: f953e763     	ldr	x3, [x27, #0x27c8]
 abc8618: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc861c: f913df60     	str	x0, [x27, #0x27b8]
 abc8620: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8624: f913b761     	str	x1, [x27, #0x2768]
 abc8628: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc862c: f953c364     	ldr	x4, [x27, #0x2780]
 abc8630: 91000484     	add	x4, x4, #0x1
 abc8634: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8638: f913db64     	str	x4, [x27, #0x27b0]
 abc863c: 914113e4     	add	x4, sp, #0x44, lsl #12  // =0x44000
 abc8640: 913e8084     	add	x4, x4, #0xfa0
 abc8644: a9007c9f     	stp	xzr, xzr, [x4]
 abc8648: a9017c9f     	stp	xzr, xzr, [x4, #0x10]
 abc864c: aa0303e0     	mov	x0, x3
 abc8650: aa0203e1     	mov	x1, x2
 abc8654: 97294d8f     	bl	0x761bc90 <.text+0x89c90>
 abc8658: d000bea2     	adrp	x2, 0xc39e000
 abc865c: 91192042     	add	x2, x2, #0x648
 abc8660: 913e83fb     	add	x27, sp, #0xfa0
 abc8664: 9141137b     	add	x27, x27, #0x44, lsl #12 // =0x44000
 abc8668: a9000362     	stp	x2, x0, [x27]
 abc866c: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8670: f953df60     	ldr	x0, [x27, #0x27b8]
 abc8674: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8678: f953b761     	ldr	x1, [x27, #0x2768]
 abc867c: 97294d85     	bl	0x761bc90 <.text+0x89c90>
 abc8680: d000bea2     	adrp	x2, 0xc39e000
 abc8684: 91192042     	add	x2, x2, #0x648
 abc8688: 913ec3fb     	add	x27, sp, #0xfb0
 abc868c: 9141137b     	add	x27, x27, #0x44, lsl #12 // =0x44000
 abc8690: a9000362     	stp	x2, x0, [x27]
 abc8694: 90fdd3e0     	adrp	x0, 0x6644000
 abc8698: 9114ac00     	add	x0, x0, #0x52b
 abc869c: b27e03e1     	orr	x1, xzr, #0x4
 abc86a0: 914113e2     	add	x2, sp, #0x44, lsl #12  // =0x44000
 abc86a4: 913e8042     	add	x2, x2, #0xfa0
 abc86a8: b27f03e3     	orr	x3, xzr, #0x2
 abc86ac: aa0303e4     	mov	x4, x3
 abc86b0: 972b9444     	bl	0x76ad7c0 <_cgo_topofstack+0x86ef0>
 abc86b4: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc86b8: f953c762     	ldr	x2, [x27, #0x2788]
 abc86bc: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc86c0: f953db63     	ldr	x3, [x27, #0x27b0]
 abc86c4: eb03005f     	cmp	x2, x3
 abc86c8: 540000c3     	b.lo	0xabc86e0 <crosscall2+0x349bf10>
 abc86cc: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc86d0: f953ef66     	ldr	x6, [x27, #0x27d8]
 abc86d4: 91408bfb     	add	x27, sp, #0x22, lsl #12 // =0x22000
 abc86d8: 395d9b64     	ldrb	w4, [x27, #0x766]
 abc86dc: 14000023     	b	0xabc8768 <crosscall2+0x349bf98>
 abc86e0: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc86e4: f913d761     	str	x1, [x27, #0x27a8]
 abc86e8: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc86ec: f927ef60     	str	x0, [x27, #0x4fd8]
 abc86f0: f100087f     	cmp	x3, #0x2
 abc86f4: 540001cc     	b.gt	0xabc872c <crosscall2+0x349bf5c>
 abc86f8: 91408bfb     	add	x27, sp, #0x22, lsl #12 // =0x22000
 abc86fc: 395d9b64     	ldrb	w4, [x27, #0x766]
 abc8700: 37000164     	tbnz	w4, #0x0, 0xabc872c <crosscall2+0x349bf5c>
 abc8704: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8708: f953c365     	ldr	x5, [x27, #0x2780]
 abc870c: b5000105     	cbnz	x5, 0xabc872c <crosscall2+0x349bf5c>
 abc8710: 9140cfe6     	add	x6, sp, #0x33, lsl #12  // =0x33000
 abc8714: 912fa0c6     	add	x6, x6, #0xbe8
 abc8718: a9007cdf     	stp	xzr, xzr, [x6]
 abc871c: a9017cdf     	stp	xzr, xzr, [x6, #0x10]
 abc8720: b27f03e2     	orr	x2, xzr, #0x2
 abc8724: b24003e4     	orr	x4, xzr, #0x1
 abc8728: 14000010     	b	0xabc8768 <crosscall2+0x349bf98>
 abc872c: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8730: f953ef60     	ldr	x0, [x27, #0x27d8]
 abc8734: aa0303e1     	mov	x1, x3
 abc8738: b24003e3     	orr	x3, xzr, #0x1
 abc873c: d000bea4     	adrp	x4, 0xc39e000
 abc8740: 91192084     	add	x4, x4, #0x648
 abc8744: 9729635b     	bl	0x76214b0 <.text+0x8f4b0>
 abc8748: aa0103e3     	mov	x3, x1
 abc874c: aa0003e6     	mov	x6, x0
 abc8750: 91408bfb     	add	x27, sp, #0x22, lsl #12 // =0x22000
 abc8754: 395d9b64     	ldrb	w4, [x27, #0x766]
 abc8758: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc875c: f967ef60     	ldr	x0, [x27, #0x4fd8]
 abc8760: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8764: f953d761     	ldr	x1, [x27, #0x27a8]
 abc8768: d1000467     	sub	x7, x3, #0x1
 abc876c: 8b0710c7     	add	x7, x6, x7, lsl #4
 abc8770: f90004e1     	str	x1, [x7, #0x8]
 abc8774: f002badb     	adrp	x27, 0x10323000
 abc8778: b947d368     	ldr	w8, [x27, #0x7d0]
 abc877c: 34000088     	cbz	w8, 0xabc878c <crosscall2+0x349bfbc>
 abc8780: f94000e8     	ldr	x8, [x7]
 abc8784: 97297877     	bl	0x7626960 <_cgo_topofstack+0x90>
 abc8788: a9002320     	stp	x0, x8, [x25]
 abc878c: 91408bfb     	add	x27, sp, #0x22, lsl #12 // =0x22000
 abc8790: 391d9b64     	strb	w4, [x27, #0x766]
 abc8794: f90000e0     	str	x0, [x7]
 abc8798: 9140c3fb     	add	x27, sp, #0x30, lsl #12 // =0x30000
 abc879c: f95dbf67     	ldr	x7, [x27, #0x3b78]
 abc87a0: b10004ff     	cmn	x7, #0x1
 abc87a4: 54000541     	b.ne	0xabc884c <crosscall2+0x349c07c>
 abc87a8: 91000461     	add	x1, x3, #0x1
 abc87ac: eb01005f     	cmp	x2, x1
 abc87b0: 540000e2     	b.hs	0xabc87cc <crosscall2+0x349bffc>
 abc87b4: aa0603e0     	mov	x0, x6
 abc87b8: b24003e3     	orr	x3, xzr, #0x1
 abc87bc: d000bea4     	adrp	x4, 0xc39e000
 abc87c0: 91192084     	add	x4, x4, #0x648
 abc87c4: 9729633b     	bl	0x76214b0 <.text+0x8f4b0>
 abc87c8: aa0003e6     	mov	x6, x0
 abc87cc: d1000425     	sub	x5, x1, #0x1
 abc87d0: 8b0510c5     	add	x5, x6, x5, lsl #4
 abc87d4: f90004bf     	str	xzr, [x5, #0x8]
 abc87d8: f002badb     	adrp	x27, 0x10323000
 abc87dc: b947d367     	ldr	w7, [x27, #0x7d0]
 abc87e0: 34000087     	cbz	w7, 0xabc87f0 <crosscall2+0x349c020>
 abc87e4: f94000a7     	ldr	x7, [x5]
 abc87e8: 9729785a     	bl	0x7626950 <_cgo_topofstack+0x80>
 abc87ec: f9000327     	str	x7, [x25]
 abc87f0: f90000bf     	str	xzr, [x5]
 abc87f4: 91000421     	add	x1, x1, #0x1
 abc87f8: eb01005f     	cmp	x2, x1
 abc87fc: 540000e2     	b.hs	0xabc8818 <crosscall2+0x349c048>
 abc8800: aa0603e0     	mov	x0, x6
 abc8804: b24003e3     	orr	x3, xzr, #0x1
 abc8808: d000bea4     	adrp	x4, 0xc39e000
 abc880c: 91192084     	add	x4, x4, #0x648
 abc8810: 97296328     	bl	0x76214b0 <.text+0x8f4b0>
 abc8814: aa0003e6     	mov	x6, x0
 abc8818: d1000425     	sub	x5, x1, #0x1
 abc881c: 8b0510c5     	add	x5, x6, x5, lsl #4
 abc8820: f90004bf     	str	xzr, [x5, #0x8]
 abc8824: f002badb     	adrp	x27, 0x10323000
 abc8828: b947d367     	ldr	w7, [x27, #0x7d0]
 abc882c: 34000087     	cbz	w7, 0xabc883c <crosscall2+0x349c06c>
 abc8830: f94000a7     	ldr	x7, [x5]
 abc8834: 97297847     	bl	0x7626950 <_cgo_topofstack+0x80>
 abc8838: f9000327     	str	x7, [x25]
 abc883c: f90000bf     	str	xzr, [x5]
 abc8840: 91408bfb     	add	x27, sp, #0x22, lsl #12 // =0x22000
 abc8844: 395d9f60     	ldrb	w0, [x27, #0x767]
 abc8848: 17fffe97     	b	0xabc82a4 <crosscall2+0x349bad4>
 abc884c: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc8850: f927eb66     	str	x6, [x27, #0x4fd0]
 abc8854: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8858: f913c363     	str	x3, [x27, #0x2780]
 abc885c: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8860: f913d362     	str	x2, [x27, #0x27a0]
 abc8864: 912ec3fb     	add	x27, sp, #0xbb0
 abc8868: 9140cf7b     	add	x27, x27, #0x33, lsl #12 // =0x33000
 abc886c: a9402367     	ldp	x7, x8, [x27]
 abc8870: b50000e8     	cbnz	x8, 0xabc888c <crosscall2+0x349c0bc>
 abc8874: 91408bfb     	add	x27, sp, #0x22, lsl #12 // =0x22000
 abc8878: 395d9f60     	ldrb	w0, [x27, #0x767]
 abc887c: aa1f03e1     	mov	x1, xzr
 abc8880: aa1f03e5     	mov	x5, xzr
 abc8884: aa1f03e7     	mov	x7, xzr
 abc8888: 1400005f     	b	0xabc8a04 <crosscall2+0x349c234>
 abc888c: d2879809     	mov	x9, #0x3cc0             // =15552
 abc8890: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8894: f953e36a     	ldr	x10, [x27, #0x27c0]
 abc8898: 8b0a0129     	add	x9, x9, x10
 abc889c: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc88a0: f927f369     	str	x9, [x27, #0x4fe0]
 abc88a4: 913f03fb     	add	x27, sp, #0xfc0
 abc88a8: 9141137b     	add	x27, x27, #0x44, lsl #12 // =0x44000
 abc88ac: a9007f7f     	stp	xzr, xzr, [x27]
 abc88b0: aa1f03e0     	mov	x0, xzr
 abc88b4: 90fe3301     	adrp	x1, 0x7228000
 abc88b8: 91056021     	add	x1, x1, #0x158
 abc88bc: b24003e2     	orr	x2, xzr, #0x1
 abc88c0: aa0703e3     	mov	x3, x7
 abc88c4: aa0803e4     	mov	x4, x8
 abc88c8: f0fe3245     	adrp	x5, 0x7213000
 abc88cc: 913fc0a5     	add	x5, x5, #0xff0
 abc88d0: aa0203e6     	mov	x6, x2
 abc88d4: 9728df23     	bl	0x7600560 <.text+0x6e560>
 abc88d8: 913f03fb     	add	x27, sp, #0xfc0
 abc88dc: 9141137b     	add	x27, x27, #0x44, lsl #12 // =0x44000
 abc88e0: a9000760     	stp	x0, x1, [x27]
 abc88e4: 91408be7     	add	x7, sp, #0x22, lsl #12  // =0x22000
 abc88e8: 911f80e7     	add	x7, x7, #0x7e0
 abc88ec: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc88f0: f967f368     	ldr	x8, [x27, #0x4fe0]
 abc88f4: d2800158     	mov	x24, #0xa               // =10
 abc88f8: acc14510     	ldp	q16, q17, [x8], #0x20
 abc88fc: ac8144f0     	stp	q16, q17, [x7], #0x20
 abc8900: acc14510     	ldp	q16, q17, [x8], #0x20
 abc8904: ac8144f0     	stp	q16, q17, [x7], #0x20
 abc8908: d1000718     	sub	x24, x24, #0x1
 abc890c: b5ffff78     	cbnz	x24, 0xabc88f8 <crosscall2+0x349c128>
 abc8910: f9400119     	ldr	x25, [x8]
 abc8914: f90000f9     	str	x25, [x7]
 abc8918: 910023e7     	add	x7, sp, #0x8
 abc891c: 91408be8     	add	x8, sp, #0x22, lsl #12  // =0x22000
 abc8920: 911f8108     	add	x8, x8, #0x7e0
 abc8924: d2800158     	mov	x24, #0xa               // =10
 abc8928: acc14510     	ldp	q16, q17, [x8], #0x20
 abc892c: ac8144f0     	stp	q16, q17, [x7], #0x20
 abc8930: acc14510     	ldp	q16, q17, [x8], #0x20
 abc8934: ac8144f0     	stp	q16, q17, [x7], #0x20
 abc8938: d1000718     	sub	x24, x24, #0x1
 abc893c: b5ffff78     	cbnz	x24, 0xabc8928 <crosscall2+0x349c158>
 abc8940: f9400119     	ldr	x25, [x8]
 abc8944: f90000f9     	str	x25, [x7]
 abc8948: 914113e0     	add	x0, sp, #0x44, lsl #12  // =0x44000
 abc894c: 913f0000     	add	x0, x0, #0xfc0
 abc8950: b24003e1     	orr	x1, xzr, #0x1
 abc8954: aa0103e2     	mov	x2, x1
 abc8958: 9763b956     	bl	0x84b6eb0 <crosscall2+0xd8a6e0>
 abc895c: 91408bfb     	add	x27, sp, #0x22, lsl #12 // =0x22000
 abc8960: 395d9f62     	ldrb	w2, [x27, #0x767]
 abc8964: 370000e2     	tbnz	w2, #0x0, 0xabc8980 <crosscall2+0x349c1b0>
 abc8968: 9140cfe5     	add	x5, sp, #0x33, lsl #12  // =0x33000
 abc896c: 912f20a5     	add	x5, x5, #0xbc8
 abc8970: a9007cbf     	stp	xzr, xzr, [x5]
 abc8974: a9017cbf     	stp	xzr, xzr, [x5, #0x10]
 abc8978: b27f03e2     	orr	x2, xzr, #0x2
 abc897c: 14000011     	b	0xabc89c0 <crosscall2+0x349c1f0>
 abc8980: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8984: f913db61     	str	x1, [x27, #0x27b0]
 abc8988: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc898c: f927ef60     	str	x0, [x27, #0x4fd8]
 abc8990: aa1f03e0     	mov	x0, xzr
 abc8994: b24003e1     	orr	x1, xzr, #0x1
 abc8998: aa1f03e2     	mov	x2, xzr
 abc899c: aa0103e3     	mov	x3, x1
 abc89a0: d000bea4     	adrp	x4, 0xc39e000
 abc89a4: 91192084     	add	x4, x4, #0x648
 abc89a8: 972962c2     	bl	0x76214b0 <.text+0x8f4b0>
 abc89ac: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc89b0: f953db61     	ldr	x1, [x27, #0x27b0]
 abc89b4: aa0003e5     	mov	x5, x0
 abc89b8: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc89bc: f967ef60     	ldr	x0, [x27, #0x4fd8]
 abc89c0: f90004a1     	str	x1, [x5, #0x8]
 abc89c4: f002badb     	adrp	x27, 0x10323000
 abc89c8: b947d366     	ldr	w6, [x27, #0x7d0]
 abc89cc: 34000086     	cbz	w6, 0xabc89dc <crosscall2+0x349c20c>
 abc89d0: f94000a6     	ldr	x6, [x5]
 abc89d4: 972977e3     	bl	0x7626960 <_cgo_topofstack+0x90>
 abc89d8: a9001b20     	stp	x0, x6, [x25]
 abc89dc: f90000a0     	str	x0, [x5]
 abc89e0: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc89e4: f953c363     	ldr	x3, [x27, #0x2780]
 abc89e8: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc89ec: f967eb66     	ldr	x6, [x27, #0x4fd0]
 abc89f0: b24003e0     	orr	x0, xzr, #0x1
 abc89f4: aa0203e1     	mov	x1, x2
 abc89f8: b24003e7     	orr	x7, xzr, #0x1
 abc89fc: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8a00: f953d362     	ldr	x2, [x27, #0x27a0]
 abc8a04: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8a08: f913eb65     	str	x5, [x27, #0x27d0]
 abc8a0c: 91408bfb     	add	x27, sp, #0x22, lsl #12 // =0x22000
 abc8a10: 391d9f60     	strb	w0, [x27, #0x767]
 abc8a14: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8a18: f913bf61     	str	x1, [x27, #0x2778]
 abc8a1c: 9140cffb     	add	x27, sp, #0x33, lsl #12 // =0x33000
 abc8a20: 396f0368     	ldrb	w8, [x27, #0xbc0]
 abc8a24: 37000b48     	tbnz	w8, #0x0, 0xabc8b8c <crosscall2+0x349c3bc>
 abc8a28: 912e83fb     	add	x27, sp, #0xba0
 abc8a2c: 9140cf7b     	add	x27, x27, #0x33, lsl #12 // =0x33000
 abc8a30: a9402768     	ldp	x8, x9, [x27]
 abc8a34: b40015c9     	cbz	x9, 0xabc8cec <crosscall2+0x349c51c>
 abc8a38: 910004e3     	add	x3, x7, #0x1
 abc8a3c: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8a40: f913db63     	str	x3, [x27, #0x27b0]
 abc8a44: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8a48: f953e363     	ldr	x3, [x27, #0x27c0]
 abc8a4c: 91144063     	add	x3, x3, #0x510
 abc8a50: 913f03fb     	add	x27, sp, #0xfc0
 abc8a54: 9141137b     	add	x27, x27, #0x44, lsl #12 // =0x44000
 abc8a58: a9002768     	stp	x8, x9, [x27]
 abc8a5c: 91408be4     	add	x4, sp, #0x22, lsl #12  // =0x22000
 abc8a60: 911f8084     	add	x4, x4, #0x7e0
 abc8a64: d2800158     	mov	x24, #0xa               // =10
 abc8a68: acc14470     	ldp	q16, q17, [x3], #0x20
 abc8a6c: ac814490     	stp	q16, q17, [x4], #0x20
 abc8a70: acc14470     	ldp	q16, q17, [x3], #0x20
 abc8a74: ac814490     	stp	q16, q17, [x4], #0x20
 abc8a78: d1000718     	sub	x24, x24, #0x1
 abc8a7c: b5ffff78     	cbnz	x24, 0xabc8a68 <crosscall2+0x349c298>
 abc8a80: f9400079     	ldr	x25, [x3]
 abc8a84: f9000099     	str	x25, [x4]
 abc8a88: 910023e3     	add	x3, sp, #0x8
 abc8a8c: 91408be4     	add	x4, sp, #0x22, lsl #12  // =0x22000
 abc8a90: 911f8084     	add	x4, x4, #0x7e0
 abc8a94: d2800158     	mov	x24, #0xa               // =10
 abc8a98: acc14490     	ldp	q16, q17, [x4], #0x20
 abc8a9c: ac814470     	stp	q16, q17, [x3], #0x20
 abc8aa0: acc14490     	ldp	q16, q17, [x4], #0x20
 abc8aa4: ac814470     	stp	q16, q17, [x3], #0x20
 abc8aa8: d1000718     	sub	x24, x24, #0x1
 abc8aac: b5ffff78     	cbnz	x24, 0xabc8a98 <crosscall2+0x349c2c8>
 abc8ab0: f9400099     	ldr	x25, [x4]
 abc8ab4: f9000079     	str	x25, [x3]
 abc8ab8: 914113e0     	add	x0, sp, #0x44, lsl #12  // =0x44000
 abc8abc: 913f0000     	add	x0, x0, #0xfc0
 abc8ac0: b24003e1     	orr	x1, xzr, #0x1
 abc8ac4: aa0103e2     	mov	x2, x1
 abc8ac8: 9763b8fa     	bl	0x84b6eb0 <crosscall2+0xd8a6e0>
 abc8acc: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8ad0: f953bf62     	ldr	x2, [x27, #0x2778]
 abc8ad4: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8ad8: f953db63     	ldr	x3, [x27, #0x27b0]
 abc8adc: eb03005f     	cmp	x2, x3
 abc8ae0: 54000083     	b.lo	0xabc8af0 <crosscall2+0x349c320>
 abc8ae4: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8ae8: f953eb64     	ldr	x4, [x27, #0x27d0]
 abc8aec: 14000012     	b	0xabc8b34 <crosscall2+0x349c364>
 abc8af0: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc8af4: f927ef60     	str	x0, [x27, #0x4fd8]
 abc8af8: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8afc: f913db61     	str	x1, [x27, #0x27b0]
 abc8b00: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8b04: f953eb60     	ldr	x0, [x27, #0x27d0]
 abc8b08: aa0303e1     	mov	x1, x3
 abc8b0c: b24003e3     	orr	x3, xzr, #0x1
 abc8b10: d000bea4     	adrp	x4, 0xc39e000
 abc8b14: 91192084     	add	x4, x4, #0x648
 abc8b18: 97296266     	bl	0x76214b0 <.text+0x8f4b0>
 abc8b1c: aa0103e3     	mov	x3, x1
 abc8b20: aa0003e4     	mov	x4, x0
 abc8b24: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc8b28: f967ef60     	ldr	x0, [x27, #0x4fd8]
 abc8b2c: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8b30: f953db61     	ldr	x1, [x27, #0x27b0]
 abc8b34: d1000465     	sub	x5, x3, #0x1
 abc8b38: 8b051085     	add	x5, x4, x5, lsl #4
 abc8b3c: f90004a1     	str	x1, [x5, #0x8]
 abc8b40: f002badb     	adrp	x27, 0x10323000
 abc8b44: b947d366     	ldr	w6, [x27, #0x7d0]
 abc8b48: 34000086     	cbz	w6, 0xabc8b58 <crosscall2+0x349c388>
 abc8b4c: f94000a6     	ldr	x6, [x5]
 abc8b50: 97297784     	bl	0x7626960 <_cgo_topofstack+0x90>
 abc8b54: a9001b20     	stp	x0, x6, [x25]
 abc8b58: f90000a0     	str	x0, [x5]
 abc8b5c: 91408bfb     	add	x27, sp, #0x22, lsl #12 // =0x22000
 abc8b60: 395d9f60     	ldrb	w0, [x27, #0x767]
 abc8b64: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc8b68: f967eb66     	ldr	x6, [x27, #0x4fd0]
 abc8b6c: aa0203e1     	mov	x1, x2
 abc8b70: aa0303e7     	mov	x7, x3
 abc8b74: aa0403e5     	mov	x5, x4
 abc8b78: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8b7c: f953d362     	ldr	x2, [x27, #0x27a0]
 abc8b80: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8b84: f953c363     	ldr	x3, [x27, #0x2780]
 abc8b88: 14000059     	b	0xabc8cec <crosscall2+0x349c51c>
 abc8b8c: 910004e3     	add	x3, x7, #0x1
 abc8b90: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8b94: f913db63     	str	x3, [x27, #0x27b0]
 abc8b98: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8b9c: f953e363     	ldr	x3, [x27, #0x27c0]
 abc8ba0: d2967d04     	mov	x4, #0xb3e8             // =46056
 abc8ba4: 8b040063     	add	x3, x3, x4
 abc8ba8: f0fde604     	adrp	x4, 0x688b000
 abc8bac: 91355084     	add	x4, x4, #0xd54
 abc8bb0: d2800505     	mov	x5, #0x28               // =40
 abc8bb4: 913f03fb     	add	x27, sp, #0xfc0
 abc8bb8: 9141137b     	add	x27, x27, #0x44, lsl #12 // =0x44000
 abc8bbc: a9001764     	stp	x4, x5, [x27]
 abc8bc0: 91408be4     	add	x4, sp, #0x22, lsl #12  // =0x22000
 abc8bc4: 911f8084     	add	x4, x4, #0x7e0
 abc8bc8: d2800158     	mov	x24, #0xa               // =10
 abc8bcc: acc14470     	ldp	q16, q17, [x3], #0x20
 abc8bd0: ac814490     	stp	q16, q17, [x4], #0x20
 abc8bd4: acc14470     	ldp	q16, q17, [x3], #0x20
 abc8bd8: ac814490     	stp	q16, q17, [x4], #0x20
 abc8bdc: d1000718     	sub	x24, x24, #0x1
 abc8be0: b5ffff78     	cbnz	x24, 0xabc8bcc <crosscall2+0x349c3fc>
 abc8be4: f9400079     	ldr	x25, [x3]
 abc8be8: f9000099     	str	x25, [x4]
 abc8bec: 910023e3     	add	x3, sp, #0x8
 abc8bf0: 91408be4     	add	x4, sp, #0x22, lsl #12  // =0x22000
 abc8bf4: 911f8084     	add	x4, x4, #0x7e0
 abc8bf8: d2800158     	mov	x24, #0xa               // =10
 abc8bfc: acc14490     	ldp	q16, q17, [x4], #0x20
 abc8c00: ac814470     	stp	q16, q17, [x3], #0x20
 abc8c04: acc14490     	ldp	q16, q17, [x4], #0x20
 abc8c08: ac814470     	stp	q16, q17, [x3], #0x20
 abc8c0c: d1000718     	sub	x24, x24, #0x1
 abc8c10: b5ffff78     	cbnz	x24, 0xabc8bfc <crosscall2+0x349c42c>
 abc8c14: f9400099     	ldr	x25, [x4]
 abc8c18: f9000079     	str	x25, [x3]
 abc8c1c: 914113e0     	add	x0, sp, #0x44, lsl #12  // =0x44000
 abc8c20: 913f0000     	add	x0, x0, #0xfc0
 abc8c24: b24003e1     	orr	x1, xzr, #0x1
 abc8c28: aa0103e2     	mov	x2, x1
 abc8c2c: 9763b8a1     	bl	0x84b6eb0 <crosscall2+0xd8a6e0>
 abc8c30: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8c34: f953bf62     	ldr	x2, [x27, #0x2778]
 abc8c38: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8c3c: f953db63     	ldr	x3, [x27, #0x27b0]
 abc8c40: eb03005f     	cmp	x2, x3
 abc8c44: 54000083     	b.lo	0xabc8c54 <crosscall2+0x349c484>
 abc8c48: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8c4c: f953eb64     	ldr	x4, [x27, #0x27d0]
 abc8c50: 14000012     	b	0xabc8c98 <crosscall2+0x349c4c8>
 abc8c54: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc8c58: f927ef60     	str	x0, [x27, #0x4fd8]
 abc8c5c: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8c60: f913db61     	str	x1, [x27, #0x27b0]
 abc8c64: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8c68: f953eb60     	ldr	x0, [x27, #0x27d0]
 abc8c6c: aa0303e1     	mov	x1, x3
 abc8c70: b24003e3     	orr	x3, xzr, #0x1
 abc8c74: d000bea4     	adrp	x4, 0xc39e000
 abc8c78: 91192084     	add	x4, x4, #0x648
 abc8c7c: 9729620d     	bl	0x76214b0 <.text+0x8f4b0>
 abc8c80: aa0103e3     	mov	x3, x1
 abc8c84: aa0003e4     	mov	x4, x0
 abc8c88: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc8c8c: f967ef60     	ldr	x0, [x27, #0x4fd8]
 abc8c90: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8c94: f953db61     	ldr	x1, [x27, #0x27b0]
 abc8c98: d1000465     	sub	x5, x3, #0x1
 abc8c9c: 8b051085     	add	x5, x4, x5, lsl #4
 abc8ca0: f90004a1     	str	x1, [x5, #0x8]
 abc8ca4: f002badb     	adrp	x27, 0x10323000
 abc8ca8: b947d366     	ldr	w6, [x27, #0x7d0]
 abc8cac: 34000086     	cbz	w6, 0xabc8cbc <crosscall2+0x349c4ec>
 abc8cb0: f94000a6     	ldr	x6, [x5]
 abc8cb4: 9729772b     	bl	0x7626960 <_cgo_topofstack+0x90>
 abc8cb8: a9001b20     	stp	x0, x6, [x25]
 abc8cbc: f90000a0     	str	x0, [x5]
 abc8cc0: 91408bfb     	add	x27, sp, #0x22, lsl #12 // =0x22000
 abc8cc4: 395d9f60     	ldrb	w0, [x27, #0x767]
 abc8cc8: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc8ccc: f967eb66     	ldr	x6, [x27, #0x4fd0]
 abc8cd0: aa0303e7     	mov	x7, x3
 abc8cd4: aa0203e1     	mov	x1, x2
 abc8cd8: aa0403e5     	mov	x5, x4
 abc8cdc: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8ce0: f953d362     	ldr	x2, [x27, #0x27a0]
 abc8ce4: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8ce8: f953c363     	ldr	x3, [x27, #0x2780]
 abc8cec: b50002e7     	cbnz	x7, 0xabc8d48 <crosscall2+0x349c578>
 abc8cf0: 91000461     	add	x1, x3, #0x1
 abc8cf4: eb01005f     	cmp	x2, x1
 abc8cf8: 54000122     	b.hs	0xabc8d1c <crosscall2+0x349c54c>
 abc8cfc: aa0603e0     	mov	x0, x6
 abc8d00: b24003e3     	orr	x3, xzr, #0x1
 abc8d04: d000bea4     	adrp	x4, 0xc39e000
 abc8d08: 91192084     	add	x4, x4, #0x648
 abc8d0c: 972961e9     	bl	0x76214b0 <.text+0x8f4b0>
 abc8d10: aa0003e6     	mov	x6, x0
 abc8d14: 91408bfb     	add	x27, sp, #0x22, lsl #12 // =0x22000
 abc8d18: 395d9f60     	ldrb	w0, [x27, #0x767]
 abc8d1c: d1000425     	sub	x5, x1, #0x1
 abc8d20: 8b0510c5     	add	x5, x6, x5, lsl #4
 abc8d24: f90004bf     	str	xzr, [x5, #0x8]
 abc8d28: f002badb     	adrp	x27, 0x10323000
 abc8d2c: b947d367     	ldr	w7, [x27, #0x7d0]
 abc8d30: 34000087     	cbz	w7, 0xabc8d40 <crosscall2+0x349c570>
 abc8d34: f94000a7     	ldr	x7, [x5]
 abc8d38: 97297706     	bl	0x7626950 <_cgo_topofstack+0x80>
 abc8d3c: f9000327     	str	x7, [x25]
 abc8d40: f90000bf     	str	xzr, [x5]
 abc8d44: 14000038     	b	0xabc8e24 <crosscall2+0x349c654>
 abc8d48: aa0503e0     	mov	x0, x5
 abc8d4c: aa0103e2     	mov	x2, x1
 abc8d50: 90fdd3e3     	adrp	x3, 0x6644000
 abc8d54: 911fbc63     	add	x3, x3, #0x7ef
 abc8d58: b27e03e4     	orr	x4, xzr, #0x4
 abc8d5c: aa0703e1     	mov	x1, x7
 abc8d60: 972bed40     	bl	0x76c4260 <_cgo_topofstack+0x9d990>
 abc8d64: b27e03e2     	orr	x2, xzr, #0x4
 abc8d68: aa0003e3     	mov	x3, x0
 abc8d6c: aa0103e4     	mov	x4, x1
 abc8d70: aa1f03e0     	mov	x0, xzr
 abc8d74: 90fdd3e1     	adrp	x1, 0x6644000
 abc8d78: 91383c21     	add	x1, x1, #0xe0f
 abc8d7c: 9728dddd     	bl	0x76004f0 <.text+0x6e4f0>
 abc8d80: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8d84: f953c365     	ldr	x5, [x27, #0x2780]
 abc8d88: 910004a5     	add	x5, x5, #0x1
 abc8d8c: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8d90: f953d362     	ldr	x2, [x27, #0x27a0]
 abc8d94: eb05005f     	cmp	x2, x5
 abc8d98: 54000083     	b.lo	0xabc8da8 <crosscall2+0x349c5d8>
 abc8d9c: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc8da0: f967eb63     	ldr	x3, [x27, #0x4fd0]
 abc8da4: 14000012     	b	0xabc8dec <crosscall2+0x349c61c>
 abc8da8: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8dac: f913db61     	str	x1, [x27, #0x27b0]
 abc8db0: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc8db4: f927ef60     	str	x0, [x27, #0x4fd8]
 abc8db8: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc8dbc: f967eb60     	ldr	x0, [x27, #0x4fd0]
 abc8dc0: aa0503e1     	mov	x1, x5
 abc8dc4: b24003e3     	orr	x3, xzr, #0x1
 abc8dc8: d000bea4     	adrp	x4, 0xc39e000
 abc8dcc: 91192084     	add	x4, x4, #0x648
 abc8dd0: 972961b8     	bl	0x76214b0 <.text+0x8f4b0>
 abc8dd4: aa0103e5     	mov	x5, x1
 abc8dd8: aa0003e3     	mov	x3, x0
 abc8ddc: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc8de0: f967ef60     	ldr	x0, [x27, #0x4fd8]
 abc8de4: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 abc8de8: f953db61     	ldr	x1, [x27, #0x27b0]
 abc8dec: d10004a6     	sub	x6, x5, #0x1
 abc8df0: 8b061066     	add	x6, x3, x6, lsl #4
 abc8df4: f90004c1     	str	x1, [x6, #0x8]
 abc8df8: f002badb     	adrp	x27, 0x10323000
 abc8dfc: b947d367     	ldr	w7, [x27, #0x7d0]
 abc8e00: 34000087     	cbz	w7, 0xabc8e10 <crosscall2+0x349c640>
 abc8e04: f94000c7     	ldr	x7, [x6]
 abc8e08: 972976d6     	bl	0x7626960 <_cgo_topofstack+0x90>
 abc8e0c: a9001f20     	stp	x0, x7, [x25]
 abc8e10: f90000c0     	str	x0, [x6]
 abc8e14: 91408bfb     	add	x27, sp, #0x22, lsl #12 // =0x22000
 abc8e18: 395d9f60     	ldrb	w0, [x27, #0x767]
 abc8e1c: aa0503e1     	mov	x1, x5
 abc8e20: aa0303e6     	mov	x6, x3
 abc8e24: 91000421     	add	x1, x1, #0x1
 abc8e28: eb01005f     	cmp	x2, x1
 abc8e2c: 54000122     	b.hs	0xabc8e50 <crosscall2+0x349c680>
 abc8e30: aa0603e0     	mov	x0, x6
 abc8e34: b24003e3     	orr	x3, xzr, #0x1
 abc8e38: d000bea4     	adrp	x4, 0xc39e000
 abc8e3c: 91192084     	add	x4, x4, #0x648
 abc8e40: 9729619c     	bl	0x76214b0 <.text+0x8f4b0>
 abc8e44: aa0003e6     	mov	x6, x0
 abc8e48: 91408bfb     	add	x27, sp, #0x22, lsl #12 // =0x22000
 abc8e4c: 395d9f60     	ldrb	w0, [x27, #0x767]
 abc8e50: d1000425     	sub	x5, x1, #0x1
 abc8e54: 8b0510c5     	add	x5, x6, x5, lsl #4
 abc8e58: f90004bf     	str	xzr, [x5, #0x8]
 abc8e5c: f002badb     	adrp	x27, 0x10323000
 abc8e60: b947d367     	ldr	w7, [x27, #0x7d0]
 abc8e64: 34000087     	cbz	w7, 0xabc8e74 <crosscall2+0x349c6a4>
 abc8e68: f94000a7     	ldr	x7, [x5]
 abc8e6c: 972976b9     	bl	0x7626950 <_cgo_topofstack+0x80>
 abc8e70: f9000327     	str	x7, [x25]
 abc8e74: f90000bf     	str	xzr, [x5]
 abc8e78: 17fffd0b     	b	0xabc82a4 <crosscall2+0x349bad4>
 abc8e7c: 910263fb     	add	x27, sp, #0x98
 abc8e80: 9141177b     	add	x27, x27, #0x45, lsl #12 // =0x45000
 abc8e84: ad400760     	ldp	q0, q1, [x27]
 abc8e88: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc8e8c: f9685f67     	ldr	x7, [x27, #0x50b8]
 abc8e90: 912de3fb     	add	x27, sp, #0xb78
 abc8e94: 9140cf7b     	add	x27, x27, #0x33, lsl #12 // =0x33000
 abc8e98: ad000760     	stp	q0, q1, [x27]
 abc8e9c: 9140c3fb     	add	x27, sp, #0x30, lsl #12 // =0x30000
 abc8ea0: f91dcf67     	str	x7, [x27, #0x3b98]
 abc8ea4: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc8ea8: f9684767     	ldr	x7, [x27, #0x5088]
 abc8eac: 9140c3fb     	add	x27, sp, #0x30, lsl #12 // =0x30000
 abc8eb0: f91dcb67     	str	x7, [x27, #0x3b90]
 abc8eb4: 914103fb     	add	x27, sp, #0x40, lsl #12 // =0x40000
 abc8eb8: f9685367     	ldr	x7, [x27, #0x50a0]
 abc8ebc: cb0700a5     	sub	x5, x5, x7
 abc8ec0: 9140c3fb     	add	x27, sp, #0x30, lsl #12 // =0x30000
 abc8ec4: f91dcf65     	str	x5, [x27, #0x3b98]
 abc8ec8: aa0603e0     	mov	x0, x6
 abc8ecc: aa0303e1     	mov	x1, x3
 abc8ed0: f0fe3243     	adrp	x3, 0x7213000
 abc8ed4: 912ce063     	add	x3, x3, #0xb38
 abc8ed8: 972bece2     	bl	0x76c4260 <_cgo_topofstack+0x9d990>
 abc8edc: 91408be5     	add	x5, sp, #0x22, lsl #12  // =0x22000
 abc8ee0: 911f80a5     	add	x5, x5, #0x7e0
 abc8ee4: 9140cfe6     	add	x6, sp, #0x33, lsl #12  // =0x33000
 abc8ee8: 913020c6     	add	x6, x6, #0xc08
 abc8eec: d28089d8     	mov	x24, #0x44e             // =1102
 abc8ef0: acc144d0     	ldp	q16, q17, [x6], #0x20
 abc8ef4: ac8144b0     	stp	q16, q17, [x5], #0x20
 abc8ef8: acc144d0     	ldp	q16, q17, [x6], #0x20
 abc8efc: ac8144b0     	stp	q16, q17, [x5], #0x20
 abc8f00: d1000718     	sub	x24, x24, #0x1
 abc8f04: b5ffff78     	cbnz	x24, 0xabc8ef0 <crosscall2+0x349c720>
 abc8f08: 3dc000d0     	ldr	q16, [x6]
 abc8f0c: 3d8000b0     	str	q16, [x5]
 abc8f10: f94008d9     	ldr	x25, [x6, #0x10]
 abc8f14: f90008b9     	str	x25, [x5, #0x10]
 abc8f18: 912d43fb     	add	x27, sp, #0xb50
 abc8f1c: 9140cf7b     	add	x27, x27, #0x33, lsl #12 // =0x33000
 abc8f20: a9000760     	stp	x0, x1, [x27]
 abc8f24: 912de3fb     	add	x27, sp, #0xb78
 abc8f28: 9140cf7b     	add	x27, x27, #0x33, lsl #12 // =0x33000
 abc8f2c: a9400760     	ldp	x0, x1, [x27]
 abc8f30: 912e23fb     	add	x27, sp, #0xb88
 abc8f34: 9140cf7b     	add	x27, x27, #0x33, lsl #12 // =0x33000
 abc8f38: a9400f62     	ldp	x2, x3, [x27]
 abc8f3c: 9140c3fb     	add	x27, sp, #0x30, lsl #12 // =0x30000
 abc8f40: f95dcf64     	ldr	x4, [x27, #0x3b98]
 abc8f44: 910023e5     	add	x5, sp, #0x8
 abc8f48: 91408be6     	add	x6, sp, #0x22, lsl #12  // =0x22000
 abc8f4c: 911f80c6     	add	x6, x6, #0x7e0
 abc8f50: d28089d8     	mov	x24, #0x44e             // =1102
 abc8f54: acc144d0     	ldp	q16, q17, [x6], #0x20
 abc8f58: ac8144b0     	stp	q16, q17, [x5], #0x20
 abc8f5c: acc144d0     	ldp	q16, q17, [x6], #0x20
 abc8f60: ac8144b0     	stp	q16, q17, [x5], #0x20
 abc8f64: d1000718     	sub	x24, x24, #0x1
 abc8f68: b5ffff78     	cbnz	x24, 0xabc8f54 <crosscall2+0x349c784>
 abc8f6c: 3dc000d0     	ldr	q16, [x6]
 abc8f70: 3d8000b0     	str	q16, [x5]
 abc8f74: f94008d9     	ldr	x25, [x6, #0x10]
 abc8f78: f90008b9     	str	x25, [x5, #0x10]
 abc8f7c: 97f3dea5     	bl	0xa8c0a10 <crosscall2+0x3194240>
 abc8f80: 9140cfe5     	add	x5, sp, #0x33, lsl #12  // =0x33000
 abc8f84: 913020a5     	add	x5, x5, #0xc08
 abc8f88: 914047e6     	add	x6, sp, #0x11, lsl #12  // =0x11000
 abc8f8c: 910e80c6     	add	x6, x6, #0x3a0
 abc8f90: d28089d8     	mov	x24, #0x44e             // =1102
 abc8f94: acc144d0     	ldp	q16, q17, [x6], #0x20
 abc8f98: ac8144b0     	stp	q16, q17, [x5], #0x20
 abc8f9c: acc144d0     	ldp	q16, q17, [x6], #0x20
 abc8fa0: ac8144b0     	stp	q16, q17, [x5], #0x20
 abc8fa4: d1000718     	sub	x24, x24, #0x1
 abc8fa8: b5ffff78     	cbnz	x24, 0xabc8f94 <crosscall2+0x349c7c4>
 abc8fac: 3dc000d0     	ldr	q16, [x6]
 abc8fb0: 3d8000b0     	str	q16, [x5]
 abc8fb4: f94008d9     	ldr	x25, [x6, #0x10]
 abc8fb8: f90008b9     	str	x25, [x5, #0x10]
 abc8fbc: 910023e5     	add	x5, sp, #0x8
 abc8fc0: 9140cfe6     	add	x6, sp, #0x33, lsl #12  // =0x33000
 abc8fc4: 913020c6     	add	x6, x6, #0xc08
 abc8fc8: d28089d8     	mov	x24, #0x44e             // =1102
 abc8fcc: acc144d0     	ldp	q16, q17, [x6], #0x20
 abc8fd0: ac8144b0     	stp	q16, q17, [x5], #0x20
 abc8fd4: acc144d0     	ldp	q16, q17, [x6], #0x20
 abc8fd8: ac8144b0     	stp	q16, q17, [x5], #0x20
 abc8fdc: d1000718     	sub	x24, x24, #0x1
 abc8fe0: b5ffff78     	cbnz	x24, 0xabc8fcc <crosscall2+0x349c7fc>
 abc8fe4: 3dc000d0     	ldr	q16, [x6]
 abc8fe8: 3d8000b0     	str	q16, [x5]
 abc8fec: f94008d9     	ldr	x25, [x6, #0x10]
 abc8ff0: f90008b9     	str	x25, [x5, #0x10]
 abc8ff4: 97f3df0b     	bl	0xa8c0c20 <crosscall2+0x3194450>
 abc8ff8: 914113e5     	add	x5, sp, #0x44, lsl #12  // =0x44000
 abc8ffc: 913fe0a5     	add	x5, x5, #0xff8
 abc9000: a9007cbf     	stp	xzr, xzr, [x5]
 abc9004: a9017cbf     	stp	xzr, xzr, [x5, #0x10]
 abc9008: a9027cbf     	stp	xzr, xzr, [x5, #0x20]
 abc900c: a9037cbf     	stp	xzr, xzr, [x5, #0x30]
 abc9010: a9047cbf     	stp	xzr, xzr, [x5, #0x40]
 abc9014: a9057cbf     	stp	xzr, xzr, [x5, #0x50]
 abc9018: a9067cbf     	stp	xzr, xzr, [x5, #0x60]
 abc901c: f90038bf     	str	xzr, [x5, #0x70]
 abc9020: 913fe3fb     	add	x27, sp, #0xff8
 abc9024: 9141137b     	add	x27, x27, #0x44, lsl #12 // =0x44000
 abc9028: a9000760     	stp	x0, x1, [x27]
 abc902c: a97ffbfd     	ldp	x29, x30, [sp, #-0x8]
 abc9030: d289fe1b     	mov	x27, #0x4ff0            // =20464
 abc9034: f2a0009b     	movk	x27, #0x4, lsl #16
 abc9038: 8b3b63ff     	add	sp, sp, x27
 abc903c: d65f03c0     	ret
 abc9040: 972976fc     	bl	0x7626c30 <_cgo_topofstack+0x360>
 abc9044: 97285ec7     	bl	0x75e0b60 <.text+0x4eb60>
 abc9048: d503201f     	nop
 abc904c: a90807e0     	stp	x0, x1, [sp, #0x80]
 abc9050: a9090fe2     	stp	x2, x3, [sp, #0x90]
 abc9054: a90a17e4     	stp	x4, x5, [sp, #0xa0]
 abc9058: a90b1fe6     	stp	x6, x7, [sp, #0xb0]
 abc905c: a90c27e8     	stp	x8, x9, [sp, #0xc0]
 abc9060: 390343ea     	strb	w10, [sp, #0xd0]
 abc9064: aa1e03e3     	mov	x3, x30
 abc9068: 97296e66     	bl	0x7624a00 <.text+0x92a00>
 abc906c: a94807e0     	ldp	x0, x1, [sp, #0x80]
 abc9070: a9490fe2     	ldp	x2, x3, [sp, #0x90]
 abc9074: a94a17e4     	ldp	x4, x5, [sp, #0xa0]
 abc9078: a94b1fe6     	ldp	x6, x7, [sp, #0xb0]
 abc907c: a94c27e8     	ldp	x8, x9, [sp, #0xc0]
 abc9080: 394343ea     	ldrb	w10, [sp, #0xd0]
 abc9084: 17fffbab     	b	0xabc7f30 <crosscall2+0x349b760>
		...
