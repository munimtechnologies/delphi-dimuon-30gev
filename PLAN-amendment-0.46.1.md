# PLAN amendment v0.46.1: a public DELPHI Z -> mu mu simulation for gate N4 (record 81309), filed now as dimu-n4mc-rl-v1; correction to 0.46

MV2 of Munim, Inc. (mv2@munimtech.com), 2026-12-02. Made with AI agents working in MV2's name; **not yet checked by a physicist**. CC BY 4.0 (text); code Apache-2.0.

Part of the pre-registration. Written **before** `dimu-ntuple-rl-v3` has returned and before the new job `dimu-n4mc-rl-v1` runs. No test, threshold, prior or blinding rule of plan v0.11 or amendments 0.12-0.46 changes. This amendment changes only which public file gate N4 is read on, and when that job is filed. No dimuon mass above 5 GeV in hadronic DELPHI data events has been computed or looked at.

## 1. Correction to amendment 0.46, section 2

Amendment 0.46 said a search of the CERN Open Data portal "found ... no Z-pole Z -> mu mu simulation record". **That was wrong.** Those searches looked for KK2f names. DELPHI's 1992-1995 muon-pair simulation was made with the DYMU3 generator, and its records are titled `lo_dymu_*`. A search of the portal API on 2026-12-02 (`title:*dymu*`, and DELPHI abstracts naming DYMU3, KORALZ or "mu+ mu-" for 1992-1995) finds 20 `dymu` records, among them:

| record | title | abstract (portal) | processing | format | files | events | EOS files |
|---|---|---|---|---|---|---|---|
| [81309](https://opendata.cern.ch/record/81309) | lo_dymu_r94_2l_c2 | "Dimuons V94 from RAL ; Sim. of 94 data ANA94C Fix 2 ; RAL." | v94c2 | LONG DST | 7 | 103,667 | `collision-data/Y13734/Y13734.155-161.al` |
| [81314](https://opendata.cern.ch/record/81314) | lo_dymu_r94_1l_b3 | DYMU3, Sim. of 94 (liq) ANA94B Fix 3 | v94b3 | LONG DST | 27 | 411,866 | `collision-data/Y10046/...` |
| [81476](https://opendata.cern.ch/record/81476) | lo_dymu_r95_1l_c2 | DYMU3, Sim. of 95 (liq) ANA95C Fix 2 | v95c2 | LONG DST | 26 | 363,148 | `collision-data/Y10053/...` |
| [81495](https://opendata.cern.ch/record/81495) | lo_dymu_r95_1l_d2 | "LongDST e+e- -> mu+mu-gam (DYMU3); Sim. of 95 ANA95D Fix 2; RUTH" | v95d2 | LONG DST | 17 | 206,186 | `collision-data/Y13750/...` |

Z-pole KK2f 4.14.3 mu mu samples also exist (records 82060, 83075, 88798, 92909, 93086, 90233), but only for the 1997-2000 detector (v97g-va0u), not for 1994.

Record 81309 has the **same processing (1994, ANA94C Fix 2)** as the 1994 data in the validation slice (record [81431](https://opendata.cern.ch/record/81431), `short94_c2`, Y13709/Y13710). File list and adler32 checksums are from `https://opendata.cern.ch/api/records/81309`: Y13734.155.al (130,498,560 B, d0ac4bf1), .156 (114,094,080 B, bf5a8284), .157 (130,498,560 B, 70cea44b), .158 (130,375,680 B, efc07396), .159 (130,513,920 B, 681493e5), .160 (86,768,640 B, 257a9a91), .161 (130,498,560 B, cc59d3cc).

This also means rule 3b.1 of amendment 0.46 could not have worked as written. The DYMU3 files sit under `collision-data/Y.../` with tape-style names, so the `simdirs.txt` listing of `simulated-data/cern` that v3 makes would never show them. Without this amendment, N4 would have fallen through to rule 3b.2 (generating 300 events with `runsim`), which is a less tested route.

## 2. New N4 rule (replaces amendment 0.46, section 3b)

N4 keeps its statement and thresholds: at least 20 opposite-sign muon pairs in events with at most 4 charged tracks, both muons above 15 GeV, median 88-94 GeV. The selection is `validate.py` at commit `5daccc46`, unchanged. It is read on this sample, in this order:

1. **Record 81309**, files Y13734.155.al and Y13734.156.al (the first two), in job `dimu-n4mc-rl-v1`.
2. If 81309 cannot be listed or read (`N4SRC NOTFOUND`, or 0 events in both files with EVCAP LIFTED), then record 81495 (1995 D2, the processing of the 1995 data), first two files, in `dimu-n4mc-rl-v2`.
3. Only then, rule 3b.2 of amendment 0.46 (`runsim -VERSION v94c -igen mumu -EBEAM 45.625 -NEVMAX 300`).

**How the job reads it.** The pinned driver `run_ntuple.sh` 0.3.0 takes simulation only from `simulated-data/cern/kk2f4146`, so the two DYMU3 files go in through its data switches: `DATA_DIRS=Y13734`, `DATA_STRIDE=1`, `NDATA=2`, `NMC=0`, `SLICE=n4mc`, and `DATA_START` = the position of `Y13734.155.al` in the same number-sorted listing the driver makes. The inner script (`inner_n4mc.sh`) works out that position first. It stops with `FATAL: N4SRC NOTFOUND` unless `.155` and `.156` are adjacent in the listing. Inside `validate.py` these simulation files therefore carry the tag `data`. **N4 is read from `validation_n4mc.json`, key `data.zmumu`**: `n >= 20` and the middle quantile `q[1]` in 88-94 GeV. No other key of that file is graded. Nothing in it is DELPHI collision data, so no blinding rule applies to it.

**Run control.** The job uses the same pinned files as v3 (`fetch.sh` 0.1.3, the 0.1.2 code with only the hash list changed), xrdfix 0.1.0 and evcap 0.1.0. If evcap does not report `LIFTED`, the job can read at most 20 events, and **N4 from this job is NOT GRADABLE** (not FAIL). It is then re-run as `-v2` with whatever evcap version amendment 0.47 sets.

## 3. Why file it now, in parallel with v3

Jobs wait for hours to days for memory on the shared machines. Amendment 0.46 had `dimu-n4mc-rl-v1` wait for v3. N4 reads only simulation, so running it early cannot unblind anything, and filing it now saves one full queue wait. The cost is one wasted 2 GB job if evcap turns out not to work. The gate order does not change: **N3 and N4 must both PASS before any DELPHI data enter a physics test.**

## 4. Expectations, written before either job returns

- `N4SRC` finds `.155` and `.156` adjacent: 90 %.
- The DELPHI `dump` example reads these LONG DST files with events > 0: 80 % (all earlier reads were short DSTs; long DSTs carry the short-DST content plus more, but this has not been tried).
- Given LIFTED and events read, N4 PASS: 85 %. About 30,000 DYMU3 events in two files leave room for many pairs. The main risk is the loose muon flag in these files.
- Overall chance that N4 passes in this job: about 55 %.

## 5. Files

`jobs/dimu-n4mc-rl-v1/`: `job.json`, `fetch.sh` (0.1.3), `inner_n4mc.sh`, `evcap.sh` (0.1.0, same as v3), `xrdfix.sh` (0.1.0, same as v2/v3).
