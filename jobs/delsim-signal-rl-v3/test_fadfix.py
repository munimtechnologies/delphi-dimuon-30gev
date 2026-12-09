# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2). Made with AI agents working in MV2's name.
"""Tests for fadfix 0.1.0 (standard library only): python -m unittest -v test_fadfix"""
import json
import os
import struct
import tempfile
import unittest

import fadfix


def event(entries):
    """entries: list of (k1, kf); returns one FADGEN record with recognisable floats."""
    n = len(entries)
    rec = 4 + 60 * n
    out = struct.pack("<ii", rec, n)
    for i, (k1, kf) in enumerate(entries):
        out += struct.pack("<5i", k1, kf, i, 0, 0)
        out += struct.pack("<5f", 1.5 + i, -2.25, 3.0, 4.5, 0.98)
        out += struct.pack("<5f", 0.1, 0.2, 0.3, 0.4, 0.0)
    return out + struct.pack("<i", rec)


END = struct.pack("<iii", 4, 0, 4)


def codes(data):
    out, off = [], 0
    while True:
        rec, n = struct.unpack_from("<ii", data, off)
        if n == 0:
            return out
        out.append([struct.unpack_from("<ii", data, off + 8 + 60 * i) for i in range(n)])
        off += 8 + 60 * n + 4


class TestCode(unittest.TestCase):
    def test_known_codes_unchanged(self):
        for kf in (511, -521, 413, -413, 221, 113, 15, -15, 3122, -4122, 5122, 10441, 20443, 445,
                   10313, -20323, 30443, 310):
            self.assertEqual(fadfix.delsim_code(kf), kf)

    def test_renames_keep_sign(self):
        self.assertEqual(fadfix.delsim_code(9010221), 10221)
        self.assertEqual(fadfix.delsim_code(9000111), 10111)
        self.assertEqual(fadfix.delsim_code(-9000211), -10211)
        self.assertEqual(fadfix.delsim_code(100443), 30443)
        self.assertEqual(fadfix.delsim_code(100553), 30553)

    def test_fallback_drops_excitation(self):
        self.assertEqual(fadfix.delsim_code(9020221), 221)
        self.assertEqual(fadfix.delsim_code(200553), 553)
        self.assertEqual(fadfix.delsim_code(100113), 113)
        self.assertEqual(fadfix.delsim_code(-100213), -213)
        self.assertEqual(fadfix.delsim_code(227), 223)
        self.assertEqual(fadfix.delsim_code(3124), 3122)
        self.assertEqual(fadfix.delsim_code(-14122), -4122)

    def test_no_mapping_is_none(self):
        self.assertIsNone(fadfix.delsim_code(99))
        self.assertIsNone(fadfix.delsim_code(-88))

    def test_forced_codes(self):
        self.assertEqual(fadfix.delsim_code(10221, forced={10221}), 221)
        self.assertEqual(fadfix.delsim_code(9010221, forced={10221}), 221)
        self.assertEqual(fadfix.delsim_code(-10323, forced={10323}), -323)
        self.assertEqual(fadfix.delsim_code(20443, forced={20443}), 443)
        # a rejected ground state has nowhere to go except its spin partner
        self.assertEqual(fadfix.delsim_code(221, forced={221}), 223)

    def test_known_table_spot_checks(self):
        for c in (111, 113, 115, 10111, 10113, 20113, 333, 10331, 553, 20553, 555, 2212, 3334,
                  4122, 5334, 130, 15):
            self.assertIn(c, fadfix.KNOWN)
        for c in (9010221, 100443, 3124, 21, 23, 32, 1, 2101):
            self.assertNotIn(c, fadfix.KNOWN)


class TestFile(unittest.TestCase):
    def setUp(self):
        self.data = (event([(21, 23), (21, 32), (11, 511), (11, 9010221), (1, 211), (1, -211),
                            (21, 9010221), (4, 310)])
                     + event([(11, -9000211), (11, 99), (1, 13), (1, -13), (1, 9010221)])
                     + END)

    def test_only_decayed_entries_change(self):
        new, rep = fadfix.fix_bytes(self.data)
        self.assertEqual(len(new), len(self.data))
        got = codes(new)
        self.assertEqual(got[0], [(21, 23), (21, 32), (11, 511), (11, 10221), (1, 211), (1, -211),
                                  (21, 9010221), (4, 310)])
        self.assertEqual(got[1], [(11, -10211), (11, 99), (1, 13), (1, -13), (1, 9010221)])
        self.assertEqual(rep["events"], 2)
        self.assertEqual(rep["entries"], 13)
        self.assertEqual(rep["decayed_entries"], 4)
        self.assertEqual(rep["changed"], 2)
        self.assertEqual(rep["changes"]["9010221->10221"], {"n": 1, "first_event": 1})
        self.assertEqual(rep["changes"]["-9000211->-10211"], {"n": 1, "first_event": 2})
        self.assertEqual(rep["unmapped"], {"99": {"n": 1, "first_event": 2}})

    def test_everything_but_the_code_is_untouched(self):
        new, _ = fadfix.fix_bytes(self.data)
        diff = [i for i in range(len(new)) if new[i] != self.data[i]]
        # two changed int32 codes: at most 8 bytes, all inside K(2) fields
        self.assertTrue(0 < len(diff) <= 8)
        first = 8 + 60 * 3 + 4
        self.assertTrue(all(first <= i < first + 4 or i > 8 + 60 * 8 + 4 for i in diff))

    def test_idempotent(self):
        new, _ = fadfix.fix_bytes(self.data)
        again, rep = fadfix.fix_bytes(new)
        self.assertEqual(again, new)
        self.assertEqual(rep["changed"], 0)

    def test_forced_second_pass(self):
        new, _ = fadfix.fix_bytes(self.data)
        again, rep = fadfix.fix_bytes(new, forced=[10221])
        self.assertEqual(codes(again)[0][3], (11, 221))
        self.assertEqual(rep["forced"], [10221])

    def test_malformed_raises(self):
        with self.assertRaises(ValueError):
            fadfix.fix_bytes(self.data[:-12])
        with self.assertRaises(ValueError):
            fadfix.fix_bytes(struct.pack("<ii", 99, 1) + b"\0" * 64)

    def test_cli_in_place(self):
        with tempfile.TemporaryDirectory(prefix="mv2-fadfix-test-") as d:
            f = os.path.join(d, "ev.fadgen")
            r = os.path.join(d, "rep.json")
            with open(f, "wb") as fh:
                fh.write(self.data)
            self.assertEqual(fadfix.main(["--file", f, "--report", r]), 0)
            with open(f, "rb") as fh:
                self.assertEqual(codes(fh.read())[0][3], (11, 10221))
            with open(r) as fh:
                self.assertEqual(json.load(fh)["changed"], 2)
            with open(f, "wb") as fh:
                fh.write(self.data[:-5])
            self.assertEqual(fadfix.main(["--file", f]), 2)


if __name__ == "__main__":
    unittest.main()
