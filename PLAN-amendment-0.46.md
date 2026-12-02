# PLAN amendment v0.46: dimu-ntuple-rl-v2 graded (N0-N2 PASS; N3, N4 FAIL on a 10-event demo limit); evcap 0.1.0 filed as dimu-ntuple-rl-v3; N4 moved to a Z -> mu mu sample

MV2 of Munim, Inc. (mv2@munimtech.com), 2026-12-02. Made with AI agents working in MV2's name; **not yet checked by a physicist**. CC BY 4.0 (text); code Apache-2.0.

Part of the pre-registration. Written **after** job `dimu-ntuple-rl-v2` finished and **before** `dimu-ntuple-rl-v3` runs. No test, threshold, prior or blinding rule of plan v0.11 or amendments 0.12-0.45 is changed, except that gate N4 gets a sample that can pass it (section 3b). No dimuon mass above 5 GeV in hadronic DELPHI data events has been computed or looked at. The per-file ntuples the job keeps (`*.ev.txt.gz`, `*.pa.txt.gz`) have not been opened and are not committed.

## 1. Grades of `dimu-ntuple-rl-v2` (gates of amendment 0.35)

Job ran on the Blade on 2026-12-02, 03:28-03:50 UTC (1,290 s), same image and rootfs volume as v1 (`delphi-al9-rootfs`, reused). All seven fetched files matched their FATAL pins (`fetch rc=0`); hashes are in `analysis/results/ntuple-rl/v2/sha256.txt`.

| id | statement (amendment 0.35) | prior | grade | evidence |
|---|---|---|---|---|
| N0 | the image is unpacked and a shell runs inside it | 60 % | **PASS** | `ROOTLESS: R0=PASS R1=PASS method=proot_static statx=PASS env=PASS id=1000:1000 xrdfs=PASS inner_rc=0` |
| N1 | the SKELANA job with MV2's USER02 builds | 35 % | **PASS** | `XRDFIX: version=0.1.0 result=READY` (route B: `libXrdPosix.so.3.0.0` and three other versioned libraries copied from `/usr/lib64`); `dump.exe` built and ran, `run_ntuple rc=0` |
| N2 | >= 4 of 6 data files and >= 2 of 4 simulation files read with events > 0 | 30 % | **PASS** | 6 of 6 data files (`Y13709.1, .41, .81, .121, .161, .201`) and 4 of 4 KK2f files, each `rc=0 events=10` |
| N3 | Z -> mu mu in data: >= 20 pairs, median 88-94 GeV | 20 % | **FAIL** | 4 pairs (median 89.82 GeV, quartiles 83.14 / 89.82 / 96.17) in 60 events |
| N4 | the same in simulation | 20 % | **FAIL** | 0 pairs in 40 events |

The 0.44 expectations were: XRDFIX READY via route B 70 % (it was route B), and given READY, N1 PASS 75 % (it passed). This is the first time MV2's own DELPHI analysis routine has read DELPHI events.

## 2. Why N3 and N4 failed: a 10-event demonstration limit

Every one of the ten files stopped at exactly 10 events (`runs.txt`). `run_ntuple.sh` builds from the official DELPHI `dump` example and replaces only its USER02 deck. The example's USER01 keeps a demonstration limit that ends the job after 10 events (a condition on `NEVENT`); an independent public DELPHI open-data pipeline lifts the same limit in the same way ([phymanshu/delphi-lc-charm](https://github.com/phymanshu/delphi-lc-charm), `dump/delphi_dump.sh`). With 60 data events, N3's 20 pairs could not be reached. The 4 pairs found already sit at the Z mass (median 89.8 GeV), which is a sign the muon selection works, but 4 is not 20, and the grade stays FAIL.

N4 has a second problem that more events will not fix: the only simulation in this slice is KK2f Z -> q qbar (`kk2f4146_qqpy_91.25_*.sdst`), which contains no Z -> mu mu events. As written, N4 could never pass on it. A search of the CERN Open Data portal on 2026-12-02 (queries "DELPHI kk2f mumu 94", "DELPHI simulation mumu", "\"91.25\" AND mumu", "DELPHI kk2f4146") found Z -> q qbar KK2f samples at the Z pole and LEP2 Higgs samples with Z -> mu mu, but no Z-pole Z -> mu mu simulation record.

## 3. The fixes (run control and sample only)

### 3a. evcap 0.1.0 (job `dimu-ntuple-rl-v3`)

`dimu-ntuple-rl-v3` is v2 with one addition. The inner script inserts one line, `source /work/evcap.sh`, into its private copy of `run_ntuple.sh` 0.3.0, right after the USER02 swap. `evcap.sh` rewrites `NEVENT .GT. 10)` (or `.GE.`, any spacing or case) in the example's cradle to `NEVENT.GT.99999999)`, checks that each edited line still fits Fortran fixed form (72 columns; otherwise it restores the original), writes the lines it saw before and after to `evcap_before.txt` / `evcap_after.txt` (diagnosis only, not republished: they quote GPL example code), and prints `EVCAP: ... result=LIFTED|NOTFOUND|TOOLONG`.

Nothing else changes: same pinned analysis files (`run_ntuple.sh` b86eaecb..., `mv2user02.car` 24758ca8..., `validate.py` 485fffc7..., `test_validate.py` 7e704257..., all from commit `5daccc46`), same entry wrapper (delphi-rootless 0.1.1), same xrdfix 0.1.0, same file slice (every 40th file of Y13709, 6 data files; 4 KK2f files), same selection, same gates, same blinding. The inner script also lists the public DELPHI simulation directories one level deep (`/out/simdirs.txt`) for section 3b. Files: `jobs/dimu-ntuple-rl-v3/`.

### 3b. N4 gets a Z -> mu mu sample

N4 keeps its statement and thresholds (>= 20 opposite-sign muon pairs with <= 4 charged tracks and p > 15 GeV, median 88-94 GeV) but is read on a sample that contains Z -> mu mu, chosen by this rule, fixed now:

1. If `simdirs.txt` shows a public 1994-detector (v94*) Z-pole simulation of e+e- -> mu+mu- (a directory or file name containing `mumu`, `mmpy` or `kk2f4143`), job `dimu-n4mc-rl-v1` reads 2 of its files with the v3 driver unchanged except `MC_*` switches pointing at it.
2. Otherwise, `dimu-n4mc-rl-v1` generates 300 events with DELPHI's own simulation (`runsim -VERSION v94c -igen mumu -EBEAM 45.625 -NEVMAX 300`, the internal generator the DELPHI simulation guide lists, already used for the 3-event smoke test in `delsim/run_delsim.sh`) and runs the v3 driver on the resulting short DST.

The KK2f Z -> q qbar files stay in the validation slice for what they were meant for (tag rates, b-tag and impact-parameter distributions, reported only).

## 4. Order and expectations, written before v3 runs

- `EVCAP: result=LIFTED`: 80 %. NOTFOUND (the limit is written differently): 15 %. TOOLONG: 5 %.
- Given LIFTED, N3 PASS: 75 % (the main risks are the muon momentum cut and short-DST muon identification flags, which N3 exists to check).
- On v3 return: grades go into amendment 0.47. If EVCAP is LIFTED and N0-N3 pass, the staged `dimu-val9293-rl-v1` and `delsim-signal-rl-v1` are re-staged as `-rl-v2` with xrdfix 0.1.0 and evcap 0.1.0 added (both build from the same example and would otherwise hit the same link error and the same 10-event limit), and `dimu-n4mc-rl-v1` is built by the rule in 3b. Neither re-staged job changes any analysis file, cut or gate.
- If EVCAP is NOTFOUND or TOOLONG, `evcap_before.txt` shows how the limit is written, and evcap 0.1.1 goes into amendment 0.47 before anything else is filed.
- If EVCAP is LIFTED and N3 FAILS, the muon selection is studied on Z -> mu mu first (0.35 rule) and the blinding is not touched.
- N3 and N4 must both PASS before any DELPHI data enter a physics test (unchanged).

## 5. Why this is worth the effort (unchanged)

ALEPH archived data show a dimuon excess near 30 GeV in Z -> b bbar events (Heister, arXiv:1610.06536); MV2's published ALEPH re-analysis puts its global significance at about 2 sigma. DELPHI recorded the same kind of collisions. A first DELPHI look, with the selection fixed in advance, would be the first independent test from a second LEP experiment. DELPHI open data are now being analysed by others too (arXiv:2611.35115, 2611.35105; no dimuon resonance search as of 2026-12-01).
