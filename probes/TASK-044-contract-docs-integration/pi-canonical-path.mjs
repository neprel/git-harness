import { realpathSync, lstatSync, mkdtempSync, mkdirSync, writeFileSync, symlinkSync, rmSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import assert from "node:assert/strict";
function canonicalPath(value) {
  let path = resolve(value)
  const missing = []
  for (;;) {
    try { return join(realpathSync(path), ...missing) }
    catch (error) {
      if (!(error instanceof Error) || !("code" in error) || error.code !== "ENOENT") throw error
      // Only absent native SDK path components may be deferred. A dangling
      // symlink or an existing inaccessible/non-directory entry must refuse.
      try { lstatSync(path) }
      catch (absent) {
        if (!(absent instanceof Error) || !("code" in absent) || absent.code !== "ENOENT") throw absent
        const parent = dirname(path)
        if (parent === path) throw error
        missing.unshift(path.slice(parent.length).replace(/^\//, ""))
        path = parent
        continue
      }
      throw error
    }
  }
}
const canonicalFile = (value) => join(canonicalPath(dirname(value)), resolve(value).split("/").at(-1))

const root=realpathSync(mkdtempSync('/tmp/task044-pi-path-'));
try {
 const future=join(root,'sessions','project','session.jsonl');
 assert.equal(canonicalFile(future),future);
 assert.equal(canonicalPath(dirname(future)),dirname(future));
 assert.throws(()=>lstatSync(join(root,'sessions')), {code:'ENOENT'});
 mkdirSync(dirname(future),{recursive:true});
 assert.equal(canonicalFile(future),future);
 writeFileSync(future,'native'); assert.equal(canonicalFile(future),future);
 symlinkSync(join(root,'absent'),join(root,'dangling'));
 assert.throws(()=>canonicalFile(join(root,'dangling','session.jsonl')), {code:'ENOENT'});
 writeFileSync(join(root,'regular'),'x');
 assert.throws(()=>canonicalFile(join(root,'regular','child','session.jsonl')), {code:'ENOTDIR'});
 const other=join(root,'other');mkdirSync(other);
 rmSync(dirname(future),{recursive:true});symlinkSync(other,dirname(future));
 assert.notEqual(canonicalFile(future),future); // captured snapshot detects redirected parent
 console.log(JSON.stringify({future_missing_root:true,no_created_directories:true,created_root_stable:true,dangling_symlink_refused:true,non_directory_refused:true,redirect_changes_captured_path:true,native_clients:0}));
} finally {rmSync(root,{recursive:true,force:true});}
