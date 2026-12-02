// Observation only: actual native startup/route metadata; no Core enrollment fields.
import { Plugin } from "@opencode/plugin/tui"
import { appendFileSync } from "node:fs"
export default Plugin.define({
  id: "git-harness-launch-cases-fixture",
  setup(context) {
    const label = process.env.TASK013_LAUNCH_CASE
    const record = (value: any) => appendFileSync(process.env.TASK013_EVIDENCE + "/cases.jsonl", JSON.stringify({ case: label, ...value }) + "\n")
    record({ pid: process.pid, directory: context.location?.directory })
    const original = console.error
    console.error = (...args) => {
      if (args.some(value => String(value).includes("git-harness"))) record({ error: args.map(String).join(" ") })
      original(...args)
    }
    let previous = ""
    const timer = setInterval(() => {
      const route = context.ui.router.current()
      const sid = route.type === "session" ? route.sessionID : undefined
      const info = sid ? context.data.session.get(sid) : undefined
      const value = { pid: process.pid, directory: context.location?.directory, route: { type: route.type, sessionID: sid }, info: info ? { id: info.id, parentID: info.parentID } : null }
      const encoded = JSON.stringify(value)
      if (previous !== encoded) { previous = encoded; record(value) }
    }, 20)
    return () => { clearInterval(timer); console.error = original }
  },
})
