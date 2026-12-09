"""Task-only observation of existing Codex fixture; no product/native calls."""
import functools
import hashlib
import json
import re
from pathlib import Path


class Observer:
    def __init__(self, namespace, root=None):
        self.ns = namespace
        self.root = root
        self.phase = "setup"
        self.events = 0
        self.seen = set()
        self.latest = {}

    def snapshot(self, event, view=None, result=None, error=None):
        try:
            root = self.root if self.root is not None else Path(self.ns["OUT"]) / "bootstrap-observation"
            root.mkdir(mode=0o700, exist_ok=True)
            view = view if view is not None else self.ns.get("active")
            name = getattr(view, "name", "none")
            if not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", name):
                name = "unavailable"
            raw = bytes(getattr(view, "transcript", b""))
            digest = hashlib.sha256(raw).hexdigest()
            # Never read the master: only the original pump can consume it.
            if self.latest.get(name) != digest:
                temporary = root / (name + "-latest.tmp")
                temporary.write_bytes(raw)
                temporary.replace(root / (name + "-latest.bin"))
                self.latest[name] = digest
            warning_lines = re.findall(rb"warning: Codex [^\r\n\x1b]{0,240}", raw)
            new = set(warning_lines) - self.seen
            self.seen.update(warning_lines)
            row = {
                "event": event,
                "phase": self.phase,
                "view": name,
                "bytes": len(raw),
                "sha256": digest,
                "status": getattr(view, "status", None),
                "warning_lines": [v.decode("ascii", "backslashreplace") for v in sorted(new)],
                "result_kind": type(result).__name__,
                "result_bool": result if type(result) is bool else None,
                "error_class": type(error).__name__ if error is not None else None,
                "original_state": {
                    key: value for key, value in getattr(view, "state", {}).items()
                    if key in {"quit_echo_observed", "quit_enter_sent", "expected_close_exit", "exit"}
                    and type(value) in {bool, int}
                },
            }
            (root / "current.json").write_text(json.dumps(row, indent=2) + "\n")
            if event == "checkpoint" and re.fullmatch(r"[a-z_]{1,40}", self.phase):
                (root / ("phase-" + self.phase + "-" + name + ".bin")).write_bytes(raw)
                (root / ("phase-" + self.phase + ".json")).write_text(json.dumps(row, indent=2) + "\n")
            # Bounded transition evidence; latest stream is not a new polling loop.
            if event != "pump" or new:
                if self.events < 256:
                    if new:
                        (root / ("warning-%03d.bin" % self.events)).write_bytes(raw)
                    with (root / "events.jsonl").open("a") as stream:
                        stream.write(json.dumps(row, sort_keys=True) + "\n")
                    self.events += 1
        except Exception:
            # Observation can never replace the original return/error or authority.
            pass

    def wrap(self, original, event, view_method=False):
        @functools.wraps(original)
        def observed(*args, **kwargs):
            view = args[0] if view_method and args else None
            result = None
            failure = None
            if event != "pump":
                self.snapshot(event + "-enter", view)
            try:
                result = original(*args, **kwargs)
                return result
            except BaseException as error:
                failure = error
                raise
            finally:
                self.snapshot(event, view, result, failure)
        return observed


def install(namespace, root=None):
    observer = Observer(namespace, root)
    view = namespace["View"]
    for name in ("pump", "message", "finish"):
        setattr(view, name, observer.wrap(getattr(view, name), name, True))
    namespace["completed"] = observer.wrap(namespace["completed"], "completed")
    original = namespace["checkpoint"]

    @functools.wraps(original)
    def checkpoint(out, component, phase, **kwargs):
        result = None
        failure = None
        try:
            result = original(out, component, phase, **kwargs)
            return result
        except BaseException as error:
            failure = error
            raise
        finally:
            observer.phase = phase
            observer.snapshot("checkpoint", result=result, error=failure)

    namespace["checkpoint"] = checkpoint
    return observer


INSERTION = '\n\ntry:\n    checkpoint(OUT, "controller", "setup")'
PREFIX = '\n\nrunpy.run_path("/opt/task045-observer.py")["install"](globals(), Path("/reports/task045-codex-observation"))'


def instrument(source):
    if source.count(INSERTION) != 1 or PREFIX in source:
        raise ValueError("expected one exact existing controller entry")
    return source.replace(INSERTION, PREFIX + INSERTION, 1)
