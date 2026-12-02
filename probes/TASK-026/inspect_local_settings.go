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
	table, err := gosym.NewTable(nil, gosym.NewLineTable(data, 0))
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
	found := []map[string]any{}
	calls := []map[string]any{}
	wanted := map[string]bool{"main.parseSessionSettings": true, "google3/third_party/jetski/cli/store/store.(*Manager).initCliSettings": true, "google3/third_party/jetski/cli/types/types.init.func1": true, "google3/third_party/jetski/cli/types/types.init.func1.1": true, "google3/third_party/jetski/cli/types/types.ValidateSessionSetting": true, "google3/third_party/jetski/cli/types/types.CliSetting.Effective": true, "main.init.2": true, "main.resolveCliSettingsPath": true, "google3/third_party/jetski/cli/store/store.(*Manager).applySessionSettings": true, "google3/third_party/jetski/cli/store/store.ParseSettingsFile": true, "google3/third_party/jetski/cli/store/store.parseSettingsJSON": true}
	for _, fn := range table.Funcs {
		if !wanted[fn.Name] {
			continue
		}
		file, line, _ := table.PCToLine(fn.Entry)
		found = append(found, map[string]any{"name": fn.Name, "entry": fmt.Sprintf("0x%x", textBase+fn.Entry), "end": fmt.Sprintf("0x%x", textBase+fn.End), "file": file, "line": line})
		if fn.Name == "main.init.2" {
			continue
		}
		section := f.Section(".text")
		code, err := section.Data()
		if err != nil {
			panic(err)
		}
		for pc := textBase + fn.Entry; pc+4 <= textBase+fn.End; pc += 4 {
			word := binary.LittleEndian.Uint32(code[pc-section.Addr:])
			if word&0xfc000000 != 0x94000000 {
				continue
			}
			offset := int64(word & 0x3ffffff)
			if offset&(1<<25) != 0 {
				offset -= 1 << 26
			}
			target := uint64(int64(pc) + (offset << 2))
			callee := table.PCToFunc(target - textBase)
			if callee == nil {
				panic("unresolved")
			}
			calls = append(calls, map[string]any{"caller": fn.Name, "pc": fmt.Sprintf("0x%x", pc), "callee": callee.Name, "target": fmt.Sprintf("0x%x", target)})
		}
	}
	literals := []map[string]any{}
	for _, span := range [][2]uint64{{0x66870a1, 8}, {0x69516ed, 106}, {0x6709e9d, 13}} {
		matched := false
		for _, section := range f.Sections {
			if span[0] < section.Addr || span[0]+span[1] > section.Addr+section.Size {
				continue
			}
			data, err := section.Data()
			if err != nil {
				panic(err)
			}
			literals = append(literals, map[string]any{"address": fmt.Sprintf("0x%x", span[0]), "bytes": span[1], "value": string(data[span[0]-section.Addr : span[0]-section.Addr+span[1]])})
			matched = true
			break
		}
		if !matched {
			panic("literal missing")
		}
	}
	read := func(address, size uint64) []byte {
		for _, section := range f.Sections {
			if address >= section.Addr && address+size <= section.Addr+section.Size {
				data, err := section.Data()
				if err != nil {
					panic(err)
				}
				return data[address-section.Addr : address-section.Addr+size]
			}
		}
		panic("data span missing")
	}
	relocations := map[uint64]uint64{}
	for i := 0; i+24 <= len(relocation); i += 24 {
		if binary.LittleEndian.Uint64(relocation[i+8:])&0xffffffff == 1027 {
			relocations[binary.LittleEndian.Uint64(relocation[i:])] = binary.LittleEndian.Uint64(relocation[i+16:])
		}
	}
	pointer := func(address uint64) uint64 {
		if value, ok := relocations[address]; ok {
			return value
		}
		return binary.LittleEndian.Uint64(read(address, 8))
	}
	// Exact reflect.Type data argument in init.func1 at84d6e64..84.
	const descriptor = uint64(0xcf8d628)
	if read(descriptor+23, 1)[0]&31 != 25 || pointer(descriptor) != 576 || pointer(descriptor+64) != 43 {
		panic("unexpected CliSetting descriptor")
	}
	structFields := []map[string]any{}
	base := pointer(descriptor + 56)
	for i := uint64(0); i < 43; i++ {
		entry := base + i*24
		data := read(pointer(entry), 300)
		pos := 1
		readString := func() string {
			size, n := binary.Uvarint(data[pos:])
			if n <= 0 {
				panic("name varint")
			}
			pos += n
			value := string(data[pos : pos+int(size)])
			pos += int(size)
			return value
		}
		name := readString()
		tag := ""
		if data[0]&2 != 0 {
			tag = readString()
		}
		if name == "StatusLine" || name == "Overrides" {
			structFields = append(structFields, map[string]any{"index": i, "name": name, "tag": tag, "offset": pointer(entry + 16), "field_type": fmt.Sprintf("0x%x", pointer(entry+8))})
		}
	}
	json.NewEncoder(os.Stdout).Encode(map[string]any{"native_executions": 0, "pin": fmt.Sprintf("%x", digest.Sum(nil)), "functions": found, "calls": calls, "literals": literals, "selected_CliSetting_fields": structFields})
}
