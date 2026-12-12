#!/bin/bash
# dimu-y94-prod fetch 0.1.0 (PLAN amendment 0.54) -- copy the committed DELPHI-route and analysis
# files into /work and check them, for the 1994 production of plan v0.11 section 4h.
#  * order guard: refuses (rc=9) unless PLAN-amendment-0.54.md is on main AND the shipped
#    inner_prod.sh, prodana.py and test_prodana.py equal the copies under jobs/dimu-y94-prod-v1/
#    on main (retries for up to 2 h: the job and the commit are made in the same run);
#  * DELPHI route (rootless 0.1.1, xrdfix 0.1.0, evcap 0.1.0, run_ntuple 0.3.0, mv2user02.car,
#    validate.py) from the commits and with the FATAL sha256 pins of dimu-ntuple-rl-v3 and
#    delsim-signal-rl-v5;
#  * analysis code into /work/ana (NOT /work, so run_ntuple does not run it inside the image):
#    dimusel 0.3.0 and btagcal 0.2.0 with the FATAL pins of delsim-signal-rl-v5; their tests and
#    the five hemisphere configs from the same commit (a fixed commit pins their content; the
#    sha256 is recorded).
# Part of the open DELPHI test of the ALEPH 30 GeV dimuon excess.
# MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. Apache-2.0.
set -u
S_COMMIT=87504c33cd461286f251697e6b0ffac2ac98d99f   # analysis/, ntuple/configs/ (as delsim-signal-rl-v5)
A_COMMIT=5daccc46608c7a47c577bdbaa974745778e7f2e9   # ntuple/ route files (as dimu-ntuple-rl-v3)
R_COMMIT=9f575600c13bd0fc30e532c1bbd1736012d87996   # delphi-rootless 0.1.1
X_COMMIT=2ff5deaea912820a54ff24cb5a89c1f4b2a3106a   # jobs/dimu-ntuple-rl-v2/xrdfix.sh 0.1.0
E_COMMIT=b0a81c9a789e4ffb877bd26e49ef1d1eb3e29d8a   # jobs/dimu-ntuple-rl-v3/evcap.sh 0.1.0
GH=https://raw.githubusercontent.com/munimtechnologies/delphi-dimuon-30gev
JOB=jobs/dimu-y94-prod-v1
OUT=${OUT:-/out}
rc=0
mkdir -p /work/ana/configs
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
  curl -fsSL --max-time 120 -o /tmp/amend054.md "$GH/main/PLAN-amendment-0.54.md?t=$(date +%s)" \
    && grep -q 'PLAN amendment v0.54' /tmp/amend054.md || { echo "ORDER WAIT PLAN-amendment-0.54.md not on main yet"; return 1; }
  for f in inner_prod.sh prodana.py test_prodana.py; do
    curl -fsSL --max-time 120 -o /tmp/main_$f "$GH/main/$JOB/$f?t=$(date +%s)" \
      || { echo "ORDER WAIT $JOB/$f not on main yet"; return 1; }
    a=$(sed 's/\r$//' /tmp/main_$f | sha256sum | cut -d' ' -f1)
    b=$(sed 's/\r$//' /work/$f | sha256sum | cut -d' ' -f1)
    [ "$a" = "$b" ] || { echo "ORDER DIFF $f shipped=$b main=$a"; return 1; }
    echo "ORDER OK $f $b"
  done
  echo "ORDER OK PLAN-amendment-0.54.md on main $(sha256sum /tmp/amend054.md | cut -d' ' -f1)"
  return 0
}
# 0. order guard (up to 13 tries, 10 minutes apart)
k=0
until order_once; do
  k=$(( k + 1 ))
  if [ $k -ge 13 ]; then
    echo "ORDER FAIL amendment 0.54 or the job's code is not on main; nothing was run"
    echo "fetch rc=9"; exit 9
  fi
  sleep 600
done
# 1. rootless entry and entry fixes (pins as in delsim-signal-rl-v5)
get $R_COMMIT rootless/ocipull.py              bb3230f0a211e1d9974ca65197f20863349f25c243c8c9fed841116a7df2b303 /work
get $R_COMMIT rootless/delphi_rootless.sh      b57b83c5fc514ea4904f806df332ff60d8af6d1c46f0f9d006971a9c75d40ab2 /work
get $R_COMMIT rootless/delphi_env.sh           fe14fd968d99dd95e1fec20ffed658b8f30dab632cb367916e47c953748b4689 /work
get $X_COMMIT jobs/dimu-ntuple-rl-v2/xrdfix.sh c816f9426d20dad5f37863065fa6d6165f1c8ae6772bea0f41dee1bc25955ce2 /work
get $E_COMMIT jobs/dimu-ntuple-rl-v3/evcap.sh  04ed7c8036120567473c2005c510565874794b56420452a7a94f1db816ce2643 /work
# 2. ntuple route (pins as in dimu-ntuple-rl-v3, which read real 1994 data with them)
get $A_COMMIT ntuple/run_ntuple.sh    b86eaecb193ba6a75355ff51089f17e29a4ddc379cff1d156b9302e80704c5e2 /work
get $A_COMMIT ntuple/mv2user02.car    24758ca8080335b3b320f99e4b293c87e2a6134a246d2c3bb188b6677b3ae5f3 /work
get $A_COMMIT ntuple/validate.py      485fffc76543c8680b5208b2b7622eb2327eab91623f5c202e6b5082c12d4d0f /work
get $A_COMMIT ntuple/test_validate.py 7e70425787fe5bd3c0fa39503c4459b38283080e6553ab90cb788059fa5ccc2b /work
# 3. analysis code (outside the image)
get $S_COMMIT analysis/dimusel.py      e5b7ef656f2da90ed2611a9fff58652abf647cc7b8cca806c7f74c1161f1571b /work/ana
get $S_COMMIT analysis/btagcal.py      8a7ccbc139c2e24dcd79e4d23995ce34c387527faa0afef21232967ae96b624d /work/ana
get $S_COMMIT analysis/test_dimusel.py RECORD /work/ana
get $S_COMMIT analysis/test_btagcal.py RECORD /work/ana
for c in hemi_w1e-2 hemi_w3e-3 hemi_w1e-3 hemi_w3e-4 hemi_w1e-4; do
  get $S_COMMIT ntuple/configs/$c.json RECORD /work/ana/configs
done
grep -q '^VERSION=0.1.1' /work/delphi_rootless.sh || { echo "delphi_rootless.sh is not 0.1.1"; rc=1; }
grep -q '^XRDFIX_VERSION=0.1.0' /work/xrdfix.sh || { echo "xrdfix.sh is not 0.1.0"; rc=1; }
grep -q '^EVCAP_VERSION=0.1.0' /work/evcap.sh || { echo "evcap.sh is not 0.1.0"; rc=1; }
grep -q 'mv2dimu-ntuple 0.3.0' /work/run_ntuple.sh || { echo "run_ntuple.sh is not 0.3.0"; rc=1; }
grep -q "^grep -c 'MV2DIMU' \$TARGET\$" /work/run_ntuple.sh || { echo "evcap hook line not in run_ntuple.sh"; rc=1; }
grep -q 'mv2 dimusel 0.3.0' /work/ana/dimusel.py || { echo "dimusel.py is not 0.3.0"; rc=1; }
grep -q 'mv2 btagcal 0.2.0' /work/ana/btagcal.py || { echo "btagcal.py is not 0.2.0"; rc=1; }
grep -q '^VERSION = "mv2 prodana 0.1.0"' /work/prodana.py || { echo "prodana.py is not 0.1.0"; rc=1; }
[ -e /work/dimusel.py ] && { echo "dimusel.py must not sit in /work (run_ntuple would run it in the image)"; rc=1; }
{ echo "analysis commit $S_COMMIT"; echo "ntuple commit $A_COMMIT"; echo "rootless commit $R_COMMIT";
  echo "xrdfix commit $X_COMMIT"; echo "evcap commit $E_COMMIT"; } > $OUT/sha256.txt
(cd /work && sha256sum ocipull.py delphi_rootless.sh delphi_env.sh xrdfix.sh evcap.sh run_ntuple.sh \
   mv2user02.car validate.py test_validate.py fetch.sh inner_prod.sh prodana.py test_prodana.py \
   ana/dimusel.py ana/btagcal.py ana/test_dimusel.py ana/test_btagcal.py ana/configs/*.json) | tee -a $OUT/sha256.txt
echo "fetch rc=$rc"
exit $rc
