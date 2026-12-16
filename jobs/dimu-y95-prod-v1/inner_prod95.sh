#!/bin/bash
# inner_prod95 0.1.0 (PLAN amendment 0.57) -- runs INSIDE the DELPHI image via delphi_rootless.sh
# 0.1.1, for job dimu-y95-prod-v1. Same route and hooks as inner_prod 0.1.0 (amendment 0.54, the
# 1994 production); only the switches differ (plan v0.11 4h and prod/templates/README.md, 1995 row):
#   y95s01..y95s05  DATA_DIRS="Y13716" DATA_STRIDE=1 NDATA=50 DATA_START=1,51,101,151,201 NMC=0
#                   (246 files: slice 5 holds 46)
#   y95mc01         NDATA=0 MC_VERSION=v95d MC_STRIDE=1 MC_START=1 NMC=80
# run_ntuple 0.3.0 keeps an explicit MC_VERSION (its v94c auto-pick runs only when MC_VERSION is
# empty), takes the first energy directory matching '91.2' (v95d has 91.25 only for q-qbar) and
# the lexically sorted *qqpy*.sdst files there: kk2f4146_qqpy_91.25_60001..60080 (CERN record
# 81619, 353 files, 1,031,130 events) sort before the Bose-Einstein variant kk2f4146_qqpybe321_*
# in the same directory. The Lyon copy (record 81631) lives under simulated-data/lyon and is not
# listed. The job prints the MC version line and the first and last simulation file.
# Blind-safe: the Fortran writes no masses; validate.py never shows a data dimuon mass above
# 5 GeV in hadronic events; no spectrum is made here.
# MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. Apache-2.0.
export PYTHONDONTWRITEBYTECODE=1
P=/out/prod
mkdir -p $P
echo "PROD_INNER: version=inner_prod95-0.1.0 start=$(date -u +%Y-%m-%dT%H:%M:%SZ) uid=$(id -u)"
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
for i in 1 2 3 4 5; do
  s=$(printf 'y95s%02d' $i)
  st=$(( 1 + 50 * (i - 1) ))
  T0=$(date +%s)
  OUT=$P/$s DATA_DIRS="Y13716" DATA_STRIDE=1 DATA_START=$st NDATA=50 NMC=0 \
    PERIOD=y95 SLICE=$s KEEP_GZ=1 bash /tmp/run_ntuple.sh > $P/$s.log 2>&1
  rc=$?
  [ $rc -ne 0 ] && nfail=$(( nfail + 1 ))
  R=$P/$s/ntuple
  echo "PROD_SLICE: $s start=$st rc=$rc s=$(( $(date +%s) - T0 )) listed=$(wc -l < $R/data_all_$s.txt 2>/dev/null) files_run=$(grep -c '^data ' $R/runs.txt 2>/dev/null) files_ok=$(grep -c '^data .* rc=0 events=[1-9]' $R/runs.txt 2>/dev/null) events=$(awk '/^data /{for(i=1;i<=NF;i++) if($i ~ /^events=/){split($i,a,"="); n+=a[2]}} END{print n+0}' $R/runs.txt 2>/dev/null)"
  grep -m1 '^EVCAP:' $P/$s.log | sed "s/^/PROD_SLICE_$s /"
  grep -E 'FATAL' $P/$s.log | head -3
done
T0=$(date +%s)
OUT=$P/y95mc01 NDATA=0 MC_VERSION=v95d MC_STRIDE=1 MC_START=1 NMC=80 \
  PERIOD=y95 SLICE=y95mc01 KEEP_GZ=1 bash /tmp/run_ntuple.sh > $P/y95mc01.log 2>&1
rc=$?
[ $rc -ne 0 ] && nfail=$(( nfail + 1 ))
R=$P/y95mc01/ntuple
grep -m1 '^MC version:' $P/y95mc01.log | sed 's/^/PROD_MC /'
grep -q '^MC version: v95d$' $P/y95mc01.log || echo "PROD_MC: WARNING MC version is not v95d (see y95mc01.log)"
echo "PROD_MC: y95mc01 rc=$rc s=$(( $(date +%s) - T0 )) files_run=$(grep -c '^mc ' $R/runs.txt 2>/dev/null) files_ok=$(grep -c '^mc .* rc=0 events=[1-9]' $R/runs.txt 2>/dev/null) first=$(grep -m1 '^mc ' $R/runs.txt 2>/dev/null | awk '{print $2}') last=$(grep '^mc ' $R/runs.txt 2>/dev/null | tail -1 | awk '{print $2}')"
grep -m1 '^EVCAP:' $P/y95mc01.log | sed 's/^/PROD_MC /'
du -sh $P 2>/dev/null
echo "PROD_INNER: done end=$(date -u +%Y-%m-%dT%H:%M:%SZ) slices_with_rc_not_0=$nfail"
exit 0
