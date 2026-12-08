jobs/delsim-signal-rl-v2/ -- FILED 2026-12-08 with PLAN amendment 0.49

The signal simulation of plan v0.11 section 4e (DELPHI detector simulation DELSIM, 1994 detector
v94c, of a 30.4 GeV dimuon signal radiated off the b line in Z -> b bbar), entered through
delphi-rootless 0.1.1. It measures DELPHI's dimuon mass resolution near 30 GeV and the signal
efficiency of the analysis's own selection. Simulation only: no real-data dimuon mass is read.

Same as the staged jobs/delsim-signal-rl-v1/ (never filed) plus two entry fixes the data jobs
needed after v1 was staged (amendment 0.49 section 2):
 - xrdfix 0.1.0 (sha256 c816f942...) sourced first, so stage 6 can link -lXrdPosix;
 - evcap 0.1.0 (sha256 04ed7c80...) sourced right after stage 6 writes PDLINPUT, so the DELPHI
   dump example reads every simulated event instead of stopping after 10.
fetch.sh refuses (rc=9) until PLAN-amendment-0.49.md is on main. Grades D1-D8 unchanged.

MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents; not yet checked by a physicist.
Code Apache-2.0; text CC BY 4.0.
