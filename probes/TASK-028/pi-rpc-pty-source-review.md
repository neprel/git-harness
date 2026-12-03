# TASK-028 source consultation: PTY output and actual extension RPC

reviewer/1 independently reran submitted check_pi_rpc_pty_backpressure.py and
pi_rpc_pty_actor.mjs copied byte-for-byte into immutable3f9fda28 review archive,
from works/. Ordinary Node26.12.1/DarwinARM/psutil7.2.2 only, synthetic SDK host,
actual source-extracted snapshot/listen/respond/close and actual Core protocol.
No Pi/SDK/client import or coding-client execution. Product source unchanged.

Four controls each one probe: normal=current; undrained synthetic16MiB TTY
stdout=TimeoutError in actual protocol.py137 recv; concurrent drain of same
synthetic16MiB=current; wrongowner=unknown. Every child normalexit0 and actual
close removes its owned socket directory. This reproduces a local mechanism and
supports the manager-selected minimal controller pump change. It does not prove
the hosted Pi emitted this output volume, blocked in stdout, lacked a response,
or experienced this precise physical cause. It also does not explain historical
busyUNKNOWN or claim SDK compatibility. Synthetic flood is an adversarial local
fixture input, not a new product requirement or acceptance performance threshold.

Independently fetched pinned pi-tui0.80.6 npm tar as DATA, verified archiveSHA256/
lockSHA512/source terminal.jsSHA256 and all20 listed process.stdout.write sites.
Verified pinned Node22.19 process.md SHA256 and official source explanation:
[Node process I/O](https://raw.githubusercontent.com/nodejs/node/v22.19.0/doc/api/process.md#L3882)
documents POSIX TTY synchronous output and event-loop blocking while it completes.
No upstream source copied into Git; original peer evidence unchanged. These source
facts support plausibility across pinned versions, not direct actual Pi cause.

Existing controller performs blocking CoreCLI/probe callbacks on same thread as
View.pump. Manager authorized TESTONLY callback-once temporary Python worker,
main-thread existing pump for ALL live owned PTYs, joining before returning same
result/exception and before cleanup. No product change/newinput/processquery/
retry/budget/logger/framework permitted. Exact implementation, actualPTY/control
path, wrongowner/multiview/error/deadline/join controls still require independent
review; source consultation is not implementation acceptance or run permission.
No local Native/newrun/retry/dispatch. PriorFAILs/Agy902OC11878/TASK028WORK/
TASK016held and owner LICENSE/AGENTS/peer changes retained. AdjacentJSON scalars.
