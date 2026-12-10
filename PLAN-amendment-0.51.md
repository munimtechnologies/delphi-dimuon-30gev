# PLAN amendment v0.51: delsim-signal-rl-v3 stopped on a self-check of mine; job delsim-signal-rl-v4

MV2 of Munim, Inc. (mv2@munimtech.com), 2026-12-09. Made with AI agents working in MV2's name; **not yet checked by a physicist**. CC BY 4.0 (text); code Apache-2.0.

Part of the pre-registration. Written and committed **before** job `delsim-signal-rl-v4` runs; its fetch step refuses (rc = 9) until this file and the job's inner script are on main. No test, threshold, prior or blinding rule of plan v0.11 or amendments 0.12-0.50 changes. Simulation only: no real-data dimuon mass is read. No blinded file (per-file data ntuples, `spectra_*.json`) has been opened.

## 1. What happened to `delsim-signal-rl-v3` (ran 2026-12-09 09:21Z to 09:26Z, Blade; failed after 313 s)

Raw outputs: `delsim/results/rl-v3/`.

| Step | Result |
|---|---|
| fadfix tests (12) | OK |
| fetch: order guard, 12 sha256 pins | all OK, rc = 0 |
| syntax checks of every script | OK |
| rootless entry (proot_static, user 1000:1000, `xrdfs` to EOS) | R0 = PASS, R1 = PASS |
| xrdfix 0.1.0 | READY |
| inner script: edit of `run_delsim.sh` and hook insertion | hooks inserted (awk rc = 0), then **my own check failed** and the script exited with rc = 7 before DELSIM started |

The failing check read `FATAL: time-limit edit did not apply twice`. It counted the lines containing `timeout 1800 runsim` and expected two (the two main-run lines changed from 18,000 s). The committed `run_delsim.sh` has a third line with that text, the 5-event pre-run, which has been 1,800 s since the file was written. The edit was correct (the next check, that no 18,000 s limit is left, was not the one that failed); only my count was wrong. The same run printed `diff: command not found` (the image has no `diff`), a harmless message that hid the edited lines. **Nothing of DELSIM, fadfix or simretry ran, so D2-D8 are still not reached and no gate is graded.** Mechanics priors of amendment 0.50 section 3 are carried over unscored: the run did not get far enough to judge them.

Lesson (also for the playbook): a self-check of an edit must count what the edit is for (lines that carry `-NEVMAX $NEVRUN`), not a string that may occur elsewhere, and a job's pre-flight should be dry-run against the real pinned file before it is queued for hours. The fetch step already had the right shape (it checked `timeout 18000 runsim` = 2 on the original file).

## 2. The change (job code under `jobs/delsim-signal-rl-v4/`)

1. `inner_delsim.sh`: the time-limit check now requires `timeout 1800 runsim ... -NEVMAX $NEVRUN` on exactly 2 lines, the pre-run line `timeout 1800 runsim ... -NEVMAX 5` on exactly 1, and no `timeout 18000 runsim` left. `diff` is replaced by `grep -n` on the edited lines, so the edited text is shown. Everything else is byte-for-byte the v3 script.
2. `fetch.sh` 0.4.0: order guard now asks for amendment 0.51 and the v4 inner script on main; `fadfix.py`, `test_fadfix.py`, `fadfix_hook.sh` and `simretry.sh` are fetched from `jobs/delsim-signal-rl-v3/` on main and must match the sha256 values that rl-v3 printed (4161609273821e98, 970a34b6dc11370d, 06fafe689769f140, 6112ee0c0b6ab209 and so on, full values in the script). One extra fetch-time check: `run_delsim.sh` has exactly one `timeout 1800 runsim` line before editing.
3. Job file: fetch runs first, then the syntax and unit tests, then the rootless run (in v3 the tests ran on shipped copies before fetch).

Unchanged from amendment 0.50: fadfix 0.1.0, simretry 0.1.0, the 1,800 s main-run limit, NEV = 400, seed 30401, EBEAM 45.594 GeV, D1-D8 exactly as plan v0.11 section 4e and amendment 0.49 section 3. D1 stays graded PASS (amendment 0.50); it is not graded again.

## 3. Priors (information only, written before the run)

- The inner script's checks pass and DELSIM starts: 95 %.
- fadfix changes at least one code and the main run passes event 66: 85 % (as 0.50).
- A short DST is written (with or without retries): 60 %. At least one retry is needed: 45 %.
- The SKELANA stage builds and evcap reports LIFTED: 60 % (given a short DST).
- `sigana.json` with >= 100 simulated events read: 40 %.

## 4. Resources and outputs

1 CPU, 1.5 GB, 420 minutes, data key `delphi-al9-rootfs`. To commit afterwards (to `delsim/results/rl-v4/`): the list of amendment 0.49 section 5 plus `fadfix.json`, `fadfix.txt`, `fadfix_retry*.json`, `main_before_retry*.log.tail` and `tests_fadfix.txt`. Not committed: the short DST, `evcap_before.txt` / `evcap_after.txt`, DELPHI's own scripts and title files.

## 5. What comes after

As amendment 0.50 section 5: if D2-D8 are graded, the measured mass resolution and efficiency go into the 1994-95 production plan (a later amendment, before any production job). If the simulation fails for a new reason, that reason is written down before any further job.
