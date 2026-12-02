# dimu-ntuple-rl-v2: outputs (built and ran; every file stopped at 10 events)

Job `dimu-ntuple-rl-v2` (amendment 0.44) ran on the Blade on 2026-12-02, 03:28-03:50 UTC. Grades are in PLAN-amendment-0.46.md: N0, N1, N2 PASS; N3 FAIL (4 Z -> mu mu pairs in data, median 89.8 GeV, gate needs 20); N4 FAIL (0 pairs in Z -> q qbar simulation). Cause: the DELPHI `dump` example's 10-event demonstration limit, which run_ntuple.sh 0.3.0 did not lift; fixed in `jobs/dimu-ntuple-rl-v3/` (evcap 0.1.0).

The files here are copied unchanged from the job's `/out` (text only): `fetch.txt`, `compile.txt`, `sha256.txt`, `rootless.txt` (the full entry log; it quotes the DELPHI `dump.cra` cradle, GPL-3.0-or-later, Members of the DELPHI collaboration), `xrdfix.txt`, `outer_xrd.txt`, the build tail and errors, the file lists, `runs.txt`, `validation_val.json` (blind-safe: no data dimuon mass above 5 GeV in hadronic events), and the diagnosis files of the rootless entry, plus the runner's `summary.json` and the `job.json`. Not copied: the per-file ntuples (`*.ev.txt.gz`, `*.pa.txt.gz`; event data, not opened), the per-file log tails, and the DELPHI example sources the job saved (`dump.cra.orig`, the head of the original USER02 deck), which belong to the DELPHI software release.

MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. CC BY 4.0.
