# Focused setup correction; Native0

The original inspection-result/driver.json and inspection-results.md remain
unchanged. The original inner source manifest remains
`3e8961f17796b0490c86293528b589cdce293c2d750aa0db7a36d0c24ee7f3b7`.
All seven frozen inputs still match. No inspect_cli.py/test/runtime/image/native
pin, command, profile, audit, output/time bound or privilege change.

Replace only the raw binary Docker copy with the existing tar transfer method:

```python
with tarfile.open(client_archive, "w") as archive:
    member = archive.gettarinfo(str(verified_client), arcname="opt/task026/agy")
    member.mode = 0o700
    with verified_client.open("rb") as source:
        archive.addfile(member, source)
```

After the unchanged container creation, source extraction and mkdir /opt/task026:

```text
docker cp CLIENT_ARCHIVE CONTAINER:/tmp/task026-client.tar
docker exec CONTAINER tar --no-same-owner -xf /tmp/task026-client.tar -C /
docker exec CONTAINER chmod 0700 /opt/task026/agy
```

Then use the unchanged reviewed capsule invocation and finally export/removal.
Verify the same native bytes before staging; the capsule verifies them again.
The tar contains exactly one regular file with the fixed relative path above.
No chown, extra capabilities, changed image/user, host mount or package install.
Use a fresh `inspection-result-copyfix` destination, never overwrite the failed
original. No native call or automatic retry is authorized by this document.

## Data-only evidence

copyfix-preparation.json first exercises archived UID501 with synthetic plain
data under the actual image/capability set. copyfix-actual-data-preparation.json
then copies the actual verified ELF as **data only** and exercises the exact tar,
stat, chmod and read/hash operations. Both containers are removed. In the actual
data case: UID0/GID0, mode0700, chmod succeeds, and SHA-256 equals
`30fad8ef4f3c725f52933c111aaea17c601b9a775873369a6c08ed472cd36b64`.
Removal is independently verified by a failed inspect. Native executions0.

This proves the corrected transfer prerequisite, not any native behavior.
The previous9Mac/9Linux fake checks and exact7-source binding remain applicable;
there is no reason to rerun unchanged helpers, portable suite, build or wheel.
Original reviewer should assess this focused setup diff/evidence; manager must
coordinate a separate fresh finite execution before any native invocation.
