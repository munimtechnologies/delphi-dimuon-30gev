#!/bin/bash
# dimu-ntuple-rl fetch 0.1.3 -- copy the committed DELPHI-route files into /work and record sha256.
# 0.1.3 (amendment 0.46.1, job dimu-n4mc-rl-v1): fetch 0.1.2 (job dimu-ntuple-rl-v3) unchanged,
# except that the hash list names the N4 inner script (inner_n4mc.sh) instead of inner_ntuple.sh.
# The same seven files from the same commits, FATAL-pinned by the same sha256 values (printed by
# dimu-ntuple-rl-v1 and -v2). xrdfix.sh 0.1.0 is taken from the repository copy committed with
# amendment 0.44 and checked against the sha256 that v2 printed; if it differs, the workdir copy
# is kept and its hash printed. evcap.sh 0.1.0 and inner_n4mc.sh sit in the workdir and are
# committed to jobs/dimu-n4mc-rl-v1/ before the job runs.
# Part of the open DELPHI test of the ALEPH 30 GeV dimuon excess.
# MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. Apache-2.0.
set -u
A_COMMIT=5daccc46608c7a47c577bdbaa974745778e7f2e9   # analysis files (unchanged since fetch 0.1.0)
R_COMMIT=9f575600c13bd0fc30e532c1bbd1736012d87996   # delphi-rootless 0.1.1
X_COMMIT=2ff5deaea912820a54ff24cb5a89c1f4b2a3106a   # main after amendment 0.45 (holds xrdfix 0.1.0)
X_SHA=c816f9426d20dad5f37863065fa6d6165f1c8ae6772bea0f41dee1bc25955ce2
GH=https://raw.githubusercontent.com/munimtechnologies/delphi-dimuon-30gev
OUT=${OUT:-/out}
rc=0
get(){  # $1 commit, $2 repo path, $3 expected sha256 of the file as committed
  local dest=/work/$(basename "$2") ok=0
  for k in 1 2 3 4 5; do
    if curl -fsSL --max-time 120 -o "$dest" "$GH/$1/$2"; then ok=1; break; fi
    echo "attempt $k for $2 failed"; sleep 20
  done
  [ $ok = 1 ] || { echo "FETCH FAIL $2"; rc=1; return; }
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
get $R_COMMIT rootless/ocipull.py         bb3230f0a211e1d9974ca65197f20863349f25c243c8c9fed841116a7df2b303
get $R_COMMIT rootless/delphi_rootless.sh b57b83c5fc514ea4904f806df332ff60d8af6d1c46f0f9d006971a9c75d40ab2
get $R_COMMIT rootless/delphi_env.sh      fe14fd968d99dd95e1fec20ffed658b8f30dab632cb367916e47c953748b4689
get $A_COMMIT ntuple/run_ntuple.sh        b86eaecb193ba6a75355ff51089f17e29a4ddc379cff1d156b9302e80704c5e2
get $A_COMMIT ntuple/mv2user02.car        24758ca8080335b3b320f99e4b293c87e2a6134a246d2c3bb188b6677b3ae5f3
get $A_COMMIT ntuple/validate.py          485fffc76543c8680b5208b2b7622eb2327eab91623f5c202e6b5082c12d4d0f
get $A_COMMIT ntuple/test_validate.py     7e70425787fe5bd3c0fa39503c4459b38283080e6553ab90cb788059fa5ccc2b
# xrdfix 0.1.0: repository copy if it matches v2's hash (after CR stripping), else the workdir copy.
if curl -fsSL --max-time 120 -o /tmp/xrdfix_repo.sh "$GH/$X_COMMIT/jobs/dimu-ntuple-rl-v2/xrdfix.sh"; then
  sed -i 's/\r$//' /tmp/xrdfix_repo.sh
  xg=$(sha256sum /tmp/xrdfix_repo.sh | cut -d' ' -f1)
  if [ "$xg" = "$X_SHA" ]; then
    cp /tmp/xrdfix_repo.sh /work/xrdfix.sh; echo "PIN OK jobs/dimu-ntuple-rl-v2/xrdfix.sh $xg (repository copy used)"
  else
    echo "PIN WARN jobs/dimu-ntuple-rl-v2/xrdfix.sh: repository copy $xg differs from v2's $X_SHA; workdir copy kept"
  fi
else
  echo "PIN WARN xrdfix.sh repository copy not fetched; workdir copy kept"
fi
grep -q '^VERSION=0.1.1' /work/delphi_rootless.sh || { echo "delphi_rootless.sh is not 0.1.1"; rc=1; }
grep -q '^set +u' /work/run_ntuple.sh || { echo "run_ntuple.sh lacks the set +u guard around profile sourcing"; rc=1; }
grep -q '^XRDFIX_VERSION=0.1.0' /work/xrdfix.sh || { echo "xrdfix.sh is not 0.1.0"; rc=1; }
grep -q '^EVCAP_VERSION=0.1.0' /work/evcap.sh || { echo "evcap.sh is not 0.1.0"; rc=1; }
grep -q "^grep -c 'MV2DIMU' \$TARGET\$" /work/run_ntuple.sh || { echo "evcap hook line not in run_ntuple.sh"; rc=1; }
grep -q -F 'DATA_DIRS:-Y13709' /work/run_ntuple.sh || { echo "run_ntuple.sh lacks the DATA_DIRS switch"; rc=1; }
{ echo "analysis commit $A_COMMIT"; echo "rootless commit $R_COMMIT"; echo "xrdfix commit $X_COMMIT"; } > $OUT/sha256.txt
(cd /work && sha256sum ocipull.py delphi_rootless.sh delphi_env.sh run_ntuple.sh mv2user02.car \
   validate.py test_validate.py inner_n4mc.sh fetch.sh xrdfix.sh evcap.sh) | tee -a $OUT/sha256.txt
echo "fetch rc=$rc"
exit $rc
