#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2). Made with AI agents working in MV2's name.
"""fadskip 0.1.0 -- take one event out of a FADGEN file when DELPHI's simulation hangs on it.

Why: job delsim-signal-rl-v4 simulated 68 signal events in about 75 s and then stopped making
progress inside event 69 until its 1,800 s limit (PLAN amendment 0.52). DELSIM reads the events in
file order, so the only way past such an event is to remove it and start the run again.

What it does: removes record number --drop (1 = first event) from --file and, if given, from
--also (the unmodified generator file that sigana.py reads as truth), so both files keep the same
events in the same order. Before anything is written it checks that the two files have the same
number of events and that the record to drop is the same event in both (every field equal except
the particle code K(2), which fadfix may have rewritten). The dropped event is written out as text
(--dump) so it can be studied, and a side file <file>.orig.json keeps, for every remaining record,
its number in the file as generated. No other event is touched.

    python fadskip.py --drop 69 --file my_events.fadgen --also fadgen_V.fort26 \
        --dump hang_event_1.txt --report fadskip_1.json
Standard library only. FADGEN layout as in xkin/fadgen.py and fadfix.py: per event a Fortran
record [len][N][N x (5 int32 K, 5 float32 P, 5 float32 V)][len] with len = 4 + 60 N, closed by a
record with N = 0.
"""
import argparse
import json
import os
import struct
import sys

VERSION = "0.1.0"
ENTRY = 60


def records(data):
    """[(offset, n_entries, n_bytes)] of every event record (the end marker is not listed).
    Raises ValueError on a malformed file."""
    out, off = [], 0
    while True:
        if off + 8 > len(data):
            raise ValueError("file ended without end marker")
        rec, n = struct.unpack_from("<ii", data, off)
        if n < 0 or rec != 4 + ENTRY * n:
            raise ValueError("bad record length %d for N=%d at byte %d" % (rec, n, off))
        size = 8 + ENTRY * n + 4
        if off + size > len(data):
            raise ValueError("truncated event at byte %d" % off)
        (tail,) = struct.unpack_from("<i", data, off + 8 + ENTRY * n)
        if tail != rec:
            raise ValueError("trailing length mismatch at byte %d" % off)
        if n == 0:
            return out
        out.append((off, n, size))
        off += size


def entries(rec_bytes):
    """[(K tuple of 5 ints, P tuple of 5 floats, V tuple of 5 floats)] of one record."""
    (n,) = struct.unpack_from("<i", rec_bytes, 4)
    out = []
    for i in range(n):
        p = 8 + ENTRY * i
        out.append((struct.unpack_from("<5i", rec_bytes, p),
                    struct.unpack_from("<5f", rec_bytes, p + 20),
                    struct.unpack_from("<5f", rec_bytes, p + 40)))
    return out


def same_event(a, b):
    """True if two records are the same event up to the particle codes K(2)."""
    if len(a) != len(b):
        return False
    (n,) = struct.unpack_from("<i", a, 4)
    x, y = bytearray(a), bytearray(b)
    for i in range(n):
        p = 8 + ENTRY * i + 4
        x[p:p + 4] = b"\0\0\0\0"
        y[p:p + 4] = b"\0\0\0\0"
    return x == y


def drop(data, pos):
    """(data without record pos, the record's bytes). pos counts from 1."""
    recs = records(data)
    if not 1 <= pos <= len(recs):
        raise ValueError("no event %d in a file of %d events" % (pos, len(recs)))
    off, _, size = recs[pos - 1]
    return data[:off] + data[off + size:], data[off:off + size]


def dump_text(rec_bytes, header=""):
    lines = ["# " + header] if header else []
    lines.append("#   i  K1        K2    K3    K4    K5          px          py          pz"
                 "           E           m          vx          vy          vz          vt          v5")
    for i, (k, p, v) in enumerate(entries(rec_bytes), 1):
        lines.append("%5d %3d %9d %5d %5d %5d " % ((i,) + tuple(k))
                     + " ".join("%11.5f" % x for x in p) + " "
                     + " ".join("%11.4e" % x for x in v))
    return "\n".join(lines) + "\n"


def census(rec_bytes):
    """Counts of |K2| by status K1 for the statuses DELSIM acts on (1 final, 4 left to DELSIM)."""
    out = {"n_entries": 0, "final_K1_1": {}, "for_delsim_K1_4": {}, "status_counts": {},
           "not_finite": 0, "max_abs_p": 0.0}
    for k, p, v in entries(rec_bytes):
        out["n_entries"] += 1
        out["status_counts"][str(k[0])] = out["status_counts"].get(str(k[0]), 0) + 1
        key = {1: "final_K1_1", 4: "for_delsim_K1_4"}.get(k[0])
        if key:
            out[key][str(abs(k[1]))] = out[key].get(str(abs(k[1])), 0) + 1
        vals = tuple(p) + tuple(v)
        if any(x != x or x in (float("inf"), float("-inf")) for x in vals):
            out["not_finite"] += 1
        else:
            out["max_abs_p"] = max(out["max_abs_p"], abs(p[0]), abs(p[1]), abs(p[2]))
    return out


def load_orig(path, n_events):
    """Original event numbers of the records now in the file (side file, or 1..n the first time)."""
    side = path + ".orig.json"
    if os.path.isfile(side):
        with open(side) as fh:
            orig = json.load(fh)
        if not isinstance(orig, list) or len(orig) != n_events:
            raise ValueError("side file %s does not match the file (%d events)" % (side, n_events))
        return orig
    return list(range(1, n_events + 1))


def write_atomic(path, data, mode="wb"):
    tmp = path + ".fadskip_tmp"
    with open(tmp, mode) as fh:
        fh.write(data)
    os.replace(tmp, path)


def run(file, pos, also="", dump="", report=""):
    """Returns (rc, report dict). Nothing is written unless every check passes."""
    with open(file, "rb") as fh:
        data = fh.read()
    new, rec = drop(data, pos)
    n_before = len(records(data))
    orig = load_orig(file, n_before)
    rep = {"tool": "mv2 fadskip " + VERSION, "file": os.path.basename(file), "dropped_position": pos,
           "original_event": orig[pos - 1], "events_before": n_before, "events_after": n_before - 1,
           "also": os.path.basename(also) if also else None, "census": census(rec)}
    new2 = None
    if also:
        with open(also, "rb") as fh:
            data2 = fh.read()
        n2 = len(records(data2))
        if n2 != n_before:
            raise ValueError("--also has %d events, --file has %d" % (n2, n_before))
        new2, rec2 = drop(data2, pos)
        if not same_event(rec, rec2):
            raise ValueError("record %d is not the same event in --file and --also" % pos)
        rep["code_differences_file_vs_also"] = sum(
            1 for a, b in zip(entries(rec), entries(rec2)) if a[0][1] != b[0][1])
    if len(records(new)) != n_before - 1:
        raise ValueError("internal: wrong event count after the drop")
    if dump:
        write_atomic(dump, dump_text(rec, "fadskip %s: event at position %d (generated as event %d) "
                                          "of %s" % (VERSION, pos, orig[pos - 1], os.path.basename(file))),
                     mode="w")
    write_atomic(file, new)
    write_atomic(file + ".orig.json", json.dumps(orig[:pos - 1] + orig[pos:]), mode="w")
    if new2 is not None:
        write_atomic(also, new2)
    if report:
        write_atomic(report, json.dumps(rep, indent=1, sort_keys=True), mode="w")
    return 0, rep


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--drop", type=int, required=True)
    ap.add_argument("--also", default="")
    ap.add_argument("--dump", default="")
    ap.add_argument("--report", default="")
    a = ap.parse_args(argv)
    try:
        rc, rep = run(a.file, a.drop, a.also, a.dump, a.report)
    except (ValueError, OSError) as exc:
        print("FADSKIP: version=%s result=FAILED %s (files left unchanged)" % (VERSION, exc))
        return 2
    print("FADSKIP: version=%s result=OK dropped_position=%d original_event=%d entries=%d "
          "events_after=%d also=%s" % (VERSION, rep["dropped_position"], rep["original_event"],
                                       rep["census"]["n_entries"], rep["events_after"], rep["also"]))
    return rc


if __name__ == "__main__":
    sys.exit(main())
