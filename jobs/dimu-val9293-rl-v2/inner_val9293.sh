#!/bin/bash
# Inner script for dimu-val9293-rl-v2 (PLAN amendment 0.47): runs INSIDE the DELPHI image via
# delphi_rootless.sh 0.1.1. Validation run 2 of plan v0.11 section 4j (1992 = Y13723 / v92e,
# 1993 = Y12340 / v93d; 3 data and 2 KK2f files per year), gates W1-W5 unchanged.
# Differences from the staged dimu-val9293-rl-v1 inner script, and nothing else:
#  1. source /work/xrdfix.sh first (xrdfix 0.1.0, as dimu-ntuple-rl-v2/v3);
#  2. run_val9293.sh (pinned at commit 0b674847 by fetch.sh) runs from a private copy in which
#     (a) the analysis code it downloads is read at commit 5daccc46 (the commit whose files
#         dimu-ntuple-rl-v3 used) instead of 'main', so it cannot change, and
#     (b) one line, 'bash /work/hook_evcap.sh || exit 7', follows the line that writes
#         /tmp/run_ntuple.sh, so evcap 0.1.0 lifts the DELPHI example's 10-event limit exactly
#         as it did in dimu-ntuple-rl-v3.
# Blind-safe: no dimuon mass above 5 GeV in hadronic data events is shown anywhere; dimusel
# spectra are blinded in 26-35 GeV (unchanged).
# MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. Apache-2.0.
export PYTHONDONTWRITEBYTECODE=1
A_COMMIT=5daccc46608c7a47c577bdbaa974745778e7f2e9
source /work/xrdfix.sh
sed 's/\r$//' /work/run_val9293.sh > /tmp/rv_a.sh
sed "s#delphi-dimuon-30gev/main#delphi-dimuon-30gev/${A_COMMIT}#" /tmp/rv_a.sh > /tmp/rv_b.sh
if [ "$(grep -c "delphi-dimuon-30gev/${A_COMMIT}" /tmp/rv_b.sh)" != 1 ] || grep -q 'delphi-dimuon-30gev/main' /tmp/rv_b.sh; then
  echo "FATAL: could not pin run_val9293.sh's analysis downloads to ${A_COMMIT}"
  echo "VAL9293_RL: run_val9293 rc=7"
  exit 7
fi
awk '{ print } /^grep -n .\/work. \/tmp\/run_ntuple\.sh/ { print "bash /work/hook_evcap.sh || exit 7"; n++ } END { if (n != 1) exit 7 }' \
  /tmp/rv_b.sh > /tmp/run_val9293.sh
hook=$?
if [ $hook -ne 0 ]; then
  echo "FATAL: hook point (the /work check after writing /tmp/run_ntuple.sh) not found in run_val9293.sh (awk rc=$hook)"
  echo "VAL9293_RL: run_val9293 rc=7"
  exit 7
fi
echo "VAL9293_PIN: analysis downloads at ${A_COMMIT}; hook at line $(grep -n 'hook_evcap' /tmp/run_val9293.sh | cut -d: -f1)"
bash /tmp/run_val9293.sh
rc=$?
echo "VAL9293_RL: run_val9293 rc=$rc"
for y in y92 y93; do
  grep -E '^(data|mc) ' /out/$y/ntuple/runs.txt 2>/dev/null | sed "s/^/VAL9293_RL_RUN: $y /"
done
exit $rc
