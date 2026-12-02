
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 abfe340: f9400b90     	ldr	x16, [x28, #0x10]
 abfe344: eb3063ff     	cmp	sp, x16
 abfe348: 540028a9     	b.ls	0xabfe85c <crosscall2+0x34d208c>
 abfe34c: f8180ffe     	str	x30, [sp, #-0x80]!
 abfe350: f81f83fd     	stur	x29, [sp, #-0x8]
 abfe354: d10023fd     	sub	x29, sp, #0x8
 abfe358: 910023ee     	add	x14, sp, #0x8
 abfe35c: a9007ddf     	stp	xzr, xzr, [x14]
 abfe360: a9017ddf     	stp	xzr, xzr, [x14, #0x10]
 abfe364: a9027ddf     	stp	xzr, xzr, [x14, #0x20]
 abfe368: a9037ddf     	stp	xzr, xzr, [x14, #0x30]
 abfe36c: a9047ddf     	stp	xzr, xzr, [x14, #0x40]
 abfe370: a9057ddf     	stp	xzr, xzr, [x14, #0x50]
 abfe374: a9067ddf     	stp	xzr, xzr, [x14, #0x60]
 abfe378: f940000f     	ldr	x15, [x0]
 abfe37c: f94001ef     	ldr	x15, [x15]
 abfe380: f940edef     	ldr	x15, [x15, #0x1d8]
 abfe384: b400014f     	cbz	x15, 0xabfe3ac <crosscall2+0x34d1bdc>
 abfe388: f94009f0     	ldr	x16, [x15, #0x10]
 abfe38c: b4000110     	cbz	x16, 0xabfe3ac <crosscall2+0x34d1bdc>
 abfe390: f9400610     	ldr	x16, [x16, #0x8]
 abfe394: b4000070     	cbz	x16, 0xabfe3a0 <crosscall2+0x34d1bd0>
 abfe398: a940c610     	ldp	x16, x17, [x16, #0x8]
 abfe39c: 14000006     	b	0xabfe3b4 <crosscall2+0x34d1be4>
 abfe3a0: aa1f03f1     	mov	x17, xzr
 abfe3a4: aa1f03f0     	mov	x16, xzr
 abfe3a8: 14000003     	b	0xabfe3b4 <crosscall2+0x34d1be4>
 abfe3ac: aa1f03f1     	mov	x17, xzr
 abfe3b0: aa1f03f0     	mov	x16, xzr
 abfe3b4: f100263f     	cmp	x17, #0x9
 abfe3b8: 54000681     	b.ne	0xabfe488 <crosscall2+0x34d1cb8>
 abfe3bc: f9400211     	ldr	x17, [x16]
 abfe3c0: d28cae53     	mov	x19, #0x6572            // =25970
 abfe3c4: f2ac8c33     	movk	x19, #0x6461, lsl #16
 abfe3c8: f2cccbf3     	movk	x19, #0x665f, lsl #32
 abfe3cc: f2ed8d33     	movk	x19, #0x6c69, lsl #48
 abfe3d0: eb13023f     	cmp	x17, x19
 abfe3d4: 540005a1     	b.ne	0xabfe488 <crosscall2+0x34d1cb8>
 abfe3d8: 39402210     	ldrb	w16, [x16, #0x8]
 abfe3dc: 7101961f     	cmp	w16, #0x65
 abfe3e0: 54000541     	b.ne	0xabfe488 <crosscall2+0x34d1cb8>
 abfe3e4: 90004ffb     	adrp	x27, 0xb5fa000
 abfe3e8: f9478761     	ldr	x1, [x27, #0xf08]
 abfe3ec: 90004ffb     	adrp	x27, 0xb5fa000
 abfe3f0: f9478f63     	ldr	x3, [x27, #0xf18]
 abfe3f4: 90004ffb     	adrp	x27, 0xb5fa000
 abfe3f8: f9479765     	ldr	x5, [x27, #0xf28]
 abfe3fc: 90004ffb     	adrp	x27, 0xb5fa000
 abfe400: f9479f67     	ldr	x7, [x27, #0xf38]
 abfe404: 90004ffb     	adrp	x27, 0xb5fa000
 abfe408: f947a769     	ldr	x9, [x27, #0xf48]
 abfe40c: 90004ffb     	adrp	x27, 0xb5fa000
 abfe410: f947af6b     	ldr	x11, [x27, #0xf58]
 abfe414: 90004ffb     	adrp	x27, 0xb5fa000
 abfe418: f947b76d     	ldr	x13, [x27, #0xf68]
 abfe41c: 90004fef     	adrp	x15, 0xb5fa000
 abfe420: 913c01ef     	add	x15, x15, #0xf00
 abfe424: ad4045f0     	ldp	q16, q17, [x15]
 abfe428: ad0045d0     	stp	q16, q17, [x14]
 abfe42c: ad4145f0     	ldp	q16, q17, [x15, #0x20]
 abfe430: ad0145d0     	stp	q16, q17, [x14, #0x20]
 abfe434: ad4245f0     	ldp	q16, q17, [x15, #0x40]
 abfe438: ad0245d0     	stp	q16, q17, [x14, #0x40]
 abfe43c: 3dc019f0     	ldr	q16, [x15, #0x60]
 abfe440: 3d8019d0     	str	q16, [x14, #0x60]
 abfe444: f0fde020     	adrp	x0, 0x6805000
 abfe448: 9100f800     	add	x0, x0, #0x3e
 abfe44c: f0fddb22     	adrp	x2, 0x6765000
 abfe450: 9116b842     	add	x2, x2, #0x5ae
 abfe454: 90fdd9e4     	adrp	x4, 0x673a000
 abfe458: 912c4c84     	add	x4, x4, #0xb13
 abfe45c: b0fde766     	adrp	x6, 0x68eb000
 abfe460: 912e00c6     	add	x6, x6, #0xb80
 abfe464: d0fde6a8     	adrp	x8, 0x68d4000
 abfe468: 910f7908     	add	x8, x8, #0x3de
 abfe46c: 90fde72a     	adrp	x10, 0x68e2000
 abfe470: 9120e94a     	add	x10, x10, #0x83a
 abfe474: 90fde66c     	adrp	x12, 0x68ca000
 abfe478: 911ee18c     	add	x12, x12, #0x7b8
 abfe47c: 9101e3fd     	add	x29, sp, #0x78
 abfe480: 910203ff     	add	sp, sp, #0x80
 abfe484: d65f03c0     	ret
 abfe488: b400014f     	cbz	x15, 0xabfe4b0 <crosscall2+0x34d1ce0>
 abfe48c: f94009f0     	ldr	x16, [x15, #0x10]
 abfe490: b4000110     	cbz	x16, 0xabfe4b0 <crosscall2+0x34d1ce0>
 abfe494: f9400610     	ldr	x16, [x16, #0x8]
 abfe498: b4000070     	cbz	x16, 0xabfe4a4 <crosscall2+0x34d1cd4>
 abfe49c: a940c610     	ldp	x16, x17, [x16, #0x8]
 abfe4a0: 14000006     	b	0xabfe4b8 <crosscall2+0x34d1ce8>
 abfe4a4: aa1f03f1     	mov	x17, xzr
 abfe4a8: aa1f03f0     	mov	x16, xzr
 abfe4ac: 14000003     	b	0xabfe4b8 <crosscall2+0x34d1ce8>
 abfe4b0: aa1f03f1     	mov	x17, xzr
 abfe4b4: aa1f03f0     	mov	x16, xzr
 abfe4b8: f100223f     	cmp	x17, #0x8
 abfe4bc: 54000101     	b.ne	0xabfe4dc <crosscall2+0x34d1d0c>
 abfe4c0: f9400213     	ldr	x19, [x16]
 abfe4c4: d28cae54     	mov	x20, #0x6572            // =25970
 abfe4c8: f2ac8c34     	movk	x20, #0x6461, lsl #16
 abfe4cc: f2ceabf4     	movk	x20, #0x755f, lsl #32
 abfe4d0: f2ed8e54     	movk	x20, #0x6c72, lsl #48
 abfe4d4: eb14027f     	cmp	x19, x20
 abfe4d8: 54000220     	b.eq	0xabfe51c <crosscall2+0x34d1d4c>
 abfe4dc: f1002e3f     	cmp	x17, #0xb
 abfe4e0: 54000701     	b.ne	0xabfe5c0 <crosscall2+0x34d1df0>
 abfe4e4: f9400211     	ldr	x17, [x16]
 abfe4e8: d28f0cb3     	mov	x19, #0x7865            // =30821
 abfe4ec: f2ac6cb3     	movk	x19, #0x6365, lsl #16
 abfe4f0: f2ce8eb3     	movk	x19, #0x7475, lsl #32
 abfe4f4: f2ebecb3     	movk	x19, #0x5f65, lsl #48
 abfe4f8: eb13023f     	cmp	x17, x19
 abfe4fc: 54000621     	b.ne	0xabfe5c0 <crosscall2+0x34d1df0>
 abfe500: 79401211     	ldrh	w17, [x16, #0x8]
 abfe504: d28e4eb3     	mov	x19, #0x7275            // =29301
 abfe508: 6b13023f     	cmp	w17, w19
 abfe50c: 540005a1     	b.ne	0xabfe5c0 <crosscall2+0x34d1df0>
 abfe510: 39402a10     	ldrb	w16, [x16, #0xa]
 abfe514: 7101b21f     	cmp	w16, #0x6c
 abfe518: 54000541     	b.ne	0xabfe5c0 <crosscall2+0x34d1df0>
 abfe51c: 90004ffb     	adrp	x27, 0xb5fa000
 abfe520: f947bf61     	ldr	x1, [x27, #0xf78]
 abfe524: 90004ffb     	adrp	x27, 0xb5fa000
 abfe528: f947c763     	ldr	x3, [x27, #0xf88]
 abfe52c: 90004ffb     	adrp	x27, 0xb5fa000
 abfe530: f947cf65     	ldr	x5, [x27, #0xf98]
 abfe534: 90004ffb     	adrp	x27, 0xb5fa000
 abfe538: f947d767     	ldr	x7, [x27, #0xfa8]
 abfe53c: 90004ffb     	adrp	x27, 0xb5fa000
 abfe540: f947df69     	ldr	x9, [x27, #0xfb8]
 abfe544: 90004ffb     	adrp	x27, 0xb5fa000
 abfe548: f947e76b     	ldr	x11, [x27, #0xfc8]
 abfe54c: 90004ffb     	adrp	x27, 0xb5fa000
 abfe550: f947ef6d     	ldr	x13, [x27, #0xfd8]
 abfe554: 90004fef     	adrp	x15, 0xb5fa000
 abfe558: 913dc1ef     	add	x15, x15, #0xf70
 abfe55c: ad4045f0     	ldp	q16, q17, [x15]
 abfe560: ad0045d0     	stp	q16, q17, [x14]
 abfe564: ad4145f0     	ldp	q16, q17, [x15, #0x20]
 abfe568: ad0145d0     	stp	q16, q17, [x14, #0x20]
 abfe56c: ad4245f0     	ldp	q16, q17, [x15, #0x40]
 abfe570: ad0245d0     	stp	q16, q17, [x14, #0x40]
 abfe574: 3dc019f0     	ldr	q16, [x15, #0x60]
 abfe578: 3d8019d0     	str	q16, [x14, #0x60]
 abfe57c: b0fddfc0     	adrp	x0, 0x67f7000
 abfe580: 91067800     	add	x0, x0, #0x19e
 abfe584: f0fddb22     	adrp	x2, 0x6765000
 abfe588: 9116b842     	add	x2, x2, #0x5ae
 abfe58c: 90fdd9e4     	adrp	x4, 0x673a000
 abfe590: 912c4c84     	add	x4, x4, #0xb13
 abfe594: b0fde766     	adrp	x6, 0x68eb000
 abfe598: 912e00c6     	add	x6, x6, #0xb80
 abfe59c: d0fde6a8     	adrp	x8, 0x68d4000
 abfe5a0: 910f7908     	add	x8, x8, #0x3de
 abfe5a4: 90fde72a     	adrp	x10, 0x68e2000
 abfe5a8: 9120e94a     	add	x10, x10, #0x83a
 abfe5ac: 90fde66c     	adrp	x12, 0x68ca000
 abfe5b0: 911ee18c     	add	x12, x12, #0x7b8
 abfe5b4: 9101e3fd     	add	x29, sp, #0x78
 abfe5b8: 910203ff     	add	sp, sp, #0x80
 abfe5bc: d65f03c0     	ret
 abfe5c0: b400014f     	cbz	x15, 0xabfe5e8 <crosscall2+0x34d1e18>
 abfe5c4: f94009f0     	ldr	x16, [x15, #0x10]
 abfe5c8: b4000110     	cbz	x16, 0xabfe5e8 <crosscall2+0x34d1e18>
 abfe5cc: f9400610     	ldr	x16, [x16, #0x8]
 abfe5d0: b4000070     	cbz	x16, 0xabfe5dc <crosscall2+0x34d1e0c>
 abfe5d4: a940c610     	ldp	x16, x17, [x16, #0x8]
 abfe5d8: 14000006     	b	0xabfe5f0 <crosscall2+0x34d1e20>
 abfe5dc: aa1f03f1     	mov	x17, xzr
 abfe5e0: aa1f03f0     	mov	x16, xzr
 abfe5e4: 14000003     	b	0xabfe5f0 <crosscall2+0x34d1e20>
 abfe5e8: aa1f03f1     	mov	x17, xzr
 abfe5ec: aa1f03f0     	mov	x16, xzr
 abfe5f0: f1000e3f     	cmp	x17, #0x3
 abfe5f4: 54000621     	b.ne	0xabfe6b8 <crosscall2+0x34d1ee8>
 abfe5f8: 79400211     	ldrh	w17, [x16]
 abfe5fc: d28c6db3     	mov	x19, #0x636d            // =25453
 abfe600: 6b13023f     	cmp	w17, w19
 abfe604: 540005a1     	b.ne	0xabfe6b8 <crosscall2+0x34d1ee8>
 abfe608: 39400a10     	ldrb	w16, [x16, #0x2]
 abfe60c: 7101c21f     	cmp	w16, #0x70
 abfe610: 54000541     	b.ne	0xabfe6b8 <crosscall2+0x34d1ee8>
 abfe614: 90004ffb     	adrp	x27, 0xb5fa000
 abfe618: f947f761     	ldr	x1, [x27, #0xfe8]
 abfe61c: 90004ffb     	adrp	x27, 0xb5fa000
 abfe620: f947ff63     	ldr	x3, [x27, #0xff8]
 abfe624: b0004ffb     	adrp	x27, 0xb5fb000
 abfe628: f9400765     	ldr	x5, [x27, #0x8]
 abfe62c: b0004ffb     	adrp	x27, 0xb5fb000
 abfe630: f9400f67     	ldr	x7, [x27, #0x18]
 abfe634: b0004ffb     	adrp	x27, 0xb5fb000
 abfe638: f9401769     	ldr	x9, [x27, #0x28]
 abfe63c: b0004ffb     	adrp	x27, 0xb5fb000
 abfe640: f9401f6b     	ldr	x11, [x27, #0x38]
 abfe644: b0004ffb     	adrp	x27, 0xb5fb000
 abfe648: f940276d     	ldr	x13, [x27, #0x48]
 abfe64c: 90004fef     	adrp	x15, 0xb5fa000
 abfe650: 913f81ef     	add	x15, x15, #0xfe0
 abfe654: ad4045f0     	ldp	q16, q17, [x15]
 abfe658: ad0045d0     	stp	q16, q17, [x14]
 abfe65c: ad4145f0     	ldp	q16, q17, [x15, #0x20]
 abfe660: ad0145d0     	stp	q16, q17, [x14, #0x20]
 abfe664: ad4245f0     	ldp	q16, q17, [x15, #0x40]
 abfe668: ad0245d0     	stp	q16, q17, [x14, #0x40]
 abfe66c: 3dc019f0     	ldr	q16, [x15, #0x60]
 abfe670: 3d8019d0     	str	q16, [x14, #0x60]
 abfe674: f0fddf40     	adrp	x0, 0x67e9000
 abfe678: 910d4800     	add	x0, x0, #0x352
 abfe67c: 90fddd02     	adrp	x2, 0x679e000
 abfe680: 9115c842     	add	x2, x2, #0x572
 abfe684: d0fddbc4     	adrp	x4, 0x6778000
 abfe688: 9134d884     	add	x4, x4, #0xd36
 abfe68c: d0fde6a6     	adrp	x6, 0x68d4000
 abfe690: 911048c6     	add	x6, x6, #0x412
 abfe694: f0fde5c8     	adrp	x8, 0x68b9000
 abfe698: 913fed08     	add	x8, x8, #0xffb
 abfe69c: 90fde66a     	adrp	x10, 0x68ca000
 abfe6a0: 911fa94a     	add	x10, x10, #0x7ea
 abfe6a4: f0fde56c     	adrp	x12, 0x68ad000
 abfe6a8: 913d918c     	add	x12, x12, #0xf64
 abfe6ac: 9101e3fd     	add	x29, sp, #0x78
 abfe6b0: 910203ff     	add	sp, sp, #0x80
 abfe6b4: d65f03c0     	ret
 abfe6b8: b400014f     	cbz	x15, 0xabfe6e0 <crosscall2+0x34d1f10>
 abfe6bc: f94009ef     	ldr	x15, [x15, #0x10]
 abfe6c0: b400010f     	cbz	x15, 0xabfe6e0 <crosscall2+0x34d1f10>
 abfe6c4: f94005ef     	ldr	x15, [x15, #0x8]
 abfe6c8: b400006f     	cbz	x15, 0xabfe6d4 <crosscall2+0x34d1f04>
 abfe6cc: a940c1ef     	ldp	x15, x16, [x15, #0x8]
 abfe6d0: 14000006     	b	0xabfe6e8 <crosscall2+0x34d1f18>
 abfe6d4: aa1f03f0     	mov	x16, xzr
 abfe6d8: aa1f03ef     	mov	x15, xzr
 abfe6dc: 14000003     	b	0xabfe6e8 <crosscall2+0x34d1f18>
 abfe6e0: aa1f03f0     	mov	x16, xzr
 abfe6e4: aa1f03ef     	mov	x15, xzr
 abfe6e8: f1001a1f     	cmp	x16, #0x6
 abfe6ec: 54000661     	b.ne	0xabfe7b8 <crosscall2+0x34d1fe8>
 abfe6f0: b94001f0     	ldr	w16, [x15]
 abfe6f4: d28eac71     	mov	x17, #0x7563            // =30051
 abfe6f8: f2ae8e71     	movk	x17, #0x7473, lsl #16
 abfe6fc: 6b11021f     	cmp	w16, w17
 abfe700: 540005c1     	b.ne	0xabfe7b8 <crosscall2+0x34d1fe8>
 abfe704: 794009ef     	ldrh	w15, [x15, #0x4]
 abfe708: d28dadf0     	mov	x16, #0x6d6f            // =28015
 abfe70c: 6b1001ff     	cmp	w15, w16
 abfe710: 54000541     	b.ne	0xabfe7b8 <crosscall2+0x34d1fe8>
 abfe714: b0004ffb     	adrp	x27, 0xb5fb000
 abfe718: f9402f61     	ldr	x1, [x27, #0x58]
 abfe71c: b0004ffb     	adrp	x27, 0xb5fb000
 abfe720: f9403763     	ldr	x3, [x27, #0x68]
 abfe724: b0004ffb     	adrp	x27, 0xb5fb000
 abfe728: f9403f65     	ldr	x5, [x27, #0x78]
 abfe72c: b0004ffb     	adrp	x27, 0xb5fb000
 abfe730: f9404767     	ldr	x7, [x27, #0x88]
 abfe734: b0004ffb     	adrp	x27, 0xb5fb000
 abfe738: f9404f69     	ldr	x9, [x27, #0x98]
 abfe73c: b0004ffb     	adrp	x27, 0xb5fb000
 abfe740: f940576b     	ldr	x11, [x27, #0xa8]
 abfe744: b0004ffb     	adrp	x27, 0xb5fb000
 abfe748: f9405f6d     	ldr	x13, [x27, #0xb8]
 abfe74c: b0004fef     	adrp	x15, 0xb5fb000
 abfe750: 910141ef     	add	x15, x15, #0x50
 abfe754: ad4045f0     	ldp	q16, q17, [x15]
 abfe758: ad0045d0     	stp	q16, q17, [x14]
 abfe75c: ad4145f0     	ldp	q16, q17, [x15, #0x20]
 abfe760: ad0145d0     	stp	q16, q17, [x14, #0x20]
 abfe764: ad4245f0     	ldp	q16, q17, [x15, #0x40]
 abfe768: ad0245d0     	stp	q16, q17, [x14, #0x40]
 abfe76c: 3dc019f0     	ldr	q16, [x15, #0x60]
 abfe770: 3d8019d0     	str	q16, [x14, #0x60]
 abfe774: f0fde080     	adrp	x0, 0x6811000
 abfe778: 91316400     	add	x0, x0, #0xc59
 abfe77c: d0fddd82     	adrp	x2, 0x67b0000
 abfe780: 912f0842     	add	x2, x2, #0xbc2
 abfe784: b0fddc64     	adrp	x4, 0x678b000
 abfe788: 913d2c84     	add	x4, x4, #0xf4b
 abfe78c: d0fde806     	adrp	x6, 0x6900000
 abfe790: 911fecc6     	add	x6, x6, #0x7fb
 abfe794: b0fde768     	adrp	x8, 0x68eb000
 abfe798: 912ee508     	add	x8, x8, #0xbb9
 abfe79c: d0fde7ca     	adrp	x10, 0x68f8000
 abfe7a0: 911c294a     	add	x10, x10, #0x70a
 abfe7a4: 90fde72c     	adrp	x12, 0x68e2000
 abfe7a8: 9121c58c     	add	x12, x12, #0x871
 abfe7ac: 9101e3fd     	add	x29, sp, #0x78
 abfe7b0: 910203ff     	add	sp, sp, #0x80
 abfe7b4: d65f03c0     	ret
 abfe7b8: b0004ffb     	adrp	x27, 0xb5fb000
 abfe7bc: f9406761     	ldr	x1, [x27, #0xc8]
 abfe7c0: b0004ffb     	adrp	x27, 0xb5fb000
 abfe7c4: f9406f63     	ldr	x3, [x27, #0xd8]
 abfe7c8: b0004ffb     	adrp	x27, 0xb5fb000
 abfe7cc: f9407765     	ldr	x5, [x27, #0xe8]
 abfe7d0: b0004ffb     	adrp	x27, 0xb5fb000
 abfe7d4: f9407f67     	ldr	x7, [x27, #0xf8]
 abfe7d8: b0004ffb     	adrp	x27, 0xb5fb000
 abfe7dc: f9408769     	ldr	x9, [x27, #0x108]
 abfe7e0: b0004ffb     	adrp	x27, 0xb5fb000
 abfe7e4: f9408f6b     	ldr	x11, [x27, #0x118]
 abfe7e8: b0004ffb     	adrp	x27, 0xb5fb000
 abfe7ec: f940976d     	ldr	x13, [x27, #0x128]
 abfe7f0: b0004fef     	adrp	x15, 0xb5fb000
 abfe7f4: 910301ef     	add	x15, x15, #0xc0
 abfe7f8: ad4045f0     	ldp	q16, q17, [x15]
 abfe7fc: ad0045d0     	stp	q16, q17, [x14]
 abfe800: ad4145f0     	ldp	q16, q17, [x15, #0x20]
 abfe804: ad0145d0     	stp	q16, q17, [x14, #0x20]
 abfe808: ad4245f0     	ldp	q16, q17, [x15, #0x40]
 abfe80c: ad0245d0     	stp	q16, q17, [x14, #0x40]
 abfe810: 3dc019f0     	ldr	q16, [x15, #0x60]
 abfe814: 3d8019d0     	str	q16, [x14, #0x60]
 abfe818: 90fddee0     	adrp	x0, 0x67da000
 abfe81c: 910fa400     	add	x0, x0, #0x3e9
 abfe820: 90fdd7a2     	adrp	x2, 0x66f2000
 abfe824: 912c9842     	add	x2, x2, #0xb26
 abfe828: b0fdd5e4     	adrp	x4, 0x66bb000
 abfe82c: 91061484     	add	x4, x4, #0x185
 abfe830: 90fde5e6     	adrp	x6, 0x68ba000
 abfe834: 9100a8c6     	add	x6, x6, #0x2a
 abfe838: 90fde4e8     	adrp	x8, 0x689a000
 abfe83c: 910f6108     	add	x8, x8, #0x3d8
 abfe840: f0fde56a     	adrp	x10, 0x68ad000
 abfe844: 913e454a     	add	x10, x10, #0xf91
 abfe848: b0fde46c     	adrp	x12, 0x688b000
 abfe84c: 9137318c     	add	x12, x12, #0xdcc
 abfe850: 9101e3fd     	add	x29, sp, #0x78
 abfe854: 910203ff     	add	sp, sp, #0x80
 abfe858: d65f03c0     	ret
 abfe85c: f90007e0     	str	x0, [sp, #0x8]
 abfe860: aa1e03e3     	mov	x3, x30
 abfe864: 97289867     	bl	0x7624a00 <.text+0x92a00>
 abfe868: f94007e0     	ldr	x0, [sp, #0x8]
 abfe86c: 17fffeb5     	b	0xabfe340 <crosscall2+0x34d1b70>
