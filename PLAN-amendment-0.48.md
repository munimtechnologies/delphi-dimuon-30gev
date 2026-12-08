# PLAN amendment v0.48: validation run 2 (1992-93, gates W1-W5) graded: W4 FAILS in both years, so 1992-93 stay out

MV2 of Munim, Inc. (mv2@munimtech.com), 2026-12-08. Made with AI agents working in MV2's name; **not yet checked by a physicist**. CC BY 4.0 (text); code Apache-2.0.

Part of the pre-registration. Written **after** `dimu-val9293-rl-v2` finished (Dell, 2026-12-05 22:05-22:24 UTC, 1,115 s) and before any further DELPHI job is filed. No test, threshold, prior or blinding rule of plan v0.11 or amendments 0.12-0.47 changes. No dimuon mass of 5 GeV or above in hadronic DELPHI data events has been computed or looked at: `validate.py` reports `blind_pairs_not_computed` = 429 (1992) and 321 (1993). The per-file ntuples (`*.ev.txt.gz`, `*.pa.txt.gz`) and the `spectra_val9*.json` files have not been opened and are not committed.

## 1. The run

All pins matched (`fetch rc=0`: `ORDER OK PLAN-amendment-0.47.md on main`, rootless files, xrdfix `c816f942...`, evcap `04ed7c80...`; `run_val9293.sh` recorded at `0b674847` with sha256 `1292e23f...`), `syntax rc=0`, `ROOTLESS: R0=PASS R1=PASS method=proot_static statx=PASS env=PASS`, `XRDFIX ... result=READY`, `VAL9293_PIN: analysis downloads at 5daccc46...`, `EVCAP_HOOK: inserted after the USER02 swap`, `EVCAP ... result=LIFTED` for both years, `VAL9293_RL: run_val9293 rc=0`, `inner rc=0`.

| year | data files (events) | KK2f Z -> q qbar files (events) |
|---|---|---|
| 1992 (Y13723, short92_e2) | .1 (15,941), .58 (14,549), .115 (15,161): 45,651 | 21001 (2,999), 21102 (58): 3,057 |
| 1993 (Y12340, ANA_D fix 2) | .1 (15,434), .61 (13,565), .121 (19,063): 48,062 | 31001 (2,999), 31201 (3,000): 5,999 |

Every file returned `rc=0`. Evidence for every grade below: `analysis/results/val9293-rl/v2/y92/ntuple/validation_val92.json` and `.../y93/ntuple/validation_val93.json` (tool `mv2dimu validate 0.1.0`); quantiles are 10 / 50 / 90 % by nearest rank.

## 2. Grades (plan v0.11 section 4j, unchanged; amendment 0.47 for the W3 reference)

| gate | rule | 1992 | 1993 | grade |
|---|---|---|---|---|
| W1 | builds, reads 1992 and 1993 short DSTs and simulation; rc = 0; non-empty event files; QBTPRP(3) in [0, 1] for most hadronic events | 5/5 files rc=0, all with events; btp3 in range for 99.16 % of IHAD4 events | 5/5 files rc=0; 98.21 % in range | **PASS** both years |
| W2 (V2) | Z -> mu mu (NCTR4 <= 4, two opposite-sign muon tags > 15 GeV): median 88-94 GeV | n = 1,126, median **88.85** GeV | n = 921, median **88.83** GeV | **PASS** both years |
| W2 (V3) | J/psi: window 3.0-3.2 GeV holds more pairs per bin than the mean of the sideband bins (2.5-2.9, 3.3-3.7 GeV), statistics permitting | any tag: 3.0 vs 2.875; standard tag: 1.5 vs 0.125 | any tag: 3.5 vs 2.75; standard tag: 0 vs 0.25 (2 sideband pairs in 8 bins) | **PASS** 1992 (both tags); **1993 tag-dependent** (see 2a) |
| W3 | median muon abs(z0) in 1992-93 data >= 3 x the 1994 median (0.15287 cm, `ntuple-rl/v3` `muon_abs_z0_q[1]`), i.e. >= 0.4586 cm | **1.23995** cm (8.1 x) | **1.07531** cm (7.0 x) | **PASS** both years |
| W4 | median muon abs(d0) (to the primary vertex) below 0.1 cm in each year | **0.17066** cm | **0.10112** cm | **FAIL** both years |
| W5 | data and simulation within a factor 1.3 on the fraction of hadronic events with QBTPRP(3) < 0.01 | data 0.16826, sim 0.15122, ratio **1.113** | data 0.15951, sim 0.16209, ratio **0.984** | **PASS** both years |

W2/V3 bins: the histogram `hist_2_4p5_0p1` starts at 2.0 GeV in 0.1-GeV bins, so the window is bins 10-11 and the sidebands bins 5-8 and 13-16. W5 fractions are the sum of the three `btag_event_prob_pos_ip` bins below 0.01 (`btp3`, which the plan and `mv2user02.car` name QBTPRP(3); denominator all IHAD4 > 0 events).

### 2a. The W2 J/psi tag question (decided here, cannot change the outcome)

Plan v0.11 does not say which muon tag V3 uses, and `validate.py` reports both (`jpsi_any`: kmu1 > 0; `jpsi_standard`: bit 2 of kmu1 on both muons). With the standard tag, 1993 has 0 pairs in the window against a sideband mean of 0.25 per bin, from 2 pairs in 8 bins, which is the "statistics permitting" case the plan foresaw. We record W2 for 1993 as **PASS with the any tag, statistics-limited with the standard tag** and do not pick one after the fact. This does not change any decision: W4 already fails in both years (section 3).

## 3. What follows from the frozen rules

- **1992 and 1993 stay out of the analysis.** Plan section 5d adds them only if W1-W5 all pass (and only if the S2 forecast gives P(EXCLUDED | mu = 0) < 0.5). W4 fails in both years, so neither year can be added, whatever S2 says. The search goes on with 1994-95 as planned, and its limit is quoted as it comes out.
- No d0 limit for 1992-93 is set and the working-point grid is not re-made for them (section 4h only applies to periods that enter).
- The 1994 gates are unaffected: the 1994 median abs(d0) in `ntuple-rl/v3` is 0.02311 cm.

## 4. Information only (not graded; written before anything else is filed)

1. **The abs(d0) distribution in 1992-93 data is much wider than in 1994 data or in simulation.** Medians: 1992 0.171, 1993 0.101, 1994 0.023 cm (data); 0.0072, 0.0074, 0.0077 cm (KK2f simulation of each year). Abs(d0) to the beam spot (`muon_abs_d0bs_q[1]`) shows the same pattern: 0.105, 0.070, 0.022 cm (data) vs 0.011, 0.015, 0.012 cm (simulation).
2. **Sentinel values sit inside the quantiles.** In data of all three years the 90 % quantile of abs(d0) and abs(z0) to the primary vertex is exactly 999.0, i.e. more than 10 % of data muon candidates carry a missing-value code. Simulation has none (90 % quantiles 0.57-0.78 cm), and abs(d0) to the beam spot has none in any sample. `validate.py` 0.1.0 does not remove them, so if their share is larger in 1992-93 than in 1994 they alone could push the median over 0.1 cm. That would mean that "muon candidates with a primary-vertex association" are a different set in the older processings, and it fits the plan's own warning that a failed validation check points to the word mapping or the selection. W4 stays FAIL: the threshold and the statistic were frozen, and the beam-spot medians are worse in 1992-93 too.
3. **The Z -> mu mu medians sit near the lower edge of 88-94 GeV** (88.85, 88.83 GeV against 90.12 GeV in 1994), with long tails as in 1994 (10 % / 90 %: 43.1 / 151.8 GeV in 1992 and 44.2 / 158.6 GeV in 1993; 1994: 48.3 / 134.0 GeV).
4. **One 1992 simulation file is short:** `kk2f4146_qqpy_91.25_21102.sdst` gave 58 events (`rc=0`). The 1992 simulation statistics are therefore about half of 1993's.
5. **Muon-tag mix:** the share of muon candidates with lock bit 0 set differs strongly between data and simulation in both years (1992: 41 % data vs 10 % sim; 1993: 36 % vs 9 %). It does not enter any gate.

A diagnostic that counts the sentinel share per year and recomputes the medians without it would explain W4. It is **not** needed for the 30 GeV search (1992-93 are out) and is not filed now. If it is ever run, it is information only and cannot re-grade W4.

## 5. Next

The signal simulation `delsim-signal-rl-v2` (plan section 4e, gates D1-D8) follows in a later amendment, as amendment 0.47 said. It is the last validation step before production on 1994-95.

## 6. Files

`analysis/results/val9293-rl/v2/`: job `summary.json`, `stdout.txt`, fetch, compile, sha256 and xrdfix logs, and for each year `ntuple/` with `runs.txt`, the validation JSON, build logs, input lists and simulation metadata. Not committed: the per-file ntuples (data, kept blind), `spectra_val9*.json`, `btagcal_*.json`, `dump.cra.orig`, `evcap_before.txt` / `evcap_after.txt` and `user02_orig_head.txt` (they quote GPL example code), and the per-file log tails.
