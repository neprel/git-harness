// Native test wrapper only: real product registration implementation imported below.
import { Plugin } from "@opencode/plugin/tui"
import { appendFileSync, readFileSync, mkdirSync, existsSync } from "node:fs"
import { registration } from "./registration.ts"

export default Plugin.define({
  id: "git-harness.task013-core-bridge",
  async setup(context) {
    const cwd = process.cwd()
    mkdirSync(cwd + "/.harness", { recursive: true })
    const record = (event: string, value: any = {}) => appendFileSync("/evidence/bridge.jsonl",
      JSON.stringify({ event, pid: process.pid, version: context.app.version, ...value }) + "\n")
    record("setup", { location: context.location })
    let first: any
    let second: any
    let oldCleanup: (() => Promise<any>) | undefined
    let phase = "first"
    let bridge: ReturnType<typeof registration>
    bridge = registration(context, {
      target: cwd + "/.harness/agent.json", launchDirectory: cwd,
      helper: ["/workspace/works/.venv/bin/python", "-m", "git_harness.harnesses.opencode.registration"],
      observe(event, value) {
        record(event, value)
        if (event !== "init") return
        if (phase === "first") {
          phase = "repeat"
          first = value.receipt
          queueMicrotask(async () => {
            try {
              const repeated = await bridge.repeat()
              if (JSON.stringify(repeated) !== JSON.stringify(first)) throw Error("repeat changed receipt")
              record("repeat-ok", { receipt: repeated, deeplyFrozen: Object.isFrozen(repeated?.enrollment.owner.key) })
              oldCleanup = bridge.captureCleanup()
              phase = "second"
              context.ui.router.navigate({ type: "session", sessionID: process.env.TASK013_SECOND! })
            } catch (error) { record("scenario-error", { reason: String(error) }) }
          })
        } else if (phase === "second") {
          phase = "waiting"
          second = value.receipt
          record("ready-B", { old: first.enrollment, current: second.enrollment })
        }
      },
    })
    const interval = setInterval(async () => {
      if (phase === "waiting" && existsSync("/tmp/task013-old-cleanup")) {
        phase = "cleanup"
        try {
          let refused = false
          try { await oldCleanup!() } catch { refused = true }
          const descriptor = JSON.parse(readFileSync(cwd + "/.harness/agent.json", "utf8"))
          if (!refused || descriptor.agent_id !== second.descriptor.agent_id) throw Error("stale cleanup changed B")
          record("done", { delayedOldRefused: refused, descriptor })
          phase = "done"
        } catch (error) { record("scenario-error", { reason: String(error) }) }
      }
      if (phase === "done" && existsSync("/tmp/task013-close-witness")) {
        phase = "closed"
        bridge.dispose()
        record("witness-closed")
      }
    }, 25)
    return () => { clearInterval(interval); bridge.dispose(); record("disposed") }
  },
})
