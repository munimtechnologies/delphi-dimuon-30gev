#!/bin/bash
# Inner script for dimu-n4mc-rl-v1 (PLAN amendment 0.46.1): runs INSIDE the DELPHI image via
# delphi_rootless.sh 0.1.1, exactly like the v3 inner script, but on the public DELPHI DYMU3
# Z -> mu mu simulation that gate N4 needs:
#   CERN Open Data record 81309, "DELPHI simulation data lo_dymu_r94_2l_c2"
#   ("Dimuons V94 from RAL ; Sim. of 94 data ANA94C Fix 2 ; RAL.", PXDST v94c2, LONG DST,
#   7 files, 103,667 events, DOI 10.7483/OPENDATA.DELPHI.HPEY.71CR, CC0),
#   files /eos/opendata/delphi/collision-data/Y13734/Y13734.155.al ... .161.al.
# Its processing (94C Fix 2) is the same as the 1994 data of the validation slice
# (record 81431, short94_c2, Y13709/Y13710).
# The pinned driver run_ntuple.sh 0.3.0 only takes simulation from simulated-data/cern/kk2f4146,
# so the two DYMU3 files are passed through its DATA switches instead (DATA_DIRS=Y13734,
# DATA_STRIDE=1, DATA_START=<position of Y13734.155.al in the number-sorted listing>, NDATA=2,
# NMC=0, SLICE=n4mc). They are therefore tagged "data" inside validate.py; they are simulation,
# and N4 is read from validation_n4mc.json -> data.zmumu (amendment 0.46.1).
# No analysis file, cut, gate or blinding rule changes. evcap 0.1.0 is hooked in as in v3.
# MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. Apache-2.0.
export PYTHONDONTWRITEBYTECODE=1
export OUT=/out
source /work/xrdfix.sh
EOS=root://eospublic.cern.ch/
N4_REC=81309
N4_DIR=Y13734
N4_FIRST=155
N4_SECOND=156
timeout 120 xrdfs $EOS ls /eos/opendata/delphi/collision-data/$N4_DIR 2>/dev/null | \
  grep -E '\.al$' | sort -t. -k2,2n > /out/n4_listing.txt
pos=$(grep -n -E "/$N4_DIR\.$N4_FIRST\.al\$" /out/n4_listing.txt | head -1 | cut -d: -f1)
nxt=""
[ -n "$pos" ] && nxt=$(sed -n "$((pos + 1))p" /out/n4_listing.txt)
echo "N4SRC: record=$N4_REC dir=$N4_DIR listed=$(wc -l < /out/n4_listing.txt) pos=${pos:-none} next=$(basename "${nxt:-none}")"
if [ -z "$pos" ] || ! echo "$nxt" | grep -q -E "/$N4_DIR\.$N4_SECOND\.al\$"; then
  echo "FATAL: N4SRC NOTFOUND: $N4_DIR.$N4_FIRST.al and $N4_DIR.$N4_SECOND.al are not adjacent in the listing"
  echo "NTUPLE_RL: run_ntuple rc=8"
  exit 8
fi
export DATA_DIRS=$N4_DIR DATA_STRIDE=1 DATA_START=$pos NDATA=2 NMC=0 SLICE=n4mc
sed 's/\r$//' /work/run_ntuple.sh | \
  awk '{ print } /^grep -c .MV2DIMU. [$]TARGET$/ { print "source /work/evcap.sh"; n++ } END { if (n != 1) exit 7 }' \
  > /tmp/run_ntuple.sh
hook=$?
if [ $hook -ne 0 ]; then
  echo "FATAL: evcap hook point not found in run_ntuple.sh (awk rc=$hook)"
  echo "NTUPLE_RL: run_ntuple rc=7"
  exit 7
fi
echo "EVCAP_HOOK: inserted after the USER02 swap ($(grep -n 'source /work/evcap.sh' /tmp/run_ntuple.sh | cut -d: -f1))"
bash /tmp/run_ntuple.sh
rc=$?
echo "NTUPLE_RL: run_ntuple rc=$rc"
grep -E '^(data|mc) ' /out/ntuple/runs.txt 2>/dev/null | sed 's/^/NTUPLE_RL_RUN: /'
for f in /out/ntuple/input_files_n4mc.txt /out/ntuple/data_list_n4mc.txt; do
  [ -f "$f" ] && sed "s|^|N4SRC_INPUT: |" "$f"
done
exit $rc
