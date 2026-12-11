#!/bin/bash
# delsim-signal-rl fetch 0.5.0 (PLAN amendment 0.52) -- copy the committed DELSIM-route files into
# /work and check them. Signal simulation of plan v0.11 section 4e (gates D1-D8, unchanged).
#  * as 0.4.0, every fetched file has a FATAL sha256 pin (after CR stripping);
#  * fadfix.py, test_fadfix.py and fadfix_hook.sh are fetched from jobs/delsim-signal-rl-v3/ on
#    main and must equal the sha256 values that rl-v3 and rl-v4 printed (unchanged);
#  * simretry.sh 0.1.0 is no longer used; simretry2.sh (0.2.0), fadskip.py and test_fadskip.py
#    are shipped with this job;
#  * order guard: refuses (rc=9) unless PLAN-amendment-0.52.md is on main AND the shipped
#    inner_delsim.sh, simretry2.sh, fadskip.py and test_fadskip.py equal the copies under
#    jobs/delsim-signal-rl-v5/ on main (retries for up to 2 h: job and commit are made in the
#    same run).
# Part of the open DELPHI test of the ALEPH 30 GeV dimuon excess.
# MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. Apache-2.0.
set -u
S_COMMIT=87504c33cd461286f251697e6b0ffac2ac98d99f   # repo main at staging (delsim/, xkin/, analysis/)
R_COMMIT=9f575600c13bd0fc30e532c1bbd1736012d87996   # delphi-rootless 0.1.1
X_COMMIT=2ff5deaea912820a54ff24cb5a89c1f4b2a3106a   # holds jobs/dimu-ntuple-rl-v2/xrdfix.sh 0.1.0
E_COMMIT=b0a81c9a789e4ffb877bd26e49ef1d1eb3e29d8a   # holds jobs/dimu-ntuple-rl-v3/evcap.sh 0.1.0
GH=https://raw.githubusercontent.com/munimtechnologies/delphi-dimuon-30gev
OUT=${OUT:-/out}
rc=0
dl(){  # $1 url, $2 dest
  local k
  for k in 1 2 3 4 5; do
    if curl -fsSL --max-time 120 -o "$2" "$1"; then return 0; fi
    echo "attempt $k for $1 failed"; sleep 20
  done
  return 1
}
get(){  # $1 commit or branch, $2 repo path, $3 expected sha256 (after CR stripping)
  local dest=/work/$(basename "$2")
  dl "$GH/$1/$2" "$dest" || { echo "FETCH FAIL $2"; rc=1; return; }
  sed -i 's/\r$//' "$dest"
  local got
  got=$(sha256sum "$dest" | cut -d' ' -f1)
  if [ "$got" != "$3" ]; then
    echo "PIN FAIL $2: got $got want $3"; rc=1
  else
    echo "PIN OK $2 $got"
  fi
}
order_once(){
  local f a b
  curl -fsSL --max-time 120 -o /tmp/amend052.md "$GH/main/PLAN-amendment-0.52.md?t=$(date +%s)" \
    && grep -q 'PLAN amendment v0.52' /tmp/amend052.md || { echo "ORDER WAIT PLAN-amendment-0.52.md not on main yet"; return 1; }
  for f in inner_delsim.sh simretry2.sh fadskip.py test_fadskip.py; do
    curl -fsSL --max-time 120 -o /tmp/main_$f "$GH/main/jobs/delsim-signal-rl-v5/$f?t=$(date +%s)" \
      || { echo "ORDER WAIT jobs/delsim-signal-rl-v5/$f not on main yet"; return 1; }
    a=$(sed 's/\r$//' /tmp/main_$f | sha256sum | cut -d' ' -f1)
    b=$(sed 's/\r$//' /work/$f | sha256sum | cut -d' ' -f1)
    [ "$a" = "$b" ] || { echo "ORDER DIFF $f shipped=$b main=$a"; return 1; }
    echo "ORDER OK $f $b"
  done
  echo "ORDER OK PLAN-amendment-0.52.md on main $(sha256sum /tmp/amend052.md | cut -d' ' -f1)"
  return 0
}
# 0. order guard (up to 13 tries, 10 minutes apart)
k=0
until order_once; do
  k=$(( k + 1 ))
  if [ $k -ge 13 ]; then
    echo "ORDER FAIL amendment 0.52 or the job's code is not on main; nothing was run"
    echo "fetch rc=9"; exit 9
  fi
  sleep 600
done
# 1. rootless entry
get $R_COMMIT rootless/ocipull.py         bb3230f0a211e1d9974ca65197f20863349f25c243c8c9fed841116a7df2b303
get $R_COMMIT rootless/delphi_rootless.sh b57b83c5fc514ea4904f806df332ff60d8af6d1c46f0f9d006971a9c75d40ab2
get $R_COMMIT rootless/delphi_env.sh      fe14fd968d99dd95e1fec20ffed658b8f30dab632cb367916e47c953748b4689
# 2. entry fixes
get $X_COMMIT jobs/dimu-ntuple-rl-v2/xrdfix.sh c816f9426d20dad5f37863065fa6d6165f1c8ae6772bea0f41dee1bc25955ce2
get $E_COMMIT jobs/dimu-ntuple-rl-v3/evcap.sh  04ed7c8036120567473c2005c510565874794b56420452a7a94f1db816ce2643
# 3. staged DELSIM route (pins = the values rl-v2 printed)
get $S_COMMIT delsim/run_delsim.sh   9218d13235306d69d1ea884a7261a905988a50a63f6c41511e1360e434840934
get $S_COMMIT delsim/gen_signal.py   c874636d57b4c48b0eb72879f75eca299975fa66b7f8ce6d67adcb67ae561c96
get $S_COMMIT delsim/sigana.py       2f6e6de2a0999840f79f83ba817778f30ac57db5e42ac6fa05e56a8fc0775f31
get $S_COMMIT delsim/test_sigana.py  7bbde686f2399c73a1846308fe9c7e1c920ad67e06f8ea27d874a25ed42dc6e8
get $S_COMMIT delsim/mv2user02s.car  de1137e24754e69ce92f41b229a8fb6af250d9424450cd960cdd1651996e29d1
get $S_COMMIT analysis/dimusel.py    e5b7ef656f2da90ed2611a9fff58652abf647cc7b8cca806c7f74c1161f1571b
get $S_COMMIT analysis/btagcal.py    8a7ccbc139c2e24dcd79e4d23995ce34c387527faa0afef21232967ae96b624d
# 4. amendment-0.50 code, unchanged since rl-v3 (pins = the values rl-v3 and rl-v4 printed)
get main jobs/delsim-signal-rl-v3/fadfix.py      4161609273821e9806b36cd202502becb5395783603cb8271e31c6f179968319
get main jobs/delsim-signal-rl-v3/test_fadfix.py 970a34b6dc11370da58948c227b2357f93fc02d141350957ef05c3bf2d58b070
get main jobs/delsim-signal-rl-v3/fadfix_hook.sh 06fafe689769f140d4161125beea699f148ca603758e625db6d8d6520f13e91e
grep -q '^VERSION=0.1.1' /work/delphi_rootless.sh || { echo "delphi_rootless.sh is not 0.1.1"; rc=1; }
grep -q '^XRDFIX_VERSION=0.1.0' /work/xrdfix.sh || { echo "xrdfix.sh is not 0.1.0"; rc=1; }
grep -q '^EVCAP_VERSION=0.1.0' /work/evcap.sh || { echo "evcap.sh is not 0.1.0"; rc=1; }
grep -q '^REPO=https://raw.githubusercontent.com/munimtechnologies/delphi-dimuon-30gev/main$' /work/run_delsim.sh \
  || { echo "run_delsim.sh REPO line not as expected (inner pin would not apply)"; rc=1; }
[ "$(grep -c '^[[:space:]]*echo "FILE = [$]SDST" > PDLINPUT$' /work/run_delsim.sh)" = 1 ] \
  || { echo "evcap hook point not found exactly once in run_delsim.sh"; rc=1; }
[ "$(grep -c '^[[:space:]]*cp [$]FAD my_events[.]fadgen$' /work/run_delsim.sh)" = 1 ] \
  || { echo "fadfix hook point not found exactly once in run_delsim.sh"; rc=1; }
[ "$(grep -c '^[[:space:]]*RC=[$][?]; DT=' /work/run_delsim.sh)" = 1 ] \
  || { echo "retry hook point not found exactly once in run_delsim.sh"; rc=1; }
[ "$(grep -c 'timeout 18000 runsim' /work/run_delsim.sh)" = 2 ] \
  || { echo "the two main-run time limits were not found in run_delsim.sh"; rc=1; }
[ "$(grep -c 'timeout 1800 runsim' /work/run_delsim.sh)" = 1 ] \
  || { echo "the one pre-run line (already 1800 s) was not found in run_delsim.sh"; rc=1; }
[ "$(sed 's/\r$//' /work/simretry2.sh | grep -c '^SIMRETRY_VERSION=0.2.0$')" = 1 ] \
  || { echo "simretry2.sh is not simretry 0.2.0"; rc=1; }
{ echo "delsim commit $S_COMMIT"; echo "rootless commit $R_COMMIT"; echo "xrdfix commit $X_COMMIT";
  echo "evcap commit $E_COMMIT"; } > $OUT/sha256.txt
(cd /work && sha256sum ocipull.py delphi_rootless.sh delphi_env.sh xrdfix.sh evcap.sh run_delsim.sh \
   gen_signal.py sigana.py test_sigana.py mv2user02s.car dimusel.py btagcal.py inner_delsim.sh fetch.sh \
   fadfix.py test_fadfix.py fadfix_hook.sh simretry2.sh fadskip.py test_fadskip.py) | tee -a $OUT/sha256.txt
echo "fetch rc=$rc"
exit $rc
