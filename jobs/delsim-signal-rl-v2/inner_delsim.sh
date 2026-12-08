#!/bin/bash
# Inner script for delsim-signal-rl-v2 (PLAN amendment 0.49): runs INSIDE the DELPHI image via
# delphi_rootless.sh 0.1.1. Runs the committed delsim/run_delsim.sh 0.1.0 (plan v0.11 section 4e,
# gates D1-D8 unchanged) with the two preparations of the staged v1 (REPO pinned to the staging
# commit; dimusel.py and btagcal.py placed in /tmp/code) plus the two entry fixes that the data
# jobs needed and that v1 was staged without:
#   3. source /work/xrdfix.sh first (xrdfix 0.1.0, as dimu-ntuple-rl-v2/v3 and dimu-val9293-rl-v2),
#      so the SKELANA build of stage 6 can link the XRootD-enabled CERNLIB (-lXrdPosix);
#   4. one line, 'source /work/evcap.sh', right after stage 6 writes PDLINPUT (after the USER02
#      swap), so evcap 0.1.0 lifts the DELPHI dump example's 10-event demonstration limit exactly
#      as in dimu-ntuple-rl-v3 and dimu-val9293-rl-v2. Without it sigana would see 10 events.
# Simulation only: no real-data dimuon mass is read, so blinding does not apply.
# MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. Apache-2.0.
export PYTHONDONTWRITEBYTECODE=1
C=87504c33cd461286f251697e6b0ffac2ac98d99f
B=https://raw.githubusercontent.com/munimtechnologies/delphi-dimuon-30gev
source /work/xrdfix.sh
mkdir -p /tmp/code
cp /work/dimusel.py /work/btagcal.py /tmp/code/
sed -e 's/\r$//' -e "s#^REPO=$B/main\$#REPO=$B/$C#" /work/run_delsim.sh > /tmp/rd_a.sh
awk '{ print } /^[ \t]*echo "FILE = [$]SDST" > PDLINPUT$/ { print "    source /work/evcap.sh"; n++ } END { if (n != 1) exit 7 }' \
  /tmp/rd_a.sh > /tmp/run_delsim.sh
hook=$?
if [ $hook -ne 0 ]; then
  echo "FATAL: evcap hook point (the PDLINPUT line of stage 6) not found once in run_delsim.sh (awk rc=$hook)"
  echo "DELSIM_RL: run_delsim rc=7"
  exit 7
fi
echo "DELSIM_RL: prepared run_delsim.sh (diff against committed file follows)"
diff /work/run_delsim.sh /tmp/run_delsim.sh
if grep -q "^REPO=$B/$C\$" /tmp/run_delsim.sh; then
  echo "DELSIM_RL: repo pin OK $C"
else
  echo "FATAL: repo pin FAILED"
  echo "DELSIM_RL: run_delsim rc=7"
  exit 7
fi
echo "EVCAP_HOOK: inserted at line $(grep -n 'source /work/evcap.sh' /tmp/run_delsim.sh | cut -d: -f1)"
ls -la /tmp/code
OUT=/out bash /tmp/run_delsim.sh
rc=$?
echo "DELSIM_RL: run_delsim rc=$rc"
sed 's/^/DELSIM_RL_STATUS: /' /out/delsim/status.txt 2>/dev/null
[ -f /out/delsim/sigana.json ] && echo "DELSIM_RL: sigana.json bytes=$(stat -c %s /out/delsim/sigana.json)" \
  || echo "DELSIM_RL: sigana.json MISSING"
for f in /out/delsim/sig_V_v94c.mv2ev.txt.gz; do
  [ -f "$f" ] && echo "DELSIM_RL: ntuple events $(zcat "$f" | wc -l) lines in $(basename "$f")"
done
exit $rc
