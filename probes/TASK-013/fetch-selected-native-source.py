"""Retrieve selected exact release files; verify Git blob hashes."""
import hashlib,json,urllib.request,concurrent.futures
from pathlib import Path
root=Path.cwd().parent;out=root/'probes/TASK-013';tree=json.loads((out/'native-source-tree.json').read_text());commit='0fd7e2829449b052abf0078666669302923d77af';entries={x['path']:x for x in tree['tree'] if x['type']=='blob'}
wanted=['LICENSE','packages/plugin/package.json','packages/plugin/src/tui/context.ts','packages/plugin/src/tui/index.ts','packages/plugin/src/tui/plugin.ts','packages/tui/src/plugin/api.tsx','packages/tui/src/plugin/context.tsx','packages/tui/src/plugin/discovery.ts','packages/tui/src/plugin/runtime-plugin-support.bun.ts','packages/tui/src/plugin/source.ts','packages/tui/src/config/index.tsx','packages/tui/src/context/route.tsx','packages/tui/src/util/config-directories.ts','packages/tui/test/plugin-discovery.test.ts','packages/cli/src/commands/handlers/session/export.ts','packages/cli/src/commands/handlers/session/import.ts','packages/cli/src/server-process.ts','packages/cli/src/services/server-connection.ts','packages/cli/src/config/schema.ts']
wanted += ['packages/cli/src/env.ts','packages/cli/src/services/standalone.ts','packages/client/src/effect/service.ts','packages/client/src/promise/service.ts','packages/client/src/service.ts','packages/tui/src/mini/runtime.lifecycle.ts','packages/tui/test/app-lifecycle.test.tsx']
wanted += ['packages/core/src/models-dev.ts','packages/core/src/plugin/models-dev.ts','packages/core/src/plugin/warming.ts','packages/core/src/config/plugin/provider.ts','packages/core/src/config/discovery.ts']
wanted += ['packages/cli/src/commands/handlers/serve.ts','packages/cli/src/node/index.ts','packages/server/src/options.ts','packages/server/src/server-info.ts','packages/server/src/handlers/session.ts','packages/server/src/handlers/config.ts']
wanted += ['packages/server/src/handlers/server.ts','packages/plugin/src/source.bun.ts','packages/tui/src/app.tsx']
wanted += ['packages/plugin/src/source.ts','packages/plugin/src/source.package.ts','packages/plugin/src/host.ts','packages/tui/src/context/runtime.tsx','packages/tui/src/context/exit.tsx']
wanted += ['packages/schema/src/config.ts','packages/schema/src/config/model.ts','packages/core/src/config/normalize.ts','packages/tui/src/config/keybind.ts']
wanted += ['packages/cli/src/services/update-preflight.tsx','packages/cli/src/services/updater.ts','packages/tui/src/plugin/structure.ts']
wanted += ['packages/protocol/src/groups/session.ts','packages/protocol/src/groups/server.ts']
wanted += ['packages/schema/src/prompt-input.ts','packages/schema/src/session-inbox.ts']
wanted += ['packages/schema/src/identifier.ts','packages/schema/src/session-message.ts']
wanted += ['packages/tui/src/context/keymap.tsx']
wanted += ['packages/tui/test/fixture/plugin/setup-keymap/tui.tsx','packages/tui/test/plugin-keymap.test.tsx','packages/tui/src/context/interactivity.tsx']
wanted += [p for p in entries if ('transfer' in p and p.startswith('packages/'))]
source=out/'native-source';source.mkdir(exist_ok=True)
def fetch(path):
 url=f'https://raw.githubusercontent.com/anomalyco/opencode/{commit}/{path}'
 destination=source/path
 if destination.exists():raw=destination.read_bytes()
 else:
  with urllib.request.urlopen(url,timeout=20) as response:raw=response.read(2*1024**2+1)
 assert len(raw)<=2*1024**2
 assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==entries[path]['sha'],path
 destination=source/path;destination.parent.mkdir(parents=True,exist_ok=True);destination.write_bytes(raw)
 return {'path':path,'url':url,'git_blob':entries[path]['sha'],'sha256':hashlib.sha256(raw).hexdigest()}
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:records=list(pool.map(fetch,sorted(set(wanted))))
(out/'selected-native-source-manifest.json').write_text(json.dumps({'commit':commit,'files':records},indent=2)+'\n');print(len(records),'source files verified')
