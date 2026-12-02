"""Prepare a recorder-only exact expected-witness endpoint; no product authority."""
from pathlib import Path
root=Path(__file__).parent
s=(root/'recorder-phases3-tui.ts').read_text()
s=s.replace('    const pending: Array<() => void> = []','''    const known = new Map<string, string>()
    let disposed = false
    // A request can only ask about its exact captured witness. Never enumerate
    // or return a current token. Unavailability is unknown, never proof of death.
    const proof = Bun.serve({ hostname: "127.0.0.1", port: 0,
      async fetch(request) {
        if (request.method !== "POST" || new URL(request.url).pathname !== "/proof")
          return new Response("", { status: 404 })
        let expected: { view?: string; token?: string; sessionID?: string }
        try { expected = await request.json() } catch { return Response.json({ state: "unknown" }) }
        if (!expected || expected.view !== nonce || typeof expected.token !== "string" ||
          typeof expected.sessionID !== "string" || !known.has(expected.token) ||
          known.get(expected.token) !== expected.sessionID)
          return Response.json({ state: "unknown" })
        const route = context.ui.router.current()
        const matches = !disposed && current?.token === expected.token &&
          current?.sessionID === expected.sessionID && route.type === "session" &&
          route.sessionID === expected.sessionID
        return Response.json({ state: matches ? "current" : "revoked" })
      },
    })
    record("proof-endpoint", { url: proof.url.toString(), view: nonce })
    const pending: Array<() => void> = []''')
s=s.replace('pending.push(() => record("delayed-old-end", { expected: captured, current }))','''pending.push(async () => {
        const expected = Object.freeze({ view: nonce, ...captured })
        const response = await fetch(new URL("/proof", proof.url), {
          method: "POST", body: JSON.stringify(expected),
        })
        const result = await response.json()
        // The recorded candidate label is only a test label, not a registration.
        const attemptedLabel = current?.token
        record("delayed-old-end", { expected: captured, current,
          proof: result, attemptedLabel, permitted: result.state === "current" })
      })''')
s=s.replace('          record("activation-start", { activation: current })','''          known.set(current.token, current.sessionID)
          record("activation-start", { activation: current })''')
s=s.replace('      current = undefined\n      if (returnTimer)', '      disposed = true\n      current = undefined\n      proof.stop(true)\n      if (returnTimer)')
assert 'known.set' in s and 'proof.stop' in s
(root/'recorder-readonly-proof-tui.ts').write_text(s)
