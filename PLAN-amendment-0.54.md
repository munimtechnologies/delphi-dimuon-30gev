# PLAN amendment v0.54: the 1994 production (section 4h) is filed; V1-V5 status; muon-tag data check M1; job dimu-y94-prod-v1

MV2 of Munim, Inc. (mv2@munimtech.com), 2026-12-12. Made with AI agents working in MV2's name; **not yet checked by a physicist**. CC BY 4.0 (text); code Apache-2.0.

This amendment is written and committed **before** the production job runs and before any production number exists. It files the 1994 production of plan v0.11 section 4h through the rootless route, fixes how each production gate is read where the plan leaves a choice open, settles the prerequisites of 4h, and adds one new check (M1) for the open item of amendment 0.53 section 3. No threshold, prior, selection or blinding rule of v0.11 is changed. 1992-93 stay out (amendment 0.48, W4). 1995 (Y13716) follows in a later amendment, after the 1994 pass has returned.

## 1. Prerequisites of section 4h

Section 4h says production is filed only after V1-V5 (4d) pass or their failures are understood, and after `dimusel-tests-v2` passes. Neither was ever recorded as graded for 1994. They are graded here from the 1994 validation slice that `dimu-ntuple-rl-v3` read (6 files of Y13709, 4 KK2f files; `analysis/results/ntuple-rl/v3/ntuple/validation_val.json`, public since amendment 0.47), as far as that file allows.

| Gate | Value (validation_val.json) | Grade |
|---|---|---|
| V1, build | SKELANA job with MV2's USER02 built and ran (rl-v3, N1) | **PASS** |
| V1, "IHAD4 > 0 for most events with NCTR4 >= 5" | the file holds only marginal counts (19,372 events with IHAD4 > 0 and 20,168 with NCTR4 >= 5, of 88,566), which do not give the fraction asked | **graded in production** (exact count, section 3); "most" is read as more than 50 % |
| V2 | Z -> mu mu median 90.12 GeV (n = 1,456) | **PASS** (as N3) |
| V3 | mean per 0.1 GeV bin, any tag: 3.0-3.2 GeV 6.0 (8 + 4 pairs) against 3.75 in the sidebands 2.5-2.9 and 3.3-3.7 GeV (30 pairs in 8 bins); standard tag 2.5 against 0.125 | **PASS** (same per-bin reading as amendment 0.48) |
| V4a | hadronic events with QBTPRP(3) < 0.01: data 0.2008, KK2f 0.1999 (ratio 1.004) | **PASS** |
| V4b | see below | **graded in production** |
| V5 | median abs(d0) of muon candidates: data 0.0231 cm, KK2f 0.0077 cm | **PASS** (both below 0.1 cm) |

V4b, information only. The plan asks for "muon-tagged tracks above 2 GeV per hadronic event". `validate.py` counts muon-tagged tracks above 2 GeV in **all** events that carry particle lines (data 11,916; KK2f 3,512). Per IHAD4 > 0 event that is 0.615 in data and 0.306 in simulation (ratio 2.0), but the data numerator contains non-hadronic events that the pure Z -> q qbar simulation lacks (the 1,456 Z -> mu mu pairs alone give at least 2,912 tagged tracks; tau pairs, two-photon and cosmic muons add more). The file therefore does not measure V4b as defined. The production job computes it with the hadronic restriction (tracks in IHAD4 > 0 events, per IHAD4 > 0 event), window 1/1.3 to 1.3.

`dimusel-tests-v2` (filed 2026-11-17, never run) is replaced by step 2 of the production job: the frozen `test_dimusel` and `test_btagcal` (plus `test_prodana`) run on the fetched code before any data is read, and a failure stops the job.

**Hold rule.** If V1 or V4b fails in production, every production result (B1-B4, P1-P7, D7, M1) is still computed and committed, but held: none enters plan v1.0 until a later amendment explains the failure, as section 4d requires.

## 2. The job: `dimu-y94-prod-v1`

One sealed CPU job (python:3.12, 1 CPU, 1.25 GB, 720 min, data volume `delphi-al9-rootfs`), code in `jobs/dimu-y94-prod-v1/`:

1. `fetch.sh` 0.1.0: order guard (this amendment and the shipped `inner_prod.sh`, `prodana.py`, `test_prodana.py` must be on main), then every file from a fixed commit: the rootless entry, xrdfix 0.1.0 and evcap 0.1.0 with the sha256 pins of `delsim-signal-rl-v5`; `run_ntuple.sh` 0.3.0, `mv2user02.car`, `validate.py` with the pins of `dimu-ntuple-rl-v3`; `dimusel.py` 0.3.0 and `btagcal.py` 0.2.0 with the pins of `delsim-signal-rl-v5` (commit 87504c33), their tests and the five hemisphere configs from the same commit. The analysis code goes to `/work/ana`, so `run_ntuple.sh` does not run it inside the DELPHI image.
2. Unit tests (above).
3. `inner_prod.sh` 0.1.0 inside the DELPHI image (the `dimu-ntuple-rl-v3` entry: xrdfix, evcap hook): `run_ntuple.sh` with the switches of `prod/templates/README.md`: slices y94s01-y94s08 (`DATA_DIRS="Y13709 Y13710"`, `DATA_STRIDE=1`, `NDATA=54`, `DATA_START=1, 55, ..., 379`, 429 files; slice 8 holds 51), then y94mc01 (KK2f v94c, 91.25 GeV, `MC_STRIDE=1`, `NMC=80`), all with `PERIOD=y94`, `KEEP_GZ=1`. Expected time from rl-v3 (about 40 s per data file, 20 s per simulation file): about 5.5 h.
4. `prodana.py` 0.1.0 in the python container: `btagcal.py` per slice and `--combine`, `btagcal.py --sample mc` on y94mc01, `dimusel.py` (default config) per slice and on y94mc01 for the cut flows, one counting pass for V1, V4b and M1, then the gates below; then, while time is left (690 min after the job starts), `dimusel.py` per slice for the five hemisphere configs, combined per config, and P4.

Committed afterwards: `fetch.txt`, `sha256.txt`, the test outputs, `rootless.txt`, every slice's `runs.txt`, and `/out/grade/` (btagcal count files, which hold only event-level counts, their logs, and `grade_prod94.json`). Never opened or committed while blind: the per-file data ntuples and every `spectra_*.json`.

## 3. How each gate is read (fixed now)

- **w_h (4g):** log-linear crossing of the data event-level b efficiency (`event_eff_b`, rho_b = 0) through 0.38 on btagcal's ten-point grid. If there is more than one crossing, w_h is the smallest and B1 requires all of them inside 1e-4 to 1e-2. No crossing: B1 FAIL, B2-B4 and D7 not gradable.
- **Grid point (4h):** of the five spectrum configs (1e-2, 3e-3, 1e-3, 3e-4, 1e-4), the one closest to w_h in log(w); a tie goes to the smaller w.
- **B2:** at w_h, as the plan says (purity interpolated log-linearly); the grid-point value is reported too.
- **B3, B4:** the plan does not say at which w. Both readings (grid point and w_h) are computed; one verdict is given only if they agree, otherwise both are reported. B3 compares data with the KK2f slice through the same btagcal method.
- **P1:** denominator = the 1994 file listing (429 expected); a listed file that never ran counts as a failure.
- **P2, P7:** N_had = the "hadronic" count of the `dimusel.py` cut flow (plan 5f), summed over slices; btagcal's identical selection count is reported beside it. P2 window 1.02M-1.38M; P7: N_Z = N_had / eff_had within 1.232M-1.568M.
- **P3:** per slice, the fraction of hadronic events with at least one hemisphere tagged at the grid point (btagcal counts), binomial errors, chi2/dof around the weighted mean below 2. The QBTPRP(3) event-word tag rate is reported as information.
- **P4:** every data spectrum written (per slice default, per slice per config, combined): every bin of every blinded category that overlaps 26-35 GeV is null, and the file says it is blinded. Only null-ness is read; no bin content is written or printed.
- **P5:** not applicable (1992-93 out).
- **P6:** eff_had = hadronic / events in the `dimusel.py` cut flow of the KK2f slice, window 0.78-0.92. If P6 or P7 fails, N_exp is not computed (plan 5f).
- **D7 (4e):** rho_D = `tag_eff_selected` at the grid point (amendment 0.53 section 4: 1e-2 0.672, 3e-3 0.613, 1e-3 0.554, 3e-4 0.480, 1e-4 0.435) divided by the 1994 data eps at the same grid point (btagcal `event_eff_b`, rho_b = 0), window 0.60-1.05.

## 4. New check M1: does the simulation tag muons too readily?

Amendment 0.53 found a simulated loose muon-tag efficiency of 0.974 for signal muons and left open a comparison with data. A tag-and-probe measurement in Z -> mu mu is not possible with this ntuple: particle lines are written only for events with at least two lepton candidates, so an untagged probe muon is never stored. M1 therefore compares data with the same-version simulation (KK2f v94c, which also models b and c semileptonic decays):

R_mu = (selected loose-tagged muons per hadronic event, data) / (the same, KK2f), with the analysis's own muon selection (`dimusel.lepton_ok` with the default cuts: p > 2.5 GeV, abs(cos theta) < 0.95, abs(d0) < 0.2 cm, abs(z0) < 1.0 cm, any MUCAL2 tag) and hadronic events as in `dimusel` (IHAD4 > 0, NCTR4 >= 5, abs(cos thrust) <= 0.866). No pair is formed and no mass is computed.

- 0.90 <= R_mu <= 1.10: **PASS**; eff_sel is used unchanged, with a relative systematic of 2 abs(1 - R_mu) on N_exp.
- R_mu < 0.90: **FAIL (low)**; eff_sel is multiplied by R_mu^2 in N_exp, with a relative systematic of 1 - R_mu^2.
- R_mu > 1.10: **FAIL (high)**; eff_sel unchanged (more tagged muons in data cannot be explained by a too-high simulated efficiency of 0.974), relative systematic 2(R_mu - 1).

The fraction of loose tags that also pass the "standard" level is reported for data and simulation (information). Limit: R_mu mixes tagging efficiency, fake tags and the modelled heavy-flavour semileptonic rates (known to a few per cent), so it is a coarse check, not a measurement of the tag efficiency.

## 5. Blinding

Unchanged. The job forms no pair mass outside `dimusel.py`, which writes the 26-35 GeV bins of every blinded data category as null. `prodana.py` keeps only the five hadronic-selection counters of the dimusel cut flows (events, ihad4, nctr4, thrust, hadronic); no other cut-flow word is read, written or printed.

## 6. Inputs carried forward (amendment 0.53 section 4, unchanged)

Mass resolution at 30 GeV sigma = 0.486 GeV; eff_sel = 0.6775 +- 0.0234 (bracket 0.671-0.681); A_gen = 0.8975; the signal tag efficiencies per grid point listed under D7.

## 7. Priors (information, written before the run)

The job completes within 720 min: 65 %. P1 passes: 85 %. V1 passes: 90 %. V4b passes: 55 %. M1 passes: 45 %. B1 passes: 70 %. B2 passes at w_h: 60 %. B3 passes in both readings: 50 %. B4 passes in both readings: 80 %. P2 passes: 70 %. P3 passes: 60 %. P4 passes: 97 %. P6 passes: 80 %. P7 passes: 60 %. D7 passes: 30 % (if eps at the grid point is near 0.38, the signal's 0.48-0.67 gives rho_D above 1.05).

## 8. What comes next

1. Grade `dimu-y94-prod-v1` in amendment 0.55 (all gates above; committed results).
2. 1995 (Y13716, 246 files, KK2f v95d) through the same scripts, with its own period label, in a later amendment.
3. Then plan v1.0 (frozen selection and working point, background model, N_exp) and only then the unblinding of the 26-35 GeV window in b-tagged events.
