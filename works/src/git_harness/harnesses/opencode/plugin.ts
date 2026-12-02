// git-harness:managed-opencode:v1
import { Plugin } from "@opencode/plugin/tui"
import { realpathSync } from "node:fs"
import { createRoot, createEffect } from "solid-js"
import { registration } from "./registration.ts"

const helper: string[] = __GIT_HARNESS_HELPER__
const prepare: string[] = __GIT_HARNESS_PREPARE__

export default Plugin.define({
  id: "git-harness",
  setup(context) {
    if (
      !(process.platform === "linux" || (process.platform === "darwin" && process.arch === "x64")) ||
      context.app.version !== "2.0.23"
    )
      throw Error("git-harness requires the Linux or macOS Intel OpenCode 2.0.23 integration")
    const environment = { ...process.env }
    let disposed = false
    let started = false
    let preparing: ReturnType<typeof Bun.spawn> | undefined
    let pending: Promise<void> | undefined
    let bridge: ReturnType<typeof registration> | undefined
    let cleanup: (() => Promise<any>) | undefined
    let closing: Promise<void> | undefined

    async function attach(location: { directory: string }) {
      const launch = realpathSync(location.directory)
      const child = Bun.spawn(prepare, { cwd: launch, stdin: "ignore", stdout: "pipe", stderr: "pipe", env: environment })
      preparing = child
      const timer = setTimeout(() => child.kill(), 5000)
      let target: string
      try {
        const [output, error, code] = await Promise.all([
          new Response(child.stdout).text(), new Response(child.stderr).text(), child.exited,
        ])
        if (code !== 0 || output.length > 65536 || error.length > 65536)
          throw Error("git-harness installed helper or target resolution failed")
        const resolved = JSON.parse(output)
        if (typeof resolved.target !== "string" || resolved.launch_directory !== launch)
          throw Error("git-harness target differs from the native launch context")
        target = resolved.target
      } finally {
        clearTimeout(timer)
        child.kill()
        await child.exited
        preparing = undefined
      }
      if (disposed) return
      bridge = registration(context, { target, launchDirectory: launch, helper, environment,
        observe(event, value) {
          if (event === "init") cleanup = value.cleanup
          if (event === "refused") console.error("git-harness registration refused: " + value.reason)
        },
      })
    }

    const stopRoot = createRoot((dispose) => {
      createEffect(() => {
        const location = context.location
        if (!location || started || disposed) return
        started = true
        pending = attach(location).catch((error) => {
          console.error("git-harness registration refused: " + String(error))
        })
      })
      return dispose
    })
    return () => closing ??= (async () => {
      disposed = true
      stopRoot()
      preparing?.kill()
      await pending
      const captured = cleanup
      try { if (captured) await captured() } finally { bridge?.dispose() }
    })()
  },
})
