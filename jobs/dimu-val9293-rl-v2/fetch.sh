#!/bin/bash
# dimu-val9293-rl fetch 0.2.0 (PLAN amendment 0.47) -- copy the committed DELPHI-route files into
# /work and check them. Every file is FATAL-pinned:
#  * the three delphi-rootless 0.1.1 files: the same commit and sha256 values as dimu-ntuple-rl-v3;
#  * xrdfix 0.1.0 (repository copy at the amendment-0.45 commit) and evcap 0.1.0: the sha256 that
#    dimu-ntuple-rl-v3 printed (after CR stripping); evcap is taken from the repository copy of
#    jobs/dimu-ntuple-rl-v3/ if it matches, otherwise from the workdir copy if THAT matches;
#  * val9293/run_val9293.sh at the staging commit 0b674847 (a commit URL cannot change; its
#    sha256 is printed and recorded).
# Order guard: refuses (rc=9) unless PLAN-amendment-0.47.md is on main.
# Part of the open DELPHI test of the ALEPH 30 GeV dimuon excess.
# MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. Apache-2.0.
set -u
R_COMMIT=9f575600c13bd0fc30e532c1bbd1736012d87996   # delphi-rootless 0.1.1
X_COMMIT=2ff5deaea912820a54ff24cb5a89c1f4b2a3106a   # main after amendment 0.45 (holds xrdfix 0.1.0)
V_COMMIT=0b674847dc411cceac8b9ab67e33eefe806177e0   # val9293/run_val9293.sh as staged 2026-11-24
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
get(){  # $1 commit, $2 repo path, $3 expected sha256 of the file as committed
  local dest=/work/$(basename "$2")
  dl "$GH/$1/$2" "$dest" || { echo "FETCH FAIL $2"; rc=1; return; }
  local got
  got=$(sha256sum "$dest" | cut -d' ' -f1)
  if [ "$got" != "$3" ]; then
    echo "PIN FAIL $2: got $got want $3"; rc=1
  else
    echo "PIN OK $2 $got"
  fi
  sed -i 's/\r$//' "$dest"
  echo "fetched $2 at ${1:0:12} ($(stat -c %s "$dest") bytes)"
}
# 0. order guard
if dl "$GH/main/PLAN-amendment-0.47.md" /tmp/amend047.md && grep -q 'PLAN amendment v0.47' /tmp/amend047.md; then
  echo "ORDER OK PLAN-amendment-0.47.md on main $(sha256sum /tmp/amend047.md | cut -d' ' -f1)"
else
  echo "ORDER FAIL PLAN-amendment-0.47.md is not on main yet; nothing was run"
  echo "fetch rc=9"; exit 9
fi
# 1. rootless entry (same pins as dimu-ntuple-rl-v3)
get $R_COMMIT rootless/ocipull.py         bb3230f0a211e1d9974ca65197f20863349f25c243c8c9fed841116a7df2b303
get $R_COMMIT rootless/delphi_rootless.sh b57b83c5fc514ea4904f806df332ff60d8af6d1c46f0f9d006971a9c75d40ab2
get $R_COMMIT rootless/delphi_env.sh      fe14fd968d99dd95e1fec20ffed658b8f30dab632cb367916e47c953748b4689
# 2. xrdfix 0.1.0, repository copy (FATAL pin after CR stripping)
if dl "$GH/$X_COMMIT/jobs/dimu-ntuple-rl-v2/xrdfix.sh" /tmp/xrdfix_repo.sh; then
  sed -i 's/\r$//' /tmp/xrdfix_repo.sh
  xg=$(sha256sum /tmp/xrdfix_repo.sh | cut -d' ' -f1)
  if [ "$xg" = "$X_SHA" ]; then
    cp /tmp/xrdfix_repo.sh /work/xrdfix.sh; echo "PIN OK jobs/dimu-ntuple-rl-v2/xrdfix.sh $xg"
  else
    echo "PIN FAIL jobs/dimu-ntuple-rl-v2/xrdfix.sh: $xg != $X_SHA"; rc=1
  fi
else
  echo "FETCH FAIL jobs/dimu-ntuple-rl-v2/xrdfix.sh"; rc=1
fi
# 3. evcap 0.1.0: repository copy of v3, else the workdir copy; either must have v3's hash
eg=none
if dl "$GH/main/jobs/dimu-ntuple-rl-v3/evcap.sh" /tmp/evcap_repo.sh; then
  sed -i 's/\r$//' /tmp/evcap_repo.sh
  eg=$(sha256sum /tmp/evcap_repo.sh | cut -d' ' -f1)
fi
if [ "$eg" = "$E_SHA" ]; then
  cp /tmp/evcap_repo.sh /work/evcap.sh; echo "PIN OK jobs/dimu-ntuple-rl-v3/evcap.sh $eg (repository copy used)"
else
  sed -i 's/\r$//' /work/evcap.sh
  wg=$(sha256sum /work/evcap.sh | cut -d' ' -f1)
  if [ "$wg" = "$E_SHA" ]; then
    echo "PIN OK evcap.sh $wg (workdir copy used; repository copy gave $eg)"
  else
    echo "PIN FAIL evcap.sh: repository $eg, workdir $wg, want $E_SHA"; rc=1
  fi
fi
# 4. run_val9293.sh at the staging commit (hash recorded)
if dl "$GH/$V_COMMIT/val9293/run_val9293.sh" /work/run_val9293.sh; then
  sed -i 's/\r$//' /work/run_val9293.sh
  echo "PIN RECORDED val9293/run_val9293.sh at ${V_COMMIT:0:12} $(sha256sum /work/run_val9293.sh | cut -d' ' -f1)"
else
  echo "FETCH FAIL val9293/run_val9293.sh"; rc=1
fi
grep -q '^VERSION=0.1.1' /work/delphi_rootless.sh || { echo "delphi_rootless.sh is not 0.1.1"; rc=1; }
grep -q '^XRDFIX_VERSION=0.1.0' /work/xrdfix.sh || { echo "xrdfix.sh is not 0.1.0"; rc=1; }
grep -q '^EVCAP_VERSION=0.1.0' /work/evcap.sh || { echo "evcap.sh is not 0.1.0"; rc=1; }
grep -q 'run_val9293.sh -- validation run 2' /work/run_val9293.sh || { echo "run_val9293.sh is not the staged script"; rc=1; }
grep -q "^grep -n '/work' /tmp/run_ntuple.sh" /work/run_val9293.sh || { echo "hook point not in run_val9293.sh"; rc=1; }
{ echo "rootless commit $R_COMMIT"; echo "xrdfix commit $X_COMMIT"; echo "run_val9293 commit $V_COMMIT";
  echo "analysis commit (downloads inside run_val9293) 5daccc46608c7a47c577bdbaa974745778e7f2e9"; } > $OUT/sha256.txt
(cd /work && sha256sum ocipull.py delphi_rootless.sh delphi_env.sh run_val9293.sh xrdfix.sh evcap.sh \
   hook_evcap.sh inner_val9293.sh fetch.sh) | tee -a $OUT/sha256.txt
echo "fetch rc=$rc"
exit $rc
