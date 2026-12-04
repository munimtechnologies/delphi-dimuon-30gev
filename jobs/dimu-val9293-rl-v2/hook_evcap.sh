#!/bin/bash
# hook_evcap 0.1.0 (PLAN amendment 0.47, job dimu-val9293-rl-v2). Run once by the private copy
# of run_val9293.sh, right after that script has written /tmp/run_ntuple.sh. It inserts the line
# 'source /work/evcap.sh' after the USER02 swap of /tmp/run_ntuple.sh, by exactly the rule that
# inner_ntuple.sh of dimu-ntuple-rl-v3 used (the line "grep -c 'MV2DIMU' $TARGET", which must
# occur once). Exit 7 if the hook point is not found (nothing then runs).
# Part of the open DELPHI test of the ALEPH 30 GeV dimuon excess.
# MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. Apache-2.0.
awk '{ print } /^grep -c .MV2DIMU. [$]TARGET$/ { print "source /work/evcap.sh"; n++ } END { if (n != 1) exit 7 }' \
  /tmp/run_ntuple.sh > /tmp/run_ntuple.hooked
hook=$?
if [ $hook -ne 0 ]; then
  echo "FATAL: evcap hook point not found in /tmp/run_ntuple.sh (awk rc=$hook)"
  exit 7
fi
mv /tmp/run_ntuple.hooked /tmp/run_ntuple.sh
echo "EVCAP_HOOK: inserted after the USER02 swap ($(grep -n 'source /work/evcap.sh' /tmp/run_ntuple.sh | cut -d: -f1))"
exit 0
