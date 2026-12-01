
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 ac00bec: b001541b     	adrp	x27, 0xd681000
 ac00bf0: f9440f61     	ldr	x1, [x27, #0x818]
 ac00bf4: f000a460     	adrp	x0, 0xc08f000
 ac00bf8: 91144000     	add	x0, x0, #0x510
 ac00bfc: 97266bed     	bl	0x759bbb0 <.text+0x9bb0>
 ac00c00: 36000721     	tbz	w1, #0x0, 0xac00ce4 <crosscall2+0x34d4514>
 ac00c04: f9400001     	ldr	x1, [x0]
 ac00c08: d1000421     	sub	x1, x1, #0x1
 ac00c0c: 914023fb     	add	x27, sp, #0x8, lsl #12  // =0x8000
 ac00c10: f95c7762     	ldr	x2, [x27, #0x38e8]
 ac00c14: eb01005f     	cmp	x2, x1
 ac00c18: 5400066d     	b.le	0xac00ce4 <crosscall2+0x34d4514>
 ac00c1c: 914083fb     	add	x27, sp, #0x20, lsl #12 // =0x20000
 ac00c20: f9554b60     	ldr	x0, [x27, #0x2a90]
 ac00c24: f9000801     	str	x1, [x0, #0x10]
 ac00c28: 91402fe1     	add	x1, sp, #0xb, lsl #12   // =0xb000
 ac00c2c: 91246021     	add	x1, x1, #0x918
 ac00c30: d2805c42     	mov	x2, #0x2e2              // =738
 ac00c34: a8817c3f     	stp	xzr, xzr, [x1], #0x10
 ac00c38: a8817c3f     	stp	xzr, xzr, [x1], #0x10
 ac00c3c: a8817c3f     	stp	xzr, xzr, [x1], #0x10
 ac00c40: a8817c3f     	stp	xzr, xzr, [x1], #0x10
 ac00c44: d1000442     	sub	x2, x2, #0x1
 ac00c48: b5ffff62     	cbnz	x2, 0xac00c34 <crosscall2+0x34d4464>
 ac00c4c: a9007c3f     	stp	xzr, xzr, [x1]
 ac00c50: a9017c3f     	stp	xzr, xzr, [x1, #0x10]
 ac00c54: f900103f     	str	xzr, [x1, #0x20]
 ac00c58: 9400060a     	bl	0xac02480 <crosscall2+0x34d5cb0>
