#!/bin/bash
# dimu-y95-prod fetch 0.1.0 (PLAN amendment 0.57) -- copy the committed DELPHI-route and analysis
# files into /work and check them, for the 1995 production of plan v0.11 section 4h.
#  * order guard: refuses (rc=9) unless PLAN-amendment-0.57.md is on main AND the shipped
#    fetch95.sh, pointgrade.py and test_pointgrade.py equal the copies under jobs/dimu-y95-prod-v1/
#    on main (retries for up to 2 h: the job and the commit are made in the same run). Main is read
#    at one commit sha (GitHub API), printed, and every main file comes from that sha;
#  * inner_prod95.sh, prodana.py (0.2.0) and test_prodana.py come from jobs/dimu-y95-prod-v1/ at
#    that sha (their sha256 is recorded);
#  * DELPHI route and analysis code exactly as dimu-y94-prod-v1 (fetch.sh 0.1.0 of amendment 0.54):
#    same commits, same FATAL sha256 pins;
#  * the committed 1994 grade files (commit 96d1f98b, amendment 0.55) into /work/y94grade, for the
#    1994 re-grade at the working point of amendment 0.56.
# Part of the open DELPHI test of the ALEPH 30 GeV dimuon excess.
# MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. Apache-2.0.
set -u
S_COMMIT=87504c33cd461286f251697e6b0ffac2ac98d99f   # analysis/, ntuple/configs/ (as delsim-signal-rl-v5)
A_COMMIT=5daccc46608c7a47c577bdbaa974745778e7f2e9   # ntuple/ route files (as dimu-ntuple-rl-v3)
R_COMMIT=9f575600c13bd0fc30e532c1bbd1736012d87996   # delphi-rootless 0.1.1
X_COMMIT=2ff5deaea912820a54ff24cb5a89c1f4b2a3106a   # jobs/dimu-ntuple-rl-v2/xrdfix.sh 0.1.0
E_COMMIT=b0a81c9a789e4ffb877bd26e49ef1d1eb3e29d8a   # jobs/dimu-ntuple-rl-v3/evcap.sh 0.1.0
G_COMMIT=96d1f98b46dd2c3bcfa1a2cc49e0f5ac16230214   # results/dimu-y94-prod-v1/grade (amendment 0.55)
GH=https://raw.githubusercontent.com/munimtechnologies/delphi-dimuon-30gev
API=https://api.github.com/repos/munimtechnologies/delphi-dimuon-30gev/commits/main
JOB=jobs/dimu-y95-prod-v1
OUT=${OUT:-/out}
rc=0
MAIN_SHA=
mkdir -p /work/ana/configs /work/y94grade
dl(){  # $1 url, $2 dest
  local k
  for k in 1 2 3 4 5; do
    if curl -fsSL --max-time 120 -o "$2" "$1"; then return 0; fi
    echo "attempt $k for $1 failed"; sleep 20
  done
  return 1
}
get(){  # $1 commit, $2 repo path, $3 expected sha256 (after CR stripping) or RECORD, $4 dest dir
  local dest=$4/$(basename "$2")
  dl "$GH/$1/$2" "$dest" || { echo "FETCH FAIL $2"; rc=1; return; }
  sed -i 's/\r$//' "$dest"
  local got
  got=$(sha256sum "$dest" | cut -d' ' -f1)
  if [ "$3" = RECORD ]; then
    echo "PIN RECORD $2 $got (commit ${1:0:12})"
  elif [ "$got" != "$3" ]; then
    echo "PIN FAIL $2: got $got want $3"; rc=1
  else
    echo "PIN OK $2 $got"
  fi
}
order_once(){
  local f a b
  MAIN_SHA=$(curl -fsSL --max-time 60 "$API" | python3 -c 'import json,sys; print(json.load(sys.stdin)["sha"])' 2>/dev/null)
  [ ${#MAIN_SHA} -eq 40 ] || { echo "ORDER WAIT could not read the main commit sha"; return 1; }
  curl -fsSL --max-time 120 -o /tmp/amend057.md "$GH/$MAIN_SHA/PLAN-amendment-0.57.md" \
    && grep -q 'PLAN amendment v0.57' /tmp/amend057.md || { echo "ORDER WAIT PLAN-amendment-0.57.md not on main ${MAIN_SHA:0:12}"; return 1; }
  for f in fetch95.sh pointgrade.py test_pointgrade.py; do
    curl -fsSL --max-time 120 -o /tmp/main_$f "$GH/$MAIN_SHA/$JOB/$f" \
      || { echo "ORDER WAIT $JOB/$f not on main ${MAIN_SHA:0:12}"; return 1; }
    a=$(sed 's/\r$//' /tmp/main_$f | sha256sum | cut -d' ' -f1)
    b=$(sed 's/\r$//' /work/$f | sha256sum | cut -d' ' -f1)
    [ "$a" = "$b" ] || { echo "ORDER DIFF $f shipped=$b main=$a"; return 1; }
    echo "ORDER OK $f $b"
  done
  echo "ORDER OK PLAN-amendment-0.57.md on main $(sha256sum /tmp/amend057.md | cut -d' ' -f1)"
  echo "MAIN_COMMIT $MAIN_SHA"
  return 0
}
# 0. order guard (up to 13 tries, 10 minutes apart)
k=0
until order_once; do
  k=$(( k + 1 ))
  if [ $k -ge 13 ]; then
    echo "ORDER FAIL amendment 0.57 or the job's code is not on main; nothing was run"
    echo "fetch rc=9"; exit 9
  fi
  sleep 600
done
# 1. the job's own production files, from the same main commit
get $MAIN_SHA $JOB/inner_prod95.sh  RECORD /work
get $MAIN_SHA $JOB/prodana.py       RECORD /work
get $MAIN_SHA $JOB/test_prodana.py  RECORD /work
# 2. rootless entry and entry fixes (pins as in dimu-y94-prod-v1)
get $R_COMMIT rootless/ocipull.py              bb3230f0a211e1d9974ca65197f20863349f25c243c8c9fed841116a7df2b303 /work
get $R_COMMIT rootless/delphi_rootless.sh      b57b83c5fc514ea4904f806df332ff60d8af6d1c46f0f9d006971a9c75d40ab2 /work
get $R_COMMIT rootless/delphi_env.sh           fe14fd968d99dd95e1fec20ffed658b8f30dab632cb367916e47c953748b4689 /work
get $X_COMMIT jobs/dimu-ntuple-rl-v2/xrdfix.sh c816f9426d20dad5f37863065fa6d6165f1c8ae6772bea0f41dee1bc25955ce2 /work
get $E_COMMIT jobs/dimu-ntuple-rl-v3/evcap.sh  04ed7c8036120567473c2005c510565874794b56420452a7a94f1db816ce2643 /work
# 3. ntuple route (pins as in dimu-y94-prod-v1)
get $A_COMMIT ntuple/run_ntuple.sh    b86eaecb193ba6a75355ff51089f17e29a4ddc379cff1d156b9302e80704c5e2 /work
get $A_COMMIT ntuple/mv2user02.car    24758ca8080335b3b320f99e4b293c87e2a6134a246d2c3bb188b6677b3ae5f3 /work
get $A_COMMIT ntuple/validate.py      485fffc76543c8680b5208b2b7622eb2327eab91623f5c202e6b5082c12d4d0f /work
get $A_COMMIT ntuple/test_validate.py 7e70425787fe5bd3c0fa39503c4459b38283080e6553ab90cb788059fa5ccc2b /work
# 4. analysis code (outside the image)
get $S_COMMIT analysis/dimusel.py      e5b7ef656f2da90ed2611a9fff58652abf647cc7b8cca806c7f74c1161f1571b /work/ana
get $S_COMMIT analysis/btagcal.py      8a7ccbc139c2e24dcd79e4d23995ce34c387527faa0afef21232967ae96b624d /work/ana
get $S_COMMIT analysis/test_dimusel.py RECORD /work/ana
get $S_COMMIT analysis/test_btagcal.py RECORD /work/ana
for c in hemi_w1e-2 hemi_w3e-3 hemi_w1e-3 hemi_w3e-4 hemi_w1e-4; do
  get $S_COMMIT ntuple/configs/$c.json RECORD /work/ana/configs
done
# 5. the committed 1994 grade files (for the 1994 re-grade at the 0.56 working point)
for f in btagcal_y94.json btagcal_mc_y94.json grade_prod94.json \
         btagcal_y94s01.json btagcal_y94s02.json btagcal_y94s03.json btagcal_y94s04.json \
         btagcal_y94s05.json btagcal_y94s06.json btagcal_y94s07.json btagcal_y94s08.json; do
  get $G_COMMIT results/dimu-y94-prod-v1/grade/$f RECORD /work/y94grade
done
grep -q '^VERSION=0.1.1' /work/delphi_rootless.sh || { echo "delphi_rootless.sh is not 0.1.1"; rc=1; }
grep -q '^XRDFIX_VERSION=0.1.0' /work/xrdfix.sh || { echo "xrdfix.sh is not 0.1.0"; rc=1; }
grep -q '^EVCAP_VERSION=0.1.0' /work/evcap.sh || { echo "evcap.sh is not 0.1.0"; rc=1; }
grep -q 'mv2dimu-ntuple 0.3.0' /work/run_ntuple.sh || { echo "run_ntuple.sh is not 0.3.0"; rc=1; }
grep -q "^grep -c 'MV2DIMU' \$TARGET\$" /work/run_ntuple.sh || { echo "evcap hook line not in run_ntuple.sh"; rc=1; }
grep -q 'mv2 dimusel 0.3.0' /work/ana/dimusel.py || { echo "dimusel.py is not 0.3.0"; rc=1; }
grep -q 'mv2 btagcal 0.2.0' /work/ana/btagcal.py || { echo "btagcal.py is not 0.2.0"; rc=1; }
grep -q '^VERSION = "mv2 prodana 0.2.0"' /work/prodana.py || { echo "prodana.py is not 0.2.0"; rc=1; }
grep -q '^VERSION = "mv2 pointgrade 0.1.0"' /work/pointgrade.py || { echo "pointgrade.py is not 0.1.0"; rc=1; }
grep -q 'inner_prod95-0.1.0' /work/inner_prod95.sh || { echo "inner_prod95.sh is not 0.1.0"; rc=1; }
grep -q 'MC_VERSION=v95d' /work/inner_prod95.sh || { echo "inner_prod95.sh does not ask for v95d"; rc=1; }
[ -e /work/dimusel.py ] && { echo "dimusel.py must not sit in /work (run_ntuple would run it in the image)"; rc=1; }
{ echo "main commit $MAIN_SHA"; echo "analysis commit $S_COMMIT"; echo "ntuple commit $A_COMMIT";
  echo "rootless commit $R_COMMIT"; echo "xrdfix commit $X_COMMIT"; echo "evcap commit $E_COMMIT";
  echo "1994 grade commit $G_COMMIT"; } > $OUT/sha256.txt
(cd /work && sha256sum ocipull.py delphi_rootless.sh delphi_env.sh xrdfix.sh evcap.sh run_ntuple.sh \
   mv2user02.car validate.py test_validate.py fetch95.sh inner_prod95.sh prodana.py test_prodana.py \
   pointgrade.py test_pointgrade.py ana/dimusel.py ana/btagcal.py ana/test_dimusel.py ana/test_btagcal.py \
   ana/configs/*.json y94grade/*.json) | tee -a $OUT/sha256.txt
echo "fetch rc=$rc"
exit $rc
