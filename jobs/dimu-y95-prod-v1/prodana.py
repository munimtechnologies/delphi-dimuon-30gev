#!/usr/bin/env python3
"""prodana 0.2.0 (DRAFT for the 1995 production amendment) -- grades one period of the DELPHI
production of plan v0.11 section 4h for the open DELPHI test of the ALEPH 30 GeV dimuon excess.

MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents. Apache-2.0.

0.2.0 changes against 0.1.0 (amendment 0.54), nothing else:
  * --period y94|y95 picks the slices, the KK2f slice, the file count and the gate windows from
    PERIODS (y94 is byte-for-byte the 0.1.0 behaviour; the y95 entry is fixed by the 1995
    amendment BEFORE its job runs);
  * a gate the plan does not define for a period is reported as INFO (value computed, no verdict);
  * output names carry the period (grade_prod94.json / grade_prod95.json, btagcal_<period>.json,
    spectra_<period>_<config>.json).

Runs in the plain python:3.12 container AFTER the inner script has written the per-slice ntuples
under PROD/<slice>/ntuple. It only calls the frozen analysis code (btagcal 0.2.0, dimusel 0.3.0,
fetched into ANA) and adds the counting checks of amendment 0.54. Order of work:

  1. btagcal per data slice, combined (period), and on the KK2f slice (sample mc);
     dimusel default config per slice and on the KK2f slice -> cut flows only
     (events, ihad4, nctr4, thrust, hadronic; no other cut-flow word is read or written).
  2. one counting pass over every ntuple for V1, V4b and M1 (no pair mass is ever formed).
  3. gates B1-B4 (4g), P1-P3 and P6-P7 (4h), V1/V4b (4d), M1 (amendment 0.54), D7 (4e).
  4. if time is left: dimusel per slice for the five hemisphere configs, combined per config
     (blinded spectra written under SPECTRA, never printed), then P4 on every data spectrum.

Blinding: nothing here forms a pair mass. From the blinded spectra it reads only whether the
bins that overlap 26-35 GeV are null; it never writes or prints any bin content. From dimusel
cut flows it keeps only the five hadronic-selection counters.
"""
import argparse
import glob
import gzip
import json
import math
import os
import subprocess
import sys
import time

VERSION = "mv2 prodana 0.2.0"
ANA = os.environ.get("PRODANA_ANA", "/work/ana")
TARGET_EVENT_EFF = 0.38
GRID = (1e-2, 3e-3, 1e-3, 3e-4, 1e-4)
CFG = {1e-2: "hemi_w1e-2", 3e-3: "hemi_w3e-3", 1e-3: "hemi_w1e-3", 3e-4: "hemi_w3e-4", 1e-4: "hemi_w1e-4"}
# amendment 0.53 section 4: signal tag efficiency per grid point (dimusel_exact.tag_eff_selected)
TAG_EFF_SEL = {1e-2: 0.672, 3e-3: 0.613, 1e-3: 0.554, 3e-4: 0.480, 1e-4: 0.435}
WINDOW = (26.0, 35.0)
HAD_KEYS = ("events", "ihad4", "nctr4", "thrust", "hadronic")
# frozen dimusel 0.3.0 defaults, used only if the module does not expose DEFAULTS
FALLBACK_DEFAULTS = dict(min_nctr4=5, need_ihad4=True, thrust_cos_max=0.866, p_min=2.5, cos_max=0.95,
                         d0_max=0.2, z0_max=1.0)

# Per-period production settings. A window of None means the plan defines no gate for that
# period: the value is computed and reported as INFO.
#   y94: plan v0.11 4h + amendment 0.54 (unchanged from prodana 0.1.0).
#   y95: plan v0.11 4h ("1995 = DATA_DIRS=Y13716 (246 files) in 5 slices of 50"; P2 "between
#        0.45M and 0.65M", all energies); P3 and P7 are defined only for 1994 in the plan -> INFO;
#        P6 for 1995 is a NEW gate set by the 1995 amendment before the run (same window as 1994,
#        on the KK2f v95d 91.25 GeV sample, the only 1995 KK2f q-qbar sample in the open data).
PERIODS = {
    "y94": dict(slices=["y94s%02d" % i for i in range(1, 9)], mc="y94mc01", n_files=429,
                p2=(1.02e6, 1.38e6), p3=True, p6=(0.78, 0.92), p7=(1.232e6, 1.568e6), amendment="0.54"),
    "y95": dict(slices=["y95s%02d" % i for i in range(1, 6)], mc="y95mc01", n_files=246,
                p2=(0.45e6, 0.65e6), p3=False, p6=(0.78, 0.92), p7=None, amendment="0.56 (draft)"),
}

PERIOD = None
DATA_SLICES = MC_SLICE = None
N_FILES_EXPECTED = 0
P2_WINDOW = P6_WINDOW = P7_WINDOW = None
P3_GRADED = True
AMENDMENT = None


def configure(period):
    """Set the module-level period settings (y94 at import, as in 0.1.0)."""
    global PERIOD, DATA_SLICES, MC_SLICE, N_FILES_EXPECTED, P2_WINDOW, P6_WINDOW, P7_WINDOW
    global P3_GRADED, AMENDMENT
    p = PERIODS[period]
    PERIOD = period
    DATA_SLICES = list(p["slices"])
    MC_SLICE = p["mc"]
    N_FILES_EXPECTED = p["n_files"]
    P2_WINDOW, P6_WINDOW, P7_WINDOW = p["p2"], p["p6"], p["p7"]
    P3_GRADED = p["p3"]
    AMENDMENT = p["amendment"]


configure("y94")


# ---------------------------------------------------------------- small helpers
def wkey_map(d):
    """{"0.01": x, ...} -> {0.01: x, ...}; non-numeric keys are dropped."""
    out = {}
    for k, v in (d or {}).items():
        try:
            out[float(k)] = v
        except (TypeError, ValueError):
            pass
    return out


def interp_crossings(points, target=TARGET_EVENT_EFF):
    """Working points w where the event efficiency crosses target, log-linear in w (plan 4g).
    points: iterable of (w, eff); None effs are skipped. Scans from small to large w."""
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


def interp_at(points, w):
    """Value at w, linear in log(w) between the two neighbouring grid points; None outside."""
    if w is None or w <= 0:
        return None
    pts = sorted((x, y) for x, y in points if y is not None and x > 0)
    for (w1, y1), (w2, y2) in zip(pts, pts[1:]):
        if w1 <= w <= w2:
            if w2 == w1:
                return y1
            t = (math.log(w) - math.log(w1)) / (math.log(w2) - math.log(w1))
            return y1 + t * (y2 - y1)
    return None


def nearest_grid(wh, grid=GRID):
    """Grid point closest in log(w) to wh (plan 4h); a tie goes to the smaller w."""
    return min(grid, key=lambda g: (abs(math.log(g) - math.log(wh)), g))


def gate(value, lo=None, hi=None, hi_strict=False, lo_strict=False):
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "NOT GRADABLE"
    ok = True
    if lo is not None:
        ok = ok and (value > lo if lo_strict else value >= lo)
    if hi is not None:
        ok = ok and (value < hi if hi_strict else value <= hi)
    return "PASS" if ok else "FAIL"


def window_gate(value, window):
    """Gate on a closed window; INFO when the plan defines no window for this period."""
    if window is None:
        return "INFO"
    return gate(value, lo=window[0], hi=window[1])


def both(primary, other, plabel, olabel):
    """Two readings of a gate whose reading the plan leaves open: one verdict if they agree."""
    if primary == other:
        return primary
    return "%s at %s, %s at %s" % (primary, plabel, other, olabel)


def ratio(a, b):
    if a is None or b in (None, 0):
        return None
    return a / b


def rnd(x, n=6):
    return None if x is None else round(x, n)


# ---------------------------------------------------------------- 4g gates (B1-B4) and D7
def rho(sol, w, key="rho_0"):
    s = sol.get(w) or {}
    return s.get(key) or {}


def grade_btag(cal_data, cal_mc):
    sol = wkey_map((cal_data or {}).get("solution"))
    msol = wkey_map((cal_mc or {}).get("solution"))
    ws = sorted(sol)
    eff = [(w, rho(sol, w).get("event_eff_b")) for w in ws]
    pur = [(w, rho(sol, w).get("purity_single")) for w in ws]
    eb0 = [(w, rho(sol, w).get("e_b")) for w in ws]
    eb3 = [(w, rho(sol, w, "rho_0.03").get("e_b")) for w in ws]
    ebm = [(w, rho(msol, w).get("e_b")) for w in sorted(msol)]
    xs = interp_crossings(eff)
    r = {"event_eff_b_by_wp": {repr(w): rnd(e) for w, e in eff},
         "e_b_by_wp": {repr(w): rnd(e) for w, e in eb0},
         "e_b_err_by_wp": {repr(w): rnd(rho(sol, w).get("e_b_err")) for w in ws},
         "purity_single_by_wp": {repr(w): rnd(p) for w, p in pur},
         "e_b_mc_by_wp": {repr(w): rnd(e) for w, e in ebm},
         "w_h_crossings": [rnd(x, 8) for x in xs],
         "btagcal_reported_wp": (cal_data or {}).get("wp_hemisphere_for_event_eff_%.2f" % TARGET_EVENT_EFF)}
    if not sol:
        for g in ("B1", "B2", "B3", "B4", "D7"):
            r[g] = "NOT GRADABLE"
        r["w_h"] = r["grid_point"] = None
        r["note"] = "no data calibration"
        return r
    if not xs:
        r.update(w_h=None, grid_point=None, B1="FAIL", B2="NOT GRADABLE", B3="NOT GRADABLE",
                 B4="NOT GRADABLE", D7="NOT GRADABLE",
                 note="no grid interval reaches a 38 % event-level b efficiency")
        return r
    wh = xs[0]
    gp = nearest_grid(wh)
    r["w_h"] = rnd(wh, 8)
    r["grid_point"] = gp
    r["B1"] = "PASS" if all(1e-4 <= x <= 1e-2 for x in xs) else "FAIL"
    if len(xs) > 1:
        r["B1_note"] = "more than one crossing; w_h is the smallest, B1 needs all inside 1e-4..1e-2"
    # B2: the plan says "at w_h"; the grid-point value is reported too
    p_wh = interp_at(pur, wh)
    p_gp = rho(sol, gp).get("purity_single")
    r["B2_purity_at_w_h"] = rnd(p_wh)
    r["B2_purity_at_grid_point"] = rnd(p_gp)
    r["B2"] = gate(p_wh, lo=0.85)
    r["B2_at_grid_point"] = gate(p_gp, lo=0.85)
    # B3: reading not fixed by the plan -> both (grid point, w_h)
    q_gp = ratio(rho(sol, gp).get("e_b"), rho(msol, gp).get("e_b"))
    q_wh = ratio(interp_at(eb0, wh), interp_at(ebm, wh))
    r["B3_ratio_data_over_mc_grid_point"] = rnd(q_gp)
    r["B3_ratio_data_over_mc_w_h"] = rnd(q_wh)
    g3a = gate(None if q_gp is None else abs(q_gp - 1.0), hi=0.10)
    g3b = gate(None if q_wh is None else abs(q_wh - 1.0), hi=0.10)
    r["B3"] = both(g3a, g3b, "the grid point", "w_h")
    # B4: rho_b 0 -> 0.03, relative change of e_b below 3 % -> both readings
    c_gp = ratio(rho(sol, gp, "rho_0.03").get("e_b"), rho(sol, gp).get("e_b"))
    c_wh = ratio(interp_at(eb3, wh), interp_at(eb0, wh))
    r["B4_rel_change_grid_point"] = rnd(None if c_gp is None else c_gp - 1.0)
    r["B4_rel_change_w_h"] = rnd(None if c_wh is None else c_wh - 1.0)
    g4a = gate(None if c_gp is None else abs(c_gp - 1.0), hi=0.03, hi_strict=True)
    g4b = gate(None if c_wh is None else abs(c_wh - 1.0), hi=0.03, hi_strict=True)
    r["B4"] = both(g4a, g4b, "the grid point", "w_h")
    # D7 (4e): rho_D = signal tag_eff_selected / data eps at the 4h grid point
    eps = rho(sol, gp).get("event_eff_b")
    rho_d = ratio(TAG_EFF_SEL.get(gp), eps)
    r["eps_D_grid_point"] = rnd(eps)
    r["eps_D_err_note"] = "event-level error follows from e_b_err: 2(1-e_b) e_b_err"
    eb_gp = rho(sol, gp).get("e_b")
    eb_err = rho(sol, gp).get("e_b_err")
    r["eps_D_err"] = rnd(2 * (1 - eb_gp) * eb_err) if (eb_gp is not None and eb_err is not None) else None
    r["tag_eff_selected_grid_point"] = TAG_EFF_SEL.get(gp)
    r["rho_D"] = rnd(rho_d)
    r["D7"] = gate(rho_d, lo=0.60, hi=1.05)
    return r


# ---------------------------------------------------------------- 4h gates
def parse_runs(path):
    """runs.txt of run_ntuple 0.3.0 -> list of (tag, name, ok)."""
    rows = []
    try:
        fh = open(path)
    except OSError:
        return rows
    with fh:
        for line in fh:
            f = line.split()
            if len(f) < 3 or f[0] not in ("data", "mc"):
                continue
            kv = dict(x.split("=", 1) for x in f[2:] if "=" in x)
            ev = kv.get("events", "")
            ok = ("xrdcp_failed" not in f[2:] and kv.get("rc") == "0" and ev.isdigit() and int(ev) > 0)
            rows.append((f[0], f[1], ok))
    return rows


def grade_p1(prod, slices=None, n_expected=None):
    slices = DATA_SLICES if slices is None else slices
    n_expected = N_FILES_EXPECTED if n_expected is None else n_expected
    listed = set()
    for s in slices:
        p = os.path.join(prod, s, "ntuple", "data_all_%s.txt" % s)
        if os.path.exists(p):
            listed |= {os.path.basename(x.strip()) for x in open(p) if x.strip().endswith(".al")}
    ok = set()
    seen = set()
    per = {}
    for s in slices:
        rows = [r for r in parse_runs(os.path.join(prod, s, "ntuple", "runs.txt")) if r[0] == "data"]
        per[s] = {"files_run": len(rows), "files_ok": sum(1 for r in rows if r[2])}
        for _, name, good in rows:
            seen.add(name)
            if good:
                ok.add(name)
    n_list = len(listed) if listed else n_expected
    frac = len(ok & listed) / n_list if listed else len(ok) / n_list
    return {"files_listed": len(listed), "files_expected": n_expected, "files_seen": len(seen),
            "files_ok": len(ok),
            "files_ok_of_listed": len(ok & listed) if listed else None,
            "listed_but_not_run": len(listed - seen) if listed else None,
            "fraction_ok": rnd(frac), "per_slice": per,
            "P1": gate(frac, lo=0.97) if n_list else "NOT GRADABLE"}


def p3_stability(slice_cals, gp):
    """Fraction of hadronic events with at least one tagged hemisphere at the grid point, per slice;
    chi2/dof around the weighted mean (binomial errors). Also the event-word tag (information)."""
    out = {"grid_point": gp, "per_slice": {}}
    if gp is None:
        out["P3"] = "NOT GRADABLE"
        return out
    rows, rows_ev = [], []
    for s, cal in slice_cals.items():
        cnt = wkey_map((cal or {}).get("counts")).get(gp)
        if not cnt:
            continue
        n = sum(cnt.get(k, 0) for k in ("n00", "n10", "n01", "n11"))
        if n <= 0:
            continue
        f = (n - cnt.get("n00", 0)) / n
        fe = cnt.get("n_event_tag", 0) / n
        out["per_slice"][s] = {"N": n, "f_hemi_tag": rnd(f), "f_event_word_tag": rnd(fe)}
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
        c2 = sum((f - mean) ** 2 / v for f, v in terms)
        return mean, c2 / (len(terms) - 1)
    a = chi2(rows)
    b = chi2(rows_ev)
    out["n_slices"] = len(rows)
    out["mean_f_hemi_tag"], out["chi2_per_dof"] = (rnd(a[0]), rnd(a[1], 4)) if a else (None, None)
    out["event_word_info"] = {"mean": rnd(b[0]), "chi2_per_dof": rnd(b[1], 4)} if b else None
    out["P3"] = gate(a[1] if a else None, hi=2.0, hi_strict=True)
    return out


def blinded_bins_ok(spec):
    """P4 on one dimusel output: every bin of a blinded data category that overlaps 26-35 GeV
    must be null, and the file must say it is blinded. Returns (checked, non_null, problems)."""
    probs = []
    if spec.get("unblinded") not in (False, None):
        probs.append("unblinded flag set")
    w = spec.get("window_gev")
    if w is not None and [float(x) for x in w] != list(WINDOW):
        probs.append("window_gev is %r" % (w,))
    data = (spec.get("samples") or {}).get("data")
    if data is None:
        return 0, 0, probs
    cats = data.get("categories") or {}
    checked = bad = 0
    names = spec.get("blinded_categories") or []
    if not names:
        probs.append("no blinded_categories listed")
    for name in names:
        c = cats.get(name)
        if c is None:
            probs.append("category %s missing" % name)
            continue
        if c.get("blinded") is not True:
            probs.append("category %s not flagged blinded" % name)
        for key, bins in (("fine", spec.get("fine_bins")), ("coarse", spec.get("coarse_bins"))):
            if not bins or len(bins) != 3:
                probs.append("%s bins missing" % key)
                continue
            lo, _hi, bw = (float(x) for x in bins)
            for i, v in enumerate(c.get(key) or []):
                a, b = lo + i * bw, lo + (i + 1) * bw
                if b > WINDOW[0] + 1e-9 and a < WINDOW[1] - 1e-9:
                    checked += 1
                    if v is not None:
                        bad += 1
    return checked, bad, probs


# ---------------------------------------------------------------- counting pass (V1, V4b, M1)
def load_ana():
    if ANA not in sys.path:
        sys.path.insert(0, ANA)
    import dimusel as D  # noqa: E402  (frozen 0.3.0, fetched by fetch.sh)
    return D


def hadronic(e, c):
    """dimusel 0.3.0 Selector._hadronic, default config (ihad4 > 0, nctr4 >= 5, |cos thrust| <= 0.866)."""
    if c["need_ihad4"] and e["ihad4"] <= 0:
        return False
    if e["nctr4"] < c["min_nctr4"]:
        return False
    if c["thrust_cos_max"] < 1.0:
        n = math.sqrt(e["thx"] ** 2 + e["thy"] ** 2 + e["thz"] ** 2)
        if n <= 0 or abs(e["thz"]) / n > c["thrust_cos_max"]:
            return False
    return True


COUNT_KEYS = ("events", "nctr4_ge5", "nctr4_ge5_ihad4", "ihad4", "mu_any_p2_ihad4", "had",
              "had_with_P", "mu_sel_any", "mu_sel_std")


def scan_file(ev_path, D, c):
    r = dict.fromkeys(COUNT_KEYS, 0)
    events = []
    with gzip.open(ev_path, "rt", errors="replace") as fh:
        for line in fh:
            e = D.parse_e(line)
            if e is not None:
                events.append(e)
    parts = {}
    pa = ev_path.replace(".ev.txt.gz", ".pa.txt.gz")
    if os.path.exists(pa):
        with gzip.open(pa, "rt", errors="replace") as fh:
            for line in fh:
                p = D.parse_p(line)
                if p is not None:
                    parts.setdefault((p["run"], p["evt"]), []).append(p)
    for e in events:
        r["events"] += 1
        ts = parts.get((e["run"], e["evt"])) or []
        if e["nctr4"] >= 5:
            r["nctr4_ge5"] += 1
            if e["ihad4"] > 0:
                r["nctr4_ge5_ihad4"] += 1
        if e["ihad4"] > 0:
            r["ihad4"] += 1
            r["mu_any_p2_ihad4"] += sum(1 for t in ts if t["q"] != 0 and t["p"] > 2.0 and t["kmu1"] > 0)
        if hadronic(e, c):
            r["had"] += 1
            if ts:
                r["had_with_P"] += 1
            sel = [t for t in ts if D.lepton_ok(t, c)]
            r["mu_sel_any"] += sum(1 for t in sel if D.is_muon(t, "any"))
            r["mu_sel_std"] += sum(1 for t in sel if D.is_muon(t, "standard"))
    return r


def scan_dirs(dirs, D, c, want_data):
    tot = dict.fromkeys(COUNT_KEYS, 0)
    nf = 0
    for d in dirs:
        for f in sorted(glob.glob(os.path.join(d, "**", "*.ev.txt.gz"), recursive=True)):
            if D.is_data_tag(f) != want_data:
                continue
            r = scan_file(f, D, c)
            for k in COUNT_KEYS:
                tot[k] += r[k]
            nf += 1
    tot["n_files"] = nf
    return tot


def grade_counts(cd, cm):
    """V1 (4d), V4b (4d, second quantity), M1 (amendment 0.54) from the two count dicts."""
    out = {"data": cd, "mc": cm}
    v1 = ratio(cd.get("nctr4_ge5_ihad4"), cd.get("nctr4_ge5"))
    out["V1_fraction_ihad4_given_nctr4_ge5"] = rnd(v1)
    out["V1_mc_info"] = rnd(ratio(cm.get("nctr4_ge5_ihad4"), cm.get("nctr4_ge5")))
    out["V1"] = gate(v1, lo=0.5, lo_strict=True)
    rd = ratio(cd.get("mu_any_p2_ihad4"), cd.get("ihad4"))
    rm = ratio(cm.get("mu_any_p2_ihad4"), cm.get("ihad4"))
    v4 = ratio(rd, rm)
    out["V4b_rate_data"], out["V4b_rate_mc"], out["V4b_ratio"] = rnd(rd), rnd(rm), rnd(v4)
    out["V4b"] = gate(v4, lo=1 / 1.3, hi=1.3)
    sd = ratio(cd.get("mu_sel_any"), cd.get("had"))
    sm = ratio(cm.get("mu_sel_any"), cm.get("had"))
    rmu = ratio(sd, sm)
    out["M1_rate_data"], out["M1_rate_mc"], out["R_mu"] = rnd(sd), rnd(sm), rnd(rmu)
    if rmu is not None and cd.get("mu_sel_any") and cm.get("mu_sel_any"):
        out["R_mu_stat_err"] = rnd(rmu * math.sqrt(1 / cd["mu_sel_any"] + 1 / cm["mu_sel_any"]))
    out["f_standard_data"] = rnd(ratio(cd.get("mu_sel_std"), cd.get("mu_sel_any")))
    out["f_standard_mc"] = rnd(ratio(cm.get("mu_sel_std"), cm.get("mu_sel_any")))
    if rmu is None:
        out["M1"] = "NOT GRADABLE"
        out["M1_consequence"] = None
    elif 0.90 <= rmu <= 1.10:
        out["M1"] = "PASS"
        out["M1_consequence"] = {"eff_sel_scale": 1.0, "rel_syst_on_N_exp": rnd(2 * abs(1 - rmu))}
    elif rmu < 0.90:
        out["M1"] = "FAIL (low)"
        out["M1_consequence"] = {"eff_sel_scale": rnd(rmu ** 2), "rel_syst_on_N_exp": rnd(1 - rmu ** 2)}
    else:
        out["M1"] = "FAIL (high)"
        out["M1_consequence"] = {"eff_sel_scale": 1.0, "rel_syst_on_N_exp": rnd(2 * (rmu - 1))}
    return out


def grade_yield(n_had_dimu, n_had_btag, mc_cf, from_dimusel):
    """P2, P6, P7 with this period's windows (INFO where the plan sets none)."""
    n_had = n_had_dimu if n_had_dimu is not None else n_had_btag
    p2 = {"N_had_dimusel": n_had_dimu, "N_had_btagcal": n_had_btag, "N_had_used": n_had,
          "window": list(P2_WINDOW) if P2_WINDOW else None, "P2": window_gate(n_had, P2_WINDOW)}
    eff_had = ratio((mc_cf or {}).get("hadronic"), (mc_cf or {}).get("events"))
    p6 = {"eff_had_D": rnd(eff_had), "from": "dimusel" if from_dimusel else "btagcal",
          "mc_cutflow": {k: (mc_cf or {}).get(k) for k in HAD_KEYS} if mc_cf else None,
          "window": list(P6_WINDOW) if P6_WINDOW else None, "P6": window_gate(eff_had, P6_WINDOW)}
    nz = ratio(n_had, eff_had)
    p7 = {"N_Z_D": rnd(nz, 1), "window": list(P7_WINDOW) if P7_WINDOW else None,
          "P7": window_gate(nz, P7_WINDOW)}
    return p2, p6, p7


def nexp_held(p6, p7):
    """Plan 5f/4h: N_exp is not computed while P6 or P7 fails; an INFO gate does not hold it."""
    return any(g not in ("PASS", "INFO") for g in (p6["P6"], p7["P7"]))


# ---------------------------------------------------------------- running the frozen tools
def run(cmd, log):
    t0 = time.time()
    with open(log, "w") as fh:
        rc = subprocess.call(cmd, cwd=ANA, stdout=fh, stderr=subprocess.STDOUT)
    return rc, round(time.time() - t0, 1)


def load(p):
    try:
        with open(p) as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def had_cutflow(spec, kind):
    cf = (((spec or {}).get("samples") or {}).get(kind) or {}).get("cutflow") or {}
    return {k: cf.get(k) for k in HAD_KEYS} if cf else None


def check_config(path, w):
    c = load(path)
    return bool(c) and c.get("btag_mode") == "hemi" and abs(float(c.get("btag_wp", -1)) - w) < 1e-12 * max(w, 1)


def grade_name(period=None):
    return "grade_prod%s.json" % (period or PERIOD)[1:]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--period", default="y94", choices=sorted(PERIODS))
    ap.add_argument("--prod", default="/out/prod")
    ap.add_argument("--out", default="/out/grade")
    ap.add_argument("--spectra", default="/out/spectra")
    ap.add_argument("--t0-file", default="/out/t0.txt")
    ap.add_argument("--budget-min", type=float, default=700.0)
    a = ap.parse_args(argv)
    configure(a.period)
    os.makedirs(a.out, exist_ok=True)
    os.makedirs(a.spectra, exist_ok=True)
    try:
        t0 = float(open(a.t0_file).read().split()[0])
    except (OSError, ValueError, IndexError):
        t0 = time.time()
    deadline = t0 + a.budget_min * 60
    py = sys.executable
    res = {"tool": VERSION, "period": PERIOD, "amendment": AMENDMENT, "steps": {}}
    D = load_ana()
    res["analysis_versions"] = {"dimusel": getattr(D, "VERSION", None)}

    # 1. btagcal per slice, combined, KK2f; dimusel default cut flows
    slice_cals, cal_files = {}, []
    hadflows = {}
    for s in DATA_SLICES:
        nt = os.path.join(a.prod, s, "ntuple")
        if not glob.glob(os.path.join(nt, "*.ev.txt.gz")):
            res["steps"][s] = "no ntuples"
            continue
        f = os.path.join(a.out, "btagcal_%s.json" % s)
        rc, dt = run([py, "btagcal.py", "--dir", nt, "--period", PERIOD, "--out", f],
                     os.path.join(a.out, "btagcal_%s.log" % s))
        res["steps"][s] = {"btagcal_rc": rc, "btagcal_s": dt}
        if rc == 0 and load(f):
            slice_cals[s] = load(f)
            cal_files.append(f)
        sp = os.path.join(a.spectra, "spectra_%s.json" % s)
        rc2, dt2 = run([py, "dimusel.py", "--dir", nt, "--period", PERIOD, "--out", sp],
                       os.path.join(a.spectra, "spectra_%s.log" % s))
        res["steps"][s].update(dimusel_rc=rc2, dimusel_s=dt2)
        hadflows[s] = had_cutflow(load(sp), "data") if rc2 == 0 else None
    comb = os.path.join(a.out, "btagcal_%s.json" % PERIOD)
    cal_data = None
    if cal_files:
        rc, dt = run([py, "btagcal.py", "--combine"] + cal_files + ["--out", comb],
                     os.path.join(a.out, "btagcal_%s.log" % PERIOD))
        res["steps"]["combine"] = {"rc": rc, "s": dt, "n": len(cal_files)}
        cal_data = load(comb) if rc == 0 else None
    mcnt = os.path.join(a.prod, MC_SLICE, "ntuple")
    cal_mc, mc_flow = None, None
    if glob.glob(os.path.join(mcnt, "*.ev.txt.gz")):
        f = os.path.join(a.out, "btagcal_mc_%s.json" % PERIOD)
        rc, dt = run([py, "btagcal.py", "--dir", mcnt, "--sample", "mc", "--period", PERIOD, "--out", f],
                     os.path.join(a.out, "btagcal_mc_%s.log" % PERIOD))
        res["steps"][MC_SLICE] = {"btagcal_rc": rc, "btagcal_s": dt}
        cal_mc = load(f) if rc == 0 else None
        sp = os.path.join(a.spectra, "spectra_%s.json" % MC_SLICE)
        rc2, dt2 = run([py, "dimusel.py", "--dir", mcnt, "--period", PERIOD, "--out", sp],
                       os.path.join(a.spectra, "spectra_%s.log" % MC_SLICE))
        res["steps"][MC_SLICE].update(dimusel_rc=rc2, dimusel_s=dt2)
        mc_flow = had_cutflow(load(sp), "mc") if rc2 == 0 else None

    # 2. counting pass
    c = dict(FALLBACK_DEFAULTS)
    c.update(getattr(D, "DEFAULTS", {}) or {})
    t1 = time.time()
    cd = scan_dirs([os.path.join(a.prod, s, "ntuple") for s in DATA_SLICES], D, c, True)
    cm = scan_dirs([mcnt], D, c, False)
    res["steps"]["count_pass_s"] = round(time.time() - t1, 1)
    res["counts"] = grade_counts(cd, cm)

    # 3. gates
    res["btag"] = grade_btag(cal_data, cal_mc)
    gp = res["btag"].get("grid_point")
    res["P1"] = grade_p1(a.prod)
    res["P3"] = p3_stability(slice_cals, gp)
    if not P3_GRADED and res["P3"].get("P3") != "NOT GRADABLE":
        res["P3"]["P3_would_be"] = res["P3"]["P3"]
        res["P3"]["P3"] = "INFO"
    n_had_btag = (cal_data or {}).get("cutflow", {}).get("hadronic")
    n_had_dimu = None
    if slice_cals and all(isinstance((hadflows.get(s) or {}).get("hadronic"), int) for s in slice_cals):
        n_had_dimu = sum(hadflows[s]["hadronic"] for s in slice_cals)
    mc_cf = mc_flow or (cal_mc or {}).get("cutflow")
    res["P2"], res["P6"], res["P7"] = grade_yield(n_had_dimu, n_had_btag, mc_cf, bool(mc_flow))
    res["data_hadronic_cutflow_per_slice"] = hadflows
    v_fail = res["counts"]["V1"] != "PASS" or res["counts"]["V4b"] != "PASS"
    res["held"] = bool(v_fail)
    res["held_reason"] = ("V1 or V4b did not pass: production results are held until understood (amendment 0.54)"
                          if v_fail else None)
    res["N_exp_held"] = nexp_held(res["P6"], res["P7"])
    write(a.out, res)
    print_brief(res)

    # 4. spectra for the five hemisphere configs, then P4
    res["spectra"] = {"done": [], "skipped_for_time": [], "bad_config": []}
    cfg_dir = os.path.join(ANA, "configs")
    for w in GRID:
        name = CFG[w]
        cf = os.path.join(cfg_dir, name + ".json")
        if not check_config(cf, w):
            res["spectra"]["bad_config"].append(name)
            continue
        parts = []
        for s in list(slice_cals) + [MC_SLICE]:
            if time.time() > deadline:
                res["spectra"]["skipped_for_time"].append("%s/%s" % (s, name))
                continue
            nt = os.path.join(a.prod, s, "ntuple")
            if not glob.glob(os.path.join(nt, "*.ev.txt.gz")):
                continue
            out = os.path.join(a.spectra, "spectra_%s_%s.json" % (s, name))
            rc, _ = run([py, "dimusel.py", "--dir", nt, "--period", PERIOD, "--config", cf, "--out", out],
                        os.path.join(a.spectra, "spectra_%s_%s.log" % (s, name)))
            if rc == 0 and s != MC_SLICE:
                parts.append(out)
            res["spectra"]["done"].append("%s/%s rc=%d" % (s, name, rc))
        if len(parts) == len(slice_cals) and parts:
            out = os.path.join(a.spectra, "spectra_%s_%s.json" % (PERIOD, name))
            rc, _ = run([py, "dimusel.py", "--combine"] + parts + ["--out", out],
                        os.path.join(a.spectra, "spectra_%s_%s.log" % (PERIOD, name)))
            res["spectra"]["done"].append("%s/%s combine rc=%d" % (PERIOD, name, rc))
    checked = bad = nfiles = 0
    probs = []
    for f in sorted(glob.glob(os.path.join(a.spectra, "spectra_*.json"))):
        spec = load(f)
        if spec is None:
            probs.append("%s unreadable" % os.path.basename(f))
            continue
        ck, bd, pr = blinded_bins_ok(spec)
        if (spec.get("samples") or {}).get("data") is not None:
            nfiles += 1
        checked += ck
        bad += bd
        probs += ["%s: %s" % (os.path.basename(f), p) for p in pr]
    res["P4"] = {"data_spectra_checked": nfiles, "window_bins_checked": checked, "non_null_window_bins": bad,
                 "problems": probs[:40],
                 "P4": "NOT GRADABLE" if checked == 0 else ("PASS" if bad == 0 and not probs else "FAIL")}
    write(a.out, res)
    print("PRODANA_P4: %s files=%d bins=%d non_null=%d problems=%d"
          % (res["P4"]["P4"], nfiles, checked, bad, len(probs)))
    print("PRODANA_DONE")
    return 0


def write(outdir, res):
    with open(os.path.join(outdir, grade_name(res.get("period"))), "w") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)


def print_brief(res):
    b, k = res["btag"], res["counts"]
    print("PRODANA: %s period=%s" % (VERSION, res.get("period")))
    print("PRODANA_V: V1=%s (%s) V4b=%s (ratio %s) M1=%s (R_mu %s)"
          % (k["V1"], k["V1_fraction_ihad4_given_nctr4_ge5"], k["V4b"], k["V4b_ratio"], k["M1"], k["R_mu"]))
    print("PRODANA_B: w_h=%s grid=%s B1=%s B2=%s B3=%s B4=%s D7=%s rho_D=%s eps=%s"
          % (b.get("w_h"), b.get("grid_point"), b.get("B1"), b.get("B2"), b.get("B3"), b.get("B4"),
             b.get("D7"), b.get("rho_D"), b.get("eps_D_grid_point")))
    print("PRODANA_P: P1=%s (%s) P2=%s (N_had %s) P3=%s (chi2/dof %s) P6=%s (eff_had %s) P7=%s (N_Z %s)"
          % (res["P1"]["P1"], res["P1"]["fraction_ok"], res["P2"]["P2"], res["P2"]["N_had_used"],
             res["P3"]["P3"], res["P3"].get("chi2_per_dof"), res["P6"]["P6"], res["P6"]["eff_had_D"],
             res["P7"]["P7"], res["P7"]["N_Z_D"]))
    print("PRODANA_HELD: held=%s N_exp_held=%s" % (res["held"], res["N_exp_held"]))
    sys.stdout.flush()


if __name__ == "__main__":
    sys.exit(main())
