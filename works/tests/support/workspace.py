"""Disposable configuration roots, literal fake executables and owned processes."""

import os
import signal
import subprocess
import sys
import tempfile
from pathlib import Path


class Workspace:
    def __init__(self, root: Path):
        self.root = root
        self.environment = {}
        for key in (
            "HOME",
            "XDG_CONFIG_HOME",
            "XDG_DATA_HOME",
            "XDG_STATE_HOME",
            "XDG_CACHE_HOME",
            "XDG_RUNTIME_DIR",
            "TMPDIR",
        ):
            folder = root / key.lower()
            folder.mkdir(parents=True, mode=0o700)
            self.environment[key] = str(folder)
        self.bin = root / "bin"
        self.bin.mkdir()
        self.work = root / "work"
        self.work.mkdir()
        self.environment.update(PATH=str(self.bin), TERM="dumb", NO_COLOR="1")
        for key, relative in (
            ("CODEX_HOME", ".codex"),
            ("CLAUDE_CONFIG_DIR", ".claude"),
            ("PI_CODING_AGENT_DIR", ".pi/agent"),
        ):
            folder = Path(self.environment["HOME"]) / relative
            folder.mkdir(parents=True, mode=0o700)
            self.environment[key] = str(folder)

    def executable(self, name: str, body: str) -> Path:
        if not name or Path(name).name != name or name in {".", ".."}:
            raise ValueError("fake executable requires a single filename")
        path = self.bin / name
        # No shell evaluation or dependency on the caller's PATH.
        path.write_text(f"#!{sys.executable}\n{body}\n")
        path.chmod(0o700)
        return path


class Processes:
    def __init__(self, workspace: Workspace):
        self.workspace = workspace
        self.children: list[subprocess.Popen] = []

    def spawn(self, argv: list[str], **kwargs) -> subprocess.Popen:
        kwargs.setdefault("stdout", subprocess.PIPE)
        kwargs.setdefault("stderr", subprocess.PIPE)
        process = subprocess.Popen(
            argv,
            cwd=self.workspace.work,
            env=self.workspace.environment,
            start_new_session=True,
            **kwargs,
        )
        self.children.append(process)
        return process

    def capture(
        self, argv: list[str], *, timeout: float | None = None, progress=None
    ) -> subprocess.CompletedProcess:
        """Bound root wait independently of descendant stdio; not a cleanup receipt."""
        failure = None
        try:
            with (
                tempfile.TemporaryFile(dir=self.workspace.work) as output,
                tempfile.TemporaryFile(dir=self.workspace.work) as errors,
            ):
                process = self.spawn(argv, stdout=output, stderr=errors)

                def checkpoint(stage):
                    nonlocal failure
                    if progress is not None:
                        # Optional observation cannot replace the owned result.
                        try:
                            progress(stage, process.pid, process.returncode)
                        except Exception:
                            pass
                        except BaseException as error:
                            if failure is not None:
                                return
                            if stage in ("cleanup-started", "cleanup-complete"):
                                failure = error  # Finish owned cleanup before cancellation escapes.
                            else:
                                raise

                try:
                    checkpoint("root-started")
                    process.wait(timeout=timeout)
                    checkpoint("root-exited")
                except BaseException as error:
                    failure = error
                try:
                    checkpoint("cleanup-started")
                    self.close()
                    checkpoint("cleanup-complete")
                except Exception as error:
                    if failure is None:
                        failure = error
                    else:
                        failure.add_note("Owned cleanup also raised " + type(error).__name__)
                stdout = stderr = None
                try:
                    output_size = os.fstat(output.fileno()).st_size
                    error_size = os.fstat(errors.fileno()).st_size
                    stdout = os.pread(output.fileno(), output_size, 0)
                    stderr = os.pread(errors.fileno(), error_size, 0)
                    if len(stdout) != output_size or len(stderr) != error_size:
                        raise OSError("Process capture snapshot is incomplete")
                except Exception as error:
                    if failure is None:
                        failure = error
                    else:
                        failure.add_note("Capture read also raised " + type(error).__name__)
                if failure is not None:
                    if isinstance(failure, subprocess.TimeoutExpired):
                        if stdout is not None:
                            failure.output = stdout
                        if stderr is not None:
                            failure.stderr = stderr
                    raise failure
                return subprocess.CompletedProcess(argv, process.returncode, stdout, stderr)
        except Exception as error:
            # Optional spool teardown cannot replace the original wait/cleanup error.
            if failure is not None and error is not failure:
                raise failure from failure.__cause__
            raise

    def _signal_group(self, process, signum):
        try:
            os.killpg(process.pid, signum)
        except ProcessLookupError:
            pass
        except PermissionError:
            # macOS can return EPERM for an already reaped private group. Do not
            # signal an inaccessible/reused group, or hide failure for a live child.
            if process.poll() is None:
                raise

    def close(self):
        for process in reversed(self.children):
            # Signal the private group even if its leader already exited.
            self._signal_group(process, signal.SIGTERM)
            try:
                process.communicate(timeout=1)
            except subprocess.TimeoutExpired:
                self._signal_group(process, signal.SIGKILL)
                process.communicate(timeout=3)
            self._signal_group(process, signal.SIGKILL)
            for stream in (process.stdin, process.stdout, process.stderr):
                if stream is not None:
                    stream.close()
