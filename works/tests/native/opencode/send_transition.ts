// Test fixture only: drive an actual native route transition, no Core authority.
import { Plugin } from "@opencode/plugin/tui"
import { existsSync, unlinkSync } from "node:fs"
export default Plugin.define({
  id: "git-harness-send-transition-fixture",
  setup(context) {
    const timer = setInterval(() => {
      if (!existsSync(process.env.TASK013_ROUTE_HOME!)) return
      unlinkSync(process.env.TASK013_ROUTE_HOME!)
      context.ui.router.navigate({ type: "home" })
    }, 20)
    return () => clearInterval(timer)
  },
})
