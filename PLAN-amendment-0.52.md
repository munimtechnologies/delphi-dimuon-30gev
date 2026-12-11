# PLAN amendment v0.52: DELSIM ran for the first time and hung inside event 69; job delsim-signal-rl-v5

MV2 of Munim, Inc. (mv2@munimtech.com), 2026-12-11. Made with AI agents working in MV2's name; **not yet checked by a physicist**. CC BY 4.0 (text); code Apache-2.0.

Part of the pre-registration. Written and committed **before** job `delsim-signal-rl-v5` runs; its fetch step refuses (rc = 9) until this file and the job's code are on main. No test, threshold, prior or blinding rule of plan v0.11 or amendments 0.12-0.51 changes, except the one new rule in section 3 for a case no earlier text foresaw. Simulation only: no real-data dimuon mass is read. No blinded file (per-file data ntuples, `spectra_*.json`) has been opened.

## 1. What happened to `delsim-signal-rl-v4` (ran 2026-12-10 02:43Z, Blade)

Raw outputs: `delsim/results/rl-v4/`.

| Step | Result |
|---|---|
| fetch: order guard, 16 sha256 pins | all OK, rc = 0 |
| unit tests and syntax checks | OK |
| rootless entry (proot_static, user 1000:1000, `xrdfs` to EOS) | R0 = PASS, R1 = PASS |
| inner script: edits and the three hooks | OK ("main-run limits 1800 s on 2 lines, pre-run line unchanged") |
| event generation | 462 signal events written |
| DELSIM built-in smoke test | rc = 0 in 3 s, short DST 61,440 bytes |
| fadfix 0.1.0 | OK: 7 codes of already-decayed hadrons rewritten in 462 events (9010221 -> 10221 three times, 100443 -> 30443 three times, -4124 -> -4122 once), none unmapped |
| 5-event pre-run | rc = 0 |
| main DELSIM run (400 events asked) | **68 events simulated in about 75 s (0.5 to 1.9 s each); event 69 started at 02:47:24 and nothing more was written to the log; killed by the 1,800 s limit (rc = 124)** |
| simretry 0.1.0 | no rejected particle code in the log, so no retry |
| short DST, SKELANA ntuple, `sigana.json` | none |

So the particle-code problem of rl-v2 (event 66) is solved: the run passed events 66 to 68. The new stop is different in kind: DELSIM stopped making progress inside one event. **D2-D8 are still not reached and no gate is graded.** D1 stays PASS (amendment 0.50).

Priors of amendment 0.51, scored (information only): "the inner checks pass and DELSIM starts" (95 %): held. "fadfix changes at least one code and the main run passes event 66" (85 %): held. "A short DST is written" (60 %): did not hold. "At least one retry is needed" (45 %): no retry ran (the hook only knew rejected codes). "`sigana.json` with at least 100 events" (40 %): did not hold. The SKELANA prior was not reached.

## 2. The change (job code under `jobs/delsim-signal-rl-v5/`)

1. `fadskip.py` 0.1.0 (tests in `test_fadskip.py`): removes one event record from a FADGEN file and, in the same call, from the unmodified generator file that `sigana.py` reads as truth, after checking that the record is the same event in both (every field equal except the particle code, which fadfix may have rewritten). It writes the removed event out as text (`hang_event_<k>.txt`: every entry's status, code, links, four-momentum, mass and vertex) and keeps each remaining event's original number in a side file. No other event is touched.
2. `simretry2.sh` (simretry 0.2.0) replaces `simretry.sh`. Its handling of rejected particle codes is that of 0.1.0. New: if the main run was killed by its time limit **and** its log had not grown for at least 300 s **and** the last event that started is exactly the one after the last that finished, that event is removed with fadskip and the same run is repeated from the start. At most 6 events are removed. A run that hits the limit while its log is still growing is slow, not hung: nothing is removed and nothing is repeated.
3. `inner_delsim.sh`: sources `simretry2.sh` at the same hook point; three extra pre-flight checks (simretry version, fadskip present, hook inserted once). `fetch.sh` 0.5.0: order guard for this amendment and the four shipped files; all other pins unchanged. The job is pinned to the Blade, where the event rate is known (about 1 s per event), so 400 events fit the 1,800 s limit several times over.

Unchanged: fadfix 0.1.0, the 1,800 s limit of each run, NEV = 400, seed 30401, EBEAM 45.594 GeV, D1-D8 exactly as plan v0.11 section 4e and amendment 0.49 section 3.

## 3. The one new rule: what a removed event means for the gates

No earlier text says what to do with an input event the simulation cannot process. Written now, before any reconstructed quantity exists:

- Removed events are taken out of the simulated file and the truth file alike, so DELSIM still simulates 400 events and `sigana.py` (unchanged) matches reconstructed to generated events as before. Every fraction it reports has those 400 events as its base.
- D2, D3, D4 and D6 are graded on `sigana.json` as written.
- D5 (signal efficiency between 0.35 and 0.70) is graded on `sigana.json`'s value and also bracketed: with k removed events, the efficiency is recomputed over 400 + k events counting all k as failing and all k as passing. If the verdict (inside or outside the window) is the same for both ends of the bracket it stands; if not, D5 is graded UNCLEAR. With k <= 6 the bracket is at most 1.5 percentage points wide.
- If a seventh event hangs, or the stop cannot be attributed to one event, the run ends without a short DST and no gate is graded.
- The removed events' particle lists are published. Whether they share a feature (a particle type, a vertex, a momentum) is reported as information; any fix that would keep such events is a later amendment.

## 4. Priors (information only, written before the run)

- DELSIM starts again and reaches event 68: 95 %.
- The stop at event 69 repeats and simretry 0.2.0 removes that event: 85 %.
- A short DST is written after at most 6 removals: 55 %. Exactly one removal is enough: 30 %.
- The SKELANA stage builds and evcap reports LIFTED: 60 % (given a short DST).
- `sigana.json` with at least 100 simulated events read: 35 %.

## 5. Resources and outputs

1 CPU, 1.5 GB, 420 minutes, Blade, data key `delphi-al9-rootfs`. To commit afterwards (to `delsim/results/rl-v5/`): the list of amendment 0.51 section 4 plus `fadskip.txt`, `fadskip_<k>.json`, `hang_event_<k>.txt` and `main_before_drop<k>.log.tail`. Not committed: the short DST, `evcap_before.txt` / `evcap_after.txt`, DELPHI's own scripts and title files.

## 6. What comes after

As amendment 0.50 section 5: if D2-D8 are graded, the measured mass resolution and efficiency go into the 1994-95 production plan (a later amendment, before any production job). If the simulation fails for a new reason, that reason is written down before any further job.
