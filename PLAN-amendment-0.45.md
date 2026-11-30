# PLAN amendment 0.45: DELPHI muon momentum scale and muon-tag efficiency from the new DELPHI open-data papers

Date: 2026-11-30 (UTC). Author: MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents; no human expert
has checked it yet. Text licensed CC BY 4.0.

**Written before any DELPHI dimuon mass has been computed.** Job `dimu-ntuple-rl-v1` failed at the
SKELANA link step (amendment 0.44: N1 FAIL), and `dimu-ntuple-rl-v2` is still queued. No DELPHI event
has been read by this project, so nothing below can be tuned to the blind 26-35 GeV window. Grading of
`dimu-ntuple-rl-v2` moves to amendment 0.46.

## Why now

On 2026-11-25 Ko, Lee, Liko, Moult, Qian and Zhang posted the first physics measurements made from
DELPHI open data at the Z pole:

- arXiv:2611.35115, "First Measurement of Bottom Flux in e+e- Collisions at sqrt(s)=91.2 GeV with DELPHI
  Open Data" (https://arxiv.org/abs/2611.35115)
- arXiv:2611.35105, "Forward-Backward Asymmetries from Bottom Flux Correlators with DELPHI Open Data"
  (https://arxiv.org/abs/2611.35105)

They use the same 1994 processing as this plan (short94_c2) and publish two inputs that this plan
lacked:

1. **A charged-track momentum-scale correction** for the 94C2 and 95D2 processings,
   `track_momentum_scale` v2 in https://github.com/delphi-fullDST-edm4hep/delphi-correctionlib
   (file `tracking/momentumScale_9495.json.gz`, commit `29f76a34adb0eeffe04807afc62927e96a93062b`,
   2026-11-03). Its README states that the stored momenta "are about 0.3% too high in the barrel", that
   the correction is for data only ("Don't apply it to simulation"), and that its `scale` and
   `alignment` systematics are independent, each "fully correlated across all tracks and events of a
   dataset, and uncorrelated between 94C2 and 95D2". The stated median end-cap `alignment` shift for
   p_T > 15 GeV is 1.7-4.8%, and 0.5-1.3% at 4-8 GeV.
2. **Muon-tag efficiencies and misidentification rates measured in the open data** (2611.35115,
   Appendix A.3, Table 8; p > 3 GeV, barrel 53-127 deg without 88.5-91.5 deg, end caps 20-42 and
   138-160 deg). For the "standard" tag: efficiency 87.5 +- 0.1% in data and 86.0 +- 0.1% in simulation;
   misidentification 0.73 +- 0.07% in data and 0.49 +- 0.04% in simulation (statistical uncertainties).

Neither paper looks at dimuon masses, a 30 GeV state or the ALEPH excess (Heister, arXiv:1610.06536).
They are new tooling and calibration, not prior work on this question. The test planned here is still,
as far as our searches show (arXiv listing of 2026-11-30 for hep-ex and hep-ph, plus the repositories
above), the first look at the ALEPH 30 GeV dimuon excess in a second LEP experiment.

## What this changes (and why it matters)

The plan fixes the signal at m = 30.40 GeV, Gamma = 1.78 GeV (section 5), expects a DELPHI resolution
between 0.25 and 0.75 GeV (check D3), and has **no momentum-scale calibration and no scale
systematic** anywhere (its nearest checks are the Z -> mu mu median, the J/psi peak and D2/D6). For a pair of near-massless muons m is proportional to sqrt(p1 p2), so a common relative
shift d of both momenta moves m by d. A 0.3% barrel bias moves 30.40 GeV by about 0.09 GeV (small). An
end-cap shift of 1.7-4.8% on one muon moves m by about 0.85-2.4%, i.e. 0.26-0.73 GeV, which is as large
as the expected resolution. The end caps are inside this plan's acceptance (|cos theta| < 0.95), so the
momentum scale must be handled before unblinding.

### R1. Nominal momentum scale (data only)

For 1994 (short94_c2) and 1995 (short95_d2) data, every muon candidate's momentum vector is multiplied
by `s = corr.evaluate(dataset, "nominal", r0, theta, p, q)` from `track_momentum_scale` at the pinned
commit above, with dataset "94C2" or "95D2", r0 = 0 (tracks from the primary vertex), theta and p of
the stored momentum and q = +1/-1. Energies are rebuilt with the muon mass. Simulation is never
corrected. The file is fetched at run time from the pinned commit and its sha256 is recorded in the
job's `fetch.txt`; it is not copied into this repository (that repository states no licence).
`correctionlib` (>= 2.6) is the only new dependency.

If the 1992-1993 extension of section 5d is triggered, those processings are not covered by the
correction. They are left uncorrected and carry a mass-scale nuisance of +-0.3% per barrel muon and
+-4.8% per end-cap muon (the largest end-cap value stated above), fully correlated within each year.

### R2. Momentum-scale systematics enter the verdict

Each of the four variations `scale_up`, `scale_down`, `alignment_up`, `alignment_down` is applied to
the data in place of `nominal`, and the fits of Test A and Test B are repeated with everything else
fixed. In line with the plan's rule for the two ALEPH normalisation readings (section 5): **a verdict of EXCLUDED or COMPATIBLE stands
only if the nominal fit and all four variations give it; otherwise it is INCONCLUSIVE.** All five
results are published side by side, whatever they show.

### R3. Muon tag (resolves a mismatch between sections 4 and 4f)

Section 4 asks for the "standard" or "tight" muon tag; section 4f's code note says "any MUCAL2 tag (or
standard)". **The primary selection is the "standard" tag** (bit 2 of KMUID(1)); "tight" stays a
cross-check. The plan's p > 2.5 GeV and |cos theta| < 0.95 cuts are unchanged.

### R4. Muon efficiency in simulation

The simulated signal efficiency is multiplied by (87.5 / 86.0) = 1.0174 per muon (1.0351 per pair),
and the full size of the correction (+-1.7% per muon, +-3.5% per pair) is a signal-normalisation
systematic: it enters the fits as a nuisance on the expected signal yield. Table 8 is measured for p > 3 GeV; candidates with 2.5 < p < 3 GeV use the same factor.

### R5. Fakes in simulation (information only)

Table 8 shows the simulation's standard-tag misidentification at about two thirds of the data's (0.49%
vs 0.73%). The background in the blind window is fitted from data sidebands (15-26 and 35-50 GeV), so this
changes no nominal number. Any simulation-based background comparison (D-checks, same-sign control)
reports it next to the result, and no D-check threshold is moved.

## What is not changed

The blind window, signal mass and width, histogram binning, background family, b-tag rule (AABTAG
QBTPRP at 38% event efficiency, calibrated by hemisphere double-tag), Tests A and B, their thresholds
and the gates N0-N4 of amendment 0.35 are unchanged. The Z -> mu mu gate N3 (median 88-94 GeV) is
evaluated on uncorrected momenta, as frozen.

## Prior work searched for this amendment (2026-11-30)

- arXiv new listings for hep-ex and hep-ph, 30 November 2026 (no paper on a 30 GeV dimuon state, the
  ALEPH excess or a DELPHI dimuon spectrum).
- arXiv:2611.35115 and arXiv:2611.35105 (abstracts and full text of 2611.35115, appendices included).
- https://github.com/delphi-fullDST-edm4hep/delphi-edm4hep (converter v0.1.0, GPL-3.0-or-later;
  Zenodo 10.5281/zenodo.23898390). Not used here: it needs the DELPHI and key4hep stacks from CVMFS.
  No GPL source is copied into this repository.
- https://github.com/delphi-fullDST-edm4hep/delphi-correctionlib at commit 29f76a34.
