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
	targets := []uint64{0xa5e9b00, 0x76995c0, 0x76c6810, 0x7634d10}
	for _, pc := range targets {
		fn := table.PCToFunc(pc - textBase)
		if fn == nil {
			panic("unresolved exact transport target")
		}
		file, line, _ := table.PCToLine(fn.Entry)
		references = append(references, map[string]any{"elf_function": fmt.Sprintf("0x%x", pc), "name": fn.Name, "file": file, "line": line})
	}
	windows := []map[string]any{}
	for _, span := range [][2]uint64{{0xa5e9b1c, 36}, {0xa5e9b60, 20}, {0xacd9188, 12}, {0xa5de52c, 16}} {
		for _, section := range f.Sections {
			if span[0] >= section.Addr && span[0]+span[1] <= section.Addr+section.Size {
				body, _ := section.Data()
				selected := body[span[0]-section.Addr : span[0]-section.Addr+span[1]]
				windows = append(windows, map[string]any{"elf_start": fmt.Sprintf("0x%x", span[0]), "bytes": len(selected), "hex": fmt.Sprintf("%x", selected), "sha256": fmt.Sprintf("%x", sha256.Sum256(selected))})
			}
		}
	}
	literal := ""
	for _, section := range f.Sections {
		if 0x6826aaa >= section.Addr && 0x6826aaa+29 <= section.Addr+section.Size {
			body, _ := section.Data()
			literal = string(body[0x6826aaa-section.Addr : 0x6826aaa-section.Addr+29])
		}
	}
	if literal != "ANTIGRAVITY_SERVER_CSRF_TOKEN" {
		panic("unexpected native setting")
	}
	callers := []map[string]any{}
	for _, pc := range []uint64{0xacd9190, 0xa5de538} {
		fn := table.PCToFunc(pc - textBase)
		file, line, _ := table.PCToLine(pc - textBase)
		callers = append(callers, map[string]any{"callsite": fmt.Sprintf("0x%x", pc), "caller": fn.Name, "file": file, "line": line})
	}
	output := map[string]any{"kind": "native_server_csrf_configuration_source_only", "native_executions": 0, "text_base": fmt.Sprintf("0x%x", textBase), "environment_setting": literal, "references": references, "callsites": callers, "windows": windows}
	encoded, err := json.MarshalIndent(output, "", "  ")
	if err != nil {
		panic(err)
	}
	fmt.Println(string(encoded))
}
