# simretry 0.1.0 (PLAN amendment 0.50) -- sourced by the prepared run_delsim.sh right after the
# main DELSIM run of stage 5 (current directory /tmp/sig; RC, DT, MODE, NEVRUN, EBEAM, VERSION, R
# are set by run_delsim.sh). If the run wrote no short DST and its log shows DELSIM rejecting a
# particle code ("UPNACO: invalid value code PLUN <code>"), that code is added to fadfix's
# --force list (so it is mapped to a simpler known hadron, decayed-history entries only) and the
# same run is repeated. At most 4 repeats; stops if the same code is rejected twice or if the
# failure is something else. Nothing here looks at reconstructed quantities.
# MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. Apache-2.0.
SIMRETRY_VERSION=0.1.0
SR_FORCED=""
SR_TRY=0
while [ $SR_TRY -lt 4 ] && ! ls simana.*sdst >/dev/null 2>&1; do
  SR_BAD=$(grep -a -m1 'UPNACO: invalid value code' main.log | grep -o -E 'PLUN +[0-9]+' | grep -o -E '[0-9]+$')
  if [ -z "$SR_BAD" ]; then
    echo "SIMRETRY: no short DST and no rejected particle code in main.log (rc=$RC); not retrying"
    break
  fi
  case " $SR_FORCED " in
    *" $SR_BAD "*) echo "SIMRETRY: code $SR_BAD rejected again after remapping; stopping"; break ;;
  esac
  SR_FORCED="$SR_FORCED $SR_BAD"
  SR_TRY=$(( SR_TRY + 1 ))
  SR_DONE=$(grep -a -c 'Time TAKEN by Run Evt' main.log)
  echo "SIMRETRY: run stopped after $SR_DONE events on LUND code $SR_BAD (rc=$RC, $DT s); remap and repeat $SR_TRY"
  tail -c 3000 main.log > $R/main_before_retry$SR_TRY.log.tail
  PYRUN /work/fadfix.py --file my_events.fadgen --report $R/fadfix_retry$SR_TRY.json --force $SR_FORCED 2>&1 | tee -a $R/fadfix.txt
  rm -f simana.* FOR* fort.* simdec.data igtots.logn delsimrn.out88 scanlist.sumr T.FSEQ1 simlocal.title
  ln -sf my_events.fadgen fort.18
  T0=$(date +%s)
  if [ "$MODE" = twopass_ludecv ]; then
    timeout 1800 runsim -VERSION $VERSION -LABO CERN -NRUN 1001 -EBEAM $EBEAM -NEVMAX $NEVRUN -gext my_events.fadgen -STITL simlocal_edit.title > main.log 2>&1
  else
    timeout 1800 runsim -VERSION $VERSION -LABO CERN -NRUN 1001 -EBEAM $EBEAM -NEVMAX $NEVRUN -gext my_events.fadgen > main.log 2>&1
  fi
  RC=$?; DT=$(( $(date +%s) - T0 ))
done
status sim_retries $SR_TRY
status sim_forced_codes "${SR_FORCED:- none}"
status sim_events_timed "$(grep -a -c 'Time TAKEN by Run Evt' main.log)"
echo "SIMRETRY: version=$SIMRETRY_VERSION retries=$SR_TRY forced=${SR_FORCED:- none} final_rc=$RC"
