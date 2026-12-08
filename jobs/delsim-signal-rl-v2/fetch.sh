#!/bin/bash
# delsim-signal-rl fetch 0.2.0 (PLAN amendment 0.49) -- copy the committed DELSIM-route files into
# /work and check them. Signal simulation of plan v0.11 section 4e (gates D1-D8, unchanged).
#  * delphi-rootless 0.1.1: FATAL sha256 pins (same commit and values as dimu-val9293-rl-v2);
#  * xrdfix 0.1.0 and evcap 0.1.0: FATAL sha256 pins (after CR stripping), the values that
#    dimu-val9293-rl-v2 printed; xrdfix from commit 2ff5deae, evcap from commit b0a81c9a;
#  * delsim/, analysis/dimusel.py and analysis/btagcal.py at the staging commit 87504c33 (a commit
#    URL cannot change; sha256 printed and recorded), as the staged v1.
# Order guard: refuses (rc=9) unless PLAN-amendment-0.49.md is on main.
# Part of the open DELPHI test of the ALEPH 30 GeV dimuon excess.
# MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. Apache-2.0.
set -u
S_COMMIT=87504c33cd461286f251697e6b0ffac2ac98d99f   # repo main at staging (delsim/, xkin/, analysis/)
R_COMMIT=9f575600c13bd0fc30e532c1bbd1736012d87996   # delphi-rootless 0.1.1
X_COMMIT=2ff5deaea912820a54ff24cb5a89c1f4b2a3106a   # holds jobs/dimu-ntuple-rl-v2/xrdfix.sh 0.1.0
E_COMMIT=b0a81c9a789e4ffb877bd26e49ef1d1eb3e29d8a   # holds jobs/dimu-ntuple-rl-v3/evcap.sh 0.1.0
X_SHA=c816f9426d20dad5f37863065fa6d6165f1c8ae6772bea0f41dee1bc25955ce2
E_SHA=04ed7c8036120567473c2005c510565874794b56420452a7a94f1db816ce2643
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
get(){  # $1 commit, $2 repo path, $3 expected sha256 (after CR stripping) or COMMIT-ONLY
  local dest=/work/$(basename "$2")
  dl "$GH/$1/$2" "$dest" || { echo "FETCH FAIL $2"; rc=1; return; }
  sed -i 's/\r$//' "$dest"
  local got
  got=$(sha256sum "$dest" | cut -d' ' -f1)
  if [ "$3" = COMMIT-ONLY ]; then
    echo "PIN COMMIT-ONLY $2 $got (commit ${1:0:12})"
  elif [ "$got" != "$3" ]; then
    echo "PIN FAIL $2: got $got want $3"; rc=1
  else
    echo "PIN OK $2 $got"
  fi
}
# 0. order guard
if dl "$GH/main/PLAN-amendment-0.49.md" /tmp/amend049.md && grep -q 'PLAN amendment v0.49' /tmp/amend049.md; then
  echo "ORDER OK PLAN-amendment-0.49.md on main $(sha256sum /tmp/amend049.md | cut -d' ' -f1)"
else
  echo "ORDER FAIL PLAN-amendment-0.49.md is not on main yet; nothing was run"
  echo "fetch rc=9"; exit 9
fi
# 1. rootless entry (CR stripping does not change these LF files; values as printed before)
get $R_COMMIT rootless/ocipull.py         bb3230f0a211e1d9974ca65197f20863349f25c243c8c9fed841116a7df2b303
get $R_COMMIT rootless/delphi_rootless.sh b57b83c5fc514ea4904f806df332ff60d8af6d1c46f0f9d006971a9c75d40ab2
get $R_COMMIT rootless/delphi_env.sh      fe14fd968d99dd95e1fec20ffed658b8f30dab632cb367916e47c953748b4689
# 2. entry fixes
get $X_COMMIT jobs/dimu-ntuple-rl-v2/xrdfix.sh $X_SHA
get $E_COMMIT jobs/dimu-ntuple-rl-v3/evcap.sh  $E_SHA
# 3. staged DELSIM route
for p in delsim/run_delsim.sh delsim/gen_signal.py delsim/sigana.py delsim/test_sigana.py \
         delsim/mv2user02s.car analysis/dimusel.py analysis/btagcal.py; do
  get $S_COMMIT $p COMMIT-ONLY
done
grep -q '^VERSION=0.1.1' /work/delphi_rootless.sh || { echo "delphi_rootless.sh is not 0.1.1"; rc=1; }
grep -q '^XRDFIX_VERSION=0.1.0' /work/xrdfix.sh || { echo "xrdfix.sh is not 0.1.0"; rc=1; }
grep -q '^EVCAP_VERSION=0.1.0' /work/evcap.sh || { echo "evcap.sh is not 0.1.0"; rc=1; }
grep -q 'mv2-delsim-signal 0.1.0' /work/run_delsim.sh || { echo "run_delsim.sh is not 0.1.0"; rc=1; }
grep -q 'mv2 sigana 0.3.0' /work/sigana.py || { echo "sigana.py is not 0.3.0"; rc=1; }
grep -q 'mv2 dimusel 0.3.0' /work/dimusel.py || { echo "dimusel.py is not 0.3.0"; rc=1; }
grep -q '^REPO=https://raw.githubusercontent.com/munimtechnologies/delphi-dimuon-30gev/main$' /work/run_delsim.sh \
  || { echo "run_delsim.sh REPO line not as expected (inner pin would not apply)"; rc=1; }
[ "$(grep -c '^[[:space:]]*echo "FILE = [$]SDST" > PDLINPUT$' /work/run_delsim.sh)" = 1 ] \
  || { echo "evcap hook point not found exactly once in run_delsim.sh"; rc=1; }
{ echo "delsim commit $S_COMMIT"; echo "rootless commit $R_COMMIT"; echo "xrdfix commit $X_COMMIT";
  echo "evcap commit $E_COMMIT"; } > $OUT/sha256.txt
(cd /work && sha256sum ocipull.py delphi_rootless.sh delphi_env.sh xrdfix.sh evcap.sh run_delsim.sh \
   gen_signal.py sigana.py test_sigana.py mv2user02s.car dimusel.py btagcal.py inner_delsim.sh fetch.sh) | tee -a $OUT/sha256.txt
echo "fetch rc=$rc"
exit $rc
