// Read-only inspection of pinned ELF runtime metadata; never executes the client.
package main

import (
	"crypto/sha256"
	"debug/elf"
	"debug/gosym"
	"encoding/binary"
	"encoding/json"
	"fmt"
	"io"
	"os"
)

func main() {
	raw, err := os.Open(os.Args[1])
	if err != nil {
		panic(err)
	}
	digest := sha256.New()
	if _, err = io.Copy(digest, raw); err != nil {
		panic(err)
	}
	raw.Close()
	if fmt.Sprintf("%x", digest.Sum(nil)) != "30fad8ef4f3c725f52933c111aaea17c601b9a775873369a6c08ed472cd36b64" {
		panic("unreviewed artifact")
	}
	f, err := elf.Open(os.Args[1])
	if err != nil {
		panic(err)
	}
	defer f.Close()
	data, err := f.Section(".lrodata").Data()
	if err != nil {
		panic(err)
	}
	_, err = gosym.NewTable(nil, gosym.NewLineTable(data, 0))
	if err != nil {
		panic(err)
	}
	// Pinned Go1.28 moduledata.text relocation; never execute or modify code.
	relocation, err := f.Section(".rela.dyn").Data()
	if err != nil {
		panic(err)
	}
	module := f.Section(".go.module")
	var textBase uint64
	for i := 0; i+24 <= len(relocation); i += 24 {
		dest := binary.LittleEndian.Uint64(relocation[i:])
		kind := binary.LittleEndian.Uint64(relocation[i+8:]) & 0xffffffff
		if dest == module.Addr+0xb0 && kind == 1027 {
			textBase = binary.LittleEndian.Uint64(relocation[i+16:])
		}
	}
	if textBase != 0x75920c0 {
		panic("unexpected pinned text relocation")
	}
	reloc := map[uint64]uint64{}
	for i := 0; i+24 <= len(relocation); i += 24 {
		if binary.LittleEndian.Uint64(relocation[i+8:])&0xffffffff == 1027 {
			reloc[binary.LittleEndian.Uint64(relocation[i:])] = binary.LittleEndian.Uint64(relocation[i+16:])
		}
	}
	read := func(addr, size uint64) []byte {
		for _, sec := range f.Sections {
			if addr >= sec.Addr && addr+size <= sec.Addr+sec.Size {
				b, err := sec.Data()
				if err != nil {
					panic(err)
				}
				return b[addr-sec.Addr : addr-sec.Addr+size]
			}
		}
		panic("unmapped bounded type address")
	}
	ptr := func(addr uint64) uint64 {
		if p, ok := reloc[addr]; ok {
			return p
		}
		return binary.LittleEndian.Uint64(read(addr, 8))
	}
	addresses := []uint64{0x67da3e9, 0x66f2b26, 0x66bb185, 0x68ba02a, 0x689a3d8, 0x68adf91, 0x688bdcc}
	labels := []map[string]any{}
	for i, address := range addresses {
		size := ptr(0xb5fb0c0 + uint64(i)*16 + 8)
		if size == 0 || size > 256 {
			panic("unbounded selected public label")
		}
		labels = append(labels, map[string]any{"address": fmt.Sprintf("0x%x", address), "size": size, "value": string(read(address, size))})
	}
	json.NewEncoder(os.Stdout).Encode(map[string]any{"artifact_sha256": "30fad8ef4f3c725f52933c111aaea17c601b9a775873369a6c08ed472cd36b64", "native_executions": 0, "default_confirmation_labels": labels, "scope": "default-label vocabulary only; actual choice position must be observed", "esc_disabled_hint": string(read(0x691c2b4, 70))})
}
