#!/usr/bin/env python3
"""pointgrade 0.1.0 (PLAN amendment 0.57) -- grades each DELPHI period at the working point fixed by
amendment 0.56 and computes the expected ALEPH-like signal yield N_exp of plan v0.11 section 5f.

Part of MV2's open DELPHI test of the ALEPH 30 GeV dimuon excess.
MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. Apache-2.0.

Inputs per period (a directory holding the outputs of prodana for that period):
  btagcal_<p>.json      combined data calibration (btagcal 0.2.0)
  btagcal_mc_<p>.json   KK2f calibration
  btagcal_<p>sNN.json   per-slice data calibrations (for P3)
  grade_prod<YY>.json   prodana grade (counts for M1, N_Z for N_exp, P6/P7 and hold flags)
It reads only counts, efficiencies and purities. It never opens a spectrum.

Rules (amendment 0.56):
  1. working point: if the period's event-level b efficiency (rho_b = 0) at the tightest btagcal
     grid point is above 0.38, w_h is "below the grid" and the chosen spectrum config is 1e-4; if it
     is below 0.38 at the loosest grid point, the chosen config is 1e-2; otherwise w_h is the first
     log-linear crossing and the chosen config is the one closest in log(w) (plan 4h).
  2. B2, B3 (both rho_b readings), B4, D7 and P3 are graded at the chosen config; the literal
     reading "at w_h" is NOT GRADABLE when w_h is out of the grid.
  3. sigma_p from the period's M1 grade; sigma_N = sum_p sigma_p S_D(p) eps_D(p) / sum_p S_D(p) eps_D(p).
  4. N_exp (plan 5f) in both ALEPH readings, per period and combined.
"""
import argparse
import glob
import json
import math
import os
import sys

VERSION = "mv2 pointgrade 0.1.0"
TARGET_EVENT_EFF = 0.38
GRID = (1e-2, 3e-3, 1e-3, 3e-4, 1e-4)          # configs with hemisphere spectra
TAG_EFF_SEL = {1e-2: 0.672, 3e-3: 0.613, 1e-3: 0.554, 3e-4: 0.480, 1e-4: 0.435}  # amendment 0.53
# plan v0.11 section 5f
N_SIG_A = 32.31                                  # arXiv:1610.06536 v9
N_HAD_A = {"nominal": 1.9e6, "low": 2.2e6}       # the two ALEPH readings
EFF_HAD_A = 0.9748                               # hep-ex/9904007 table 1
A_GEN = 0.8975                                   # amendment 0.53
EFF_MU_A = 0.86
EFF_B_A = 0.38
EFF_SEL_D = 0.6775                               # amendment 0.53 (1994 v94c signal simulation)
EFF_SEL_D_ERR = 0.0234


def rnd(x, n=6):
    return None if x is None else round(x, n)


def ratio(a, b):
    if a is None or b in (None, 0):
        return None
    return a / b


def gate(value, lo=None, hi=None, hi_strict=False):
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "NOT GRADABLE"
    ok = True
    if lo is not None:
        ok = ok and value >= lo
    if hi is not None:
        ok = ok and (value < hi if hi_strict else value <= hi)
    return "PASS" if ok else "FAIL"


def wkey_map(d):
    out = {}
    for k, v in (d or {}).items():
        try:
            out[float(k)] = v
        except (TypeError, ValueError):
            pass
    return out


def load(p):
    try:
        with open(p) as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def sol_get(sol, w, key="rho_0"):
    return ((sol.get(w) or {}).get(key)) or {}


def crossings(points, target=TARGET_EVENT_EFF):
    pts = sorted((w, e) for w, e in points if e is not None and w > 0)
    xs = []
    for (w1, e1), (w2, e2) in zip(pts, pts[1:]):
        if e1 == target:
            xs.append(w1)
        elif (e1 - target) * (e2 - target) < 0:
            t = (target - e1) / (e2 - e1)
            xs.append(math.exp(math.log(w1) + t * (math.log(w2) - math.log(w1))))
    if pts and pts[-1][1] == target:
        xs.append(pts[-1][0])
    return xs


def nearest_grid(wh, grid=GRID):
    return min(grid, key=lambda g: (abs(math.log(g) - math.log(wh)), g))


# ---------------------------------------------------------------- rule 1: the chosen point
def choose_point(cal_data):
    sol = wkey_map((cal_data or {}).get("solution"))
    eff = sorted((w, sol_get(sol, w).get("event_eff_b")) for w in sol)
    eff = [(w, e) for w, e in eff if e is not None]
    r = {"event_eff_b_by_wp": {repr(w): rnd(e) for w, e in eff}}
    if not eff:
        r.update(mode="no calibration", w_h=None, grid_point=None, B1="NOT GRADABLE")
        return r
    xs = crossings(eff)
    r["w_h_crossings_info"] = [rnd(x, 8) for x in xs]
    tight_w, tight_e = eff[0]
    loose_w, loose_e = eff[-1]
    if tight_e > TARGET_EVENT_EFF:
        r.update(mode="below grid", w_h="below %g" % tight_w, grid_point=min(GRID), B1="FAIL")
    elif loose_e < TARGET_EVENT_EFF:
        r.update(mode="above grid", w_h="above %g" % loose_w, grid_point=max(GRID), B1="FAIL")
    else:
        wh = xs[0]
        r.update(mode="crossing", w_h=rnd(wh, 8), grid_point=nearest_grid(wh),
                 B1="PASS" if all(1e-4 <= x <= 1e-2 for x in xs) else "FAIL")
    return r


# ---------------------------------------------------------------- rule 2: gates at the point
def grade_at_point(cal_data, cal_mc, gp, mode):
    sol = wkey_map((cal_data or {}).get("solution"))
    msol = wkey_map((cal_mc or {}).get("solution"))
    r = {"grid_point": gp}
    if gp is None or gp not in sol:
        for g in ("B2", "B3", "B4", "D7"):
            r[g] = "NOT GRADABLE"
        r["rho"] = None
        r["eps_D"] = None
        return r
    d0, d3 = sol_get(sol, gp), sol_get(sol, gp, "rho_0.03")
    m0, m3 = sol_get(msol, gp), sol_get(msol, gp, "rho_0.03")
    r["purity_single"] = rnd(d0.get("purity_single"))
    r["B2"] = gate(d0.get("purity_single"), lo=0.85)
    q0 = ratio(d0.get("e_b"), m0.get("e_b"))
    q3 = ratio(d3.get("e_b"), m3.get("e_b"))
    r["B3_ratio_rho_0"], r["B3_ratio_rho_0.03"] = rnd(q0), rnd(q3)
    g0 = gate(None if q0 is None else abs(q0 - 1.0), hi=0.10)
    g3 = gate(None if q3 is None else abs(q3 - 1.0), hi=0.10)
    r["B3"] = g0 if g0 == g3 else "%s at rho_b 0, %s at rho_b 0.03" % (g0, g3)
    c = ratio(d3.get("e_b"), d0.get("e_b"))
    r["B4_rel_change"] = rnd(None if c is None else c - 1.0)
    r["B4"] = gate(None if c is None else abs(c - 1.0), hi=0.03, hi_strict=True)
    eps = d0.get("event_eff_b")
    eb, ebe = d0.get("e_b"), d0.get("e_b_err")
    r["eps_D"] = rnd(eps)
    r["eps_D_err"] = rnd(2 * (1 - eb) * ebe) if (eb is not None and ebe is not None) else None
    r["e_b"] = rnd(eb)
    r["tag_eff_selected"] = TAG_EFF_SEL.get(gp)
    rho_d = ratio(TAG_EFF_SEL.get(gp), eps)
    r["rho_D"] = rnd(rho_d)
    r["D7"] = gate(rho_d, lo=0.60, hi=1.05)
    r["rho"] = None if rho_d is None else max(1.0, rho_d)
    r["literal_at_w_h"] = ("NOT GRADABLE (w_h out of grid)" if mode != "crossing"
                           else "see prodana grade (w_h inside the grid)")
    return r


def p3_at_point(slice_cals, gp):
    out = {"grid_point": gp, "per_slice": {}}
    rows, rows_ev = [], []
    for s in sorted(slice_cals):
        cnt = wkey_map((slice_cals[s] or {}).get("counts")).get(gp) if gp is not None else None
        if not cnt:
            continue
        n = sum(cnt.get(k, 0) for k in ("n00", "n10", "n01", "n11"))
        if n <= 0:
            continue
        f = (cnt.get("n10", 0) + cnt.get("n01", 0) + cnt.get("n11", 0)) / n
        fe = cnt.get("n_event_tag", 0) / n
        out["per_slice"][s] = {"N": n, "f_primary": rnd(f), "f_event_word": rnd(fe)}
        rows.append((f, n))
        rows_ev.append((fe, n))

    def chi2(rs):
        terms = []
        for f, n in rs:
            var = f * (1 - f) / n
            if var <= 0:
                return None
            terms.append((f, var))
        if len(terms) < 2:
            return None
        wsum = sum(1 / v for _, v in terms)
        mean = sum(f / v for f, v in terms) / wsum
        return mean, sum((f - mean) ** 2 / v for f, v in terms) / (len(terms) - 1)
    a, b = chi2(rows), chi2(rows_ev)
    out["n_slices"] = len(rows)
    out["mean_primary"] = rnd(a[0]) if a else None
    out["chi2_per_dof_primary"] = rnd(a[1], 4) if a else None
    out["event_word_info"] = {"mean": rnd(b[0]), "chi2_per_dof": rnd(b[1], 4)} if b else None
    out["P3"] = gate(a[1] if a else None, hi=2.0, hi_strict=True)
    return out


# ---------------------------------------------------------------- rule 3: M1 and sigma_p
def m1_split(counts):
    cd, cm = (counts or {}).get("data") or {}, (counts or {}).get("mc") or {}
    r = {"M1": (counts or {}).get("M1"), "R_mu": (counts or {}).get("R_mu")}

    def rate(c, key):
        return ratio(c.get(key), c.get("had"))
    sd = ratio(rate(cd, "mu_sel_std"), rate(cm, "mu_sel_std"))
    lo_d = None if cd.get("mu_sel_any") is None or cd.get("mu_sel_std") is None else \
        ratio(cd["mu_sel_any"] - cd["mu_sel_std"], cd.get("had"))
    lo_m = None if cm.get("mu_sel_any") is None or cm.get("mu_sel_std") is None else \
        ratio(cm["mu_sel_any"] - cm["mu_sel_std"], cm.get("had"))
    r["R_mu_standard_info"] = rnd(sd)
    r["R_mu_loose_only_info"] = rnd(ratio(lo_d, lo_m))
    cons = (counts or {}).get("M1_consequence") or {}
    r["sigma_p"] = cons.get("rel_syst_on_N_exp")
    r["eff_sel_scale"] = cons.get("eff_sel_scale", 1.0) if cons else None
    return r


# ---------------------------------------------------------------- rule 4: N_exp (plan 5f)
def r_a(reading):
    eff_sig_a = A_GEN * EFF_MU_A ** 2 * EFF_B_A
    return N_SIG_A / (N_HAD_A[reading] / EFF_HAD_A) / eff_sig_a


def nexp_period(n_z, eps, rho, eff_sel_scale=1.0):
    """S_D, N_T, N_U of one period in both readings; None if an input is missing."""
    if None in (n_z, eps, rho, eff_sel_scale) or eps <= 0 or rho <= 0:
        return None
    out = {}
    for reading in ("nominal", "low"):
        s = r_a(reading) * n_z * EFF_SEL_D * eff_sel_scale
        out[reading] = {"R_A": r_a(reading), "S_D": s, "N_T": s * eps,
                        "N_U": s * eps * (1 - eps * rho) / (eps * rho)}
    return out


def combine(periods):
    """periods: {name: {"nexp": nexp_period(...), "sigma_p": x, "held": bool}}"""
    use = {k: v for k, v in periods.items() if v.get("nexp") and not v.get("held")
           and v.get("sigma_p") is not None}
    out = {"periods_used": sorted(use), "periods_left_out": sorted(set(periods) - set(use))}
    if not use:
        out["sigma_N"] = None
        return out
    w = {k: v["nexp"]["nominal"]["N_T"] for k, v in use.items()}
    out["sigma_N"] = rnd(sum(use[k]["sigma_p"] * w[k] for k in use) / sum(w.values()))
    for reading in ("nominal", "low"):
        out["N_T_" + reading] = rnd(sum(v["nexp"][reading]["N_T"] for v in use.values()), 3)
        out["N_U_" + reading] = rnd(sum(v["nexp"][reading]["N_U"] for v in use.values()), 3)
    out["EXCLUDED_needs_mu_up_below"] = rnd(1 - out["sigma_N"])
    out["COMPATIBLE_band_in_N_exp_units"] = [rnd(1 - out["sigma_N"]), rnd(1 + out["sigma_N"])]
    return out


# ---------------------------------------------------------------- one period
def grade_period(d, period):
    yy = period[1:]
    cal = load(os.path.join(d, "btagcal_%s.json" % period))
    mc = load(os.path.join(d, "btagcal_mc_%s.json" % period))
    slices = {}
    for f in sorted(glob.glob(os.path.join(d, "btagcal_%ss[0-9][0-9].json" % period))):
        s = os.path.basename(f)[len("btagcal_"):-len(".json")]
        slices[s] = load(f)
    g = load(os.path.join(d, "grade_prod%s.json" % yy)) or {}
    r = {"period": period, "inputs_found": {"cal": cal is not None, "mc": mc is not None,
                                            "slices": len(slices), "grade": bool(g)}}
    pt = choose_point(cal)
    r["point"] = pt
    gp = pt.get("grid_point")
    r["at_point"] = grade_at_point(cal, mc, gp, pt.get("mode"))
    r["P3"] = p3_at_point(slices, gp)
    r["M1"] = m1_split(g.get("counts"))
    n_z = (g.get("P7") or {}).get("N_Z_D")
    held = bool(g.get("held")) or bool(g.get("N_exp_held"))
    r["N_Z_D"] = n_z
    r["held"] = held
    ap = r["at_point"]
    r["nexp"] = nexp_period(n_z, ap.get("eps_D"), ap.get("rho"), r["M1"].get("eff_sel_scale"))
    return r


def brief(r):
    pt, ap, p3, m1 = r["point"], r["at_point"], r["P3"], r["M1"]
    ne = r.get("nexp") or {}
    nom, low = ne.get("nominal") or {}, ne.get("low") or {}
    return ("POINTGRADE_%s: mode=%s w_h=%s grid=%s B1=%s B2=%s (%s) B3=%s (%s/%s) B4=%s (%s) D7=%s (rho_D %s) "
            "P3=%s (chi2/dof %s) M1=%s sigma_p=%s R_std=%s R_loose=%s eps=%s N_T=%s/%s N_U=%s/%s held=%s"
            % (r["period"], pt.get("mode"), pt.get("w_h"), pt.get("grid_point"), pt.get("B1"),
               ap.get("B2"), ap.get("purity_single"), ap.get("B3"), ap.get("B3_ratio_rho_0"),
               ap.get("B3_ratio_rho_0.03"), ap.get("B4"), ap.get("B4_rel_change"), ap.get("D7"),
               ap.get("rho_D"), p3.get("P3"), p3.get("chi2_per_dof_primary"), m1.get("M1"), m1.get("sigma_p"),
               m1.get("R_mu_standard_info"), m1.get("R_mu_loose_only_info"), ap.get("eps_D"),
               rnd(nom.get("N_T"), 3), rnd(low.get("N_T"), 3), rnd(nom.get("N_U"), 3), rnd(low.get("N_U"), 3),
               r["held"]))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--period", action="append", default=[],
                    help="name=dir, e.g. y94=/work/y94grade (repeatable)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    res = {"tool": VERSION, "amendment": "0.57 (rules of 0.56)", "periods": {}}
    for item in a.period:
        name, d = item.split("=", 1)
        res["periods"][name] = grade_period(d, name)
    res["combined"] = combine({k: {"nexp": v["nexp"], "sigma_p": v["M1"].get("sigma_p"), "held": v["held"]}
                               for k, v in res["periods"].items()})
    with open(a.out, "w") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
    for k in sorted(res["periods"]):
        print(brief(res["periods"][k]))
    c = res["combined"]
    print("POINTGRADE_COMBINED: used=%s sigma_N=%s N_T=%s/%s N_U=%s/%s EXCLUDED_needs_mu_up_below=%s"
          % (",".join(c.get("periods_used", [])), c.get("sigma_N"), c.get("N_T_nominal"), c.get("N_T_low"),
             c.get("N_U_nominal"), c.get("N_U_low"), c.get("EXCLUDED_needs_mu_up_below")))
    print("POINTGRADE_DONE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
