# simretry 0.2.0 (PLAN amendment 0.52) -- sourced by the prepared run_delsim.sh right after the
# main DELSIM run of stage 5 (current directory /tmp/sig; RC, DT, MODE, NEVRUN, EBEAM, VERSION, R,
# FAD, PYRUN and status are set by run_delsim.sh). While the run has written no short DST:
#  (a) as simretry 0.1.0: if the log shows DELSIM rejecting a particle code ("UPNACO: invalid
#      value code PLUN <code>"), that code is added to fadfix's --force list and the run is
#      repeated (at most 4 such repeats; stops if the same code is rejected twice);
#  (b) new: if the run hit its time limit (rc 124) while the log had not grown for at least
#      300 s, and the last event that started is exactly the one after the last event that
#      finished, that event is removed from my_events.fadgen and from the generator file $FAD
#      (fadskip.py; the event is written out as text first) and the run is repeated (at most 6
#      events removed). A run that hit the limit while still writing is slow, not hung: no event
#      is removed and nothing is repeated.
# Anything else stops the loop. Nothing here looks at reconstructed quantities.
# MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. Apache-2.0.
SIMRETRY_VERSION=0.2.0
SR_FORCED=""
SR_TRY=0
SR_NDROP=0
SR_DROPPED=""
SR_STOP=none
while ! ls simana.*sdst >/dev/null 2>&1; do
  SR_DONE=$(grep -a -c 'Time TAKEN by Run Evt' main.log)
  SR_BAD=$(grep -a -m1 'UPNACO: invalid value code' main.log | grep -o -E 'PLUN +[0-9]+' | grep -o -E '[0-9]+$')
  if [ -n "$SR_BAD" ]; then
    if [ $SR_TRY -ge 4 ]; then
      echo "SIMRETRY: code $SR_BAD rejected after 4 remaps; stopping"; SR_STOP=code_limit; break
    fi
    case " $SR_FORCED " in
      *" $SR_BAD "*) echo "SIMRETRY: code $SR_BAD rejected again after remapping; stopping"; SR_STOP=code_again; break ;;
    esac
    SR_FORCED="$SR_FORCED $SR_BAD"
    SR_TRY=$(( SR_TRY + 1 ))
    echo "SIMRETRY: run stopped after $SR_DONE events on LUND code $SR_BAD (rc=$RC, $DT s); remap and repeat $SR_TRY"
    tail -c 3000 main.log > $R/main_before_retry$SR_TRY.log.tail
    PYRUN /work/fadfix.py --file my_events.fadgen --report $R/fadfix_retry$SR_TRY.json --force $SR_FORCED 2>&1 | tee -a $R/fadfix.txt
  elif [ "$RC" = 124 ]; then
    SR_AGE=$(( $(date +%s) - $(stat -c %Y main.log) ))
    SR_LAST=$(grep -a 'generation starts with random seeds' main.log | tail -n 1 | grep -o -E 'Event +[0-9]+' | grep -o -E '[0-9]+$')
    SR_HANG=$(( SR_DONE + 1 ))
    echo "SIMRETRY: time limit after $DT s; $SR_DONE events finished, last started ${SR_LAST:-none}, log idle for $SR_AGE s"
    if [ "$SR_AGE" -lt 300 ]; then
      echo "SIMRETRY: the log was still growing: slow, not hung; no event removed, not retrying"; SR_STOP=slow; break
    fi
    if [ "${SR_LAST:-none}" != "$SR_HANG" ]; then
      echo "SIMRETRY: cannot tell which event hung (expected event $SR_HANG to be the last started); stopping"; SR_STOP=hang_unclear; break
    fi
    if [ $SR_NDROP -ge 6 ]; then
      echo "SIMRETRY: event $SR_HANG hangs after 6 events were already removed; stopping"; SR_STOP=hang_limit; break
    fi
    SR_NDROP=$(( SR_NDROP + 1 ))
    tail -c 3000 main.log > $R/main_before_drop$SR_NDROP.log.tail
    PYRUN /work/fadskip.py --drop $SR_HANG --file my_events.fadgen --also $FAD --dump $R/hang_event_$SR_NDROP.txt --report $R/fadskip_$SR_NDROP.json > $R/fadskip_last.txt 2>&1
    SR_SKIP_RC=$?
    cat $R/fadskip_last.txt; cat $R/fadskip_last.txt >> $R/fadskip.txt
    if [ $SR_SKIP_RC -ne 0 ]; then
      echo "SIMRETRY: fadskip failed (rc=$SR_SKIP_RC); stopping"; SR_STOP=fadskip_failed; SR_NDROP=$(( SR_NDROP - 1 )); break
    fi
    SR_ORIG=$(grep -o -E 'original_event=[0-9]+' $R/fadskip_last.txt | grep -o -E '[0-9]+$')
    SR_DROPPED="$SR_DROPPED ${SR_ORIG:-?}"
    echo "SIMRETRY: DELSIM hung in event $SR_HANG (generated as event ${SR_ORIG:-?}); removed, repeat (events removed so far: $SR_NDROP)"
  else
    echo "SIMRETRY: no short DST, no rejected particle code and no time limit (rc=$RC); not retrying"; SR_STOP=other; break
  fi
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
status sim_events_dropped $SR_NDROP
status sim_dropped_original_events "${SR_DROPPED:- none}"
status sim_retry_stop $SR_STOP
status sim_events_timed "$(grep -a -c 'Time TAKEN by Run Evt' main.log)"
echo "SIMRETRY: version=$SIMRETRY_VERSION retries=$SR_TRY forced=${SR_FORCED:- none} dropped=$SR_NDROP original_events=${SR_DROPPED:- none} stop=$SR_STOP final_rc=$RC"
