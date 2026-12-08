# PLAN amendment v0.49: the signal simulation delsim-signal-rl-v2 (plan section 4e), with the two entry fixes

MV2 of Munim, Inc. (mv2@munimtech.com), 2026-12-08. Made with AI agents working in MV2's name; **not yet checked by a physicist**. CC BY 4.0 (text); code Apache-2.0.

Part of the pre-registration. Written and committed **before** job `delsim-signal-rl-v2` is filed; its fetch step refuses to run (rc = 9) until this file is on main. No test, threshold, prior or blinding rule of plan v0.11 or amendments 0.12-0.48 changes. Simulation only: no real-data dimuon mass is read, so blinding does not apply. No blinded file (per-file data ntuples, `spectra_*.json`) has been opened.

## 1. Why now

Amendment 0.48 graded validation run 2 (1992-93 stay out, W4 fails). The last validation step before production on 1994-95 is the signal simulation of plan section 4e: DELPHI's own detector simulation (DELSIM, 1994 detector v94c) of a 30.4 GeV dimuon resonance radiated off the b line in Z -> b bbar. It measures DELPHI's dimuon mass resolution near 30 GeV and the signal efficiency of the analysis's own selection, which the 1994-95 limit needs.

## 2. What runs

`jobs/delsim-signal-rl-v2/` = the staged `jobs/delsim-signal-rl-v1/` (2026-11-24, never filed) plus two fixes that the data jobs needed after v1 was staged:

1. **xrdfix 0.1.0** (amendment 0.44), sourced first, so the SKELANA build in stage 6 can link the XRootD-enabled CERNLIB (`-lXrdPosix`). Same file and sha256 (`c816f942...`) as dimu-ntuple-rl-v2/v3 and dimu-val9293-rl-v2.
2. **evcap 0.1.0** (amendment 0.46), sourced in stage 6 right after `run_delsim.sh` writes `PDLINPUT` (that is, after the USER02 swap), so the DELPHI `dump` example's demonstration limit of 10 events is lifted exactly as in dimu-ntuple-rl-v3 and dimu-val9293-rl-v2. Same sha256 (`04ed7c80...`). Without it, `sigana` would see at most 10 of the ~400 simulated events and gates D2-D8 could not be reached.

Unchanged from the staged v1: `delsim/run_delsim.sh` 0.1.0, `gen_signal.py`, `sigana.py` 0.3.0, `test_sigana.py`, `mv2user02s.car`, `analysis/dimusel.py` 0.3.0 and `analysis/btagcal.py`, all read at the staging commit `87504c33`; the run-time REPO line pinned to that commit (so the xkin generator code cannot change); dimusel.py and btagcal.py placed in `/tmp/code` so `dimusel_exact` (gates D5, D8) is computed and the 7 cross-check tests of test_sigana run. Entry through delphi-rootless 0.1.1 (`9f575600`, FATAL pins). NEV = 400 signal events (default of run_delsim.sh), seed 30401, EBEAM 45.594 GeV.

Resources: 1 CPU, 2 GB, 720 minutes, data key `delphi-al9-rootfs` (the image root filesystem cached by the earlier DELPHI jobs).

## 3. Grades (plan v0.11 section 4e, unchanged)

D1 route to the condition database; D2 >= 80 % of reconstructed events matched and median mass within 0.3 GeV; D3 mass resolution 0.25-0.75 GeV; D4 muon-tag efficiency 0.70-0.95; D5 selection fraction 0.35-0.70; D6 1/p resolution 0.0005-0.0015 GeV^-1 at 15-20 GeV; D7 rho_D 0.60-1.05; D8a-d as in the plan. A step not reached is NOT GRADABLE, never a fail. The D-gate priors are those of plan section 4e.

## 4. Mechanics priors (new, information only, written before the run)

- fetch rc = 0 and both entry fixes report READY / LIFTED: 80 %.
- A DELSIM route to the condition data is found (`sim_mode` not `none`): 60 % (the smoke test has never run on this entry).
- `sigana.json` written with >= 100 simulated events read: 45 %.
- If DELSIM cannot reach the condition data on any route, the result is D1 FAIL and D2-D8 NOT GRADABLE; the next step (for example a local copy of the condition data on Inspiron's disk) is then written in a new amendment before any new job.

## 5. Outputs to commit after it runs (to `delsim/results/rl-v2/`)

`out/{fetch.txt, compile.txt, sha256.txt, xrdfix.txt}`, `out/delsim/{status.txt, sigana.json, gen/gen_stats.json, tests_sigana.txt, tests_xkin.txt, code_sha256.txt, title_lines.txt, *.log.tail, smoke_*.errors.txt, sig_V_v94c.mv2ev.txt.gz, sig_V_v94c.mv2pa.txt.gz}` and the job summary. Not committed: the sdst, and `evcap_before.txt` / `evcap_after.txt` (they quote GPL example code).
