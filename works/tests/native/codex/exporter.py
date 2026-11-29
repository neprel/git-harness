"""Future fixture-only raw export. No native client or product operation is invoked."""

import hashlib
import json
import os
import stat
from pathlib import Path


def export_roots(roots, destination, *, max_bytes=32 * 1024**2, max_file=8 * 1024**2):
    """Copy regular files of explicitly supplied private fixture roots without following links.

    A running SQLite/rollout export is evidence, not an atomic history snapshot.
    The caller must record export errors and must not turn a failed run into a pass.
    """
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    records = []
    total = 0
    for label, raw_root in roots.items():
        assert label and Path(label).name == label and label not in {".", ".."}
        root = Path(raw_root)
        assert root.is_absolute() and not root.is_symlink()
        assert not destination.is_relative_to(root), "evidence must be outside exported roots"
        if not root.exists():
            records.append({"root": label, "result": "absent"})
            continue
        assert root.is_dir()
        for directory, children, files in os.walk(root, followlinks=False):
            # Record directory links too, then keep os.walk from descending them.
            links = [name for name in children if (Path(directory) / name).is_symlink()]
            children[:] = sorted(name for name in children if name not in links)
            for name in sorted(files + links):
                path = Path(directory) / name
                relative = path.relative_to(root)
                record = {"root": label, "path": relative.as_posix()}
                records.append(record)
                try:
                    if path.name in {
                        "auth.json",
                        "auth_tokens.json",
                        "authstore.json",
                        ".credentials.json",
                        "credentials.json",
                    }:
                        record["result"] = "authentication_store_excluded"
                        continue
                    info = path.lstat()
                    record.update(mode=stat.S_IMODE(info.st_mode), size=info.st_size)
                    if stat.S_ISLNK(info.st_mode):
                        record.update(result="link_not_followed", target=os.readlink(path))
                        continue
                    if not stat.S_ISREG(info.st_mode):
                        record["result"] = "nonregular_not_read"
                        continue
                    if info.st_size > max_file or total + info.st_size > max_bytes:
                        record["result"] = "size_limit_not_read"
                        continue
                    descriptor = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
                    with os.fdopen(descriptor, "rb") as stream:
                        opened = os.fstat(stream.fileno())
                        assert stat.S_ISREG(opened.st_mode)
                        assert (opened.st_dev, opened.st_ino) == (info.st_dev, info.st_ino)
                        data = stream.read(min(max_file, max_bytes - total) + 1)
                    if len(data) > min(max_file, max_bytes - total):
                        record["result"] = "size_limit_changed_file"
                        continue
                    copied = destination / label / relative
                    copied.parent.mkdir(parents=True, exist_ok=True)
                    copied.write_bytes(data)
                    copied.chmod(0o600)
                    total += len(data)
                    record.update(
                        result="copied",
                        copied_size=len(data),
                        sha256=hashlib.sha256(data).hexdigest(),
                    )
                except (OSError, AssertionError) as error:
                    record.update(result="error", error=repr(error))
    report = {
        "files": records,
        "copied_bytes": total,
        "complete_regular_files": all(
            item["result"]
            in {
                "copied",
                "absent",
                "link_not_followed",
                "nonregular_not_read",
                "authentication_store_excluded",
            }
            for item in records
        ),
        "atomic_snapshot": False,
    }
    (destination / "manifest.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def export_provider_requests(requests, destination):
    """Preserve complete parsed synthetic JSON and path/sequence; no request headers.

    Parsed JSON preserves the full logical body but is not byte-exact HTTP framing.
    This consumes the existing OfflineProvider.requests list, before container removal.
    """
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    records = []
    for sequence, (path, body) in enumerate(requests, 1):
        data = (json.dumps(body, ensure_ascii=False, indent=2) + "\n").encode()
        name = f"{sequence:02d}.json"
        (destination / name).write_bytes(data)
        records.append(
            {
                "sequence": sequence,
                "http_path": path,
                "file": name,
                "sha256": hashlib.sha256(data).hexdigest(),
            }
        )
    (destination / "manifest.json").write_text(json.dumps(records, indent=2) + "\n")
    return records
