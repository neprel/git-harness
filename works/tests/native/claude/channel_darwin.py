"""Read-only exit evidence for the one captured original Channels timer on Darwin."""

import os
import select
import sys

import psutil

from tests.native.claude.failure_projection import observe

# Public Darwin sys/event.h: request the wait status as well as NOTE_EXIT.
# Python exposes NOTE_EXIT but does not expose NOTE_EXITSTATUS.
NOTE_EXITSTATUS = 0x04000000


def alive(pid, birth):
    process = psutil.Process(pid)
    return process.create_time() == birth and process.status() != psutil.STATUS_ZOMBIE


class OriginalTimerExit:
    """One already selected PID/birth; no discovery, signalling or cleanup."""

    def __init__(self, record):
        if sys.platform != "darwin":
            raise RuntimeError("Darwin timer exit observation required")
        self.pid, self.birth = record["pid"], record["created_at"]
        assert alive(self.pid, self.birth), "original timer must still be alive"
        self.queue = select.kqueue()
        try:
            self.queue.control(
                [
                    select.kevent(
                        self.pid,
                        filter=select.KQ_FILTER_PROC,
                        flags=select.KQ_EV_ADD | select.KQ_EV_ENABLE | select.KQ_EV_ONESHOT,
                        fflags=select.KQ_NOTE_EXIT | NOTE_EXITSTATUS,
                    )
                ],
                0,
                0,
            )
            assert alive(self.pid, self.birth), "original timer changed during subscription"
        except BaseException:
            self.queue.close()
            raise

    def observed(self, state=None, *, controlled_end=False):
        # Await the original worker after normal Native exit, before fixture
        # cleanup. Only its positive exit event is evidence; the CI job watchdog
        # handles a genuinely missing event without an extra fixture deadline.
        events = self.queue.control(None, 1, None)
        assert len(events) == 1, "original timer exit was not positively observed"
        event = events[0]
        assert event.ident == self.pid and event.filter == select.KQ_FILTER_PROC
        assert not event.flags & select.KQ_EV_ERROR
        assert event.fflags & select.KQ_NOTE_EXIT and event.fflags & NOTE_EXITSTATUS
        status = os.waitstatus_to_exitcode(event.data)
        if state is not None:
            observe(state, original_timer_exit_status=status)
        # Owner-approved controlled End only; full functional proof follows in
        # history() and functional_lifecycle(). Other callers retain zero-only.
        assert status == 0 or controlled_end and status == 6, (
            "original timer did not exit normally with zero status "
            "or approved controlled End conflict"
        )
        return {
            "pid": self.pid,
            "created_at": self.birth,
            "exit": status,
            "method": "known-PID Darwin NOTE_EXITSTATUS",
            "before_fixture_cleanup": True,
        }

    def close(self):
        self.queue.close()


def functional_lifecycle(state):
    """Qualified functional facts; no inferred signal sender or syscall ordering."""
    from tests.native.claude.channel_controller import validate_checkpoint, validate_end

    assert state["result"] == "observation-complete" and state["native_exit"] == 0
    assert state["forced_fixture_cleanup"] is False and state["forced_worker_cleanup"] is False
    observed, original = state["original_timer_exit"], state["timer"]
    assert observed["pid"] == original["pid"]
    assert observed["created_at"] == original["created_at"]
    assert type(observed["exit"]) is int and observed["exit"] in (0, 6)
    assert observed["before_fixture_cleanup"] is True
    assert observed["method"] == "known-PID Darwin NOTE_EXITSTATUS"
    assert state["timer_after_end"]["records"] == []
    validate_end(state, state["history"]["after_automatic_end"])
    assert state["history"]["post_exit_sync_exit"] == 0
    validate_checkpoint(state, state["history"]["after_explicit_sync"])
    assert state["history"]["post_exit_noop_sync_exit"] == 0
    for key in ("events", "source"):
        assert (
            state["history"]["after_manual_noop"][key]
            == (state["history"]["after_explicit_sync"][key])
        )
    assert state["history"]["native_original_prefix_preserved"]
    assert state["history"]["automatic_cursors_match_native_prefix"]
    assert state["history"]["checkpoint_cursors_match_native_prefix"]
    assert state["history"]["native_unchanged_by_manual_sync"]
    return {
        "mode": "darwin_functional_automatic_end",
        "original_worker_exit_status": observed["exit"],
        "original_worker_exit_zero": observed["exit"] == 0,
        "automatic_end_before_manual_sync": True,
        "normal_native_exit_before_fixture_cleanup": True,
        "signal_sender": "not observed",
        "kernel_exit_order": "not inferred",
        "stdin_eof": "not inferred",
    }
