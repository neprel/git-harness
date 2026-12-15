# git-harness1.0.3 publication: VERIFIED

Reviewer/1. Owner-authorized tag-push Release49588722765 attempt1 completed **identity SUCCESS / build SUCCESS / publish SUCCESS** at exacttagv1.0.3→f65bb2851c394e9003033ec151877d1083e9955b. Actual tag ref independently resolves to that accepted commit. Manager created/pushed the tag once; reviewer observed/read/downloaded only. TASK-050 remains manager-closed.

## Actual gate, build and published bytes

Actual identity output official log2_identity.txt line303 at16:24:30.8016909Z records CI49544602137 attempt3, exactf65, version1.0.3 and mode=tag-release. Latest exact CI status/current attempt independently rechecked. Existing tag-mode code checks branch ancestry and owner branch/environment/tag restrictions plus existing-PyPI-version refusal before upload; actual identity gate passed. Independent read-only policy snapshots also pass the unchanged existing verify_owner_guards function: protected main, pypi environment with no admin bypass/reviewer gate, custom tag-only v* deployment policy. No policy/account setting changed.

Actual build output1_build.txt line300 at16:25:15.6630000Z records **29 distribution checks PASS**. One original tag-build distribution ZIP retained; extracted members match ZIP bytes and the accepted manual/local pair. Both PyPI files were then independently downloaded from their actual files.pythonhosted.org URLs and matched against all three copies:

| Published file | Bytes | SHA256 | Actual upload UTC |
|---|---:|---|---|
| git_harness-1.0.3-py3-none-any.whl |326436|ca2ff479714f453b8c97a075626ca73c134a46f10fc02b9ca060e1826868342a|16:25:33.869209Z|
| git_harness-1.0.3.tar.gz |337392|f271ac5cb470f758dcf3fc5d2abfd606ad27ecdabf9d9f5c732fa803da64e108|16:25:35.217634Z|

PyPI version JSON identifies exactly these two1.0.3 files with matching sizes/digests, not yanked. No partial upload or filename-only success assumption. Tag archives independently contain both112-file runtime source maps;17sdist docs/metadata match accepted source. Byte identity with independently reviewed manual artifacts preserves the existing resource/entrypoint/notices/install qualification; published files are the actual accepted artifacts.

## Provenance and installed receipt

For EACH file, actual PyPI integrity provenance contains one GitHub publisher bundle: repository neprel/git-harness, workflow release.yml, environment pypi. Decoded in-toto publish statement subject is the exact filename/SHA above. Public leaf certificate metadata contains the expected release.yml@refs/tags/v1.0.3 identity, GitHub Actions issuer, exactf65 commit and workflow run49588722765/attempts/1. Signature material and transparency entries are present. **This is provenance metadata consistency verification, not independent cryptographic signature/certificate-chain/transparency-inclusion verification.** Raw public provenance and decoded certificate text retained; no crypto validation claim is made.

Manager separately performed disposable PyPI installation. Reviewer verified its3 safe hashes and reconciled all9 exit0 command receipts: private uv venv, explicit https://pypi.org/simple git-harness==1.0.3 installation, isolated-Python installed metadata/hash audit, version and5 product CLI helps. Installed112 runtime hashes equal accepted source and audit stdout equals installed-runtime.json. Temporary root is independently confirmed absent. Private HOME/cache and no owner install/Native are manager-reported boundaries consistent with recorded disposable commands; the command log is not a full environment-variable attestation. Reviewer repeated no installation/Native test. [Receipt verification](manager-install-receipt-verification.json), [manager result](../release-pypi-install-1.0.3/result.json).

## Preservation and action limits

All440 exact accepted HEAD/disk files, empty index and root LICENSE preserved. Three green stability packets, formal acceptance, manual build and old artifact pairs remain unchanged;921 indexed previous/manager-install entries verified. Source0af6e5be/canonicalb571d312/runtime5291b9bb remain accepted. Historical failed traces and causal/NativeFD diagnostic limits are not rewritten by publication.

Sole standard watch36122 closed exit0, zero active watchers/recovery. Run was already terminal success on initial identity read; one standard watch confirmed it. No reviewer retry/cancel/dispatch/upload, deletion, version change, skip-existing override, source/index/commit, Native, account/owner configuration/session, global install or GitHub Release-object action. Existing workflow performed authorized upload. Owner installation/config refresh remains a separate intentional action; live session was not touched.

[Definitive verification](verification.json), [artifact/provenance/source proof](publication-source-provenance-verification.json), [actual PyPI file receipts](pypi-file-verification.json), [preservation](preservation-verification.json). [Published1.0.3](https://pypi.org/project/git-harness/1.0.3/), [actual Release run](https://github.com/neprel/git-harness/actions/runs/49588722765).
