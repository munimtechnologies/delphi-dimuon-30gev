#!/bin/bash
# Inner script for dimu-ntuple-rl-v3 (PLAN amendment 0.46): runs INSIDE the DELPHI image via
# delphi_rootless.sh 0.1.1. Identical to the v2 inner script (amendment 0.44) except that
#  1. it inserts one line, 'source /work/evcap.sh', into its private copy of run_ntuple.sh 0.3.0
#     right after the USER02 swap; evcap 0.1.0 lifts the DELPHI 'dump' example's demonstration
#     limit of 10 events per job (USER01), which capped every file of v2 at 10 events;
#  2. before the ntuple run it lists the public DELPHI simulation directories one level deep
#     (/out/simdirs.txt), to find a Z-pole Z -> mu mu sample for gate N4 (amendment 0.46, 3b).
# run_ntuple.sh 0.3.0 runs with no switches set, so it behaves as 0.1.0: validation slice,
# every 40th file of Y13709, 6 data files, 4 Z->qq simulation files (now every event of each).
# Blind-safe: no dimuon mass above 5 GeV in hadronic data events is shown anywhere.
# MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. Apache-2.0.
export PYTHONDONTWRITEBYTECODE=1
export OUT=/out
source /work/xrdfix.sh
EOS=root://eospublic.cern.ch/
{
  echo "simulated-data/cern, one level deep (amendment 0.46, 3b)"
  for d in $(timeout 120 xrdfs $EOS ls /eos/opendata/delphi/simulated-data/cern 2>/dev/null); do
    echo "$d"
    timeout 60 xrdfs $EOS ls "$d" 2>/dev/null | sed 's/^/    /' | head -40
  done
} > /out/simdirs.txt 2>&1
echo "SIMDIRS: top=$(grep -c -v '^ ' /out/simdirs.txt) lines=$(wc -l < /out/simdirs.txt)"
sed 's/\r$//' /work/run_ntuple.sh | \
  awk '{ print } /^grep -c .MV2DIMU. [$]TARGET$/ { print "source /work/evcap.sh"; n++ } END { if (n != 1) exit 7 }' \
  > /tmp/run_ntuple.sh
hook=$?
if [ $hook -ne 0 ]; then
  echo "FATAL: evcap hook point not found in run_ntuple.sh (awk rc=$hook)"
  echo "NTUPLE_RL: run_ntuple rc=7"
  exit 7
fi
echo "EVCAP_HOOK: inserted after the USER02 swap ($(grep -n 'source /work/evcap.sh' /tmp/run_ntuple.sh | cut -d: -f1))"
bash /tmp/run_ntuple.sh
rc=$?
echo "NTUPLE_RL: run_ntuple rc=$rc"
grep -E '^(data|mc) ' /out/ntuple/runs.txt 2>/dev/null | sed 's/^/NTUPLE_RL_RUN: /'
exit $rc
