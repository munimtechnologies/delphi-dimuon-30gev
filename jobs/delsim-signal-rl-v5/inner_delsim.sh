#!/bin/bash
# Inner script for delsim-signal-rl-v5 (PLAN amendment 0.52): runs INSIDE the DELPHI image via
# delphi_rootless.sh 0.1.1. Identical to delsim-signal-rl-v4's inner_delsim.sh except that the hook
# after the main DELSIM run is simretry2.sh (simretry 0.2.0) instead of simretry.sh (0.1.0).
# Runs the committed delsim/run_delsim.sh 0.1.0 (plan v0.11 section 4e, gates D1-D8 unchanged)
# prepared as in delsim-signal-rl-v2 (REPO pinned to the staging commit; dimusel.py and btagcal.py
# in /tmp/code; xrdfix 0.1.0 first; evcap 0.1.0 after PDLINPUT) plus the changes of amendment 0.50:
#   5. 'source /work/fadfix_hook.sh' right after stage 5 copies the events to my_events.fadgen
#      (fadfix 0.1.0: old-style codes for already-decayed hadrons only);
#   6. a retry hook right after the main DELSIM run;
#   7. the main run's time limit 18000 s -> 1800 s.
# WHY v5: rl-v4 ran DELSIM for the first time: 68 events in about 75 s, then no progress inside
# event 69 until the 1800 s limit. simretry 0.2.0 removes an event DELSIM hangs on (from the
# simulated file and from the truth file alike, at most 6 events, each written out as text) and
# repeats the run; its handling of rejected particle codes is that of 0.1.0.
# Simulation only: no real-data dimuon mass is read, so blinding does not apply.
# MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. Apache-2.0.
export PYTHONDONTWRITEBYTECODE=1
C=87504c33cd461286f251697e6b0ffac2ac98d99f
B=https://raw.githubusercontent.com/munimtechnologies/delphi-dimuon-30gev
source /work/xrdfix.sh
mkdir -p /tmp/code
cp /work/dimusel.py /work/btagcal.py /tmp/code/
sed -e 's/\r$//' -e "s#^REPO=$B/main\$#REPO=$B/$C#" -e 's/timeout 18000 runsim/timeout 1800 runsim/' \
  /work/run_delsim.sh > /tmp/rd_a.sh
awk '{ print }
  /^[ \t]*echo "FILE = [$]SDST" > PDLINPUT$/ { print "    source /work/evcap.sh"; a++ }
  /^[ \t]*cp [$]FAD my_events[.]fadgen$/ { print "  source /work/fadfix_hook.sh"; b++ }
  /^[ \t]*RC=[$][?]; DT=/ { print "  source /work/simretry2.sh"; c++ }
  END { if (a != 1 || b != 1 || c != 1) exit 7 }' /tmp/rd_a.sh > /tmp/run_delsim.sh
hook=$?
if [ $hook -ne 0 ]; then
  echo "FATAL: a hook point (PDLINPUT line, fadgen copy or main-run RC line) was not found exactly once in run_delsim.sh (awk rc=$hook)"
  echo "DELSIM_RL: run_delsim rc=7"
  exit 7
fi
echo "DELSIM_RL: prepared run_delsim.sh; edited lines follow (line number: text)"
grep -n -E '^REPO=|timeout 1800 runsim|timeout 18000 runsim|source /work/(evcap|fadfix_hook|simretry2)[.]sh' /tmp/run_delsim.sh | cut -c1-220
ok=1
grep -q "^REPO=$B/$C\$" /tmp/run_delsim.sh || { echo "FATAL: repo pin FAILED"; ok=0; }
# the two main-run lines (they carry -NEVMAX $NEVRUN) must now have the 1800 s limit
n_main=$(grep -c 'timeout 1800 runsim .*-NEVMAX [$]NEVRUN' /tmp/run_delsim.sh)
[ "$n_main" = 2 ] || { echo "FATAL: main-run time-limit edit applied to $n_main lines, expected 2"; ok=0; }
# the 5-event pre-run line must be untouched (1800 s already in the committed file)
n_pre=$(grep -c 'timeout 1800 runsim .*-NEVMAX 5 ' /tmp/run_delsim.sh)
[ "$n_pre" = 1 ] || { echo "FATAL: pre-run line count is $n_pre, expected 1"; ok=0; }
[ "$(grep -c 'timeout 18000 runsim' /tmp/run_delsim.sh)" = 0 ] || { echo "FATAL: an 18000 s limit is left"; ok=0; }
# the retry hook must be simretry 0.2.0 and its event-removal tool must be there
grep -q '^SIMRETRY_VERSION=0.2.0$' /work/simretry2.sh || { echo "FATAL: /work/simretry2.sh is not simretry 0.2.0"; ok=0; }
[ -f /work/fadskip.py ] || { echo "FATAL: /work/fadskip.py missing"; ok=0; }
[ "$(grep -c 'source /work/simretry2.sh' /tmp/run_delsim.sh)" = 1 ] || { echo "FATAL: retry hook not inserted exactly once"; ok=0; }
if [ $ok -ne 1 ]; then
  echo "DELSIM_RL: run_delsim rc=7"
  exit 7
fi
echo "DELSIM_RL: repo pin OK $C; main-run limits 1800 s on $n_main lines, pre-run line unchanged"
echo "EVCAP_HOOK: inserted at line $(grep -n 'source /work/evcap.sh' /tmp/run_delsim.sh | cut -d: -f1)"
echo "FADFIX_HOOK: inserted at line $(grep -n 'source /work/fadfix_hook.sh' /tmp/run_delsim.sh | cut -d: -f1)"
echo "SIMRETRY_HOOK: simretry2.sh inserted at line $(grep -n 'source /work/simretry2.sh' /tmp/run_delsim.sh | cut -d: -f1)"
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
