# Pi macOS Intel: static port map

Scope: source and verified artifact data only; zero native invocations and no
product changes. This is not native support or acceptance evidence.

## Verified inputs

- Pi0.80.6 entry and all165 root dist JS modules match existing product pins;
  `macos-pi-module-verification.json` retains the aggregate.
- Existing locked clipboard-darwin-x64 0.3.9 archive passes integrity; exact
  Mach-O Intel member SHA25657a7dad2e361cf1f5537c5e0f4b7d40d6ca793a8aa133d14f1330bd7c5670d70.
  `macos-pi-addon-verification.json` retains archive/member facts.
- Node22.19.0 Darwin Intel bytes verified in `verified-macos-artifacts.json`;
  binarySHA2568dfcb31593f4a20818bdf4484e025fe3a55602cf68a3028fad9bffc07acf5133.
  Existing Linux Node pin must remain for Linux.

## Concrete source boundaries

- `works/src/git_harness/harnesses/pi/native.py`: supported_platform admits
  Linux/aarch64 only; NODE_SHA256 is Linux-only. Parent/UID/birth/cwd/profile,
  entry/module/resource identity and post-validation resnapshot checks remain
  necessary on either OS. Mac argv/process.title representation is unproved.
- `works/src/git_harness/harnesses/pi/extension.ts`: independent early guard
  admits process.platform linux/process.arch arm64 only. Updating Python alone
  cannot start the extension on Mac. No SDK/event/session fencing change is
  indicated by this static inspection.
- `works/src/git_harness/harnesses/pi/protocol.py`: Darwin peer implementation
  already source-reviewed at6d430c44/fc2bc7a8; no duplicate implementation needed.
- `works/scripts/provision_native.py`: Mac all-client data provisioning already
  records x86_64 and Pi JS executable, but only Linux Pi branch validates and
  records optional_arm_addon. Mac addon is independently verified data above;
  no manifest field has yet been added or accepted for it.
- `works/tests/native/pi/capsule.py`: entry precondition requires Linux ARM Docker;
  manifest assertion requires architecture aarch64 and optional_arm_addon ELF183.
  Post-run checks read Linux strace, exact provider port, and trace destinations.
  A Mac case must use actual existing OS-confinement evidence instead of inventing
  a strace file, while retaining all actual native/provider/history assertions.
- Workspace accepts its root literally; Pi native parent requires resolved cwd.
  Resolve the private case root where needed, using the demonstrated /tmp versus
  /private/tmp issue from Antigravity; no global Workspace change is justified.
- `works/tests/native/pi/controller.py`: existing125s work budget, capsule150s,
  two sequential TUIs/three exact MAIN/zero AUX/3600s timer remain unchanged.
  No actual Mac execution has established terminal/exit/argv behavior.

Next implementation must retain existing Linux branches and all functional
assertions. No OS guards/pins/capsule/workflow changes were made by this map.

## Pinned source clarification: process.title

Source-only evidence, no Node/Pi execution or source copies in Git. URLs/byte
hashes are retained in `macos-pi-title-source-facts.json`.

Node22.19.0 [process setter](https://github.com/nodejs/node/blob/v22.19.0/src/node_process_object.cc)
calls uv_set_process_title. Its pinned [build selection](https://github.com/nodejs/node/blob/v22.19.0/deps/uv/uv.gyp)
includes generic Unix proctitle.c on Mac as well as Linux. That
[generic implementation](https://github.com/nodejs/node/blob/v22.19.0/deps/uv/src/unix/proctitle.c)
retains the original argv memory range, copies title there and clears its
remainder before the platform title hook. The separate
[Darwin hook](https://github.com/nodejs/node/blob/v22.19.0/deps/uv/src/unix/darwin-proctitle.c)
also updates application display information.

Pinned psutil7.2.2 [Mac cmdline parser](https://github.com/giampaolo/psutil/blob/release-7.2.2/psutil/arch/osx/proc.c)
reads procargs and decodes argc-counted NUL-delimited argument slots. This supports
the hypothesis that existing Pi verification, which filters empty argv entries
before checking the exact single pi title, can remain usable on Mac. It is not
an actual observation of hosted Pi/Node cmdline; do not weaken or replace argv
checks based on this source evidence. Actual native confirmation remains open.
