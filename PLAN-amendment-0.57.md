# PLAN amendment v0.57: the 1995 production `dimu-y95-prod-v1`, and grading both periods at the 0.56 working point

MV2 of Munim, Inc. (mv2@munimtech.com), 2026-12-16. Made with AI agents working in MV2's name; **not yet checked by a physicist**. CC BY 4.0 (text); code Apache-2.0.

This amendment files the 1995 production that amendment 0.56 section 4 called for. It is written **before** the job runs and before any 1995 number exists. No threshold of v0.11 or of amendments 0.48-0.56 changes. No spectrum, sideband or 26-35 GeV bin has been read. The 1994 numbers below come from the committed files of amendment 0.55 (commit 96d1f98b), and they were already seen. Everything said about 1994 is **post hoc**. Everything said about 1995 is a blind prediction.

## 1. The job

| Item | Setting |
|---|---|
| Data | `Y13716` (CERN record 81502, 246 files `Y13716.<N>.al`, 21.2 GB, 3,661,917 events of all classes, 89-94 GeV) in five slices `y95s01`-`y95s05` (50 files each; the last slice holds 46) |
| Simulation | KK2f Z -> q qbar, `MC_VERSION=v95d`, 91.25 GeV, 80 files (`kk2f4146_qqpy_91.25_60001`...; CERN record 81619). The job prints the MC version line, the first and last file, and the list of energy directories |
| Route | identical to `dimu-y94-prod-v1`: delphi-rootless 0.1.1, xrdfix 0.1.0, evcap 0.1.0, run_ntuple 0.3.0, mv2user02.car, validate.py, dimusel 0.3.0, btagcal 0.2.0, same commits and the same FATAL sha256 pins |
| New code | `jobs/dimu-y95-prod-v1/`: `fetch95.sh` 0.1.0, `inner_prod95.sh` 0.1.0, `prodana.py` 0.2.0 + `test_prodana.py`, `pointgrade.py` 0.1.0 + `test_pointgrade.py` |
| Order guard | the job reads main at one commit (printed), refuses (rc 9) until this file and its three shipped files are there, and takes `inner_prod95.sh`, `prodana.py` and `test_prodana.py` from that same commit |
| Resources | 1 CPU, 2 GB (the 1994 job hit its 1.25 GB cap without failing a step), 720 min; data volume `delphi-al9-rootfs` |
| Output order | grades and logs go to `/out/a_grade/` and `/out/a_logs/`, blinded spectra to `/out/b_spectra/`, and the ntuples last. The 1994 job returned only about 1,300 of its ~1,600 output files, and its combined per-config spectra were **not** among them. After grading, the job copies the ntuples to the data volume (`/data/mv2-ntuples/dimu-y95-prod-v1/`) for later jobs and removes them from `/out` only if the copy count matches |

**prodana 0.2.0** is the draft of 2026-12-13, committed unchanged. Its period table labels the 1995 entry `"0.56 (draft)"`. That label was written before amendment 0.56 took that number for the working-point rule, and the entry is the one this amendment fixes. Its own P3 field for 1995 reads INFO, as drafted. The graded P3 for both periods is the one `pointgrade` computes (section 2), as amendment 0.56 section 4 requires.

## 2. What is graded, and how

**prodana 0.2.0 (`--period y95`)** grades V1, V4b and M1 (4d, 0.54), B1 (4g), P1, P2, P4 and P6 (4h, 1995 windows below), and writes btagcal per slice, combined and on KK2f, plus the five hemisphere-config spectra (blinded). P7 has no 1995 window in the plan, so it is reported as INFO. N_Z,1995 = N_had / eff_had is computed all the same.

**pointgrade 0.1.0** applies amendment 0.56 to **each** period separately: 1994 from the committed files and 1995 from this job.
1. The working point follows 0.56 section 1. If the event-level b efficiency at the tightest btagcal point is above 0.38, the chosen config is 1e-4. If it is below 0.38 at the loosest point, the chosen config is 1e-2. Otherwise the first crossing is used, with the config nearest in log(w).
2. B2, B3 (rho_b 0 and 0.03), B4, D7 and P3 are graded at the chosen config. P3 uses the primary definition (n10 + n01 + n11) / N, with the event-word count reported as information. The literal "at w_h" reading is NOT GRADABLE when w_h is off the grid.
3. sigma_p is taken from each period's M1 grade, and R_mu is reported split into standard-level and loose-only tags (information). sigma_N = sum_p sigma_p S_D(p) eps_D(p) / sum_p S_D(p) eps_D(p).
4. N_exp follows plan 5f in both ALEPH readings, per period and combined: R_A = 32.31 / (N_had,A / 0.9748) / (0.8975 x 0.86^2 x 0.38), with N_had,A = 1.9M (nominal) or 2.2M (low). S_D = R_A N_Z,D eff_sel,D, with eff_sel,D = 0.6775 (amendment 0.53) times the M1 eff_sel scale. N_T = S_D eps_D, and N_U = N_T (1 - eps_D rho) / (eps_D rho). A period whose results are held (V1/V4b) or whose N_exp is held (P6/P7) is left out of the sums, and the job says so.

**1995 gate windows (fixed now).**

| Gate | 1995 rule |
|---|---|
| P1 | files run without error / files listed (246 expected), at least 0.97 |
| P2 | hadronic events, all energies, 0.45M-0.65M (plan 4h, unchanged) |
| P3 | graded, primary definition at the chosen config, chi2/dof below 2 across the five slices (0.56 section 4) |
| P6 (new for 1995) | eff_had from the v95d 91.25 GeV KK2f, 0.78-0.92 (the 1994 window) |
| P7 | INFO (the plan sets no 1995 window) |
| V1, V4b, M1 | as for 1994 (4d, 0.54); the hold rule of 0.54 applies to 1995 on its own |
| B1-B4, D7 | from 1995 data alone (4h "that period's w_h"), by the 0.56 rule |

**Off-peak data.** Part of the 1995 data was taken off the Z peak (the record lists 89-94 GeV), and the open data hold no off-peak q qbar simulation for 1995 (only tau pairs at 89.437, 91.309 and 92.964 GeV). The 91.25 GeV eff_had is applied to all 1995 data. N_exp is normalised to the measured hadronic count, so a signal that scales with the hadronic cross-section is counted correctly at every energy. The remaining approximation is the small energy dependence of the hadronic selection efficiency, which we state as a limit and do not correct.

## 3. 1994 at the chosen point: values the job must reproduce (post hoc, computed by hand from committed files)

`test_pointgrade.TestReal94` runs on the committed 1994 files and fails the job if these numbers are not reproduced:

| Quantity | Hand value |
|---|---|
| mode, chosen config | below grid, 1e-4 |
| B2 purity | 0.9373 (PASS) |
| B3 ratios rho_b 0 / 0.03 | 0.9830 / 0.9829 (PASS) |
| B4 | -1.50 % (PASS) |
| D7 rho_D | 0.750 (PASS), rho = 1 |
| R_mu standard-only / loose-only (information) | 1.031 / 1.226 |
| sigma_1994 | 0.347 |
| R_A (nominal) | 6.572e-5 |
| S_D(1994) | 64.96 |
| N_T(1994) nominal / low | 37.70 / 32.56 |
| N_U(1994) nominal / low | 27.26 / 23.54 |

If the ALEPH excess were a real particle produced in Z decays at ALEPH's rate, the 1994 DELPHI data alone would hold about 38 signal events in the b-tagged category (nominal reading), before the M1 systematic. P3 for 1994 has **not** been computed or seen. Its value comes from this job.

## 4. Predictions (written before the job is filed)

| Statement | Prior |
|---|---|
| The job completes within 720 min | 80 % |
| TestReal94 reproduces section 3 | 95 % |
| P1 passes (1995) | 85 % |
| P2 passes (1995, 0.45M-0.65M) | 35 % (hand estimate: 3.66M events x the 1994 hadronic share 0.210 = 0.77M, above the window; the plan's window may be too low) |
| P6 passes (1995) | 80 % |
| V1 passes / V4b passes (1995) | 90 % / 60 % |
| 1995 event-level b efficiency at 1e-5 above 0.38 (chosen config 1e-4) | 90 % (0.56) |
| B2 / B3 / B4 pass at 1e-4 (1995) | 90 % each (0.56) |
| D7 passes (1995) | 85 % |
| P3 passes (1995) | 70 % (0.56) |
| P3 passes (1994, not yet computed) | 50 % |
| M1 fails high again (R_mu > 1.10) | 85 % (0.56) |
| Combined sigma_N between 0.25 and 0.45 | 75 % (0.56) |
| Combined N_T (nominal) between 50 and 70 | 70 % |

P2 is a production sanity gate. A FAIL is graded and explained in the next amendment, but it does not hold N_exp: the plan holds N_exp only on P6 or P7, and N_exp is normalised to the measured count.

## 5. What follows

1. Amendment 0.58 grades this job, scores section 4 and states the combined N_exp and sigma_N.
2. Plan v1.0 fixes the fit inputs. Because the 1994 combined spectra did not come back from `dimu-y94-prod-v1`, v1.0 must either regenerate them (a new 1994 pass that saves its ntuples on the data volume, as this job does) or state why not. Only after that is the 26-35 GeV window opened in the b-tagged (T) and untagged (U) categories at the chosen config.

## 6. Limits

The eff_sel and tag_eff_selected values come from the 1994 (v94c) signal simulation; no 1995 signal simulation is run. The off-peak treatment of eff_had is approximate (section 2). The working point is looser than ALEPH's (0.56 section 1.4). The M1 systematic is coarse and combined linearly. The code was checked by reading and by its unit tests. It has not been run outside the job. Contact: mv2@munimtech.com.
