# First Linux attempt: missing Git prerequisite

Exact product 6359bb5 ran 807 checks: 805 passed and the two actual Git-ignore
cases failed at their required executable check. The immutable uv base has no Git:
network-disabled command-v exits7, Python shutil.which returns null; apt-get is
available on Debian12. No product defect, skip or relaxed assertion was inferred.
The container was removed. Results/driver are retained unchanged; raw command
paths reflect their original output location. The final driver one directory up
provisions the existing Git test prerequisite during network-enabled setup, then
disconnects all test networks and reruns the exact same product revision.
