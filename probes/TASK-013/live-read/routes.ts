// Native fixture only: hydrate real SDK metadata and select actual UI routes.
import { Plugin } from "@opencode/plugin/tui"
import { appendFileSync, existsSync, readFileSync, unlinkSync } from "node:fs"
export default Plugin.define({
  id: "git-harness-family-fixture",
  async setup(context) {
    const ids = JSON.parse(process.env.TASK013_FAMILY_IDS!)
    for (const sid of ids.initial) await context.data.session.sync(sid)
    const record = (value: any) => appendFileSync("/evidence/routes.jsonl", JSON.stringify(value) + "\n")
    record({ phase: "initial", sessions: ids.initial.map((sid: string) => context.data.session.get(sid)) })
    const original = console.error
    console.error = (...args) => {
      if (args.some(value => String(value).includes("git-harness"))) record({ refusal: args.map(String).join(" ") })
      original(...args)
    }
    let previous = ""
    let busy = false
    const timer = setInterval(async () => {
      const view = context.ui.router.current()
      const info = view.type === "session" ? context.data.session.get(view.sessionID) : undefined
      const state = { sampled: { type: view.type, sessionID: view.type === "session" ? view.sessionID : undefined }, info: info ? { id: info.id, parentID: info.parentID } : null }
      const encoded = JSON.stringify(state)
      if (previous !== encoded) { previous = encoded; record(state) }
      if (busy || !existsSync("/tmp/task013-family-route")) return
      busy = true
      try {
        const command = JSON.parse(readFileSync("/tmp/task013-family-route", "utf8"))
        unlinkSync("/tmp/task013-family-route")
        for (const sid of command.hydrate) await context.data.session.sync(sid)
        context.ui.router.navigate({ type: "session", sessionID: command.sid })
        record({ phase: command.phase, viewed: context.ui.router.current(), sessions: command.hydrate.map((sid: string) => context.data.session.get(sid)) })
      } catch (error) { record({ error: String(error) }) }
      finally { busy = false }
    }, 20)
    return () => { clearInterval(timer); console.error = original }
  },
})
