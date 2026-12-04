# PLAN amendment v0.47: gates N3 and N4 graded PASS (dimu-ntuple-rl-v3, dimu-n4mc-rl-v1); evcap 0.1.0 works; next jobs

MV2 of Munim, Inc. (mv2@munimtech.com), 2026-12-04. Made with AI agents working in MV2's name; **not yet checked by a physicist**. CC BY 4.0 (text); code Apache-2.0.

Part of the pre-registration. Written **after** `dimu-ntuple-rl-v3` and `dimu-n4mc-rl-v1` finished and before any further DELPHI job is filed. No test, threshold, prior or blinding rule of plan v0.11 or amendments 0.12-0.46.1 changes. No dimuon mass above 5 GeV in hadronic DELPHI data events has been computed or looked at: `validate.py` reports `blind_pairs_not_computed: 649` for the v3 data slice, and the per-file ntuples (`*.ev.txt.gz`, `*.pa.txt.gz`) have not been opened and are not committed.

## 1. dimu-ntuple-rl-v3 (Dell, 2026-12-03 23:26-23:46 UTC, 1,212 s, peak 0.4 GB)

All seven fetched files matched their FATAL pins (`fetch rc=0`), syntax checks passed (`syntax rc=0`), `XRDFIX: version=0.1.0 result=READY`, **`EVCAP: version=0.1.0 result=LIFTED files=dump.car lines=1`**, `run_ntuple rc=0`, `inner rc=0`. The 10-event limit is gone: the six 1994 data files gave 14,957 / 17,084 / 14,827 / 13,963 / 13,882 / 13,853 events (88,566 in total) and the four KK2f Z -> q qbar files 3,000 / 2,999 / 3,000 / 3,000 (`runs.txt`).

| id | statement (amendment 0.35) | prior (0.46) | grade | evidence (`analysis/results/ntuple-rl/v3/ntuple/validation_val.json`) |
|---|---|---|---|---|
| N0 | image unpacked, shell runs inside | | PASS (again) | `inner rc=0` |
| N1 | SKELANA job with MV2's USER02 builds | | PASS (again) | `run_ntuple rc=0` |
| N2 | >= 4 of 6 data and >= 2 of 4 simulation files read with events > 0 | | PASS (again) | 6 of 6 and 4 of 4 |
| N3 | Z -> mu mu in data: >= 20 pairs, median 88-94 GeV | 75 % given LIFTED | **PASS** | `data.zmumu.n = 1456`, quantiles (10 / 50 / 90 %) 48.34 / **90.12** / 133.96 GeV |

## 2. dimu-n4mc-rl-v1 (Dell, 2026-12-04 06:06-06:19 UTC, 745 s)

Same pins and wrappers (`fetch rc=0`, `syntax rc=0`, XRDFIX READY, **EVCAP LIFTED**). `N4SRC: record=81309 dir=Y13734 listed=182 pos=155 next=Y13734.156.al`: the two DYMU3 files were found adjacent, as amendment 0.46.1 requires, and both LONG DST files were read by the DELPHI `dump` example (15,836 and 13,837 events, `rc=0`). This is the first time this route has read LONG DSTs.

| id | statement (0.35; sample of 0.46.1) | prior (0.46.1) | grade | evidence (`analysis/results/n4mc-rl/v1/ntuple/validation_n4mc.json`, key `data.zmumu`) |
|---|---|---|---|---|
| N4 | Z -> mu mu in simulation: >= 20 pairs, median 88-94 GeV | 55 % overall | **PASS** | `n = 25336`, quantiles (10 / 50 / 90 %) 83.89 / **91.08** / 95.08 GeV |

**N0-N4 have now all passed.** Under amendment 0.46 section 4, DELPHI data may enter a physics test once the remaining steps of the plan (validation run 2 and the signal simulation, below) are done; the blinding rules stay as they are until the plan's unblinding step.

## 3. Information only (not graded; noted before anything else is filed)

The data and simulation Z -> mu mu mass distributions differ much more than the medians show. From the two JSON files above (2-GeV bins, 60-110 GeV):

| | pairs | inside 60-110 GeV | inside 88-94 GeV | 10 % / 90 % quantiles |
|---|---|---|---|---|
| 1994 data, 6 short-DST files (v3) | 1,456 | 1,041 (71.5 %) | 536 (36.8 %) | 48.3 / 134.0 GeV |
| DYMU3 simulation, 2 LONG DST files (n4mc) | 25,336 | 24,801 (97.9 %) | 16,295 (64.3 %) | 83.9 / 95.1 GeV |

In data, one pair in ten has a reconstructed mass above 134 GeV, far above the collision energy (about 91 GeV), and the peak is broader. A simulation of e+e- -> mu+mu- has no cosmic-ray muons, no tau pairs, no two-photon events and no hadronic background, and the two samples are different DST types (short vs. LONG), so a difference is expected; how much of it is momentum mismeasurement is not known. It matters for the 30 GeV search, which needs the dimuon mass resolution and its tails near 30 GeV in hadronic events. Nothing is changed here: the plan's own mass-resolution measurement (signal simulation, D3) and the 1992/1993 validation (W1-W5) are where this gets tested. We record it now, before those jobs run, so that a later finding about resolution tails cannot be presented as unforeseen.

## 4. Next jobs (unchanged analysis files, cuts and gates)

As amendment 0.46 section 4 set out: the staged `dimu-val9293-rl-v1` (validation run 2, plan section 4j, gates W1-W5) and `delsim-signal-rl-v1` (signal simulation, plan section 4e, gates D1-D8) are re-staged as `-rl-v2` with xrdfix 0.1.0 and evcap 0.1.0 added, because both build from the same DELPHI example and would otherwise hit the same link error and the same 10-event limit. Each re-staged job is committed to `jobs/<name>/` before it is filed. Neither changes any analysis file, cut, gate or blinding rule.

**`dimu-val9293-rl-v2` (committed and filed with this amendment, `jobs/dimu-val9293-rl-v2/`).** It runs the staged `val9293/run_val9293.sh` from commit `0b674847` inside the DELPHI image through delphi-rootless 0.1.1, with three run-control changes, all made in a private copy by `inner_val9293.sh` and printed by the job: (1) `xrdfix.sh` 0.1.0 is sourced first; (2) the analysis files that `run_val9293.sh` downloads (`run_ntuple.sh` 0.3.0, `mv2user02.car`, `validate.py`, `dimusel.py` 0.3.0, `btagcal.py` 0.2.0, the hemisphere configs) are read at commit `5daccc46` (the commit whose files v3 used) instead of `main`, so they cannot change between filing and running; its own version guard still applies; (3) one line after the step that writes `/tmp/run_ntuple.sh` runs `hook_evcap.sh`, which inserts `source /work/evcap.sh` after the USER02 swap by the same rule v3 used (exit 7 if the hook point is missing). `fetch.sh` 0.2.0 FATAL-pins the rootless files, xrdfix (`c816f942...`) and evcap (`04ed7c80...`, the hash v3 printed), records the hash of `run_val9293.sh`, and exits 9 unless this amendment is on main. Gates W1-W5 of plan section 4j are unchanged, with one clarification fixed now: W3's 1994 reference (median muon |z0|) is taken from `dimu-ntuple-rl-v3` (`analysis/results/ntuple-rl/v3/ntuple/validation_val.json`, `muon_abs_z0_q[1]`), because `dimu-ntuple-rl-v1`, named in the staged README, read only 10 events per file. `delsim-signal-rl-v2` follows in a later amendment.

## 5. Files

`analysis/results/ntuple-rl/v3/` and `analysis/results/n4mc-rl/v1/`: job summary, fetch/compile/sha256 logs, `rootless.txt`, `xrdfix.txt`, `runs.txt`, the validation JSON, and diagnostics. Not committed: the per-file ntuples (data, kept blind), `dump.cra.orig`, `evcap_before.txt` / `evcap_after.txt` and `user02_orig_head.txt` (they quote GPL example code).
