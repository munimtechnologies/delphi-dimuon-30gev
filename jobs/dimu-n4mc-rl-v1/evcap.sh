#!/bin/bash
# evcap 0.1.0 (PLAN amendment 0.46) -- run-control fix for job dimu-ntuple-rl-v3.
# Sourced (not executed) by run_ntuple.sh 0.3.0, through a one-line hook that inner_ntuple.sh
# (v3) inserts right after the USER02 swap, with the current directory = the build copy of the
# DELPHI 'dump' example (/tmp/build) and $R = the output directory.
#
# Why: dimu-ntuple-rl-v2 built and ran (N0, N1, N2 PASS) but every one of its 10 input files
# stopped after exactly 10 events. The official DELPHI 'dump' example that run_ntuple.sh copies
# keeps a demonstration limit in its USER01 ("stop after 10 events", an IF on NEVENT). MV2's
# USER02 replaces only USER02, so the limit stayed. With 60 data events the Z -> mu mu gate N3
# (>= 20 pairs) could not be reached.
#
# What it does: in dump.car / dump.cra, rewrites the condition 'NEVENT .GT. 10)' (or .GE.,
# any spacing, any case) to 'NEVENT.GT.99999999)', so every event of each file is read. It
# changes nothing else: no selection, cut, histogram, blinding rule or file list. It checks
# that every edited line still fits Fortran fixed form (<= 72 columns); if one does not, it
# restores the original file (the job then reads 10 events per file, as v2, and says so).
# The original and edited lines are written to $R/evcap_before.txt and $R/evcap_after.txt
# (diagnosis only; they quote DELPHI example code, GPL-3.0-or-later, and are not republished).
# It never exits the calling shell. It prints one 'EVCAP:' summary line.
# Part of the open DELPHI test of the ALEPH 30 GeV dimuon excess.
# MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. Apache-2.0.

EVCAP_VERSION=0.1.0
EVCAP_OUT=${R:-/out/ntuple}
evcap_files=""
evcap_lines=0
evcap_result=NOTFOUND
grep -n -i -E 'NEVENT' dump.car dump.cra > "$EVCAP_OUT/evcap_before.txt" 2>&1 || true
for evcap_f in dump.car dump.cra; do
  [ -f "$evcap_f" ] || continue
  if grep -q -i -E 'NEVENT *\.(GT|GE)\. *10 *\)' "$evcap_f"; then
    cp "$evcap_f" "/tmp/evcap_orig_$evcap_f"
    evcap_n=$(grep -c -i -E 'NEVENT *\.(GT|GE)\. *10 *\)' "$evcap_f")
    sed -i -E 's/NEVENT *\.(GT|GE)\. *10 *\)/NEVENT.GT.99999999)/I' "$evcap_f"
    evcap_long=$(awk '/NEVENT\.GT\.99999999\)/ { s = $0; sub(/[ \t\r]+$/, "", s); if (length(s) > 72) n++ } END { print n + 0 }' "$evcap_f")
    if [ "$evcap_long" -gt 0 ]; then
      cp "/tmp/evcap_orig_$evcap_f" "$evcap_f"
      evcap_result=TOOLONG
      echo "EVCAP: $evcap_f edited line longer than 72 columns; original restored" >&2
    else
      evcap_files="$evcap_files $evcap_f"
      evcap_lines=$(( evcap_lines + evcap_n ))
      [ "$evcap_result" = NOTFOUND ] && evcap_result=LIFTED
    fi
  fi
done
grep -n -i -E 'NEVENT' dump.car dump.cra > "$EVCAP_OUT/evcap_after.txt" 2>&1 || true
echo "EVCAP: version=$EVCAP_VERSION result=$evcap_result files=$(echo $evcap_files | tr ' ' ',') lines=$evcap_lines"
