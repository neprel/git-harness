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

	references := []map[string]any{}
	targets := []uint64{0x7bad4b0, 0x7ba9cb0, 0xaca0ef0}
	for _, slot := range []uint64{0xd01a380, 0xd01a388, 0xd01a390, 0xd01a398, 0xd01a3a0} {
		for i := 0; i+24 <= len(relocation); i += 24 {
			if binary.LittleEndian.Uint64(relocation[i:]) == slot && binary.LittleEndian.Uint64(relocation[i+8:])&0xffffffff == 1027 {
				target := binary.LittleEndian.Uint64(relocation[i+16:])
				targets = append(targets, target)
				references = append(references, map[string]any{"interface_slot": fmt.Sprintf("0x%x", slot), "relocated_function": fmt.Sprintf("0x%x", target)})
			}
		}
	}
	for _, pc := range targets {
		fn := table.PCToFunc(pc - textBase)
		if fn == nil {
			panic("unresolved exact transport target")
		}
		file, line, _ := table.PCToLine(fn.Entry)
		references = append(references, map[string]any{"elf_function": fmt.Sprintf("0x%x", pc), "name": fn.Name, "file": file, "line": line})
	}
	windows := []map[string]any{}
	for _, span := range [][2]uint64{{0xaca0910, 32}, {0xaca0a44, 60}} {
		for _, section := range f.Sections {
			if span[0] >= section.Addr && span[0]+span[1] <= section.Addr+section.Size {
				body, _ := section.Data()
				selected := body[span[0]-section.Addr : span[0]-section.Addr+span[1]]
				windows = append(windows, map[string]any{"elf_start": fmt.Sprintf("0x%x", span[0]), "bytes": len(selected), "hex": fmt.Sprintf("%x", selected), "sha256": fmt.Sprintf("%x", sha256.Sum256(selected))})
			}
		}
	}
	output := map[string]any{"kind": "exact_agentapi_transport_metadata_source_only", "native_executions": 0, "text_base": fmt.Sprintf("0x%x", textBase), "credential_interface": "0xd01a368", "references": references, "windows": windows}
	encoded, err := json.MarshalIndent(output, "", "  ")
	if err != nil {
		panic(err)
	}
	fmt.Println(string(encoded))
}
