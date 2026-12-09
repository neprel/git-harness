# Short correction recommendation — held for independent review

Correct existing ClaudeView.pump at each literal DSR6n boundary: feed ONLY the
bytes through that query to the existing Renderer, obtain the position for that
processed prefix, emit one reply, then feed the remaining bytes. Repeat in order
for multiple queries; do not feed the tail first or answer accumulated queries
from one final cursor. Keep original PTY ownership/input restrictions and status
handling. This is a fixture transport correction, not a product/native parser.

An ordered split is necessary but must not be declared sufficient until the
existing FIFO Renderer has consumed the prefix before cursor observation. Its
current feed only enqueues bytes. Independent review should settle the smallest
existing-renderer synchronization boundary; no arbitrary sleep, new emulator,
generic buffering framework or new native query/operation. This recommendation
does not invent an available Renderer acknowledgment API or prescribe an
unproven capture-stability workaround. No implementation has been made.

Reusing _core_launch_capture separates Core Python console diagnostics into an
existing file capture while retaining native fd2; it can prevent those log bytes
from sharing the fixture display. It does NOT correct query-position transport:
the demonstrated one-chunk test contains NO warning text and still replies10,21
instead of1,3. Thus log separation must not mask or substitute for the DSR fix.
Whether log separation is independently needed remains a separate review question.

Historical phase1 DSR presence/interleaving and hosted cause stay UNPROVED. No new
Native execution, source/index change or additional ordinary matrix is requested.
