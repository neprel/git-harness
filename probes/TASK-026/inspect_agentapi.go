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
	backend := []map[string]any{}
	for _, fn := range table.Funcs {
		if strings.Contains(fn.Name, "/cli/backend/backend.") && (strings.Contains(fn.Name, ".New") || strings.Contains(fn.Name, ".Close") || strings.Contains(fn.Name, ".Shutdown")) {
			file, line, _ := table.PCToLine(fn.Entry)
			backend = append(backend, map[string]any{"name": fn.Name, "elf_entry": fmt.Sprintf("0x%x", textBase+fn.Entry), "elf_end": fmt.Sprintf("0x%x", textBase+fn.End), "file": file, "line": line})
		}
		if strings.Contains(fn.Name, "/cmd/agentapi/") ||
			strings.Contains(fn.Name, "/agentapi.") &&
				(strings.Contains(fn.Name, "Client") || strings.Contains(fn.Name, "Metadata") || strings.Contains(fn.Name, "sendMessageHandler")) {
			file, line, _ := table.PCToLine(fn.Entry)
			found = append(found, map[string]any{"name": fn.Name, "entry": fmt.Sprintf("0x%x", fn.Entry), "end": fmt.Sprintf("0x%x", fn.End), "elf_entry": fmt.Sprintf("0x%x", textBase+fn.Entry), "elf_end": fmt.Sprintf("0x%x", textBase+fn.End), "file": file, "line": line})
		}
	}
	references := []map[string]any{}
	for _, pc := range []uint64{0x75ab1a0, 0x75b1260, 0x75b4c80, 0x75b5570, 0x75b58a0, 0x75b5c70, 0x75b66c0, 0x75b6a90, 0x75b89a0, 0x761bc90, 0x761bd30, 0x761c390, 0x761e4b0, 0x76213e0, 0x76214b0, 0x7624a00, 0x7626950, 0x7626960, 0x7626970, 0x7626980, 0x7626990, 0x76269c0, 0x76995c0, 0x76a0550, 0x7b8b680, 0x7cfdc30, 0x7e415c0, 0x7e42e30, 0x7e45530, 0x7e45a30, 0x7e48cd0, 0x7e4fb00, 0x8ab25a0, 0x94e31b0, 0x94e3e00, 0x94e3ef0, 0x94e3fe0, 0x94e40d0, 0x94e41c0, 0x94e42b0, 0x94e55e0, 0x9549ee0, 0x954a2c0, 0x954a930, 0x954d140, 0x9550820, 0x9573480, 0x9575840, 0x959d570, 0x9651aa0, 0x9bb7810, 0x9bb7f20, 0x9bc01b0, 0x9bc1440, 0x9bc1920, 0x9be1cd0, 0x9be1e50} {
		fn := table.PCToFunc(pc - textBase)
		if fn == nil {
			panic("unresolved exact call")
		}
		references = append(references, map[string]any{"elf_call_target": fmt.Sprintf("0x%x", pc), "function": fn.Name})
	}
	literals := []map[string]any{}
	for _, span := range [][2]uint64{{0x67c3ff3, 22}, {0x67c4009, 22}} {
		found := false
		for _, section := range f.Sections {
			if span[0] >= section.Addr && span[0]+span[1] <= section.Addr+section.Size {
				data, err := section.Data()
				if err != nil {
					panic(err)
				}
				value := data[span[0]-section.Addr : span[0]-section.Addr+span[1]]
				literals = append(literals, map[string]any{"elf_address": fmt.Sprintf("0x%x", span[0]), "length": span[1], "value": string(value)})
				found = true
				break
			}
		}
		if !found {
			panic("unresolved exact literal")
		}
	}
	json.NewEncoder(os.Stdout).Encode(map[string]any{"kind": "agentapi_metadata_source_only", "native_executions": 0, "text_base": fmt.Sprintf("0x%x", textBase), "functions": len(table.Funcs), "agentapi": found, "backend_metadata": backend, "call_targets": references, "environment_literals": literals})
}
