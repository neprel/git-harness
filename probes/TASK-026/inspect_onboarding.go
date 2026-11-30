// Read-only inspection of pinned ELF runtime metadata; never executes the client.
package main

import (
	"debug/elf"
	"debug/gosym"
	"encoding/json"
	"fmt"
	"os"
	"strings"
)

func main() {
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
	found := []map[string]any{}
	for _, fn := range table.Funcs {
		if strings.Contains(fn.Name, "/onboarding/onboarding.") && (strings.HasSuffix(fn.Name, ".updateSecurityNotice") ||
			strings.HasSuffix(fn.Name, ".partsSecurityNotice") ||
			strings.HasSuffix(fn.Name, ".footerSecurityNotice") ||
			strings.HasSuffix(fn.Name, ".navHints")) {
			file, line, _ := table.PCToLine(fn.Entry)
			found = append(found, map[string]any{"name": fn.Name, "entry": fmt.Sprintf("0x%x", fn.Entry), "end": fmt.Sprintf("0x%x", fn.End), "file": file, "line": line})
		}
	}
	json.NewEncoder(os.Stdout).Encode(map[string]any{"kind": "static_elf_metadata", "native_executions": 0, "functions": len(table.Funcs), "onboarding": found})
}
