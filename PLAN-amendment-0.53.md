# PLAN amendment v0.53: the 30 GeV signal simulation is graded (D2-D8); job delsim-signal-rl-v5

MV2 of Munim, Inc. (mv2@munimtech.com), 2026-12-12. Made with AI agents working in MV2's name; **not yet checked by a physicist**. CC BY 4.0 (text); code Apache-2.0.

This amendment grades gates D2-D8 of plan v0.11 section 4e (unchanged since; amendment 0.49 section 3; amendment 0.52 section 3 for removed events) on the output of `delsim-signal-rl-v5`. No test, threshold, prior or blinding rule changes. Simulation only: no real-data dimuon mass has been read, and no blinded file (per-file data ntuples, `spectra_*.json`) has been opened. Raw outputs: `delsim/results/rl-v5/`; the numbers below are copied from `delsim/results/rl-v5/sigana.json` and collected in `delsim/results/rl-v5/grade_rl_v5.json`.

## 1. What ran (2026-12-11 22:15Z to 2026-12-12 01:17Z, Blade, 1 CPU, peak 0.44 GB)

| Step | Result |
|---|---|
| fetch (order guard, pins), unit tests (21 sigana + 16 xkin + fadfix/fadskip), syntax | all OK, rc = 0 |
| rootless entry | R0 = PASS, R1 = PASS, proot_static, user 1000:1000, `xrdfs` PASS |
| generation | 462 V-model events (xkin + Pythia 8, seed 30401, EBEAM 45.594 GeV) |
| fadfix 0.1.0 | OK, 7 codes rewritten, none unmapped |
| main DELSIM run, attempts 1-4 | each time 68 events, then no progress inside event 69 (log idle 1,745-1,754 s); simretry 0.2.0 removed generated events 69, 70, 71, 72 in turn (fadskip 0.1.0) |
| attempt 5 | stopped cleanly after 68 events: `UPNACO: invalid value code PLUN 30443` (ZFATAL); simretry remapped 30443 -> 443 (as for rejected codes since 0.1.0) and repeated |
| attempt 6 | **400 events simulated, rc = 0, 402 s**; `sim_retry_stop=none` |
| SKELANA ntuple | evcap LIFTED; 400 events written |
| `sigana.json` | written: 400 simulated, 400 reconstructed, 397 aligned |

## 2. Grades

| Gate | Quantity (sigana.json) | Window | Value | Grade |
|---|---|---|---|---|
| D2 | `f_reco_aligned`; median reco - median generated pair mass | >= 0.80; within 0.3 GeV | 0.9925 (397/400); 30.176 - 30.187 = -0.011 GeV | **PASS** |
| D3 | `mass_resolution.sigma_iqr` | 0.25-0.75 GeV | 0.486 GeV (1.62 % of 30.19 GeV; 350 pairs) | **PASS** |
| D4 | `muon_level.eff_mutag_any_given_track` | 0.70-0.95 | 0.974 (about 735 matched muons; binomial error 0.006) | **FAIL (above the window)** |
| D5 | `selection_eff_vs_simulated.pmiss_lt18` | 0.35-0.70 | 0.755 (302/400); bracket for k = 4 removed events: 302/404 = 0.748 to 306/404 = 0.757 | **FAIL (above the window; both ends of the bracket agree, so the verdict stands)** |
| D6 | `inv_p_resolution`, 15-20 GeV | 0.0005-0.0015 GeV^-1 | 0.00105 GeV^-1 (166 muons) | **PASS** |
| D7 | rho_D = `tag_eff_selected` / 1994 data eps at the 4h working point | 0.60-1.05 | 1994 eps and w_h do not exist yet (they come from the production of section 4h) | **NOT GRADABLE yet** (a step not reached; never a fail). Graded when the 1994 production returns. |
| D8a | `thrust_pass_given_rest` | 0.78-0.95 | 0.9345 | **PASS** |
| D8b | `d0z0_pass_given_rest` | >= 0.95 | 0.9963 | **PASS** |
| D8c | `ratio_to_0p1_selection` | 0.70-0.97 | 0.8974 | **PASS** |
| D8d | step 7 `tag_eff_selected` vs step 6 thrust-cut event tag efficiency, within two binomial standard errors, at the 1994 working point | | largest difference over all ten grid points 0.0103 (at 1e-3); smallest two-standard-error allowance 0.029 | **PASS at every grid point, so PASS whichever point 4h selects** |

D8d note. The plan does not say whose standard error is meant. Both readings were checked (each sample's own error; the two errors added in quadrature); every grid point passes under both. The two samples (271 and 282 events) overlap almost completely, so agreement is expected; this gate checks that the two code paths compute the same thing, not an independent physics quantity.

Summary: **7 of 9 graded gates pass (D2, D3, D6, D8a-d); D4 and D5 fail high; D7 waits for the 1994 production.**

## 3. What the two failures mean

Both failures point the same way: in DELPHI's own simulation the signal is found **more** efficiently than the windows written in v0.9 expected.

- D4: with any MUCAL2 level, 97.4 % of tracked signal muons are tagged. The stricter "standard" level gives 0.793 (information; it would lie inside the window). The analysis (dimusel 0.3.0, `mu_level = "any"`) uses the loose level, so 0.974 is the relevant value.
- D5: 75.5 % of simulated signal events pass the ALEPH-like cuts. The generator-level ceiling (both muons in acceptance, mass 15-50 GeV) is 0.8975; tracking (0.966 per muon) and tagging (0.974 per muon) account for most of the rest.

No consequence for a D4 or D5 failure was written in the plan, and none is added now. The quantity that enters N_exp was fixed in v0.11 as `dimusel_exact.eff_sel` (full frozen selection including the thrust-axis and impact-parameter cuts): **eff_sel = 0.6775 +- 0.0234** (271/400); bracket over the four removed events 271/404 = 0.671 to 275/404 = 0.681. Information only: the ALEPH pre-tag efficiency estimated by plan 5f for the same events (A_gen x 0.86^2 = 0.8975 x 0.7396) is 0.664, so DELPHI's pre-tag selection keeps about as much signal as ALEPH's.

Open item before plan v1.0 (no new gate here): a simulated muon-tag efficiency of 0.97 must be checked against DELPHI data, because a simulation that tags muons too readily would overstate N_exp. If an existing validation (4d, Z -> mu mu) already measures the loose-level tag efficiency in data, it is compared; otherwise a later amendment adds the check, written before any production result is read.

## 4. Inputs fixed for the 1994-95 production plan (amendment 0.50 section 5)

- Dimuon mass resolution at 30 GeV for the fit of 5b: **sigma = 0.486 GeV** (interquartile width / 1.349), replacing ALEPH's 0.745 GeV. Non-Gaussian tails: 3.1 % of pairs lie more than 2 GeV from the generated mass; the RMS within +-3 GeV is 0.705 GeV.
- Signal efficiency for N_exp: eff_sel = 0.6775 +- 0.0234 (1994, v94c), with the bracket above as a systematic.
- Generator-level acceptance A_gen = 0.8975.
- Signal tag efficiency per grid point (`dimusel_exact.tag_eff_selected`, for rho_D once eps exists): 1e-2: 0.672; 3e-3: 0.613; 1e-3: 0.554; 3e-4: 0.480; 1e-4: 0.435.

These go into the production amendment (0.54), which is written and committed before any production job.

## 5. Why DELSIM "hung": the removed events were probably not at fault (information)

The four removed events contain nothing unusual: 26-53 final-state particles each, and the only particles handed to DELSIM to decay are one K0S (event 69), a Lambda and a Xi0 (70), three K0S (71) and one Lambda (72) (`fadskip_1..4.json`; full lists in `hang_event_1..4.txt`). What they share is their position: each was at position 69, with generated event 73 four, three, two and one places behind it. Event 73 is the first of three events in which fadfix 0.1.0 had rewritten psi(2S) (code 100443) to 30443. When event 73 itself reached position 69, DELSIM did not hang but stopped cleanly on that code, exactly like the rejected codes of rl-v2; once 30443 was remapped to 443, all 400 events ran in 402 s.

The most likely reading (not proven): DELSIM reads input records ahead of the event it is simulating, and an unknown code met in that read-ahead causes a hang instead of a clean stop. If so, the cause was fadfix's own mapping (100443 -> 30443, a code v94c does not know), and the four removed events were innocent. The rule of amendment 0.52 section 3 already treats removed events as unknown (the D5 bracket), so no grade depends on which reading is right. For any later DELSIM run (a later amendment), psi(2S) is mapped straight to a code v94c accepts, and the read-ahead reading predicts that no event is then removed.

## 6. Priors of amendment 0.52, scored (information)

- DELSIM starts again and reaches event 68 (95 %): held.
- The stop at event 69 repeats and simretry 0.2.0 removes that event (85 %): held (four times).
- A short DST after at most 6 removals (55 %): held. Exactly one removal is enough (30 %): did not hold (four, plus one remap).
- SKELANA builds and evcap reports LIFTED (60 %): held.
- `sigana.json` with at least 100 simulated events (35 %): held (400).

## 7. What comes next

1. Amendment 0.54: the 1994-95 production of section 4h through the rootless route (built from `jobs/dimu-ntuple-rl-v3`, the route that already read real data), with the inputs of section 4 frozen, the blinding of section 5 unchanged, and the order guard as before. 1992-93 stay out (amendment 0.48, W4).
2. D7 is graded when the 1994 eps and w_h exist.
3. Then plan v1.0 (frozen selection, background model, N_exp), and only then the unblinding of the 26-35 GeV window in b-tagged events.
