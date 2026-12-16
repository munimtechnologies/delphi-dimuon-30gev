"""Tests for pointgrade 0.1.0 (PLAN amendment 0.57).
MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. Apache-2.0.

Run in the job as: cd /work && POINTGRADE_Y94=/work/y94grade python -m unittest -v test_pointgrade
TestReal94 re-reads the committed 1994 grade files (commit 96d1f98b) and checks the numbers that
amendment 0.56 section 2 quoted from them; without POINTGRADE_Y94 it is skipped (the job refuses
skipped tests)."""
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout

import pointgrade as G

WS = [0.3, 0.1, 0.03, 0.01, 0.003, 0.001, 0.0003, 0.0001, 3e-05, 1e-05]


def cal(effs, eb=0.35, eb3=0.345, pur=0.93, ebe=0.001):
    sol = {}
    for w in WS:
        sol[repr(w)] = {"rho_0": {"e_b": eb, "e_b_err": ebe, "purity_single": pur, "event_eff_b": effs[w]},
                        "rho_0.03": {"e_b": eb3}}
    return {"solution": sol}


RISING_ABOVE = {w: 0.45 + 0.05 * i for i, w in enumerate(sorted(WS))}     # all above 0.38
RISING_BELOW = {w: 0.01 + 0.03 * i for i, w in enumerate(sorted(WS))}     # 0.01 .. 0.28
CROSSING = {1e-05: 0.20, 3e-05: 0.24, 0.0001: 0.28, 0.0003: 0.33, 0.001: 0.36, 0.003: 0.42,
            0.01: 0.50, 0.03: 0.60, 0.1: 0.75, 0.3: 0.90}


class TestChoosePoint(unittest.TestCase):
    def test_below_grid_picks_1e_4(self):
        r = G.choose_point(cal(RISING_ABOVE))
        self.assertEqual(r["mode"], "below grid")
        self.assertEqual(r["grid_point"], 1e-4)
        self.assertEqual(r["B1"], "FAIL")
        self.assertEqual(r["w_h"], "below 1e-05")

    def test_above_grid_picks_1e_2(self):
        r = G.choose_point(cal(RISING_BELOW))
        self.assertEqual(r["mode"], "above grid")
        self.assertEqual(r["grid_point"], 1e-2)
        self.assertEqual(r["B1"], "FAIL")

    def test_crossing(self):
        r = G.choose_point(cal(CROSSING))
        self.assertEqual(r["mode"], "crossing")
        self.assertAlmostEqual(r["w_h"], 1e-3 * 3 ** (1 / 3), places=8)
        self.assertEqual(r["grid_point"], 1e-3)
        self.assertEqual(r["B1"], "PASS")

    def test_crossing_below_1e_4_fails_b1_and_picks_1e_4(self):
        e = dict(CROSSING)
        e.update({1e-05: 0.30, 3e-05: 0.36, 0.0001: 0.40})
        r = G.choose_point(cal(e))
        self.assertEqual(r["mode"], "crossing")
        self.assertEqual(r["grid_point"], 1e-4)
        self.assertEqual(r["B1"], "FAIL")

    def test_missing(self):
        self.assertEqual(G.choose_point(None)["B1"], "NOT GRADABLE")
        self.assertIsNone(G.choose_point({})["grid_point"])


class TestAtPoint(unittest.TestCase):
    def test_values(self):
        d = cal(RISING_ABOVE, eb=0.35, eb3=0.345, pur=0.93)
        m = cal(RISING_ABOVE, eb=0.36, eb3=0.35, pur=0.9)
        r = G.grade_at_point(d, m, 1e-4, "below grid")
        self.assertEqual(r["B2"], "PASS")
        self.assertAlmostEqual(r["B3_ratio_rho_0"], 0.35 / 0.36, places=6)
        self.assertAlmostEqual(r["B3_ratio_rho_0.03"], 0.345 / 0.35, places=6)
        self.assertEqual(r["B3"], "PASS")
        self.assertAlmostEqual(r["B4_rel_change"], 0.345 / 0.35 - 1, places=6)
        self.assertEqual(r["B4"], "PASS")
        eps = RISING_ABOVE[1e-4]
        self.assertAlmostEqual(r["eps_D"], eps, places=6)
        self.assertAlmostEqual(r["rho_D"], 0.435 / eps, places=6)
        self.assertEqual(r["D7"], "PASS" if 0.60 <= 0.435 / eps <= 1.05 else "FAIL")
        self.assertEqual(r["rho"], max(1.0, 0.435 / eps))
        self.assertAlmostEqual(r["eps_D_err"], 2 * 0.65 * 0.001, places=9)
        self.assertTrue(r["literal_at_w_h"].startswith("NOT GRADABLE"))

    def test_fails_and_split_b3(self):
        d = cal(RISING_ABOVE, eb=0.35, eb3=0.30, pur=0.80)
        m = cal(RISING_ABOVE, eb=0.36, eb3=0.36)
        r = G.grade_at_point(d, m, 1e-4, "below grid")
        self.assertEqual(r["B2"], "FAIL")
        self.assertEqual(r["B4"], "FAIL")
        self.assertEqual(r["B3"], "PASS at rho_b 0, FAIL at rho_b 0.03")

    def test_no_mc_and_no_point(self):
        d = cal(RISING_ABOVE)
        self.assertEqual(G.grade_at_point(d, None, 1e-4, "below grid")["B3"], "NOT GRADABLE")
        r = G.grade_at_point(d, None, None, "no calibration")
        self.assertEqual(r["D7"], "NOT GRADABLE")
        self.assertIsNone(r["rho"])


class TestP3(unittest.TestCase):
    @staticmethod
    def sc(n00, n10, n01, n11, nev):
        return {"counts": {"0.0001": {"n00": n00, "n10": n10, "n01": n01, "n11": n11, "n_event_tag": nev}}}

    def test_pass_fail(self):
        same = {"y95s01": self.sc(8000, 900, 900, 200, 1500), "y95s02": self.sc(8000, 900, 900, 200, 1500)}
        r = G.p3_at_point(same, 1e-4)
        self.assertEqual(r["P3"], "PASS")
        self.assertAlmostEqual(r["mean_primary"], 0.2, places=6)
        self.assertEqual(r["chi2_per_dof_primary"], 0.0)
        self.assertAlmostEqual(r["event_word_info"]["mean"], 0.15, places=6)
        diff = {"a": self.sc(8000, 900, 900, 200, 1500), "b": self.sc(7000, 1400, 1400, 200, 1500)}
        self.assertEqual(G.p3_at_point(diff, 1e-4)["P3"], "FAIL")
        self.assertEqual(G.p3_at_point(same, None)["P3"], "NOT GRADABLE")
        self.assertEqual(G.p3_at_point(same, 1e-3)["P3"], "NOT GRADABLE")


class TestM1(unittest.TestCase):
    def test_split(self):
        counts = {"M1": "FAIL (high)", "R_mu": 1.2,
                  "M1_consequence": {"eff_sel_scale": 1.0, "rel_syst_on_N_exp": 0.4},
                  "data": {"had": 1000, "mu_sel_any": 300, "mu_sel_std": 60},
                  "mc": {"had": 1000, "mu_sel_any": 250, "mu_sel_std": 60}}
        r = G.m1_split(counts)
        self.assertAlmostEqual(r["R_mu_standard_info"], 1.0, places=9)
        self.assertAlmostEqual(r["R_mu_loose_only_info"], 240 / 190, places=6)
        self.assertEqual(r["sigma_p"], 0.4)
        self.assertEqual(r["eff_sel_scale"], 1.0)
        self.assertIsNone(G.m1_split(None)["sigma_p"])


class TestNexp(unittest.TestCase):
    def test_r_a_by_hand(self):
        want = 32.31 / (1.9e6 / 0.9748) / (0.8975 * 0.86 ** 2 * 0.38)
        self.assertAlmostEqual(G.r_a("nominal"), want, places=15)
        self.assertAlmostEqual(G.r_a("low") / G.r_a("nominal"), 1.9 / 2.2, places=12)

    def test_period(self):
        n = G.nexp_period(1.0e6, 0.5, 1.0)
        s = G.r_a("nominal") * 1.0e6 * 0.6775
        self.assertAlmostEqual(n["nominal"]["S_D"], s, places=9)
        self.assertAlmostEqual(n["nominal"]["N_T"], 0.5 * s, places=9)
        self.assertAlmostEqual(n["nominal"]["N_U"], 0.5 * s, places=9)      # rho 1: S_D (1 - eps)
        n2 = G.nexp_period(1.0e6, 0.5, 1.2, eff_sel_scale=0.81)
        s2 = s * 0.81
        self.assertAlmostEqual(n2["low"]["N_U"], s2 * (1.9 / 2.2) * (1 - 0.6) / 1.2, places=9)
        self.assertIsNone(G.nexp_period(None, 0.5, 1.0))
        self.assertIsNone(G.nexp_period(1e6, 0.5, None))

    def test_combine(self):
        a = G.nexp_period(1.0e6, 0.5, 1.0)
        b = G.nexp_period(0.5e6, 0.5, 1.0)
        c = G.combine({"y94": {"nexp": a, "sigma_p": 0.3, "held": False},
                       "y95": {"nexp": b, "sigma_p": 0.6, "held": False}})
        self.assertAlmostEqual(c["sigma_N"], (0.3 * 2 + 0.6 * 1) / 3, places=6)
        self.assertLess(abs(c["N_T_nominal"] - (a["nominal"]["N_T"] + b["nominal"]["N_T"])), 0.001)
        self.assertAlmostEqual(c["EXCLUDED_needs_mu_up_below"], 1 - 0.4, places=6)
        c2 = G.combine({"y94": {"nexp": a, "sigma_p": 0.3, "held": False},
                        "y95": {"nexp": b, "sigma_p": 0.6, "held": True}})
        self.assertEqual(c2["periods_used"], ["y94"])
        self.assertEqual(c2["periods_left_out"], ["y95"])
        self.assertAlmostEqual(c2["sigma_N"], 0.3, places=6)
        self.assertIsNone(G.combine({})["sigma_N"])


class TestMain(unittest.TestCase):
    def test_smoke(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "g")
            os.makedirs(p)

            def dump(name, obj):
                with open(os.path.join(p, name), "w") as fh:
                    json.dump(obj, fh)
            dump("btagcal_y95.json", cal(RISING_ABOVE))
            dump("btagcal_mc_y95.json", cal(RISING_ABOVE, eb=0.355, eb3=0.35))
            for s in ("y95s01", "y95s02"):
                dump("btagcal_%s.json" % s, TestP3.sc(8000, 900, 900, 200, 1500))
            dump("grade_prod95.json", {"held": False, "N_exp_held": False, "P7": {"N_Z_D": 6.0e5},
                                       "counts": {"M1": "PASS", "R_mu": 1.02,
                                                  "M1_consequence": {"eff_sel_scale": 1.0,
                                                                     "rel_syst_on_N_exp": 0.04},
                                                  "data": {"had": 100, "mu_sel_any": 30, "mu_sel_std": 8},
                                                  "mc": {"had": 100, "mu_sel_any": 29, "mu_sel_std": 8}}})
            out = os.path.join(d, "pg.json")
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = G.main(["--period", "y95=" + p, "--out", out])
            self.assertEqual(rc, 0)
            self.assertIn("POINTGRADE_DONE", buf.getvalue())
            with open(out) as fh:
                res = json.load(fh)
            r = res["periods"]["y95"]
            self.assertEqual(r["inputs_found"]["slices"], 2)
            self.assertEqual(r["point"]["grid_point"], 1e-4)
            self.assertEqual(r["P3"]["P3"], "PASS")
            self.assertEqual(res["combined"]["periods_used"], ["y95"])
            self.assertAlmostEqual(res["combined"]["sigma_N"], 0.04, places=6)


@unittest.skipUnless(os.environ.get("POINTGRADE_Y94"), "needs the committed 1994 grade files")
class TestReal94(unittest.TestCase):
    """Amendment 0.56 section 2 and amendment 0.57 section 3 (hand values) on the real 1994 files."""

    def test_1994(self):
        r = G.grade_period(os.environ["POINTGRADE_Y94"], "y94")
        self.assertEqual(r["inputs_found"], {"cal": True, "mc": True, "slices": 8, "grade": True})
        self.assertEqual(r["point"]["mode"], "below grid")
        self.assertEqual(r["point"]["grid_point"], 1e-4)
        ap = r["at_point"]
        self.assertAlmostEqual(ap["purity_single"], 0.9373, places=4)
        self.assertAlmostEqual(ap["B3_ratio_rho_0"], 0.9830, places=3)
        self.assertAlmostEqual(ap["B3_ratio_rho_0.03"], 0.9829, places=3)
        self.assertAlmostEqual(ap["B4_rel_change"], -0.0150, places=3)
        self.assertAlmostEqual(ap["rho_D"], 0.750, places=3)
        self.assertEqual((ap["B2"], ap["B3"], ap["B4"], ap["D7"]), ("PASS", "PASS", "PASS", "PASS"))
        self.assertEqual(ap["rho"], 1.0)
        m1 = r["M1"]
        self.assertAlmostEqual(m1["R_mu_standard_info"], 1.031, places=3)
        self.assertAlmostEqual(m1["R_mu_loose_only_info"], 1.226, places=3)
        self.assertAlmostEqual(m1["sigma_p"], 0.347, places=3)
        n = r["nexp"]
        self.assertLess(abs(n["nominal"]["N_T"] - 37.70), 0.05)
        self.assertLess(abs(n["low"]["N_T"] - 32.56), 0.05)
        self.assertLess(abs(n["nominal"]["N_U"] - 27.26), 0.05)
        self.assertEqual(r["P3"]["n_slices"], 8)
        self.assertIn(r["P3"]["P3"], ("PASS", "FAIL"))


if __name__ == "__main__":
    unittest.main()
