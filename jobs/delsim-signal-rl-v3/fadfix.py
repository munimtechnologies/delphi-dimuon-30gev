#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2). Made with AI agents working in MV2's name.
"""fadfix 0.1.0 -- make Pythia 8 particle codes readable by DELPHI's 1994 simulation (DELSIM).

Why: job delsim-signal-rl-v2 stopped at event 66 with
    UPNACO: invalid value code       PLUN      9010221.0000   ->  ZFATAL
9010221 is the modern PDG code of the f0(980), written by Pythia 8. DELSIM v94c knows the
JETSET 7.4 codes of its time, where the same meson is 10221.

What it does (PLAN amendment 0.50): in a FADGEN file (see xkin/fadgen.py) it rewrites K(2), the
particle code, ONLY for entries with K(1) = 11 (hadrons and taus that the generator has already
decayed, kept as history). Final particles (K(1) = 1), V0s left for DELSIM (K(1) = 4) and
documentation lines (K(1) = 21) are never touched, and no momentum, mass, vertex or mother/daughter
link changes. So the particles that reach the detector are byte-for-byte the same.

Rule for a decayed-hadron code a = |K(2)|:
  1. RENAME (same particle, old code): 9000111 -> 10111, 9000211 -> 10211, 9010221 -> 10221,
     100443 -> 30443, 100553 -> 30553.
  2. If the result is in KNOWN (the JETSET 7.4 hadron table) it is used.
  3. Otherwise the excitation digits are dropped (a mod 10000), then for mesons the vector and the
     pseudoscalar of the same quark content are tried, for baryons the spin-1/2 and spin-3/2 state.
  4. If nothing is found the code is left alone and reported as unmapped.
--force CODE ... treats those codes as not known (used by simretry.sh when DELSIM rejects one).

    python fadfix.py --file my_events.fadgen --report fadfix.json [--force 10221 ...]
Standard library only.
"""
import argparse
import json
import os
import struct
import sys

VERSION = "0.1.0"
RENAME = {9000111: 10111, 9000211: 10211, 9010221: 10221, 100443: 30443, 100553: 30553}


def _known():
    s = set()
    for m in (111, 211, 221, 331, 311, 321, 411, 421, 431, 441, 511, 521, 531, 541, 551):
        s.update((m, m + 2, m + 4, 10000 + m, 10000 + m + 2, 20000 + m + 2))
    s.update((130, 310, 30443, 30553, 15))
    s.update((2112, 2212, 3122, 3112, 3212, 3222, 3312, 3322,
              1114, 2114, 2214, 2224, 3114, 3214, 3224, 3314, 3324, 3334))
    for q in (4000, 5000):
        s.update(q + x for x in (112, 122, 212, 222, 132, 232, 312, 322, 332,
                                 114, 214, 224, 314, 324, 334))
    return frozenset(s)


KNOWN = _known()


def candidates(a):
    n = a % 10000
    stem = (n // 10) * 10
    if n < 1000:
        return [n, stem + 3, stem + 1]
    return [n, stem + 2, stem + 4]


def delsim_code(kf, forced=()):
    """New code for a decayed hadron, kf itself if nothing changes, None if no mapping exists."""
    a = abs(kf)
    sgn = -1 if kf < 0 else 1
    b = RENAME.get(a, a)
    if b in KNOWN and b not in forced:
        return kf if b == a else sgn * b
    for c in candidates(b):
        if c in KNOWN and c not in forced and c != a:
            return sgn * c
    return None


def fix_bytes(data, forced=()):
    """Return (new bytes, report). Raises ValueError on a malformed file."""
    forced = frozenset(int(x) for x in forced)
    buf = bytearray(data)
    off, nev, nent, n11 = 0, 0, 0, 0
    changes, unmapped, census = {}, {}, {}
    while True:
        if off + 8 > len(buf):
            raise ValueError("file ended without end marker")
        rec, n = struct.unpack_from("<ii", buf, off)
        if n < 0 or rec != 4 + 60 * n:
            raise ValueError("bad record length %d for N=%d at byte %d" % (rec, n, off))
        body = off + 8
        if body + 60 * n + 4 > len(buf):
            raise ValueError("truncated event at byte %d" % off)
        (tail,) = struct.unpack_from("<i", buf, body + 60 * n)
        if tail != rec:
            raise ValueError("trailing length mismatch at byte %d" % off)
        if n == 0:
            break
        nev += 1
        nent += n
        for i in range(n):
            p = body + 60 * i
            k1, kf = struct.unpack_from("<ii", buf, p)
            if k1 != 11:
                continue
            n11 += 1
            a = abs(kf)
            census[a] = census.get(a, 0) + 1
            new = delsim_code(kf, forced)
            if new is None:
                u = unmapped.setdefault(str(a), {"n": 0, "first_event": nev})
                u["n"] += 1
            elif new != kf:
                struct.pack_into("<i", buf, p + 4, new)
                c = changes.setdefault("%d->%d" % (kf, new), {"n": 0, "first_event": nev})
                c["n"] += 1
        off = body + 60 * n + 4
    report = {"tool": "mv2 fadfix " + VERSION, "events": nev, "entries": nent,
              "decayed_entries": n11, "forced": sorted(forced),
              "changed": sum(c["n"] for c in changes.values()), "changes": changes,
              "unmapped": unmapped,
              "decayed_code_census": {str(k): census[k] for k in sorted(census)}}
    return bytes(buf), report


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--report", default="")
    ap.add_argument("--force", type=int, nargs="*", default=[])
    a = ap.parse_args(argv)
    with open(a.file, "rb") as fh:
        data = fh.read()
    try:
        new, rep = fix_bytes(data, a.force)
    except ValueError as exc:
        print("FADFIX: version=%s result=FAILED %s (file left unchanged)" % (VERSION, exc))
        return 2
    if len(new) != len(data):
        print("FADFIX: version=%s result=FAILED length changed (file left unchanged)" % VERSION)
        return 2
    if new != data:
        tmp = a.file + ".fadfix_tmp"
        with open(tmp, "wb") as fh:
            fh.write(new)
        os.replace(tmp, a.file)
    if a.report:
        with open(a.report, "w") as fh:
            json.dump(rep, fh, indent=1, sort_keys=True)
    print("FADFIX: version=%s result=OK events=%d decayed_entries=%d changed=%d forced=%s "
          "changes=%s unmapped=%s" % (VERSION, rep["events"], rep["decayed_entries"], rep["changed"],
                                      rep["forced"], json.dumps(rep["changes"], sort_keys=True),
                                      json.dumps(rep["unmapped"], sort_keys=True)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
