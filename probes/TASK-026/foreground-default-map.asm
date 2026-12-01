
/tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity:	file format elf64-littleaarch64

Disassembly of section .text:

000000000772c7d0 <crosscall2>:
 8e467e0: f9400b90     	ldr	x16, [x28, #0x10]
 8e467e4: eb3063ff     	cmp	sp, x16
 8e467e8: 54003ae9     	b.ls	0x8e46f44 <crosscall2+0x171a774>
 8e467ec: f81c0ffe     	str	x30, [sp, #-0x40]!
 8e467f0: f81f83fd     	stur	x29, [sp, #-0x8]
 8e467f4: d10023fd     	sub	x29, sp, #0x8
 8e467f8: b0019440     	adrp	x0, 0xc0cf000
 8e467fc: 91198000     	add	x0, x0, #0x660
 8e46800: d2800321     	mov	x1, #0x19               // =25
 8e46804: aa1f03e2     	mov	x2, xzr
 8e46808: 979f56f6     	bl	0x761c3e0 <.text+0x8a3e0>
 8e4680c: f9001be0     	str	x0, [sp, #0x30]
 8e46810: aa0003e1     	mov	x1, x0
 8e46814: b0fec982     	adrp	x2, 0x6777000
 8e46818: 91080042     	add	x2, x2, #0x200
 8e4681c: d2800243     	mov	x3, #0x12               // =18
 8e46820: b0019440     	adrp	x0, 0xc0cf000
 8e46824: 91198000     	add	x0, x0, #0x660
 8e46828: 979d558a     	bl	0x759be50 <.text+0x9e50>
 8e4682c: d28002c3     	mov	x3, #0x16               // =22
 8e46830: f9000403     	str	x3, [x0, #0x8]
 8e46834: b003a6fb     	adrp	x27, 0x10323000
 8e46838: b947d363     	ldr	w3, [x27, #0x7d0]
 8e4683c: 34000083     	cbz	w3, 0x8e4684c <crosscall2+0x171a07c>
 8e46840: f9400004     	ldr	x4, [x0]
 8e46844: 979f8043     	bl	0x7626950 <_cgo_topofstack+0x80>
 8e46848: f9000324     	str	x4, [x25]
 8e4684c: 90fecbc4     	adrp	x4, 0x67be000
 8e46850: 910b8484     	add	x4, x4, #0x2e1
 8e46854: f9000004     	str	x4, [x0]
 8e46858: b0019440     	adrp	x0, 0xc0cf000
 8e4685c: 91198000     	add	x0, x0, #0x660
