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
	"reflect"
	"strings"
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
	name := func(addr uint64) (string, string) {
		b := read(addr, 8192)
		flags := b[0]
		n, size := binary.Uvarint(b[1:])
		if size <= 0 || n > 4096 {
			panic("invalid name length")
		}
		start := 1 + size
		end := start + int(n)
		value := string(b[start:end])
		tag := ""
		if flags&2 != 0 {
			n, size = binary.Uvarint(b[end:])
			if size <= 0 || n > 4096 {
				panic("invalid tag length")
			}
			start = end + size
			tag = string(b[start : start+int(n)])
		}
		return value, tag
	}
	address := uint64(0xbe54b78)
	chain := []map[string]any{}
	for i := 0; i < 4; i++ {
		kind := read(address+23, 1)[0] & 31
		chain = append(chain, map[string]any{"address": fmt.Sprintf("0x%x", address), "kind": kind})
		if kind != 22 {
			break
		}
		address = ptr(address + 48)
	}
	if read(address+23, 1)[0]&31 != 25 {
		panic("selected reflected type is not struct")
	}
	count := binary.LittleEndian.Uint64(read(address+64, 8))
	base := ptr(address + 56)
	if count == 0 || count > 32 {
		panic("bounded selected fields exceeded")
	}
	values := []map[string]any{}
	for i := uint64(0); i < count; i++ {
		field := base + i*24
		nm, tag := name(ptr(field))
		jsonName := reflect.StructTag(tag).Get("json")
		typ := ptr(field + 8)
		kind := read(typ+23, 1)[0] & 31
		values = append(values, map[string]any{"name": nm, "json": jsonName, "optional": strings.Contains(jsonName, ",omitempty"), "kind": kind, "type_address": fmt.Sprintf("0x%x", typ)})
	}
	json.NewEncoder(os.Stdout).Encode(map[string]any{"native_executions": 0, "artifact_sha256": "30fad8ef4f3c725f52933c111aaea17c601b9a775873369a6c08ed472cd36b64", "reflect_call_pc": "0x9730b44", "type_chain": chain, "fields": values, "tool_name": string(read(0x66d502f, 11))})
}
