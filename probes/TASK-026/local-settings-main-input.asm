
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 acd887c: 912c43fb     	add	x27, sp, #0xb10
 acd8880: a9007f7f     	stp	xzr, xzr, [x27]
 acd8884: f0014d7b     	adrp	x27, 0xd687000
 acd8888: 911dc37b     	add	x27, x27, #0x770
 acd888c: a9400760     	ldp	x0, x1, [x27]
 acd8890: 97fff6e8     	bl	0xacd6430 <crosscall2+0x35a9c60>
 acd8894: f9022fe0     	str	x0, [sp, #0x458]
 acd8898: 912c43fb     	add	x27, sp, #0xb10
 acd889c: a9000b61     	stp	x1, x2, [x27]
 acd88a0: b4000281     	cbz	x1, 0xacd88f0 <crosscall2+0x35ac120>
 acd88a4: 912b63fb     	add	x27, sp, #0xad8
 acd88a8: a9007f7f     	stp	xzr, xzr, [x27]
 acd88ac: b4000041     	cbz	x1, 0xacd88b4 <crosscall2+0x35ac0e4>
 acd88b0: f9400421     	ldr	x1, [x1, #0x8]
 acd88b4: 912b63fb     	add	x27, sp, #0xad8
 acd88b8: a9000b61     	stp	x1, x2, [x27]
 acd88bc: d0014d3b     	adrp	x27, 0xd67e000
 acd88c0: f9446761     	ldr	x1, [x27, #0x8c8]
 acd88c4: d00116c0     	adrp	x0, 0xcfb2000
 acd88c8: 91114000     	add	x0, x0, #0x450
 acd88cc: b0fdcf02     	adrp	x2, 0x66b9000
 acd88d0: 91113442     	add	x2, x2, #0x44d
 acd88d4: d2800143     	mov	x3, #0xa                // =10
 acd88d8: 912b63e4     	add	x4, sp, #0xad8
 acd88dc: b24003e5     	orr	x5, xzr, #0x1
 acd88e0: aa0503e6     	mov	x6, x5
 acd88e4: 97275387     	bl	0x76ad700 <_cgo_topofstack+0x86e30>
 acd88e8: b24003e0     	orr	x0, xzr, #0x1
 acd88ec: 97271f19     	bl	0x76a0550 <_cgo_topofstack+0x79c80>
