# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Munim, Inc. (MV2). Made with AI agents working in MV2's name.
"""Tests for fadskip 0.1.0 (standard library only): python -m unittest -v test_fadskip"""
import json
import os
import struct
import tempfile
import unittest

import fadskip


def event(entries, tag=0.0):
    """entries: list of (k1, kf); one FADGEN record with recognisable floats."""
    n = len(entries)
    rec = 4 + 60 * n
    out = struct.pack("<ii", rec, n)
    for i, (k1, kf) in enumerate(entries):
        out += struct.pack("<5i", k1, kf, i, 0, 0)
        out += struct.pack("<5f", 1.5 + i + tag, -2.25, 3.0, 4.5, 0.98)
        out += struct.pack("<5f", 0.1, 0.2, 0.3, 0.4, 0.0)
    return out + struct.pack("<i", rec)


END = struct.pack("<iii", 4, 0, 4)
E1 = event([(21, 11), (1, 13), (1, -13)], tag=10.0)
E2 = event([(11, 9010221), (1, 211), (1, -211), (4, 310)], tag=20.0)
E2_FIXED = event([(11, 10221), (1, 211), (1, -211), (4, 310)], tag=20.0)
E3 = event([(1, 22)], tag=30.0)
GEN = E1 + E2 + E3 + END           # as generated
SIM = E1 + E2_FIXED + E3 + END     # after fadfix


class TestParse(unittest.TestCase):
    def test_records(self):
        r = fadskip.records(GEN)
        self.assertEqual([n for _, n, _ in r], [3, 4, 1])
        self.assertEqual(r[0][0], 0)
        self.assertEqual(r[1][0], len(E1))
        self.assertEqual(sum(s for _, _, s in r) + len(END), len(GEN))
        self.assertEqual(fadskip.records(END), [])

    def test_malformed(self):
        for bad in (GEN[:-12], GEN[:50], b"", struct.pack("<ii", 5, 0)):
            with self.assertRaises(ValueError):
                fadskip.records(bad)
        broken = bytearray(GEN)
        struct.pack_into("<i", broken, len(E1) - 4, 999)
        with self.assertRaises(ValueError):
            fadskip.records(bytes(broken))

    def test_entries(self):
        e = fadskip.entries(E2)
        self.assertEqual(len(e), 4)
        self.assertEqual(e[0][0][:2], (11, 9010221))
        self.assertEqual(e[3][0][:2], (4, 310))
        self.assertAlmostEqual(e[1][1][0], 22.5, places=5)

    def test_same_event(self):
        self.assertTrue(fadskip.same_event(E2, E2_FIXED))
        self.assertTrue(fadskip.same_event(E1, E1))
        self.assertFalse(fadskip.same_event(E1, E2))
        self.assertFalse(fadskip.same_event(E2, event([(11, 10221), (1, 211), (1, -211), (4, 310)], tag=21.0)))
        self.assertFalse(fadskip.same_event(E2, event([(1, 10221), (1, 211), (1, -211), (4, 310)], tag=20.0)))


class TestDrop(unittest.TestCase):
    def test_drop_each(self):
        for pos, rest in ((1, E2 + E3), (2, E1 + E3), (3, E1 + E2)):
            new, rec = fadskip.drop(GEN, pos)
            self.assertEqual(new, rest + END)
            self.assertEqual(rec, (E1, E2, E3)[pos - 1])
            self.assertEqual(len(fadskip.records(new)), 2)

    def test_drop_out_of_range(self):
        for pos in (0, 4, -1):
            with self.assertRaises(ValueError):
                fadskip.drop(GEN, pos)

    def test_dump_and_census(self):
        t = fadskip.dump_text(E2, "hello")
        lines = t.splitlines()
        self.assertEqual(lines[0], "# hello")
        self.assertEqual(len(lines), 2 + 4)
        self.assertIn("9010221", lines[2])
        c = fadskip.census(E2)
        self.assertEqual(c["n_entries"], 4)
        self.assertEqual(c["final_K1_1"], {"211": 2})
        self.assertEqual(c["for_delsim_K1_4"], {"310": 1})
        self.assertEqual(c["status_counts"], {"11": 1, "1": 2, "4": 1})
        self.assertEqual(c["not_finite"], 0)
        self.assertAlmostEqual(c["max_abs_p"], 24.5, places=4)


class TestRun(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="mv2-fadskip-test-")
        self.addCleanup(self.tmp.cleanup)
        self.sim = os.path.join(self.tmp.name, "my_events.fadgen")
        self.gen = os.path.join(self.tmp.name, "fadgen_V.fort26")
        with open(self.sim, "wb") as fh:
            fh.write(SIM)
        with open(self.gen, "wb") as fh:
            fh.write(GEN)

    def read(self, p):
        with open(p, "rb") as fh:
            return fh.read()

    def test_drop_both_files(self):
        dump = os.path.join(self.tmp.name, "hang.txt")
        rep_path = os.path.join(self.tmp.name, "rep.json")
        rc = fadskip.main(["--drop", "2", "--file", self.sim, "--also", self.gen,
                           "--dump", dump, "--report", rep_path])
        self.assertEqual(rc, 0)
        self.assertEqual(self.read(self.sim), E1 + E3 + END)
        self.assertEqual(self.read(self.gen), E1 + E3 + END)
        with open(rep_path) as fh:
            rep = json.load(fh)
        self.assertEqual(rep["dropped_position"], 2)
        self.assertEqual(rep["original_event"], 2)
        self.assertEqual(rep["events_after"], 2)
        self.assertEqual(rep["code_differences_file_vs_also"], 1)
        with open(self.sim + ".orig.json") as fh:
            self.assertEqual(json.load(fh), [1, 3])
        with open(dump) as fh:
            self.assertIn("generated as event 2", fh.read())

    def test_second_drop_keeps_original_numbers(self):
        self.assertEqual(fadskip.main(["--drop", "1", "--file", self.sim, "--also", self.gen]), 0)
        rep_path = os.path.join(self.tmp.name, "rep2.json")
        self.assertEqual(fadskip.main(["--drop", "2", "--file", self.sim, "--also", self.gen,
                                       "--report", rep_path]), 0)
        self.assertEqual(self.read(self.sim), E2_FIXED + END)
        self.assertEqual(self.read(self.gen), E2 + END)
        with open(rep_path) as fh:
            self.assertEqual(json.load(fh)["original_event"], 3)
        with open(self.sim + ".orig.json") as fh:
            self.assertEqual(json.load(fh), [2])

    def test_refuses_and_leaves_files(self):
        self.assertEqual(fadskip.main(["--drop", "9", "--file", self.sim, "--also", self.gen]), 2)
        with open(self.gen, "wb") as fh:
            fh.write(E1 + E3 + E2 + END)                    # different event at position 2
        self.assertEqual(fadskip.main(["--drop", "2", "--file", self.sim, "--also", self.gen]), 2)
        with open(self.gen, "wb") as fh:
            fh.write(E1 + E2 + END)                         # different number of events
        self.assertEqual(fadskip.main(["--drop", "2", "--file", self.sim, "--also", self.gen]), 2)
        self.assertEqual(self.read(self.sim), SIM)
        self.assertFalse(os.path.exists(self.sim + ".orig.json"))
        self.assertEqual(fadskip.main(["--drop", "1", "--file", os.path.join(self.tmp.name, "nope")]), 2)

    def test_without_also(self):
        self.assertEqual(fadskip.main(["--drop", "3", "--file", self.sim]), 0)
        self.assertEqual(self.read(self.sim), E1 + E2_FIXED + END)
        self.assertEqual(self.read(self.gen), GEN)


if __name__ == "__main__":
    unittest.main()
