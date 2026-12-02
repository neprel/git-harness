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
	for _, fn := range table.Funcs {
		name := strings.ToLower(fn.Name)
		if strings.Contains(name, "jetski/cli/") && strings.Contains(name, "rewind") {
			file, line, _ := table.PCToLine(fn.Entry)
			found = append(found, map[string]any{"name": fn.Name, "elf_entry": fmt.Sprintf("0x%x", textBase+fn.Entry), "elf_end": fmt.Sprintf("0x%x", textBase+fn.End), "file": file, "line": line})
		}
	}
	literals := []map[string]any{}
	for _, span := range [][2]uint64{{0x683f330, 31}, {0x68bf464, 48}, {0x678beec, 19}} {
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

	readSpan := func(address, size uint64) []byte {
		for _, section := range f.Sections {
			if address >= section.Addr && address+size <= section.Addr+section.Size {
				raw, err := section.Data()
				if err != nil {
					panic(err)
				}
				return append([]byte(nil), raw[address-section.Addr:address-section.Addr+size]...)
			}
		}
		panic("span missing")
	}
	item := readSpan(0xb5d91c0, 80)
	for i := 0; i+24 <= len(relocation); i += 24 {
		dest := binary.LittleEndian.Uint64(relocation[i:])
		kind := binary.LittleEndian.Uint64(relocation[i+8:]) & 0xffffffff
		if dest >= 0xb5d91c0 && dest+8 <= 0xb5d9210 && kind == 1027 {
			binary.LittleEndian.PutUint64(item[dest-0xb5d91c0:], binary.LittleEndian.Uint64(relocation[i+16:]))
		}
	}
	words := []string{}
	for i := 0; i < 80; i += 8 {
		words = append(words, fmt.Sprintf("0x%x", binary.LittleEndian.Uint64(item[i:])))
	}
	texts := []map[string]any{}
	for i := 0; i+16 <= 80; i += 8 {
		address := binary.LittleEndian.Uint64(item[i:])
		size := binary.LittleEndian.Uint64(item[i+8:])
		if address >= 0x6600000 && address < 0x7500000 && size > 0 && size <= 128 {
			texts = append(texts, map[string]any{"word_offset": i, "address": fmt.Sprintf("0x%x", address), "bytes": size, "value": string(readSpan(address, size))})
		}
	}
	json.NewEncoder(os.Stdout).Encode(map[string]any{"native_executions": 0, "kind": "pinned_rewind_ui_source", "functions": found, "literals": literals, "initial_last_item_words": words, "initial_last_item_texts": texts})
}
