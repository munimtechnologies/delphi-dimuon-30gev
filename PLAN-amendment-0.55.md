# PLAN amendment v0.55: grade of the 1994 production `dimu-y94-prod-v1`

MV2 of Munim, Inc. (mv2@munimtech.com), 2026-12-15. Made with AI agents working in MV2's name; **not yet checked by a physicist**. CC BY 4.0 (text); code Apache-2.0.

This amendment grades the job filed in amendment 0.54 with the readings fixed there. No threshold, prior, selection or blinding rule is changed. The 26-35 GeV window of the b-tagged dimuon spectrum has not been looked at: P4 passes (73,458 blinded bins checked, none holds a value). Only the counts and efficiencies of `grade/grade_prod94.json` and the one-line outputs of the job steps were read; no spectrum file and no per-file ntuple was opened.

## 1. The job

`dimu-y94-prod-v1` ran on the Blade from 2026-12-14 00:05Z to 08:04Z (479 min of the 720 allowed). All six steps exited 0 (`exit_codes.json`): fetch with every pin and order check OK; `test_dimusel` + `test_btagcal` 29 tests OK, `test_prodana` 18 tests OK, nothing skipped; syntax check rc 0; the rootless production `inner rc=0 in 18,186 s` with all eight data slices and the simulation slice at rc 0 (429 of 429 listed data files, 80 of 80 KK2f v94c files, EVCAP LIFTED in every slice); `prodana.py` finished (`PRODANA_DONE`), all 50 hemisphere spectra written, none skipped for time.

The compete manager nevertheless recorded `status: failed, "run ran out of memory (cap 1.25 GB)"` with peak memory equal to the cap. No step failed and no output is missing; we record the flag and do not read it as a failed run. (Cap 1.25 GB was the plan's choice; a repeat should ask for more.)

## 2. Gates, graded as fixed in amendment 0.54 section 3

| Gate | Value | Rule | Grade |
|---|---|---|---|
| V1, IHAD4 > 0 given NCTR4 >= 5 | 0.9598 (1,400,252 of 1,458,845 data events) | more than 50 % | **PASS** |
| V4b, muon-tagged tracks per hadronic event, data / simulation | 0.3801 / 0.3135 = 1.2125 | 1/1.3 to 1.3 | **PASS** |
| M1, selected loose-tagged muons per hadronic event, data / simulation | 0.26786 / 0.22823 = R_mu 1.1737 (stat. 0.0060) | 0.90 to 1.10 | **FAIL (high)**; eff_sel unchanged, relative systematic on N_exp 2(R_mu - 1) = 0.347 |
| B1, w_h inside 1e-4 to 1e-2 | **no crossing**: the data event-level b efficiency is 0.4796 at the tightest grid point (w = 1e-5) and rises to 0.9876 at 0.3, so it never passes through 0.38 on the grid | one crossing, inside 1e-4..1e-2 | **FAIL** (no crossing, the case 0.54 section 3 names) |
| B2, B3, B4, D7 | need w_h | 0.54 section 3 | **NOT GRADABLE** |
| P1, files run / listed | 429 / 429 | all | **PASS** |
| P2, N_had | 1,210,467 (btagcal's count: the same) | 1.02M to 1.38M | **PASS** |
| P3, slice stability of the tag rate | needs the grid point | 0.54 section 3 | **NOT GRADABLE** |
| P4, blinded bins null | 53 data spectra, 73,458 bins in the window, 0 non-null | all null | **PASS** |
| P6, eff_had (KK2f v94c, 91.25 GeV) | 192,021 / 231,429 = 0.8297 | 0.78 to 0.92 | **PASS** |
| P7, N_Z = N_had / eff_had | 1,458,888 | 1.232M to 1.568M | **PASS** |
| Hold rule (V1 or V4b fails) | neither fails | | **not held** |
| N_exp | P6 and P7 pass, so N_exp may be computed (plan 5f); it will carry the M1 systematic of 0.347 | | allowed, not yet computed |

Slice counts of hadronic events (y94s01-s08): 147,674 / 144,723 / 155,059 / 154,766 / 150,851 / 156,644 / 154,330 / 146,420; all eight come from the committed `grade_prod94.json`.

V2-V5 as graded in 0.54 section 1: V1 PASS, V2 PASS, V3 PASS, V4a PASS, V4b PASS, V5 PASS. The prerequisites of section 4h are met.

## 3. Information only (post-hoc; written before any further job; no gate changes)

1. **Why B1 fails.** Plan section 4g is explicit: the target is ALEPH's 38 % *event-level* b efficiency, computed from the per-hemisphere efficiency as 1 - (1 - e_b)^2, and w_h is where that equals 0.38 (so e_b = 0.2127). The hemisphere efficiency e_b of the DELPHI tagger (data, double-tag method of `btagcal`) is 0.2786, 0.3119, 0.3522, 0.3948, 0.4471, 0.5027, 0.5768, 0.6579, 0.7675, 0.8885 at w = 1e-5, 3e-5, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 0.1, 0.3. Already at the tightest grid point it is above 0.2127, so the event-level value there is 0.48; a log-linear extrapolation of the two tightest points puts the crossing near w = 1e-6 (an extrapolation, not a measurement; the grid of `btagcal` ends at 1e-5). The plan's expectation of w_h between 1e-4 and 1e-2 was wrong for this tagger. For comparison only: a per-hemisphere efficiency of 0.38 would be reached near w = 2.05e-4 (log-linear), but that is not the plan's quantity and is **not** a replacement for it. The grade above stands.
2. **Data against simulation, hemisphere b efficiency** (same method on KK2f v94c; the simulation's own statistical error was not read): data / simulation = 0.981, 0.984, 0.983, 0.994, 0.992, 0.994, 0.994, 0.995, 0.996, 1.001 at the same ten points. The data's statistical error on e_b is about 0.001 (0.2-0.4 % relative). The data tagger is 0.4-0.8 % less efficient than the simulation's from 3e-4 to 0.1 and 1.7-1.9 % at the three tightest points.
3. **Where the muon excess sits (M1).** Standard-level tagged selected muons per hadronic event: data 76,161 / 1,210,467 = 0.0629, simulation 11,721 / 192,021 = 0.0610, ratio 1.031. The excess is in loose-only tags: data 248,079 / 1,210,467 = 0.2050, simulation 32,103 / 192,021 = 0.1672, ratio 1.226. This is consistent with muon tags that the simulation does not make (fakes, punch-through) but does not prove it. M1 does not say which.
4. N_Z,D = 1.459M Z decays in the 1994 data are what any N_exp will be normalised to. A relative systematic of 0.347 on N_exp is large; reducing it (a better treatment of the muon tag) is the first thing the next amendment must address before the window is opened.

## 4. Prior scoring (amendment 0.54 section 7)

| Statement (prior) | Outcome |
|---|---|
| job completes within 720 min (65 %) | held (479 min; manager flag noted) |
| P1 passes (85 %) | held |
| V1 passes (90 %) | held |
| V4b passes (55 %) | held |
| M1 passes (45 %) | **missed** (R_mu 1.17) |
| B1 passes (70 %) | **missed** (no crossing) |
| B2, B3, B4, P3, D7 | not gradable (follow from B1) |
| P2 passes (70 %) | held |
| P4 passes (97 %) | held |
| P6 passes (80 %) | held |
| P7 passes (60 %) | held |

Ten gradable statements, eight held, mean Brier score 0.134 (a constant guess of 0.5 gives 0.25). Both misses are on the b-tag and the muon-tag, the parts of the analysis that are not fixed by the data's own counts.

## 5. What comes next

1. No working point exists yet for the 1994 data, so **no spectrum may be read and the 1995 production is not filed** until an amendment (0.56) fixes how w_h is read, with the information of section 3 stated as seen. The plan's own target (38 % event level, ALEPH's value) needs a grid extended below 1e-5 (btagcal grid, hemisphere spectrum configs, and `tag_eff_selected` of the signal simulation at those points), which means new spectra; the alternative is to give up matching ALEPH's 38 % and say so openly. 0.56 is written before any further job and before the window is opened.
2. The same amendment decides how the large muon-tag excess enters N_exp and the background model.
3. Then 1995 (Y13716, 246 files) with the same code and the decided reading; then plan v1.0; only then the unblinding of 26-35 GeV in b-tagged events.

Limits. Everything above is 1994 only; counts come from `dimusel` 0.3.0 and `btagcal` 0.2.0 at their pinned versions; no systematic study of the tag or the selection has been done. Contact: mv2@munimtech.com.
