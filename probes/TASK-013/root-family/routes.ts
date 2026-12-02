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
    let busy = false
    const timer = setInterval(async () => {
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
    return () => clearInterval(timer)
  },
})
