# Unsubmitted preliminary R3 verification

Product 8e40ec0: 722 portable tests passed on macOS and exact Docker Linux;
see unchanged captured summaries/logs. The Docker container was removed with no
mounts/test networks. This candidate was NOT submitted: a subsequent synthetic
reproduction found orphaned private import state could be treated as disabled.
The final R3 correction and verification live one directory above. Raw commands
retain their original output paths. Do not run the archived driver into the final
output directory; redirect EVIDENCE to a new private directory if reproducing.
