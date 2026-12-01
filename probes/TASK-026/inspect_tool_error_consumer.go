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
	for _, fn := range table.Funcs {
		if fn.Name == "google3/third_party/jetski/cortex/chatconverters/chatconverters.defaultStatusOutputString" || fn.Name == "google3/third_party/jetski/cortex/chatconverters/chatconverters.(*GenericStringConverter).ToOutputString" || fn.Name == "google3/third_party/jetski/cortex_pb/cortex_go_proto.(*CortexErrorDetails).GetShortError" || fn.Name == "google3/third_party/jetski/model_api/codecs/genaisdk/genaisdk.functionResponseFromString" {
			file, line, _ := table.PCToLine(fn.Entry)
			found = append(found, map[string]any{"name": fn.Name, "elf_entry": fmt.Sprintf("0x%x", textBase+fn.Entry), "elf_end": fmt.Sprintf("0x%x", textBase+fn.End), "file": file, "line": line})
		}
	}

	read := func(address, size uint64) []byte {
		for _, section := range f.Sections {
			if address < section.Addr || address+size > section.Addr+section.Size {
				continue
			}
			data, err := section.Data()
			if err != nil {
				panic(err)
			}
			return data[address-section.Addr : address-section.Addr+size]
		}
		panic("selected ELF address missing")
	}
	for _, fn := range found {
		var entry, end uint64
		fmt.Sscanf(fn["elf_entry"].(string), "0x%x", &entry)
		fmt.Sscanf(fn["elf_end"].(string), "0x%x", &end)
		fn["code_sha256"] = fmt.Sprintf("%x", sha256.Sum256(read(entry, end-entry)))
	}
	instructions := []map[string]any{}
	for _, item := range []struct {
		address uint64
		word    uint32
		meaning string
	}{
		{0x8bd1be0, 0x97fffdf0, "Generic ToOutputString first calls defaultStatusOutputString"},
		{0x8bd1be4, 0xb5000041, "nonempty status output returns before Generic.result"},
		{0x8bd1598, 0x71001c9f, "default status branch compares status7"},
		{0x8bd15a4, 0xf9400c02, "status7 loads Step.error pointer at offset0x18"},
		{0x8bd15b4, 0xa9440440, "status7 loads error string at offset0x40"},
		{0x7c89a04, 0xa9440400, "GetShortError loads same offset0x40"},
		{0x9f6a724, 0x39422005, "Gemini response key selects tool-result error flag"},
	} {
		data := read(item.address, 4)
		if binary.LittleEndian.Uint32(data) != item.word {
			panic("unexpected instruction")
		}
		instructions = append(instructions, map[string]any{"address": fmt.Sprintf("0x%x", item.address), "word": fmt.Sprintf("0x%08x", item.word), "meaning": item.meaning})
	}
	literals := []map[string]any{}
	for _, span := range [][2]uint64{{0x6885e92, 39}, {0x664f655, 5}} {
		literals = append(literals, map[string]any{"address": fmt.Sprintf("0x%x", span[0]), "bytes": span[1], "value": string(read(span[0], span[1]))})
	}
	if len(found) != 4 {
		panic("selected function identities missing")
	}
	json.NewEncoder(os.Stdout).Encode(map[string]any{"native_executions": 0, "artifact_sha256": "30fad8ef4f3c725f52933c111aaea17c601b9a775873369a6c08ed472cd36b64", "functions": found, "instructions": instructions, "literals": literals})
}
