# PLAN amendment v0.56: the working point when w_h lies below the grid, and how the muon-tag systematic enters the labels

MV2 of Munim, Inc. (mv2@munimtech.com), 2026-12-15. Made with AI agents working in MV2's name; **not yet checked by a physicist**. CC BY 4.0 (text); code Apache-2.0.

Amendment 0.55 graded the 1994 production and stopped the analysis at two open points: no working point exists under the plan's 4g rule (B1 fails, with no crossing on the grid), and M1 fails high (R_mu = 1.1737), which the plan's rules turn into a relative systematic of 0.347 on N_exp. The plan does not say how that systematic enters the labels. This amendment settles both. It is written **before** any further job is filed and **before** any part of the 26-35 GeV window, or any sideband of any b-tagged or untagged spectrum, has been read. No threshold of v0.11 or of amendments 0.48-0.55 changes. Everything stated below about the 1994 numbers was already seen when it was written (amendment 0.55 section 3); for 1994 these grades are **post hoc**, and for 1995 they are blind tests.

## 1. The working point (sections 4g and 4h)

**What the plan says.** 4g: the hemisphere working point w_h is where the event-level data b efficiency 1 - (1 - e_b)^2 equals 0.38 (ALEPH's value), interpolated on the ten-point btagcal grid. 4h: plan v1.0 uses "the grid point closest in log(w) to that period's w_h from 4g". The grid points that have hemisphere spectra are the five configs 1e-2, 3e-3, 1e-3, 3e-4 and 1e-4.

**What the 1994 data show.** The event-level b efficiency rises with w at all ten grid points (0.4796 at 1e-5 up to 0.9876 at 0.3). So the 0.38 crossing, if it exists, lies **below 1e-5**. That is a bound, not a measurement, and the log-linear extrapolation of 0.55 (near 1e-6) is not used anywhere.

**Rule (fixed now).**
1. When the event-level b efficiency of a period is above 0.38 at the tightest grid point (1e-5), that period's w_h is recorded as "below 1e-5" (out of grid; B1 FAILS as in 0.55, and that grade stands).
2. By the letter of 4h, the chosen grid point is the spectrum config closest in log(w) to w_h. Any w_h below 1e-5 is closest to **1e-4**, whatever its exact value, so the chosen grid point is **1e-4**. The same holds in the mirror case: a w_h above 1e-2 selects 1e-2. A crossing inside the grid is handled as before.
3. Tests A and B, N_exp and rho use the chosen grid point only. The four other configs are **cross-checks for information**: their fits may be shown, never labelled, and the report says that five correlated configs exist. Tests A and B are at a fixed mass, so no trials factor applies to the primary result (plan 5e); the 16-49 GeV scan keeps its own global significance.
4. **What this costs.** At 1e-4 the 1994 data event-level b efficiency is eps_D = 0.5803 instead of ALEPH's 0.38: DELPHI keeps about 1.53 times as large a share of Z -> b bbar events as ALEPH did, with single-hemisphere b purity 0.937 (event-level 0.925). The analysis is therefore **not a like-for-like copy of ALEPH's tag**. N_exp (5f) already scales with eps_D(p), so the expected signal is correct at any working point. The background composition differs from ALEPH's, which the sideband-fitted background absorbs. We state this in every result.
5. An ALEPH-matched point (event-level 0.38, w ~ 1e-6) would need a btagcal grid and hemisphere spectra below 1e-5, plus `tag_eff_selected` of the signal simulation there, i.e. a new production pass for every period. It is **not** part of v1.0. If it is ever run, it is a cross-check under its own amendment, filed before its spectra are read.

## 2. Gates that needed w_h: read at the chosen grid point

B2 ("at w_h"), B3, B4, P3 and D7 are graded **at the chosen grid point**. The literal reading "at w_h" stays NOT GRADABLE (w_h is out of grid). Both readings are reported, as the plan's rule for an unspecified choice requires. Thresholds unchanged.

| Gate | Definition at the grid point | 1994 value at 1e-4 (post hoc, from committed files) | Grade (post hoc) |
|---|---|---|---|
| B2 | single-hemisphere b purity, data, rho_b = 0, at least 0.85 | 0.9373 (`btagcal_y94.json`) | PASS |
| B3 | data e_b / KK2f e_b within 10 %, both rho_b readings | rho 0: 0.35219 / 0.35828 = 0.9830; rho 0.03: 0.34692 / 0.35294 = 0.9829 | PASS (both) |
| B4 | e_b change rho_b 0 -> 0.03 below 3 % (data) | 0.35219 -> 0.34692, -1.50 % | PASS |
| D7 | rho_D = tag_eff_selected(1e-4) / eps_D(1e-4) in 0.60-1.05 | 0.435 / 0.5803 = 0.750 | PASS; rho = max(1, rho_D) = 1 |
| P3 | b-tagged fraction per slice, chi2/dof below 2 around the mean | not yet computed | computed by the next production job (section 4) |

**P3 definition (fixed now, because btagcal writes two counts).** Primary: the fraction of events with at least one tagged hemisphere, (n10 + n01 + n11) / (n00 + n10 + n01 + n11), from each slice's `counts["0.0001"]`, binomial errors, chi2 around the error-weighted mean, dof = slices - 1. Also reported, not graded: the same with btagcal's `n_event_tag` in the numerator (the two counts differ: 162,770 vs 164,851 of 1,199,721 events in 1994).

## 3. How the M1 systematic enters (plan 5e/5f)

The plan gives no rule for systematics on N_exp. Rule (fixed now):
1. Each period p has its own relative systematic sigma_p from its own M1 grade (0.54 section 4: 2|1 - R_mu| for PASS or FAIL high, 1 - R_mu^2 for FAIL low). 1994: sigma = 0.347.
2. The combined relative systematic is the yield-weighted linear sum (fully correlated, conservative): sigma_N = sum_p sigma_p S_D(p) eps_D(p) / sum_p S_D(p) eps_D(p).
3. **EXCLUDED** (Test A: upper limit < N_exp; Test B: upper limit on mu < 1) must hold at the low edge: limit below (1 - sigma_N) N_exp, i.e. mu_up < 1 - sigma_N, in **both** ALEPH readings. Otherwise the label is not EXCLUDED.
4. **COMPATIBLE** keeps the plan's significance condition (background-only rejected at 2 sigma, Z0 >= 2, unchanged by sigma_N). Its 68 % condition (2 Delta lnL < 1) must hold for some yield inside the band [(1 - sigma_N), (1 + sigma_N)] x N_exp, again in both readings.
5. The labels without sigma_N (the 0.11 rules as written) are reported next to them for information.
6. Information only, every period: R_mu for standard-level tags alone (1994: 1.031) and for loose-only tags (1994: 1.226). We do **not** switch the selection to standard tags: that choice would be made after seeing M1, and it would change eff_sel and the spectra.

**Expected effect, stated before any fit.** With sigma_N near 0.35, EXCLUDED needs a limit near 0.65 N_exp. Forecast F1 put the median S2 limit at 0.9-1.6 N_exp with an ALEPH-like tag, so an exclusion from 1994-95 is now unlikely unless the larger eps_D (section 1.4) improves sensitivity more than this costs. An INCONCLUSIVE label is a possible honest outcome, and it is not a failure of the test.

## 4. What follows, in order

1. Amendment 0.57 files the 1995 production (Y13716, 246 files; KK2f v95d 91.25 GeV, 80 files) with prodana extended to grade, for **both** periods at the grid point of section 1: B2-B4, D7 and P3 (both definitions), R_mu and the standard/loose split, sigma_p, and N_exp. Grades and text logs are written first into `/out/a_grade/` and `/out/a_logs/`, because only about the first 1,300 of 1,600 output files came back from the 1994 job.
2. 1995's w_h, chosen grid point, B1-B4, D7 and M1 come from 1995 data alone (4h: "that period's w_h"). If 1995's chosen point differs from 1994's, each period uses its own and the merge follows 5e.
3. Plan v1.0, then unblinding of 26-35 GeV in the b-tagged (T) and untagged (U) categories at the chosen grid point.

## 5. Predictions for 1995 (written before the job is filed)

| Statement | Prior |
|---|---|
| 1995 event-level b efficiency at 1e-5 is above 0.38 (w_h out of grid, B1 FAIL, chosen point 1e-4) | 90 % |
| B2 passes at 1e-4 | 90 % |
| B3 passes at 1e-4 in both readings | 90 % |
| B4 passes at 1e-4 | 90 % |
| P3 (primary definition) passes for 1995 | 70 % |
| M1 fails high again (R_mu > 1.10) | 85 % |
| Combined sigma_N of 1994-95 between 0.25 and 0.45 | 75 % |

## 6. Limits

The chosen working point is looser than ALEPH's, so DELPHI's b-tagged sample is not a replica of ALEPH's. The M1 rule is coarse (it mixes tagging efficiency, fake tags and modelled semileptonic rates) and the linear, fully correlated combination is conservative by design. All 1994 numbers above were read before this amendment and are post hoc. No spectrum, sideband or window bin has been opened. Contact: mv2@munimtech.com.
