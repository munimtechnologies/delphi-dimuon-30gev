# PLAN amendment v0.50: signal simulation rl-v2 graded (D1 pass, D2-D8 not reached); particle-code fix and job delsim-signal-rl-v3

MV2 of Munim, Inc. (mv2@munimtech.com), 2026-12-09. Made with AI agents working in MV2's name; **not yet checked by a physicist**. CC BY 4.0 (text); code Apache-2.0.

Part of the pre-registration. Written and committed **before** job `delsim-signal-rl-v3` runs; its fetch step refuses (rc = 9) until this file and the job's code are on main. No test, threshold, prior or blinding rule of plan v0.11 or amendments 0.12-0.49 changes. Simulation only: no real-data dimuon mass is read. No blinded file (per-file data ntuples, `spectra_*.json`) has been opened.

## 1. Grade of `delsim-signal-rl-v2` (ran 2026-12-08 20:49Z to 2026-12-09 02:12Z, Blade)

Raw outputs: `delsim/results/rl-v2/`.

| Gate (plan 4e) | Result | Evidence |
|---|---|---|
| D1 route to the condition database | **PASS: the default route works** | `/eos/opendata/delphi/condition-data` is listed from inside the image (7 files); the built-in 3-event Z -> mu mu run wrote a short DST in 3 s (`smoke default rc=0`, `sim_mode=default`); the signal pre-run returned 0 |
| D2-D8 | **NOT GRADABLE** (not reached) | the main run stopped at event 66, so no short DST, no ntuple, no `sigana.json` |

What happened in the main run: DELSIM v94c generated, simulated and timed 65 signal events at about one second each (`Time TAKEN by Run Evt. -1001 65 1.00 Sec`), then printed

    UPNACO: invalid value code       PLUN      9010221.0000
    !!!!! ZFATAL reached.

and hung until the script's 18,000 s limit (`sim_rc=124`). 9010221 is the present-day PDG code of the f0(980) meson, which Pythia 8 writes into the event history. DELSIM v94c uses the JETSET 7.4 codes of its time, in which that meson is 10221, so it could not translate the entry.

Mechanics priors of amendment 0.49, scored: fetch rc = 0 with both entry fixes reporting (80 %): fetch rc = 0 and xrdfix READY, but evcap was never reached, so **not met**; a DELSIM route is found (60 %): **right**; `sigana.json` with >= 100 events (45 %): **wrong**.

Other facts worth keeping: all 21 sigana tests passed; 462 events were generated (8 hadronisation failures); the SKELANA stage (xrdfix link, evcap) has still never run on simulated events.

## 2. The fix (job code under `jobs/delsim-signal-rl-v3/`)

1. **fadfix 0.1.0** (`fadfix.py`, 12 tests in `test_fadfix.py`, hook `fadfix_hook.sh`). In the copy of the generated events that DELSIM reads, it rewrites the particle code only for entries that the generator has **already decayed** (K(1) = 11: history lines for hadrons and taus). Rule: five renames to the old code of the same particle (9000111 -> 10111, 9000211 -> 10211, 9010221 -> 10221, 100443 -> 30443, 100553 -> 30553); any other decayed hadron that is not in the JETSET 7.4 table is relabelled as the ground-state hadron with the same quarks. Final particles (K(1) = 1), V0s left for DELSIM to decay (K(1) = 4), documentation lines, and every momentum, mass, vertex and mother/daughter link are untouched, so what reaches the detector is byte-for-byte the same. The generated file used for the truth comparison (`sigana.py --fadgen`) is the original, unmodified one. The job prints every change and a census of all decayed-hadron codes (`fadfix.json`).
2. **simretry 0.1.0** (`simretry.sh`). If the main run again writes no short DST and its log shows DELSIM rejecting another code, that code is added to fadfix's `--force` list (mapped to the ground-state hadron of the same quarks, history lines only) and the same run is repeated, at most 4 times; it stops if a code is rejected twice or the failure is something else. It reads only the simulation log, never a reconstructed quantity.
3. The main run's time limit goes from 18,000 s to 1,800 s (65 events took about 65 s).

Unchanged: `delsim/run_delsim.sh` 0.1.0 and everything else of rl-v2, now with sha256 pins equal to the values rl-v2 printed; NEV = 400, seed 30401, EBEAM 45.594 GeV, so the generated events are the same as in rl-v2. Hooks are inserted by text match and the job stops (rc = 7) if any hook point is not found exactly once.

Does the relabelling touch any gate? D2-D8 use reconstructed tracks and the generated signal muons. The muons, and every particle DELSIM tracks, are unchanged. The only route by which a history label could matter is DELSIM's own truth bank, which this analysis does not read. If any of D2-D8 depends on it in a way we have missed, that is a limit of this route and is stated here in advance.

## 3. Grades and priors

D1-D8 exactly as plan v0.11 section 4e and amendment 0.49 section 3; D1 is already graded above and is not graded again. A step not reached is NOT GRADABLE, never a fail. The D-gate priors stay those of the plan.

New mechanics priors (information only, written before the run):

- fadfix changes at least one code and the main run passes event 66: 85 %.
- A short DST is written (with or without retries): 60 %. At least one retry is needed: 45 %.
- The SKELANA stage builds and evcap reports LIFTED: 60 % (given a short DST).
- `sigana.json` with >= 100 simulated events read: 40 %.

## 4. Resources and outputs

1 CPU, 1.5 GB, 420 minutes, data key `delphi-al9-rootfs`. To commit afterwards (to `delsim/results/rl-v3/`): the list of amendment 0.49 section 5 plus `fadfix.json`, `fadfix.txt`, `fadfix_retry*.json`, `main_before_retry*.log.tail` and `tests_fadfix.txt`. Not committed: the short DST, `evcap_before.txt` / `evcap_after.txt`, DELPHI's own scripts and title files.

## 5. What comes after

If D2-D8 are graded: the measured mass resolution and efficiency go into the 1994-95 production plan (a later amendment, before any production job). If the simulation still fails for a new reason: that reason is written down before any further job.
