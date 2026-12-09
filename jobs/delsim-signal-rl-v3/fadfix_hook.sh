# fadfix hook 0.1.0 (PLAN amendment 0.50) -- sourced by the prepared run_delsim.sh right after
# stage 5 copies the generated events to my_events.fadgen (current directory /tmp/sig), before the
# 5-event pre-run. Rewrites only the codes of already-decayed hadrons (K(1) = 11) that DELSIM v94c
# does not know; final particles, momenta and vertices are untouched (see fadfix.py).
# The original file $FAD (used by sigana.py for the generated truth) is not modified.
# MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. Apache-2.0.
FADFIX_HOOK_VERSION=0.1.0
PYRUN /work/fadfix.py --file my_events.fadgen --report $R/fadfix.json > $R/fadfix.txt 2>&1
FADFIX_RC=$?
cat $R/fadfix.txt
status fadfix_rc $FADFIX_RC
cmp -s $FAD my_events.fadgen && echo "FADFIX_HOOK: no code needed changing" || echo "FADFIX_HOOK: my_events.fadgen differs from the generated file in $(cmp -l $FAD my_events.fadgen 2>/dev/null | wc -l) bytes"
