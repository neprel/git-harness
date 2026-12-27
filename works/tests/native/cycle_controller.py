"""One installed-Core native cycle; launched only inside the audited container."""

import hashlib
import json
import os
import platform
import re
import shutil
import signal
import stat
import subprocess
import sys
import time
import unicodedata
from collections import Counter
from contextlib import suppress
from pathlib import Path

import psutil

import git_harness
from git_harness.defaults import DEFAULTS, Environment
from git_harness.errors import GitHarnessError
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.antigravity import read_context as agy_context
from git_harness.harnesses.base import Activity, ProbeRequest, ProbeResult, ReadHistoryRequest
from git_harness.harnesses.claude import metadata as claude_metadata
from git_harness.harnesses.claude import read_context as claude_context
from git_harness.harnesses.claude.supervisor import OwnedUnknown
from git_harness.harnesses.codex import read_context as codex_context
from git_harness.harnesses.opencode import profile as opencode_profile
from git_harness.harnesses.opencode import read_context as opencode_context
from git_harness.harnesses.pi import read_context as pi_context
from git_harness.history import (
    EventKind,
    HistoryStore,
    SourceIdentity,
    _payload_digest,
    chronological_union,
    event_record,
)
from git_harness.history_origins import import_metadata
from git_harness.processes import ProcessIdentity
from git_harness.session import (
    Target,
    _bytes,
    atomic_json,
    current_session,
    process_alive,
    process_descends,
    read_registration,
)
from git_harness.validation import duration
from scripts.run_native import write_incomplete_report
from tests.native.antigravity.oracle import consent as gemini_consent
from tests.native.antigravity.oracle import input_equals
from tests.native.antigravity.protocol import SELECTOR as GEMINI_SELECTOR
from tests.native.claude.channel_controller import View as ClaudeView
from tests.native.claude.controller import DIAGNOSTIC_LIMIT, _with_pty_pump, owned_startup_failed
from tests.native.cycle_observation import empty_input_facts
from tests.native.cycle_profiles import prepare, seed_source
from tests.native.cycle_protocol import ORDER, REPLIES, USERS
from tests.native.cycle_provider import provider


def export_diagnostics(case, out, *, cleanup_complete=True):
    """Retain only the controlled target's Python log; never change cycle outcome."""
    value = {"status": "unavailable"}
    try:
        if case is not None:
            path = case.target.path.parent / "diagnostics.log"
            flags = os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW
            with os.fdopen(os.open(path, flags), "rb") as stream:
                if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                    raise OSError("diagnostic file is not regular")
                raw = stream.read(DIAGNOSTIC_LIMIT + 1)
            if len(raw) > DIAGNOSTIC_LIMIT:
                value = {"status": "overbound"}
            else:
                text = raw.decode("utf-8")
                # Same fixed fixture-credential boundary as controlled_view, no log filtering.
                for key, secret in case.env.items():
                    if key.endswith(("_API_KEY", "_TOKEN")) and secret:
                        text = text.replace(secret, "[fixture credential]")
                encoded = text.encode("utf-8")
                if len(encoded) > DIAGNOSTIC_LIMIT:
                    value = {"status": "overbound"}
                else:
                    value = {
                        "status": "captured"
                        if case.report.get("result") == "passed"
                        and not case.report.get("forced_cleanup")
                        and cleanup_complete
                        else "incomplete",
                        "bytes": len(raw),
                        "sha256": hashlib.sha256(raw).hexdigest(),
                        "text": text,
                        "text_bytes": len(encoded),
                        "text_sha256": hashlib.sha256(encoded).hexdigest(),
                        "redacted": raw != encoded,
                    }
    except FileNotFoundError:
        value = {"status": "missing"}
    except (OSError, UnicodeError):
        pass
    with suppress(OSError):
        (out / "diagnostics.json").write_text(json.dumps(value) + "\n", encoding="utf-8")


def controlled_view(frame, environment):
    for key, value in environment.items():
        if key.endswith(("_API_KEY", "_TOKEN")) and value:
            frame = frame.replace(value, "[fixture credential]")
    return [row[:120] for row in frame.splitlines()[:40]]


class View(ClaudeView):
    """Use the existing PTY/renderer with this cycle's finite input vocabulary."""

    def write(self, raw):
        allowed = {
            b"\r",
            b"1",
            b"2",
            b"\x1b[A",
            b"\x1b[A\x1b[A",
            b"\x1b[B\x1b[B",
            b"\x1b[B",
            b"\x1b[C",
            b"\x04",
            b"/quit",
            b"/exit",
            b"\x1b[?2026;0$y",
            b"\x1b[?2027;0$y",
            b"\x1b[?0u",
        }
        allowed.update(b"\x1b[200~" + text.encode() + b"\x1b[201~" for text in USERS)
        if raw not in allowed or self.status is not None:
            raise ValueError("unexpected or ended cycle terminal input")
        os.write(self.master, raw)

    def close(self):
        descendants = []
        if self.status is None:
            try:
                parent = psutil.Process(self.pid)
                if parent.create_time() == self.birth:
                    descendants = [
                        ProcessIdentity(child.pid, child.create_time())
                        for child in parent.children(recursive=True)
                    ]
            except psutil.NoSuchProcess:
                pass
        forced = super().close()
        # A Native child may create its own session and survive the Core group.
        # Only descendants captured while the exact unreaped Core was alive qualify.
        for child in reversed(descendants):
            if process_alive(child) is True:
                with suppress(ProcessLookupError):
                    os.kill(child.pid, signal.SIGKILL)
        return forced


def pairs(phase):
    return [
        (role, body)
        for index in range(phase + 1)
        for role, body in (("user", USERS[index]), ("assistant", REPLIES[index]))
    ]


def neutral(events):
    assert all(event.kind == EventKind.MESSAGE for event in events), "unexpected cycle event kind"
    return [(event.role, event.content.text) for event in events]


def verify_common_events(prior, after, readback, native, identity, phase):
    """Verify identity union independently of canonical display positions."""
    old = {event.event_id: event for event in prior}
    observed = {event.event_id: event for event in readback}
    saved = {event.event_id: event for event in after}
    assert len(old) == len(prior) and len(observed) == len(readback) and len(saved) == len(after)
    copied = identity["native"] if identity is not None else {}
    if identity is not None:
        assert identity["canonical"] == [event.event_id for event in prior]
        assert copied and all(
            key in observed and _payload_digest(observed[key]) == digest
            for key, digest in copied.items()
        ), "copied Native identity or payload changed"
    new = tuple(event for event in readback if event.event_id not in copied)
    assert len(new) == 2 and neutral(new) == pairs(phase)[-2:]
    assert all(
        event.event_id not in old
        and event.provenance.harness == native.harness
        and event.provenance.session_id == native.session_id
        for event in new
    ), "new receiving identities or provenance differ"
    assert saved == {**old, **{event.event_id: event for event in new}}, (
        "common event identity changed"
    )
    assert after == chronological_union(prior, new), "common chronological order differs"
    assert Counter(neutral(after)) == Counter(pairs(phase)), "cycle literal multiplicity differs"
    return new


def verify_common_losses(before, after, native):
    """Preserve other sources and account exactly for this source's loss delta."""
    key = SourceIdentity(native.harness, native.session_id).key
    assert before["version"] == after["version"]
    assert set(after) == set(before)
    old, current = before["sessions"], after["sessions"]
    assert set(current) - set(old) <= {key}
    assert all(current.get(k) == row for k, row in old.items() if k != key)
    empty = {"source_losses": [], "projection_losses": []}
    previous, row = old.get(key, empty), current.get(key, empty)
    assert row["projection_losses"] == previous["projection_losses"]
    if key in current:
        assert row["source"] == {"harness": native.harness, "session_id": native.session_id}

    def counts(values):
        return Counter({v["reason"]: v["count"] for v in values})

    prior_counts, now_counts = counts(previous["source_losses"]), counts(row["source_losses"])
    assert all(now_counts[reason] >= count for reason, count in prior_counts.items())
    assert counts(after["losses"]) == counts(before["losses"]) + (now_counts - prior_counts)


def retain_union_inputs(out, phase, after, readback):
    """Bounded same-computation DTOs stay private until the union is verified."""
    paths = []
    for name, events in (("canonical", after), ("native", readback)):
        with suppress(Exception):
            raw = json.dumps([event_record(event) for event in events], ensure_ascii=False).encode()
            assert len(raw) <= DIAGNOSTIC_LIMIT
            path = out / f"{name}-{phase}.private.json"
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "wb") as stream:
                stream.write(raw)
            paths.append(path)
    return paths


def mcp_region(frame):
    """Bounded public consent menu only; no surrounding Native transcript."""
    rows = frame.splitlines()
    for index, row in enumerate(rows):
        if "New MCP server found in this project: git-harness" in row:
            region = []
            for line in rows[index : index + 16]:
                region.append(line[:120].replace("local-dummy", "[dummy]"))
                if "Enter to confirm" in line and "Esc to cancel" in line:
                    return region
            return region
    return []


def claude_consent(frame, actions, cwd, *, observe=False):
    """The accepted pinned consent choices; unknown screens receive no key."""
    compact = "".join(frame.split())
    if "Choosethetextstyle" in compact and "theme" not in actions:
        return "theme", b"\r"
    if "DoyouwanttousethisAPIkey?" in compact and "key" not in actions:
        if "key-select" not in actions and any(v in compact for v in ("❯No", "❯2.No")):
            return "key-select", b"\x1b[A"
        if "key-select" in actions and any(v in compact for v in ("❯Yes", "❯1.Yes")):
            return "key", b"\r"
    if "Securitynotes:" in compact and "security" not in actions:
        return "security", b"\r"
    current_trust = "Trustthisfolder?" in compact
    if (current_trust or "Accessingworkspace:" in compact) and "Yes,Itrustthisfolder" in compact:
        assert str(cwd) in frame
        declined = ("❯No", "❯1.No") if current_trust else ("❯No", "❯2.No")
        selected = (
            ("❯Yes,Itrustthisfolder", "❯2.Yes,Itrustthisfolder")
            if current_trust
            else ("❯Yes,Itrustthisfolder", "❯1.Yes,Itrustthisfolder")
        )
        if "trust-select" not in actions and any(v in compact for v in declined):
            return "trust-select", b"\x1b[B" if current_trust else b"\x1b[A"
        if "trust" not in actions and any(v in compact for v in selected):
            return "trust", b"\r"
    if "NewMCPserverfoundinthisproject:" in compact and "git-harness" in compact:
        if not all(
            label in compact
            for label in (
                "UsethisMCPserver",
                "UsethisandallfutureMCPserversinthisproject",
                "ContinuewithoutusingthisMCPserver",
            )
        ):
            return None
        if "❯ContinuewithoutusingthisMCPserver" in compact:
            if observe and "mcp-select" not in actions:
                return "mcp-select", b"\x1b[A"
            if not observe and "mcp-decline" not in actions:
                return "mcp-decline", b"\r"
        return None
    if (
        "WARNING:Loadingdevelopmentchannels" in compact
        and "dev" not in actions
        and "1.Iamusingthisforlocaldevelopment" in compact
        and "2.Exit" in compact
    ):
        return "dev", b"1"
    return None


class Cycle:
    def __init__(self, root, out, manifest, server):
        self.out, self.server = out, server
        self.manifest = manifest
        self.select_workspace(prepare(root, manifest, server.url))
        self.view = None
        self.report = {"scope": "one five-switch Core cycle with a Git handoff", "phases": []}
        self.responses = set()

    def select_workspace(self, workspace):
        self.workspace = workspace
        self.env, self.cwd = self.workspace.environment, self.workspace.work
        os.environ.clear()
        os.environ.update(self.env)
        os.chdir(self.cwd)
        self.target = Target(self.cwd / ".sessions/cycle.json", self.cwd)
        self.store = HistoryStore(self.target, Environment.from_environ(self.env))

    def git(self, cwd, *args):
        executable = shutil.which("git", path=self.env["PATH"])
        assert executable is not None, "private Git prerequisite unavailable"
        result = subprocess.run([executable, *args], cwd=cwd, env=self.env, capture_output=True)
        assert result.returncode == 0, "private Git operation failed"
        return result.stdout.decode()

    def git_handoff(self, receiving):
        assert self.view is None and len(self.report["phases"]) == 1
        phase = self.report["phases"][0]
        assert phase["stage"] == "closed" and phase["known_original_owner_gone"]
        assert phase["foreground_exit"] == 0
        source = self.workspace
        snapshot = self.store.snapshot()
        assert neutral(snapshot.events) == pairs(0) and not snapshot.pending_import
        assert json.loads(self.store.index_path.read_bytes())["version"] == 2
        assert receiving.work != self.cwd and receiving.environment["HOME"] != self.env["HOME"]
        target = Target(receiving.work / ".sessions/cycle.json", receiving.work)
        store = HistoryStore(target, Environment.from_environ(receiving.environment))
        assert not target.path.exists() and not target.runtime_directory.exists()
        assert not store.root.exists()
        assert not (self.cwd / ".git").exists() and not (receiving.work / ".git").exists()
        names = [
            self.target.path.relative_to(self.cwd).as_posix(),
            self.store.index_path.relative_to(self.cwd).as_posix(),
        ]
        names.extend(
            (self.store.root / segment.name).relative_to(self.cwd).as_posix()
            for segment in snapshot.segments
        )
        remote = source.root.with_name(source.root.name + "-git-remote")
        archive = source.root.with_name(source.root.name + "-source-archive")
        assert not remote.exists() and not archive.exists()
        self.git(self.cwd, "init", "--bare", "--initial-branch=main", str(remote))
        self.git(self.cwd, "init", "--initial-branch=main")
        # Portable history is ignored by default; this handoff explicitly opts in.
        self.git(self.cwd, "add", "--force", "--", *names)
        assert set(filter(None, self.git(self.cwd, "ls-files", "-z").split("\0"))) == set(names)
        self.git(
            self.cwd,
            "-c",
            "user.name=TASK057 fixture",
            "-c",
            "user.email=task057@example.invalid",
            "commit",
            "--no-gpg-sign",
            "-m",
            "controlled portable checkpoint",
        )
        commit = self.git(self.cwd, "rev-parse", "HEAD").strip()
        self.git(self.cwd, "remote", "add", "origin", str(remote))
        self.git(self.cwd, "push", "origin", "main")
        shared = self.store.index_path.read_bytes()
        self.select_workspace(receiving)
        source.root.rename(archive)
        assert not source.root.exists() and archive.is_dir()
        self.git(self.cwd, "init", "--initial-branch=main")
        self.git(self.cwd, "remote", "add", "origin", str(remote))
        self.git(self.cwd, "pull", "--ff-only", "origin", "main")
        pulled_commit = self.git(self.cwd, "rev-parse", "HEAD").strip()
        assert pulled_commit == commit
        assert set(filter(None, self.git(self.cwd, "ls-files", "-z").split("\0"))) == set(names)
        assert not self.target.runtime_directory.exists() and not self.store.runtime.exists()
        assert self.store.index_path.read_bytes() == shared
        observed = self.store.snapshot()
        assert observed.events == snapshot.events and observed.boundary == snapshot.boundary
        assert not observed.sessions and observed.source == snapshot.source
        assert source.environment["HOME"].encode() not in shared
        assert str(source.work).encode() not in shared
        self.report["git_handoff"] = {
            "source_commit": commit,
            "receiving_commit": pulled_commit,
            "tracked_files": names,
            "independent_roots": True,
            "source_archived_paths_absent": True,
            "shared_bytes_preserved": True,
            "receiving_runtime_absent": True,
            "origin_free_index": True,
        }

    def positive_timeout(self):
        return duration(DEFAULTS.timeout)

    def cli(self, *args):
        result = subprocess.run(
            [sys.executable, "-I", "-B", "-m", "git_harness", *args],
            cwd=self.cwd,
            env=self.env,
            capture_output=True,
        )
        self.report["last_cli"] = {
            "command": args[0],
            "exit": result.returncode,
            "stderr_sha256": hashlib.sha256(result.stderr).hexdigest(),
        }
        assert result.returncode == 0, "public CLI failed: " + args[0]
        return result

    def frame(self, name, actions, seen):
        self.view.pump()
        for query, response in (
            (b"\x1b[?2026$p", b"\x1b[?2026;0$y"),
            (b"\x1b[?2027$p", b"\x1b[?2027;0$y"),
            (b"\x1b[?u", b"\x1b[?0u"),
        ):
            if query in self.view.output and query not in self.responses:
                self.view.write(response)
                self.responses.add(query)
        frame = self.view.screen()
        phases = self.report.get("phases", [])
        if name in {"opencode", "antigravity"} and (
            name == "opencode"
            and getattr(self, "opencode_observation", False)
            or phases
            and phases[-1]["stage"] == "starting"
        ):
            self.report[name + "_startup_view"] = controlled_view(frame, self.env)
        self.report["last_frame"] = {
            "harness": name,
            "sha256": hashlib.sha256(frame.encode()).hexdigest(),
            "consent_actions": list(actions),
            "known_labels": [
                label
                for label in (
                    "Choosethetextstyle",
                    "DoyouwanttousethisAPIkey?",
                    "Securitynotes:",
                    "Accessingworkspace:",
                    "Trustthisfolder?",
                    "NewMCPserverfoundinthisproject:",
                    "WARNING:Loadingdevelopmentchannels",
                    "❯UsethisMCPserver",
                    "❯UsethisandallfutureMCPserversinthisproject",
                    "❯ContinuewithoutusingthisMCPserver",
                    "?forshortcuts",
                    "Trustallandcontinue",
                    "Trustprojectfolder?",
                    "TermsofService&DataUse",
                    "Chooseyourcolorscheme",
                )
                if label in "".join(frame.split())
            ],
        }
        with suppress(Exception):
            if name in {"codex", "claude", "antigravity"} and isinstance(
                getattr(self, "env", None), dict
            ):
                safe = frame.replace(str(self.cwd), "[fixture project]")
                home = self.env.get("HOME")
                if home and home != "/":
                    safe = safe.replace(home, "[fixture home]")
                safe = re.sub(
                    r"(?i)\b[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}\b",
                    "[fixture session]",
                    safe,
                )
                safe = re.sub(r"(?i)\bpid[ :=]+[0-9]{1,10}\b", "PID [fixture]", safe)
                self.report["last_frame"]["rows"] = controlled_view(safe, self.env)
        if getattr(self, "startup_observation", False) and "mcp-select" in actions:
            return frame
        choice = None
        if name == "claude":
            choice = claude_consent(
                frame, actions, self.cwd, observe=getattr(self, "startup_observation", False)
            )
        elif name == "antigravity":
            choice = gemini_consent(frame, actions, self.cwd)
        elif name == "pi" and "Trust project folder?" in frame:
            assert str(self.cwd) in frame
            if "trust-select" not in actions:
                choice = "trust-select", b"\x1b[B\x1b[B"
            elif "trust" not in actions and "→ Trust (this session only)" in frame:
                choice = "trust", b"\r"
        elif name == "codex" and "Trust all and continue" in frame:
            now = time.monotonic()
            seen.setdefault("trust", now)
            if "trust-select" not in actions and now - seen["trust"] > 0.2:
                choice = "trust-select", b"2"
                seen["selection"] = now
            elif (
                "trust-select" in actions
                and "trust" not in actions
                and now - seen["selection"] > 0.2
            ):
                choice = "trust", b"\r"
        if choice:
            label, data = choice
            if self.view.screen() != frame:
                return ""  # No key: re-read and validate within the existing wait deadline.
            if label == "mcp-select" and getattr(self, "startup_observation", False):
                self.report["mcp_before"] = mcp_region(frame)
                seen["mcp_written"] = time.monotonic()
                self.report["mcp_output_before"] = len(self.view.output)
            self.view.write(data)
            actions.append(label)
            return ""
        blocked = (
            (name == "codex" and "Trust all and continue" in frame)
            or (name == "pi" and "Trust project folder?" in frame)
            or (
                name == "claude"
                and any(
                    label in "".join(frame.split())
                    for label in (
                        "Choosethetextstyle",
                        "DoyouwanttousethisAPIkey?",
                        "Securitynotes:",
                        "Accessingworkspace:",
                        "Trustthisfolder?",
                        "NewMCPserverfoundinthisproject:",
                        "WARNING:Loadingdevelopmentchannels",
                    )
                )
            )
            or (
                name == "antigravity"
                and any(
                    label in frame
                    for label in (
                        "Terms of Service & Data Use",
                        "Choose your color scheme",
                    )
                )
            )
        )
        return "" if blocked else frame

    def verify_saved_union(self, phase, prior, after, readback, native, identity, loss_basis):
        private_inputs = retain_union_inputs(self.out, phase, after.events, readback.events)
        new = verify_common_events(prior, after.events, readback.events, native, identity, phase)
        verify_common_losses(loss_basis, json.loads(self.store.index_path.read_text()), native)
        if identity is not None:
            assert (
                import_metadata(read_registration(self.target)[native.harness])["imports"][
                    native.session_id
                ]
                == identity
            )
        for path in private_inputs:
            with suppress(OSError):
                path.unlink()
        return new

    def _retain_failed_core(self):
        """Existing owned PTY bytes, private and failure-only; never affect failure."""
        self.report.pop("premature_output_sha256", None)
        with suppress(Exception):
            if self.view is None or type(self.view.status) is not int:
                return
            # The qualified attached client keeps bytes erased from the final screen.
            raw = getattr(getattr(self.view, "client", None), "output", None)
            if not isinstance(raw, bytes | bytearray) or not raw:
                raw = self.view.output
            if not isinstance(raw, bytes | bytearray):
                return
            raw = bytes(raw)
            if len(raw) > DIAGNOSTIC_LIMIT:
                return
            descriptor = os.open(
                self.out / "premature-core.private.txt",
                os.O_WRONLY | os.O_CREAT | os.O_EXCL,
                0o600,
            )
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(raw)
            self.report["premature_output_sha256"] = hashlib.sha256(raw).hexdigest()

    def wait(self, name, actions, seen, predicate):
        self.report["wait_call_line"] = sys._getframe(1).f_lineno
        while True:
            assert not self.server.rejections, "fixed provider refused a request"
            frame = self.frame(name, actions, seen)
            value = predicate(frame)
            if value:
                return value
            phases = self.report.get("phases", [])
            if (
                name == "claude"
                and phases
                and phases[-1]["stage"] == "starting"
                and owned_startup_failed(self.target)
            ):
                self.report["owned_startup_failure"] = "claude"
                raise AssertionError("Claude owning helper permanently refused init")
            if self.view.status is not None:
                self.report["premature_foreground_exit"] = self.view.status
                # Verbose Core diagnostics stay in the private retainer, not
                # in the existing public controlled-frame projection.
                if isinstance(self.report.get("last_frame"), dict):
                    self.report["last_frame"].update(rows=None, rows_status="unavailable")
                self._retain_failed_core()
                raise AssertionError("Core/native exited before required evidence")

    def current(self, name):
        try:
            data = read_registration(self.target)
            if data["harness"] != name:
                return None
            native = current_session(self.target, HARNESSES, self.positive_timeout(), data=data)
            if native.owner is None or not process_descends(
                native.owner.process,
                ProcessIdentity(self.view.pid, self.view.birth),
            ):
                return None
            if self.receiving_idle(native):
                return native
        except (
            OSError,
            ValueError,
            KeyError,
            GitHarnessError,
            OwnedUnknown,
            claude_metadata.MetadataUnknown,
            psutil.Error,
        ) as error:
            self.report["last_current_error"] = type(error).__name__
            if isinstance(error, GitHarnessError):
                self.report["last_current_code"] = error.code
        return None

    def receiving_idle(self, native):
        if native.harness == "claude":
            data = read_registration(self.target)
            current = current_session(self.target, HARNESSES, self.positive_timeout(), data=data)
            if (
                current != native
                or native.owner is None
                or not process_descends(
                    native.owner.process,
                    ProcessIdentity(self.view.pid, self.view.birth),
                )
            ):
                return False
            observed = claude_metadata.observe(
                claude_context.home(native),
                native.owner.process.pid,
                native.session_id,
                native.launch_directory,
                self.positive_timeout(),
            )
            if (
                read_registration(self.target) != data
                or current_session(self.target, HARNESSES, self.positive_timeout(), data=data)
                != native
            ):
                return False
            self.report["claude_receiving_state"] = {
                "oracle": "exact-pin native metadata; no public probe/safe-terminal claim",
                "status": observed.status,
            }
            return observed.status == "idle"
        probe = HARNESSES[native.harness].probe
        request = ProbeRequest(native, self.positive_timeout(), registration_path=self.target.path)
        state = (
            _with_pty_pump(self.view, probe, request) if native.harness == "pi" else probe(request)
        )
        if isinstance(state, ProbeResult):
            self.report["last_probe"] = {
                "harness": native.harness,
                "available": state.available,
                "activity": state.status.value,
            }
        return (
            isinstance(state, ProbeResult)
            and state.available is True
            and state.status == Activity.IDLE
        )

    def claude_empty_input(self, frame):
        if not frame:
            with suppress(Exception):
                self.report["claude_empty_input"] = empty_input_facts(frame, None)
            return False
        rows = frame.splitlines()
        x, y = self.view.renderer.cursor()
        with suppress(Exception):
            self.report["claude_empty_input"] = empty_input_facts(frame, (x, y))
        return (
            len(rows) == 40
            and 0 < y < 39
            and x == 2
            and rows[y].rstrip() == "❯"
            and rows[y].startswith("❯\u00a0")
            and rows[y - 1] == "─" * 120
            and rows[y + 1] == "─" * 120
        )

    def codex_multiline_input(self, frame, value):
        self.report["codex_multiline_input"] = {"cursor_known": False, "exact_match": False}
        if not frame or value != USERS[0]:
            return False
        rows = frame.splitlines()
        try:
            x, y = self.view.renderer.cursor()
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError):
            return False
        if type(x) is not int or type(y) is not int or not (0 <= x < 120 and 2 <= y < 39):
            return False
        self.report["codex_multiline_input"].update(cursor_known=True, cursor_x=x, cursor_y=y)
        if len(rows) != 40:
            return False
        first, second = value.split("\n")
        expected = ["› " + first, "  " + second]
        # Only the finite fixture text is accepted; this is not a terminal parser.
        end = sum(
            0
            if unicodedata.combining(character)
            else 2
            if unicodedata.east_asian_width(character) in {"W", "F"}
            else 1
            for character in expected[-1]
        )
        flags = {
            "rows_match": rows[y - 1 : y + 1] == expected,
            "boundaries_match": rows[y - 2] == rows[y + 1] == "",
            "cursor_at_end": x == end,
        }
        matched = all(flags.values())
        self.report["codex_multiline_input"].update(flags, exact_match=matched)
        return matched

    def enter(self, name, actions, seen, value, *, paste=True):
        if name == "claude":
            self.wait(name, actions, seen, self.claude_empty_input)
        if name == "antigravity":
            self.wait(
                name,
                actions,
                seen,
                lambda frame: input_equals(self.view, frame, ""),
            )
        closing = None
        if not paste:
            closing = {
                "harness": name,
                "command": value,
                "actions": [],
                "before": controlled_view(self.view.screen(), self.env),
            }
            self.report.setdefault("close_inputs", []).append(closing)
        raw = b"\x1b[200~" + value.encode() + b"\x1b[201~" if paste else value.encode()
        self.view.write(raw)
        if closing is not None:
            closing["actions"].append("typed")
        self.wait(
            name,
            actions,
            seen,
            lambda frame: (
                self.codex_multiline_input(frame, value)
                if name == "codex" and paste and "\n" in value
                else value in frame
            ),
        )
        if closing is not None:
            closing["actions"].append("echo observed")
            closing["typed_view"] = controlled_view(self.view.screen(), self.env)
        self.view.write(b"\r")
        if closing is not None:
            closing["actions"].append("Enter sent")

    def completed(self, native, phase):
        try:
            if not self.receiving_idle(native):
                return None
            value = HARNESSES[native.harness].read_history(
                ReadHistoryRequest(native, self.positive_timeout())
            )
            return value if neutral(value.events) == pairs(phase) else None
        except (
            OSError,
            ValueError,
            GitHarnessError,
            OwnedUnknown,
            claude_metadata.MetadataUnknown,
            psutil.Error,
        ) as error:
            self.report["last_read_error"] = type(error).__name__
            return None

    def close_normally(self, name, actions, seen):
        closing = {
            "harness": name,
            "pid": self.view.pid,
            "created_at": self.view.birth,
            "expected_exit": 0,
            "exit": None,
        }
        self.report["closing_foreground"] = closing
        command = "/quit" if name in {"codex", "pi"} else "/exit"
        self.enter(name, actions, seen, command, paste=False)
        while self.view.status is None:
            self.view.pump()
        closing["exit"] = self.view.status
        assert self.view.status == 0, "normal foreground/native exit missing"
        closing["forced_cleanup"] = self.view.close()
        assert not closing["forced_cleanup"], "normal close required forced cleanup"
        self.view = None
        if name == "opencode":
            # The accepted managed service can outlive its TUI. Stop only this
            # private selected service, then use verified cold history next.
            closing["service_stop_exit"] = None
            result = subprocess.run(
                [str(self.workspace.bin / "opencode"), "service", "stop"],
                cwd=self.cwd,
                env=self.env,
                capture_output=True,
            )
            closing["service_stop_exit"] = result.returncode
            assert result.returncode == 0

    def observe_codex_completion(self):
        self.report["scope"] = "one final-Codex completion/close; prior10 fixture; no cycle"
        seed_source(self.target, self.env, prior_turns=5)
        assert not self.server.requests
        # One Main + one existing known title + one rejected diagnostic request.
        # Admission guards still allow at most one Main and one known title.
        self.server.max_requests = 3
        self.view = View(
            [
                sys.executable,
                "-I",
                "-B",
                "-m",
                "git_harness",
                "run",
                "--target",
                str(self.cwd),
                "--harness",
                "codex",
            ],
            self.env,
            self.cwd,
        )
        actions, seen = [], {}
        native = self.wait(
            "codex", actions, seen, lambda frame: self.current("codex") if frame else None
        )
        # Diagnostic-only prior-context fixture; no preceding Native turns are claimed.
        with self.server.state.lock:
            self.server.state.phase, self.server.state.sid = 5, native.session_id
        try:
            self.report["diagnostic_stage"] = "entering fixed Main"
            self.enter("codex", actions, seen, USERS[5])
            self.report["diagnostic_stage"] = "waiting for owning readback and idle"
            readback = self.wait("codex", actions, seen, lambda frame: self.completed(native, 5))
            self.cli("sync", "--target", str(self.cwd), "--json")
            assert neutral(readback.events) == pairs(5)
            assert neutral(self.store.snapshot().events) == pairs(5)
            self.report["completion_checkpointed"] = True
            self.report["diagnostic_stage"] = "closing normally"
            self.close_normally("codex", actions, seen)
            self.report["normal_close"] = True
            self.report["known_original_owner_gone"] = process_alive(native.owner.process) is False
            assert self.report["known_original_owner_gone"]
            self.report["diagnostic_stage"] = "closed normally"
        except (AssertionError, TimeoutError):
            if not self.server.refusal_facts:
                raise
            self.report["diagnostic_refusal_observed"] = True
        assert not any(self.server.state.main[:5]) and self.server.state.main[5] <= 1
        assert not any(self.server.state.aux[:5]) and self.server.state.aux[5] <= 1
        assert self.server.discoveries == 0
        self.report["result"] = "observed"

    def observe_opencode_startup(self, *, with_observer=False):
        self.opencode_observation = True
        self.report["scope"] = "one OpenCode startup observation; zero Main; no cycle"
        evidence = self.workspace.root / "opencode-observation"
        evidence.mkdir()
        self.report["opencode_observer_installed"] = with_observer
        if with_observer:
            self.env.update(TASK013_LAUNCH_CASE="TASK015-startup", TASK013_EVIDENCE=str(evidence))
            observer = self.cwd / ".opencode/plugins/aaa-launch-cases/tui.ts"
            observer.parent.mkdir(parents=True)
            observer.write_bytes(
                (Path(__file__).with_name("opencode") / "cases_fixture.ts").read_bytes()
            )
        seed_source(self.target, self.env)
        assert not self.server.requests

        def rows():
            path = evidence / "cases.jsonl"
            if not path.exists():
                return []
            assert path.stat().st_size <= 65536
            text = path.read_text()
            if text and not text.endswith("\n"):
                return []
            for key, value in self.env.items():
                if key.endswith(("_API_KEY", "_TOKEN")) and value:
                    text = text.replace(value, "[fixture credential]")
            return [json.loads(line) for line in text.splitlines()]

        actions, seen = [], {}
        self.view = View(
            [
                sys.executable,
                "-I",
                "-B",
                "-m",
                "git_harness",
                "run",
                "--target",
                str(self.cwd),
                "--harness",
                "opencode",
            ],
            self.env,
            self.cwd,
        )
        try:
            try:
                self.wait(
                    "opencode",
                    actions,
                    seen,
                    lambda frame: (
                        (any("error" in value for value in rows()) or self.current("opencode"))
                        if frame
                        else None
                    ),
                )
            except TimeoutError:
                self.report["startup_observation_timeout"] = True
            self.report["opencode_observations"] = rows()
            self.report["opencode_registered"] = self.current("opencode") is not None
            assert not self.server.requests and not any(self.server.state.main)
            assert not any(self.server.state.aux) and self.server.discoveries == 0
            self.report["result"] = "observed"
        finally:
            self.report["forced_cleanup"] = self.view.close()
            self.view = None
            stopped = subprocess.run(
                [str(self.workspace.bin / "opencode"), "service", "stop"],
                cwd=self.cwd,
                env=self.env,
                capture_output=True,
            )
            self.report["observation_service_stop"] = stopped.returncode
            assert stopped.returncode == 0

    def observe_claude_startup(self):
        from git_harness.harnesses.base import ConfigureRequest, ConfigureResult
        from git_harness.invocation import installed_invocation

        # The existing explicit MCP diagnostic still exercises full real config.
        configured = HARNESSES["claude"].configure(
            ConfigureRequest(
                self.cwd, self.cwd, self.env, installed_invocation(module="git_harness")
            )
        )
        assert isinstance(configured, ConfigureResult)
        self.startup_observation = True
        self.report["scope"] = "one Claude startup menu observation; zero Main; no cycle"
        seed_source(self.target, self.env)
        assert not self.server.requests
        actions, seen = [], {}
        self.report["startup_actions"] = actions
        self.view = View(
            [
                sys.executable,
                "-I",
                "-B",
                "-m",
                "git_harness",
                "run",
                "--target",
                str(self.cwd),
                "--harness",
                "claude",
            ],
            self.env,
            self.cwd,
        )
        frame = self.wait(
            "claude",
            actions,
            seen,
            lambda frame: (
                frame
                if (
                    "mcp-select" in actions
                    and frame
                    and mcp_region(frame)
                    and time.monotonic() - seen["mcp_written"] >= 0.5
                )
                else None
            ),
        )
        self.report["mcp_after"] = mcp_region(frame)
        self.report["mcp_output_after"] = len(self.view.output)
        assert not self.server.requests and not any(self.server.state.main)
        assert not any(self.server.state.aux) and self.server.discoveries == 0
        self.report["result"] = "observed"

    def initialize_antigravity(self):
        """Ordinary first-use startup/exit, no user turn or canonical history."""
        assert not self.store.index_path.exists() and not self.target.path.exists()
        assert not self.server.requests and not self.server.discoveries
        actions, seen, self.responses = [], {}, set()
        setup = {
            "stage": "starting",
            "consent_actions": actions,
            "cwd": str(self.cwd),
            "home": self.env["HOME"],
            "registration": str(self.cwd / ".sessions/initialize.json"),
            "model_turns": 0,
        }
        self.report["antigravity_initialization"] = setup
        self.view = View(
            [
                str(self.workspace.bin / "agy"),
                "--model",
                GEMINI_SELECTOR,
                "--settings",
                str(self.cwd / ".agents/git-harness-antigravity-settings.json"),
            ],
            {**self.env, "GIT_HARNESS_FILE": "initialize.json"},
            self.cwd,
        )
        identity = ProcessIdentity(self.view.pid, self.view.birth)
        self.wait("antigravity", actions, seen, lambda frame: input_equals(self.view, frame, ""))
        process = psutil.Process(identity.pid)
        assert process.create_time() == identity.created_at
        assert Path(process.exe()).resolve() == (self.workspace.bin / "agy").resolve()
        assert process.cwd() == str(self.cwd)
        setup.update(pid=identity.pid, birth=identity.created_at, stage="idle-before-user-turn")
        self.close_normally("antigravity", actions, seen)
        assert process_alive(identity) is False
        assert not self.server.requests and not self.server.discoveries
        assert not any(self.server.state.main) and not any(self.server.state.aux)
        assert not self.store.index_path.exists() and not self.target.path.exists()
        # Observe Native-created files only; never manufacture project config or
        # repair missing initialization with synthetic conversation/index bytes.
        home = Path(self.env["HOME"])
        files = {}
        for name, path in (
            ("project", home / ".gemini/config/projects/default-cli-project.json"),
            ("summary", home / ".gemini/antigravity-cli/conversation_summaries.db"),
        ):
            assert path.is_file() and not path.is_symlink(), "Native initialization missing " + name
            with path.open("rb") as stream:
                raw = stream.read(2 * 1024**2 + 1)
            assert 0 < len(raw) <= 2 * 1024**2
            files[name] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
        setup.update(
            stage="closed",
            foreground_exit=0,
            owner_gone=True,
            files=files,
            registration_present=(self.cwd / ".sessions/initialize.json").exists(),
        )

    def capture_report(self):
        if len(_bytes(self.report)) > DIAGNOSTIC_LIMIT:
            raise ValueError("bounded private cycle report exceeded")
        atomic_json(self.out / "controller.json", self.report)

    def progress(self, phase):
        if phase not in {"cleanup-view", "cleanup-export"}:
            self.report["stage"] = phase
        with suppress(Exception):
            self.capture_report()
        path = getattr(self, "progress_report", None)
        if path is None:
            return
        counts = None
        with suppress(AttributeError, KeyError, TypeError, ValueError):
            counts = {
                "phase_index": self.report["phases"][-1]["phase"]
                if self.report["phases"]
                else self.server.state.phase,
                "completed_phases": sum(
                    row.get("stage") == "closed" for row in self.report["phases"]
                ),
                "main_requests": sum(self.server.state.main),
                "auxiliary_requests": sum(self.server.state.aux),
                "provider_rejections": len(self.server.rejections),
            }
        write_incomplete_report(path, "shared-cycle", phase, counts=counts)

    def run(self):
        source = self.workspace
        receiving = prepare(
            source.root.with_name(source.root.name + "-receiving"), self.manifest, self.server.url
        )
        # This functional cycle needs owned history, not MCP consent coverage.
        # Match the imported-Claude fixture; explicit menu diagnostics keep
        # prepare()'s ordinary profile and still exercise native consent.
        for workspace in (source, receiving):
            path = workspace.work / ".claude/settings.json"
            settings = json.loads(path.read_text())
            settings["disabledMcpjsonServers"] = ["git-harness", "git-harness-tools"]
            path.write_text(json.dumps(settings))
        self.select_workspace(receiving)
        self.initialize_antigravity()
        self.select_workspace(source)
        self.progress("source-seed")
        assert self.store.snapshot() is None, "cycle must start without common history"
        assert not self.server.requests, "setup made a model request"
        selectors = (
            "CODEX_HOME",
            "CLAUDE_CONFIG_DIR",
            "PI_CODING_AGENT_DIR",
            "XDG_CONFIG_HOME",
            "XDG_DATA_HOME",
            "XDG_STATE_HOME",
            "XDG_CACHE_HOME",
        )
        assert all(key not in self.env for key in selectors)
        self.report["default_profile_selectors_unset"] = list(selectors)
        self.report["initial_history_disabled"] = True
        first_sid = None
        for phase, name in enumerate(ORDER):
            before = self.store.snapshot()
            prior = before.events if before is not None else ()
            assert Counter(neutral(prior)) == Counter(pairs(phase - 1))
            row = {
                "phase": phase,
                "harness": name,
                "stage": "starting",
                "before_events": len(prior),
            }
            self.report["phases"].append(row)
            self.progress("phase-start")
            actions, seen, self.responses = [], {}, set()
            row["consent_actions"] = actions
            self.view = View(
                [
                    sys.executable,
                    "-I",
                    "-B",
                    "-m",
                    "git_harness",
                    "run",
                    "--verbose",
                    "--target",
                    str(self.cwd),
                    "--harness",
                    name,
                ],
                self.env,
                self.cwd,
            )
            self.progress("registration-wait")
            native = self.wait(
                name,
                actions,
                seen,
                lambda frame, name=name: self.current(name),
            )
            row.update(
                sid=native.session_id,
                native_pid=native.owner.process.pid,
                native_birth=native.owner.process.created_at,
                stage="registered",
            )
            self.progress("registered")
            current = self.store.snapshot()
            assert current is not None, "normal run did not enable history"
            identity = None
            if phase == 0:
                first_sid = native.session_id
                assert not current.events, "fresh registration invented context"
            else:
                copied = import_metadata(read_registration(self.target)[name])["imports"]
                identity = copied[native.session_id]
                assert identity["canonical"] == [event.event_id for event in prior]
                assert identity["native"], "Core import has no verified copied identities"
            loss_basis = json.loads(self.store.index_path.read_text())
            row["native_origin_captured"] = native.history_context is not None
            self.server.state.begin(phase, native.session_id)
            receiving_path = receiving_prefix = None
            if phase == 1:
                assert native.session_id != first_sid
                imported = self.wait(
                    name,
                    actions,
                    seen,
                    lambda frame, native=native, phase=phase: self.completed(native, phase - 1),
                )
                receiving_path = imported.session.history_path
                assert receiving_path is not None
                assert receiving_path.is_relative_to(Path(self.env["HOME"]) / ".claude")
                with receiving_path.open("rb") as stream:
                    receiving_prefix = stream.read(1024**2 + 1)
                assert 0 < len(receiving_prefix) <= 1024**2
                self.report["git_handoff"].update(
                    receiving_new_sid=True,
                    receiving_prior_context_verified=True,
                    receiving_native_prefix_sha256=hashlib.sha256(receiving_prefix).hexdigest(),
                )
            self.progress("input")
            self.enter(name, actions, seen, USERS[phase])
            self.progress("completion-wait")
            readback = self.wait(
                name,
                actions,
                seen,
                lambda frame, native=native, phase=phase: self.completed(native, phase),
            )
            captured = readback.session
            if phase == 1:
                assert captured.history_path == receiving_path
                with receiving_path.open("rb") as stream:
                    assert stream.read(len(receiving_prefix)) == receiving_prefix
                self.report["git_handoff"]["receiving_native_prefix_preserved"] = True
            home = Path(self.env["HOME"])
            if name == "codex":
                root = codex_context.home(captured)
                assert root == home / ".codex"
            elif name == "claude":
                root = claude_context.home(captured)
                assert root == home / ".claude"
            elif name == "pi":
                root = pi_context.decode(captured)["agent_directory"]
                assert root == home / ".pi/agent"
            elif name == "opencode":
                origin = opencode_context.parse(
                    captured.history_context, captured.session_id
                ).origin
                assert origin == opencode_profile.selected(self.env, origin)[0]
                root = Path(origin["database"]).parent
                assert root == home / ".local/share/opencode"
            else:
                root = agy_context.home(captured)
                assert root == home
            row["verified_default_profile_root"] = str(root)
            self.progress("normal-close")
            self.close_normally(name, actions, seen)
            row["foreground_exit"] = 0
            row["known_original_owner_gone"] = process_alive(native.owner.process) is False
            assert row["known_original_owner_gone"], "original Native owner did not end"
            after = self.store.snapshot()
            new = self.verify_saved_union(
                phase, prior, after, readback, native, identity, loss_basis
            )
            row["lifecycle_history_before_explicit_sync"] = True
            if phase == 1:
                assert len(new) == 2
                self.report["git_handoff"].update(
                    receiving_new_turn_reexported=True,
                    receiving_provenance_verified=True,
                    canonical_prior_events_preserved=True,
                )
            index = self.store.index_path.read_bytes()
            self.cli("sync", "--target", str(self.cwd), "--json")
            assert self.store.index_path.read_bytes() == index
            self.cli("sync", "--target", str(self.cwd), "--json")
            assert self.store.index_path.read_bytes() == index
            # Export only verified controlled neutral content, never profiles,
            # credentials, raw provider bodies, Native logs or private argv.
            (self.out / f"canonical-{phase}.json").write_text(
                json.dumps([event_record(v) for v in after.events], ensure_ascii=False)
            )
            (self.out / f"native-{phase}.json").write_text(
                json.dumps([event_record(v) for v in readback.events], ensure_ascii=False)
            )
            row.update(
                canonical_events=len(after.events),
                native_events=len(readback.events),
                prior_events_preserved=True,
                repeat_noop=True,
                consent_actions=actions,
                stage="checkpointed",
            )
            self.progress("checkpointed")
            row["stage"] = "closed"
            self.progress("closed")
            if phase == 0:
                self.git_handoff(receiving)
        assert self.server.state.main == [1] * 6
        assert len(self.store.snapshot().events) == 12
        assert self.report["phases"][-1]["sid"] != first_sid
        self.server.assert_clean()
        self.report.update(
            result="passed",
            main=self.server.state.main,
            aux=self.server.state.aux,
            provider_facts=self.server.state.facts,
            model_discovery=self.server.discoveries,
        )


def main():
    assert (
        sys.platform == "linux" and platform.machine() == "aarch64" and Path("/.dockerenv").exists()
    ) or (sys.platform == "darwin" and platform.machine() in {"arm64", "x86_64"})
    assert "site-packages" in Path(git_harness.__file__).parts
    progress_report = None
    if "--progress-report" in sys.argv[4:]:
        index = sys.argv.index("--progress-report", 4)
        progress_report = Path(sys.argv[index + 1])
        del sys.argv[index : index + 2]
    write_incomplete_report(progress_report, "shared-cycle", "setup")
    assert len(sys.argv) in {4, 5}
    observe_startup = len(sys.argv) == 5
    assert not observe_startup or sys.argv[4] in {
        "--observe-claude-startup",
        "--observe-opencode-startup",
        "--observe-codex-completion",
    }
    root, out, manifest_path = map(Path, sys.argv[1:4])
    if sys.platform == "darwin":
        root, out, manifest_path = (path.resolve() for path in (root, out, manifest_path))
    out.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(manifest_path.read_text())
    case, primary = None, None
    try:
        with provider(progress_report=progress_report) if progress_report else provider() as server:
            try:
                case = Cycle(root, out, manifest, server)
                case.progress_report = progress_report
                if observe_startup and sys.argv[4] == "--observe-codex-completion":
                    case.observe_codex_completion()
                elif observe_startup and sys.argv[4] == "--observe-opencode-startup":
                    case.observe_opencode_startup()
                elif observe_startup:
                    case.observe_claude_startup()
                else:
                    case.run()
            except BaseException as error:
                primary = error
                if case is None:
                    raise
                site = error.__traceback__
                while site.tb_next is not None:
                    site = site.tb_next
                case.report.update(
                    result="failed",
                    error_type=type(error).__name__,
                    error_site=[site.tb_frame.f_code.co_name, site.tb_lineno],
                    error_file=Path(site.tb_frame.f_code.co_filename).name,
                    error_line=site.tb_lineno,
                )
                raise
            finally:
                cleanup_complete = False
                if case is not None:
                    with suppress(Exception):
                        case.capture_report()
                try:
                    if case is not None:
                        case.progress("cleanup-view")
                        if case.view is not None:
                            case.report["forced_cleanup"] = case.view.close()
                        case.progress("cleanup-export")
                        case.report.update(
                            main=server.state.main,
                            aux=server.state.aux,
                            provider_facts=server.state.facts,
                            provider_rejections=server.rejections,
                            protocol_refusals=server.refusal_facts,
                            model_discovery=server.discoveries,
                        )
                        case.report["provider_json_facts"] = [
                            {
                                "endpoint": path,
                                "normalized_body_sha256": hashlib.sha256(
                                    json.dumps(body, sort_keys=True, ensure_ascii=False).encode()
                                ).hexdigest(),
                            }
                            for path, body in server.requests
                        ]
                        case.capture_report()
                        cleanup_complete = True
                except BaseException as error:
                    previous = primary
                    if primary is None:
                        primary = error
                    if case is not None:
                        with suppress(Exception):
                            case.report["cleanup_error"] = type(error).__name__
                            if previous is None:
                                case.report.update(result="failed", error_type=type(error).__name__)
                            case.capture_report()
                    if previous is None:
                        raise
                finally:
                    if primary is None:
                        export_diagnostics(case, out, cleanup_complete=cleanup_complete)
                        write_incomplete_report(
                            progress_report, "shared-cycle", "controller-return"
                        )
                    else:
                        with suppress(Exception):
                            export_diagnostics(case, out, cleanup_complete=cleanup_complete)
                            write_incomplete_report(
                                progress_report, "shared-cycle", "controller-return"
                            )
    except BaseException:
        if primary is not None:
            raise primary from primary.__cause__
        raise


if __name__ == "__main__":
    main()
