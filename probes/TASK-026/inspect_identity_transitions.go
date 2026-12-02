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
		command := strings.Contains(name, "jetski/cli/commands/commands.")
		target := strings.Contains(name, "resume") || strings.Contains(name, "rewind") || strings.Contains(name, "compact") || strings.Contains(name, "compress") || strings.Contains(name, "summar") || strings.Contains(name, "restore") || strings.Contains(name, "chatcommand") || strings.Contains(name, "switch")
		if command && target || (strings.Contains(name, "jetski/cli/") && (strings.Contains(name, "compac") || strings.Contains(name, "compress"))) || textBase+fn.Entry == 0xa9ec6c0 || textBase+fn.Entry == 0xa8ecec0 || textBase+fn.Entry == 0xa8e2e90 {
			file, line, _ := table.PCToLine(fn.Entry)
			found = append(found, map[string]any{"name": fn.Name, "elf_entry": fmt.Sprintf("0x%x", textBase+fn.Entry), "elf_end": fmt.Sprintf("0x%x", textBase+fn.End), "file": file, "line": line})
		}
	}
	literals := []map[string]any{}
	for _, span := range [][2]uint64{{0x665d2ea, 6}, {0x665e99a, 6}, {0x66f0792, 12}, {0x686d772, 36}, {0x665e9a0, 6}, {0x66444ef, 4}, {0x666ff98, 7}, {0x6893486, 41}} {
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
	json.NewEncoder(os.Stdout).Encode(map[string]any{"native_executions": 0, "kind": "pinned_identity_transition_commands", "functions": found, "literals": literals})
}
