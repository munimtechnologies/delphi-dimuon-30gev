#!/bin/bash
# inner_prod 0.1.0 (PLAN amendment 0.54) -- runs INSIDE the DELPHI image via delphi_rootless.sh
# 0.1.1, for job dimu-y94-prod-v1: the 1994 production of plan v0.11 section 4h.
# Same entry as dimu-ntuple-rl-v3 (the route that read real 1994 data): xrdfix 0.1.0 is sourced,
# and a private copy of run_ntuple.sh 0.3.0 gets one line, 'source /work/evcap.sh', right after
# the USER02 swap (evcap 0.1.0 lifts the dump example's 10-event demonstration limit).
# Then run_ntuple runs nine times with the switches of prod/templates (plan 4h):
#   y94s01..y94s08  DATA_DIRS="Y13709 Y13710" DATA_STRIDE=1 NDATA=54 DATA_START=1,55,...,379 NMC=0
#   y94mc01         NDATA=0 MC_VERSION=v94c MC_STRIDE=1 MC_START=1 NMC=80 (KK2f Z -> q qbar, 91.25)
# each with PERIOD=y94 and KEEP_GZ=1, into /out/prod/<slice>/ntuple. The analysis code is NOT in
# /work, so run_ntuple only ntuples and validates; btagcal, dimusel and the gates run afterwards
# in the plain python container (prodana.py).
# Blind-safe: the Fortran writes no masses; validate.py never shows a data dimuon mass above
# 5 GeV in hadronic events; no spectrum is made here.
# MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. Apache-2.0.
export PYTHONDONTWRITEBYTECODE=1
P=/out/prod
mkdir -p $P
echo "PROD_INNER: version=0.1.0 start=$(date -u +%Y-%m-%dT%H:%M:%SZ) uid=$(id -u)"
if [ -e /work/dimusel.py ] || [ -e /work/btagcal.py ]; then
  echo "FATAL: analysis code found in /work; it must stay in /work/ana"; exit 8
fi
source /work/xrdfix.sh
sed 's/\r$//' /work/run_ntuple.sh | \
  awk '{ print } /^grep -c .MV2DIMU. [$]TARGET$/ { print "source /work/evcap.sh"; n++ } END { if (n != 1) exit 7 }' \
  > /tmp/run_ntuple.sh
hook=$?
if [ $hook -ne 0 ]; then
  echo "FATAL: evcap hook point not found in run_ntuple.sh (awk rc=$hook)"
  exit 7
fi
echo "EVCAP_HOOK: inserted at line $(grep -n 'source /work/evcap.sh' /tmp/run_ntuple.sh | cut -d: -f1)"
nfail=0
for i in 1 2 3 4 5 6 7 8; do
  s=$(printf 'y94s%02d' $i)
  st=$(( 1 + 54 * (i - 1) ))
  T0=$(date +%s)
  OUT=$P/$s DATA_DIRS="Y13709 Y13710" DATA_STRIDE=1 DATA_START=$st NDATA=54 NMC=0 \
    PERIOD=y94 SLICE=$s KEEP_GZ=1 bash /tmp/run_ntuple.sh > $P/$s.log 2>&1
  rc=$?
  [ $rc -ne 0 ] && nfail=$(( nfail + 1 ))
  R=$P/$s/ntuple
  echo "PROD_SLICE: $s start=$st rc=$rc s=$(( $(date +%s) - T0 )) listed=$(wc -l < $R/data_all_$s.txt 2>/dev/null) files_run=$(grep -c '^data ' $R/runs.txt 2>/dev/null) files_ok=$(grep -c '^data .* rc=0 events=[1-9]' $R/runs.txt 2>/dev/null) events=$(awk '/^data /{for(i=1;i<=NF;i++) if($i ~ /^events=/){split($i,a,"="); n+=a[2]}} END{print n+0}' $R/runs.txt 2>/dev/null)"
  grep -m1 '^EVCAP:' $P/$s.log | sed "s/^/PROD_SLICE_$s /"
  grep -E 'FATAL' $P/$s.log | head -3
done
T0=$(date +%s)
OUT=$P/y94mc01 NDATA=0 MC_VERSION=v94c MC_STRIDE=1 MC_START=1 NMC=80 \
  PERIOD=y94 SLICE=y94mc01 KEEP_GZ=1 bash /tmp/run_ntuple.sh > $P/y94mc01.log 2>&1
rc=$?
[ $rc -ne 0 ] && nfail=$(( nfail + 1 ))
R=$P/y94mc01/ntuple
echo "PROD_MC: y94mc01 rc=$rc s=$(( $(date +%s) - T0 )) files_run=$(grep -c '^mc ' $R/runs.txt 2>/dev/null) files_ok=$(grep -c '^mc .* rc=0 events=[1-9]' $R/runs.txt 2>/dev/null)"
grep -m1 '^EVCAP:' $P/y94mc01.log | sed 's/^/PROD_MC /'
du -sh $P 2>/dev/null
echo "PROD_INNER: done end=$(date -u +%Y-%m-%dT%H:%M:%SZ) slices_with_rc_not_0=$nfail"
exit 0
