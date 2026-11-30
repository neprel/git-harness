# Startup path comparison before another import experiment

Actual indexed6d1b38ed, native reference3106a687 and corrected import6bf06527.
No Native execution for this comparison; no additional metadata variants.

| Case | Profile before requested resume | Native actions / diagnostics | Result |
|---|---|---|---|
| Indexed import | Fresh HOME; constructor files published before first start | theme/Terms/trust; startup model override fails then resolves; redraw empty conversation | Current-IDempty/API0 |
| Corrected-metadata import | Same first-use profile pattern | theme/Terms/trust; model resolution then empty redraw | Current-IDempty/API0 |
| Native reference first process | Fresh HOME | normal consent then explicit synthetic test turn; two completed rows/summary | Native-created conversation |
| Native reference second process | Same profile already initialized by first process | no consent actions; explicit `Resuming conversation`, found(active=false), stream and redraw3items | Exact actual ID144/Core/idle succeed |

These cases differ in more than one variable: initialization, native-created
versus constructed history, opaque auxiliary state, and current workspace
selection cache. The retained filtered startup log subset is incomplete. It
does not establish flag reset or metadata cause. Do not rewrite outcomes or
infer a missing log statement's count.

The minimal discriminator follows manager f89e7602: initialize a fresh private
Native profile normally with NO model/user conversation, stop that owner,
selectively add the unchanged constructor to the now-existing inactive index/
cache, then launch ordinary exact-ID resume. This holds constructor metadata
constant and removes first-use consent from the receiving process. Preserving
the existing Native empty index/extra search tables/cache entries is an approved
product requirement, not a new format variation. Product publication adapts MIT
BEGIN IMMEDIATE + fresh exclusive file + preserved cache-map update/rollback.
Original source/plan review and new finite scope precede Native.
