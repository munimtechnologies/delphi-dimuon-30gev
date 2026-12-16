"""Tests for prodana 0.2.0 (DRAFT, 1995 production amendment); the 0.1.0 tests are kept unchanged.
MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. Apache-2.0.

Run in the job as: cd /work && PRODANA_ANA=/work/ana python -m unittest -v test_prodana
(the counting-pass tests import the frozen dimusel 0.3.0 from PRODANA_ANA; without that
variable they are skipped, everything else runs on synthetic inputs)."""
import gzip
import json
import math
import os
import tempfile
import unittest

import prodana as P

WS = [0.3, 0.1, 0.03, 0.01, 0.003, 0.001, 0.0003, 0.0001, 3e-05, 1e-05]
EFF = {1e-05: 0.20, 3e-05: 0.24, 0.0001: 0.28, 0.0003: 0.33, 0.001: 0.36, 0.003: 0.42,
       0.01: 0.50, 0.03: 0.60, 0.1: 0.75, 0.3: 0.90}


def sol_entry(w, eb, ebm=None, pur=0.9, eb3=None, eff=None):
    return {"rho_0": {"N": 1000, "e_b": eb, "e_b_err": 0.002, "purity_single": pur,
                      "event_eff_b": eff if eff is not None else EFF[w]},
            "rho_0.03": {"N": 1000, "e_b": eb3 if eb3 is not None else eb * 0.99}}


def make_cals():
    data, mc = {"solution": {}}, {"solution": {}}
    for w in WS:
        eb = {0.001: 0.20, 0.003: 0.24}.get(w, 0.1 + w)
        pur = {0.001: 0.90, 0.003: 0.80}.get(w, 0.9)
        eb3 = {0.001: 0.195, 0.003: 0.228}.get(w)
        data["solution"][repr(w)] = sol_entry(w, eb, pur=pur, eb3=eb3)
        ebm = {0.001: 0.19, 0.003: 0.25}.get(w, 0.1 + w)
        mc["solution"][repr(w)] = sol_entry(w, ebm)
    return data, mc


class TestInterp(unittest.TestCase):
    def test_crossing_log_linear(self):
        xs = P.interp_crossings(EFF.items())
        self.assertEqual(len(xs), 1)
        self.assertAlmostEqual(xs[0], 1e-3 * 3 ** (1 / 3), places=12)

    def test_exact_hits_counted_once(self):
        self.assertEqual(P.interp_crossings([(1e-3, 0.38), (3e-3, 0.5)]), [1e-3])
        self.assertEqual(P.interp_crossings([(1e-4, 0.3), (1e-3, 0.38)]), [1e-3])
        self.assertEqual(P.interp_crossings([(1e-4, 0.3), (1e-3, 0.38), (3e-3, 0.5)]), [1e-3])

    def test_none_skipped_and_no_crossing(self):
        self.assertEqual(P.interp_crossings([(1e-4, None), (1e-3, 0.2), (1e-2, 0.3)]), [])

    def test_interp_at(self):
        self.assertAlmostEqual(P.interp_at([(1e-3, 0.9), (3e-3, 0.8)], 1e-3 * 3 ** 0.5), 0.85, places=12)
        self.assertIsNone(P.interp_at([(1e-3, 0.9), (3e-3, 0.8)], 1e-2))

    def test_nearest_grid_and_tie(self):
        self.assertEqual(P.nearest_grid(1.44e-3), 1e-3)
        self.assertEqual(P.nearest_grid(2.5e-3), 3e-3)
        self.assertEqual(P.nearest_grid(math.sqrt(1e-3 * 3e-3)), 1e-3)
        self.assertEqual(P.nearest_grid(0.5), 1e-2)


class TestBtagGates(unittest.TestCase):
    def test_full(self):
        data, mc = make_cals()
        r = P.grade_btag(data, mc)
        self.assertAlmostEqual(r["w_h"], 1e-3 * 3 ** (1 / 3), places=8)
        self.assertEqual(r["grid_point"], 1e-3)
        self.assertEqual(r["B1"], "PASS")
        self.assertAlmostEqual(r["B2_purity_at_w_h"], 0.9 - 0.1 / 3, places=6)
        self.assertEqual(r["B2"], "PASS")
        self.assertEqual(r["B2_at_grid_point"], "PASS")
        self.assertAlmostEqual(r["B3_ratio_data_over_mc_grid_point"], 0.2 / 0.19, places=6)
        self.assertAlmostEqual(r["B3_ratio_data_over_mc_w_h"], (0.2 + 0.04 / 3) / (0.19 + 0.06 / 3), places=6)
        self.assertEqual(r["B3"], "PASS")
        self.assertAlmostEqual(r["B4_rel_change_grid_point"], -0.025, places=6)
        self.assertEqual(r["B4"], "PASS at the grid point, FAIL at w_h")
        self.assertAlmostEqual(r["rho_D"], 0.554 / 0.36, places=6)
        self.assertEqual(r["D7"], "FAIL")
        self.assertAlmostEqual(r["eps_D_err"], 2 * 0.8 * 0.002, places=9)

    def test_no_crossing(self):
        data, mc = make_cals()
        for k in data["solution"]:
            data["solution"][k]["rho_0"]["event_eff_b"] = 0.1
        r = P.grade_btag(data, mc)
        self.assertEqual(r["B1"], "FAIL")
        self.assertEqual(r["D7"], "NOT GRADABLE")

    def test_missing(self):
        r = P.grade_btag(None, None)
        self.assertEqual(r["B1"], "NOT GRADABLE")

    def test_no_mc(self):
        data, _ = make_cals()
        r = P.grade_btag(data, None)
        self.assertEqual(r["B3"], "NOT GRADABLE")
        self.assertEqual(r["B1"], "PASS")


class TestProductionGates(unittest.TestCase):
    def setUp(self):
        P.configure("y94")

    def test_parse_runs(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "runs.txt")
            with open(p, "w") as fh:
                fh.write("data Y13709.1.al rc=0 events=14957 particle_lines=3 xrdcp_s=10 run_s=29\n"
                         "data Y13709.2.al xrdcp_failed\n"
                         "data Y13709.3.al rc=1 events=10 particle_lines=3 xrdcp_s=10 run_s=29\n"
                         "data Y13709.4.al rc=0 events=0 particle_lines=0 xrdcp_s=10 run_s=29\n"
                         "mc kk.sdst rc=0 events=3000 particle_lines=1 xrdcp_s=1 run_s=1\n")
            rows = P.parse_runs(p)
            self.assertEqual([r[2] for r in rows], [True, False, False, False, True])
            self.assertEqual(P.parse_runs(os.path.join(d, "nope.txt")), [])

    def test_p1(self):
        with tempfile.TemporaryDirectory() as d:
            listing = "".join("/eos/opendata/delphi/collision-data/Y13709/Y13709.%d.al\n" % i for i in range(1, 5))
            runs = {"y94s01": "data Y13709.1.al rc=0 events=5 a=1\ndata Y13709.2.al rc=0 events=5 a=1\n",
                    "y94s02": "data Y13709.3.al rc=0 events=5 a=1\ndata Y13709.4.al xrdcp_failed\n"}
            for s, txt in runs.items():
                nt = os.path.join(d, s, "ntuple")
                os.makedirs(nt)
                with open(os.path.join(nt, "data_all_%s.txt" % s), "w") as fh:
                    fh.write(listing)
                with open(os.path.join(nt, "runs.txt"), "w") as fh:
                    fh.write(txt)
            r = P.grade_p1(d)
            self.assertEqual(r["files_listed"], 4)
            self.assertEqual(r["files_ok"], 3)
            self.assertEqual(r["fraction_ok"], 0.75)
            self.assertEqual(r["P1"], "FAIL")

    def test_p3(self):
        def cal(n00, n10, n01, n11, nev):
            return {"counts": {"0.001": {"n00": n00, "n10": n10, "n01": n01, "n11": n11, "n_event_tag": nev}}}
        same = {"a": cal(8000, 900, 900, 200, 1500), "b": cal(8000, 900, 900, 200, 1500)}
        r = P.p3_stability(same, 1e-3)
        self.assertEqual(r["P3"], "PASS")
        self.assertAlmostEqual(r["mean_f_hemi_tag"], 0.2, places=6)
        self.assertEqual(r["chi2_per_dof"], 0.0)
        diff = {"a": cal(8000, 900, 900, 200, 1500), "b": cal(7000, 1400, 1400, 200, 1500)}
        self.assertEqual(P.p3_stability(diff, 1e-3)["P3"], "FAIL")
        self.assertEqual(P.p3_stability(same, None)["P3"], "NOT GRADABLE")
        self.assertEqual(P.p3_stability({"a": same["a"]}, 1e-3)["P3"], "NOT GRADABLE")

    def test_p4(self):
        def spec():
            fine = [1] * 700
            coarse = [1] * 180
            for i in range(220, 400):
                fine[i] = None
            for i in range(52, 70):
                coarse[i] = None
            return {"unblinded": False, "window_gev": [26.0, 35.0], "blinded_categories": ["os_mumu_btag"],
                    "fine_bins": [15.0, 50.0, 0.05], "coarse_bins": [0.0, 90.0, 0.5],
                    "samples": {"data": {"categories": {"os_mumu_btag": {"blinded": True, "fine": fine,
                                                                          "coarse": coarse}}}}}
        s = spec()
        self.assertEqual(P.blinded_bins_ok(s), (198, 0, []))
        s["samples"]["data"]["categories"]["os_mumu_btag"]["fine"][230] = 3
        self.assertEqual(P.blinded_bins_ok(s)[1], 1)
        s = spec()
        s["samples"]["data"]["categories"]["os_mumu_btag"]["coarse"][51] = None  # outside: not checked
        self.assertEqual(P.blinded_bins_ok(s)[:2], (198, 0))
        s = spec()
        s["unblinded"] = True
        self.assertTrue(P.blinded_bins_ok(s)[2])
        s = spec()
        del s["samples"]["data"]
        self.assertEqual(P.blinded_bins_ok(s), (0, 0, []))

    def test_counts_grades(self):
        cd = dict(nctr4_ge5=100, nctr4_ge5_ihad4=96, ihad4=100, mu_any_p2_ihad4=40, had=90, mu_sel_any=17,
                  mu_sel_std=12)
        cm = dict(nctr4_ge5=100, nctr4_ge5_ihad4=98, ihad4=100, mu_any_p2_ihad4=35, had=90, mu_sel_any=20,
                  mu_sel_std=16)
        r = P.grade_counts(cd, cm)
        self.assertEqual(r["V1"], "PASS")
        self.assertAlmostEqual(r["V4b_ratio"], 40 / 35, places=6)
        self.assertEqual(r["V4b"], "PASS")
        self.assertAlmostEqual(r["R_mu"], 0.85, places=6)
        self.assertEqual(r["M1"], "FAIL (low)")
        self.assertAlmostEqual(r["M1_consequence"]["eff_sel_scale"], 0.7225, places=6)
        cd["mu_sel_any"] = 20
        self.assertEqual(P.grade_counts(cd, cm)["M1"], "PASS")
        cd["mu_sel_any"] = 30
        self.assertEqual(P.grade_counts(cd, cm)["M1"], "FAIL (high)")
        cd["mu_any_p2_ihad4"] = 70
        self.assertEqual(P.grade_counts(cd, cm)["V4b"], "FAIL")
        cd["nctr4_ge5_ihad4"] = 50
        self.assertEqual(P.grade_counts(cd, cm)["V1"], "FAIL")
        self.assertEqual(P.grade_counts({}, {})["M1"], "NOT GRADABLE")

    def test_check_config(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "c.json")
            with open(p, "w") as fh:
                json.dump({"btag_mode": "hemi", "btag_wp": 0.003}, fh)
            self.assertTrue(P.check_config(p, 3e-3))
            self.assertFalse(P.check_config(p, 1e-3))
            self.assertFalse(P.check_config(os.path.join(d, "none.json"), 1e-3))

    def test_gate(self):
        self.assertEqual(P.gate(0.85, lo=0.85), "PASS")
        self.assertEqual(P.gate(0.03, hi=0.03, hi_strict=True), "FAIL")
        self.assertEqual(P.gate(float("nan"), lo=0), "NOT GRADABLE")
        self.assertEqual(P.both("PASS", "PASS", "a", "b"), "PASS")


class TestPeriods(unittest.TestCase):
    """0.2.0: per-period settings; y94 must equal the 0.1.0 constants."""

    def tearDown(self):
        P.configure("y94")

    def test_y94_is_0_1_0(self):
        P.configure("y94")
        self.assertEqual(P.PERIOD, "y94")
        self.assertEqual(P.DATA_SLICES, ["y94s%02d" % i for i in range(1, 9)])
        self.assertEqual(P.MC_SLICE, "y94mc01")
        self.assertEqual(P.N_FILES_EXPECTED, 429)
        self.assertEqual(P.P2_WINDOW, (1.02e6, 1.38e6))
        self.assertEqual(P.P6_WINDOW, (0.78, 0.92))
        self.assertEqual(P.P7_WINDOW, (1.232e6, 1.568e6))
        self.assertTrue(P.P3_GRADED)
        self.assertEqual(P.grade_name(), "grade_prod94.json")

    def test_y95(self):
        P.configure("y95")
        self.assertEqual(P.DATA_SLICES, ["y95s01", "y95s02", "y95s03", "y95s04", "y95s05"])
        self.assertEqual(P.MC_SLICE, "y95mc01")
        self.assertEqual(P.N_FILES_EXPECTED, 246)
        self.assertEqual(P.P2_WINDOW, (0.45e6, 0.65e6))
        self.assertIsNone(P.P7_WINDOW)
        self.assertFalse(P.P3_GRADED)
        self.assertEqual(P.grade_name(), "grade_prod95.json")

    def test_yield_gates_y94(self):
        P.configure("y94")
        p2, p6, p7 = P.grade_yield(1.2e6, 1.19e6, {"events": 1000, "hadronic": 850}, True)
        self.assertEqual((p2["P2"], p6["P6"], p7["P7"]), ("PASS", "PASS", "PASS"))
        self.assertAlmostEqual(p7["N_Z_D"], 1.2e6 / 0.85, places=0)
        self.assertFalse(P.nexp_held(p6, p7))
        p2, p6, p7 = P.grade_yield(None, 1.0e6, {"events": 1000, "hadronic": 850}, False)
        self.assertEqual(p2["N_had_used"], 1.0e6)
        self.assertEqual(p2["P2"], "FAIL")
        self.assertEqual(p6["from"], "btagcal")
        # 1.0e6 / 0.85 = 1.176M < 1.232M
        self.assertTrue(p7["N_Z_D"] < 1.232e6)
        self.assertEqual(p7["P7"], "FAIL")
        self.assertTrue(P.nexp_held(p6, p7))

    def test_yield_gates_y95_info(self):
        P.configure("y95")
        p2, p6, p7 = P.grade_yield(0.55e6, None, {"events": 1000, "hadronic": 850}, True)
        self.assertEqual(p2["P2"], "PASS")
        self.assertEqual(p6["P6"], "PASS")
        self.assertEqual(p7["P7"], "INFO")
        self.assertIsNone(p7["window"])
        self.assertFalse(P.nexp_held(p6, p7))
        p2, p6, p7 = P.grade_yield(0.70e6, None, {"events": 1000, "hadronic": 700}, True)
        self.assertEqual(p2["P2"], "FAIL")
        self.assertEqual(p6["P6"], "FAIL")
        self.assertTrue(P.nexp_held(p6, p7))
        p2, p6, p7 = P.grade_yield(None, None, None, False)
        self.assertEqual(p2["P2"], "NOT GRADABLE")
        self.assertEqual(p6["P6"], "NOT GRADABLE")
        self.assertTrue(P.nexp_held(p6, p7))

    def test_p1_y95_listing(self):
        P.configure("y95")
        with tempfile.TemporaryDirectory() as d:
            nt = os.path.join(d, "y95s01", "ntuple")
            os.makedirs(nt)
            with open(os.path.join(nt, "data_all_y95s01.txt"), "w") as fh:
                fh.write("".join("/eos/opendata/delphi/collision-data/Y13716/Y13716.%d.al\n" % i
                                 for i in range(1, 247)))
            with open(os.path.join(nt, "runs.txt"), "w") as fh:
                fh.write("".join("data Y13716.%d.al rc=0 events=9 a=1\n" % i for i in range(1, 241)))
            r = P.grade_p1(d)
            self.assertEqual(r["files_listed"], 246)
            self.assertEqual(r["files_expected"], 246)
            self.assertEqual(r["files_ok"], 240)
            self.assertEqual(r["listed_but_not_run"], 6)
            self.assertEqual(r["P1"], "PASS")  # 240/246 = 0.9756


def e_line(run, evt, ihad4, nctr4, thx=0.9, thz=0.1):
    vals = [run, evt, ihad4, nctr4, nctr4, 30, 0, 91.2, 50.0, 20.0, 10.0,
            0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, thx, 0.0, thz, 0.8]
    return "E " + " ".join(("%.6g" % v) if isinstance(v, float) else str(v) for v in vals)


def p_line(run, evt, i, q, kmu1, px, py, pz, d0=0.01, z0=0.02):
    ints = [run, evt, i, q, 0, kmu1, 0, 0, 0, 0, 0]
    reals = [px, py, pz, math.sqrt(px * px + py * py + pz * pz), 1.0, 0.0, 0.0, d0, z0, d0]
    return "P " + " ".join(str(v) for v in ints) + " " + " ".join("%.6g" % v for v in reals)


@unittest.skipUnless(os.environ.get("PRODANA_ANA"), "needs the frozen dimusel (PRODANA_ANA)")
class TestCountingPass(unittest.TestCase):
    def test_scan(self):
        D = P.load_ana()
        c = dict(P.FALLBACK_DEFAULTS)
        c.update(getattr(D, "DEFAULTS", {}) or {})
        ev = [e_line(1, 1, 1, 12), e_line(1, 2, 0, 3), e_line(1, 3, 1, 6, thx=0.1, thz=0.95),
              e_line(1, 4, 0, 7)]
        pa = [p_line(1, 1, 1, 1, 4, 0.0, 3.0, 4.0), p_line(1, 1, 2, -1, 1, 3.0, 0.0, 0.0),
              p_line(1, 1, 3, 1, 0, 10.0, 0.0, 0.0), p_line(1, 1, 4, 0, 0, 1.0, 1.0, 1.0),
              p_line(1, 2, 1, 1, 31, 40.0, 0.0, 0.0), p_line(1, 3, 1, 1, 2, 0.0, 0.0, 2.5)]
        for line in ev:
            self.assertIsNotNone(D.parse_e(line), line)
        for line in pa:
            self.assertIsNotNone(D.parse_p(line), line)
        with tempfile.TemporaryDirectory() as d:
            for tag in ("data_Y13709.1.al", "mc_kk2f_x.sdst"):
                with gzip.open(os.path.join(d, tag + ".ev.txt.gz"), "wt") as fh:
                    fh.write("\n".join(ev) + "\n")
                with gzip.open(os.path.join(d, tag + ".pa.txt.gz"), "wt") as fh:
                    fh.write("\n".join(pa) + "\n")
            r = P.scan_dirs([d], D, c, True)
            m = P.scan_dirs([d], D, c, False)
        want = dict(events=4, nctr4_ge5=3, nctr4_ge5_ihad4=2, ihad4=2, mu_any_p2_ihad4=3, had=1,
                    had_with_P=1, mu_sel_any=2, mu_sel_std=1, n_files=1)
        self.assertEqual(r, want)
        self.assertEqual(m, want)

    def test_hadronic_matches_defaults(self):
        D = P.load_ana()
        dd = getattr(D, "DEFAULTS", None)
        if dd is not None:
            for k in ("min_nctr4", "need_ihad4", "thrust_cos_max", "p_min", "cos_max", "d0_max", "z0_max"):
                self.assertEqual(dd[k], P.FALLBACK_DEFAULTS[k], k)


if __name__ == "__main__":
    unittest.main()
