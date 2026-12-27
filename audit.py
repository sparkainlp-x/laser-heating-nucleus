#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Laser heating of Ripple Nucleus 9 - classical toy per PREREG.md.
'Laser' = scheduled per-node heating variance + optional pattern pull.
No optics/physics/nucleus claim."""
import json, math
import numpy as np

R_MEMB = 1.6
ADJ_PAIRS = [(1, 2), (3, 4), (5, 6), (7, 8)]
GROUPS = [[1, 2], [3, 4], [5, 6], [7, 8], [0]]

def anchors():
    a = np.zeros((9, 2))
    for i in range(8):
        th = 2 * math.pi * i / 8
        a[i + 1] = [math.cos(th), math.sin(th)]
    return a

def rot90(a):
    return a @ np.array([[0.0, 1.0], [-1.0, 0.0]])  # (x,y)->(y,-x) rotation

def schedule_T(kind, steps=300):
    """Per-step scalar T (all-node arms)."""
    T = np.zeros(steps)
    if kind == "none":
        pass
    elif kind == "continuous":      # heat 0-149
        T[:150] = 0.005
    elif kind in ("pulsed40", "pulsed8", "pulsed120"):
        period, on = {"pulsed40": (40, 10), "pulsed8": (8, 2),
                      "pulsed120": (120, 30)}[kind]
        mask = np.array([t % period < on for t in range(150)])
        # peak normalized so total energy exactly equals continuous
        T[:150] = mask * (0.005 * 150 / mask.sum())
    elif kind == "step_anneal":
        T[:150] = 0.005
    elif kind == "linear_anneal":
        T[:150] = np.linspace(0.010, 0.0, 150)  # equal energy to step
    elif kind == "const_equal":
        T[:] = 0.0025
    elif kind == "reheat":
        for c in range(3):
            T[c*100:c*100+50] = 0.005
    elif kind == "const_peak":
        T[:] = 0.005
    else:
        raise ValueError(kind)
    return T

def simulate(seeds, T_sched=None, target=None, pattern=None, gate=None,
             dark=None, steps=300, obs_sigma=0.15, ring_displaced=False):
    """target: list of lit nodes (equal total budget 9*T split over them);
    None = all nodes at T. pattern: 'correct'|'wrong'; gate:
    None|'identity'|'set'. dark: None|'recal'|'sham'|'light'."""
    rngs = [np.random.default_rng(s) for s in seeds]
    n = len(seeds)
    A = anchors()
    x = np.tile(A, (n, 1, 1)).astype(float) + np.array([0.6, 0.0])
    if ring_displaced:
        x[:, 0] = A[0]  # centre home; only ring in wrong basin
    if T_sched is None:
        T_sched = schedule_T("step_anneal", steps)
    # pattern gate decision (deterministic, before dynamics)
    pat = None
    if pattern == "correct":
        pat = A
    elif pattern == "wrong":
        pat = rot90(A)
    if pat is not None and gate == "identity":
        if not np.array_equal(pat, A):
            pat = None
    elif pat is not None and gate == "set":
        set_match = sorted(map(tuple, np.round(pat, 9))) == \
                    sorted(map(tuple, np.round(A, 9)))
        if not set_match:
            pat = None
    max_r = 0.0
    for t in range(steps):
        dx = np.zeros_like(x)
        # repair coupling (V5)
        for i, j in ADJ_PAIRS:
            for node, partner in ((i, j), (j, i)):
                d_p = np.linalg.norm(x[:, partner] - A[partner], axis=1)
                health = np.exp(-d_p**2 / (2 * 0.3**2))
                dx[:, node] += 0.18 * health[:, None] * (A[node] - x[:, node])
        # capture pinning; dark recalibration raises outside beta
        d = np.linalg.norm(A[None] - x, axis=2, keepdims=True)
        beta_out = 0.001
        pin_target = A
        if t >= 150 and dark == "recal":
            beta_out = 0.05
        elif t >= 150 and dark == "sham":
            beta_out = 0.05
            pin_target = rot90(A)
            d = np.linalg.norm(pin_target[None] - x, axis=2, keepdims=True)
        beta = np.where(d < 0.45, 0.25, beta_out)
        dx += beta * (pin_target[None] - x)
        # laser pattern pull during heating steps
        if pat is not None and t < 150:
            dx += 0.05 * (pat[None] - x)
        # heating noise
        Tt = T_sched[t]
        if t >= 150 and dark == "light":
            Tt = 0.005
        if Tt > 0:
            noise = np.stack([r.normal(0, 1, (9, 2)) for r in rngs])
            if target is None:
                x = x + dx + math.sqrt(Tt) * noise
            else:
                scale = np.zeros(9)
                scale[target] = math.sqrt(9 * Tt / len(target))
                x = x + dx + scale[None, :, None] * noise
        else:
            # still draw to keep RNG streams aligned across arms
            _ = np.stack([r.normal(0, 1, (9, 2)) for r in rngs])
            x = x + dx
        # Wiener common-mode observer (V5)
        est = (x[:, 1:] - A[None, 1:]).mean(axis=1) + np.stack(
            [r.normal(0, obs_sigma, 2) for r in rngs])
        e2 = (est**2).sum(axis=1, keepdims=True)
        corr = 0.5 * (e2 / (e2 + 2 * obs_sigma**2)) * est
        x[:, 1:] -= corr[:, None, :]
        # membrane
        rad = np.linalg.norm(x, axis=2, keepdims=True)
        x = np.where(rad > R_MEMB, x * (R_MEMB / np.maximum(rad, 1e-12)), x)
        max_r = max(max_r, float(np.linalg.norm(x, axis=2).max()))
    err = np.linalg.norm(x - A[None], axis=2)
    gmeans = np.stack([x[:, g].mean(axis=1) for g in GROUPS], axis=1)
    spread = gmeans.std(axis=1).mean(axis=1)
    return {"err": float(err.mean()), "centre_err": float(err[:, 0].mean()),
            "ring_err": float(err[:, 1:].mean()),
            "node1_err": float(err[:, 1].mean()),
            "pair12_err": float(err[:, 1:3].mean()),
            "spread": float(spread.mean()), "max_r": max_r, "final": x}

def energy(T_sched, target=None):
    # total variance summed over steps and nodes
    return float(T_sched.sum() * 9)

def run_set(seeds):
    out, claims = {}, {}
    # A pulsed vs continuous
    cont = simulate(seeds, schedule_T("continuous"))
    p40 = simulate(seeds, schedule_T("pulsed40"))
    p8 = simulate(seeds, schedule_T("pulsed8"))
    p120 = simulate(seeds, schedule_T("pulsed120"))
    noheat = simulate(seeds, schedule_T("none"))
    out["pulsed"] = {"continuous": cont["err"], "p40": p40["err"],
                     "p8": p8["err"], "p120": p120["err"],
                     "no_heat": noheat["err"],
                     "energy_cont": energy(schedule_T("continuous")),
                     "energy_p40": energy(schedule_T("pulsed40"))}
    claims["L1"] = p40["err"] < cont["err"]
    claims["L2"] = p40["err"] < 0.90 * noheat["err"]
    claims["L3"] = p40["err"] < p120["err"]
    # B anneal schedules (step_anneal == continuous timing)
    step = cont
    lin = simulate(seeds, schedule_T("linear_anneal"))
    ceq = simulate(seeds, schedule_T("const_equal"))
    reh = simulate(seeds, schedule_T("reheat"))
    cpk = simulate(seeds, schedule_T("const_peak"))
    out["anneal"] = {"step": step["err"], "linear": lin["err"],
                     "const_equal": ceq["err"], "reheat": reh["err"],
                     "const_peak": cpk["err"]}
    claims["L4"] = step["err"] < ceq["err"]
    claims["L5"] = step["err"] <= lin["err"]
    claims["L6"] = step["err"] < reh["err"]
    claims["L7"] = cpk["err"] > step["err"]
    # C targeted (step timing, equal total budget)
    sched = schedule_T("step_anneal")
    t_all = step
    t_ring = simulate(seeds, sched, target=list(range(1, 9)))
    t_centre = simulate(seeds, sched, target=[0])
    t_pair = simulate(seeds, sched, target=[1, 2])
    t_one = simulate(seeds, sched, target=[1])
    out["targeted"] = {
        "all": t_all["err"], "ring": t_ring["err"],
        "centre": t_centre["err"], "pair": t_pair["err"], "one": t_one["err"],
        "pair_node1": t_pair["node1_err"], "all_node1": t_all["node1_err"],
        "one_node1": t_one["node1_err"],
        "centre_centre_err": t_centre["centre_err"],
        "all_centre_err": t_all["centre_err"],
        "ring_ring_err": t_ring["ring_err"]}
    claims["L8"] = t_ring["err"] < t_centre["err"]
    claims["L9"] = t_pair["node1_err"] < t_all["node1_err"]
    claims["L10"] = t_centre["centre_err"] > t_all["centre_err"]
    # D pattern
    pat_ok = simulate(seeds, sched, pattern="correct")
    pat_wrong = simulate(seeds, sched, pattern="wrong")
    pat_id = simulate(seeds, sched, pattern="wrong", gate="identity")
    pat_set = simulate(seeds, sched, pattern="wrong", gate="set")
    pat_id_ok = simulate(seeds, sched, pattern="correct", gate="identity")
    maxdiff = float(np.abs(pat_id["final"] - step["final"]).max())
    out["pattern"] = {"correct": pat_ok["err"], "wrong_ungated": pat_wrong["err"],
                      "wrong_identity_gate": pat_id["err"],
                      "wrong_set_gate": pat_set["err"],
                      "correct_identity_gate": pat_id_ok["err"],
                      "no_pattern": step["err"],
                      "identity_gate_maxdiff_vs_nopattern": maxdiff,
                      "wrong_spread": pat_wrong["spread"]}
    claims["L11"] = pat_ok["err"] < step["err"]
    claims["L12"] = pat_wrong["err"] > 1.5 * pat_ok["err"]
    claims["L13"] = maxdiff == 0.0
    claims["L14"] = pat_set["err"] > pat_id["err"]
    # E dark recalibration
    d_wait = step
    d_recal = simulate(seeds, sched, dark="recal")
    d_light = simulate(seeds, sched, dark="light")
    d_sham = simulate(seeds, sched, dark="sham")
    out["dark"] = {"wait": d_wait["err"], "recal": d_recal["err"],
                   "light_stays": d_light["err"], "sham": d_sham["err"]}
    claims["L15"] = d_recal["err"] < d_wait["err"]
    claims["L16"] = d_recal["err"] < d_light["err"]
    claims["L17"] = d_sham["err"] > d_wait["err"]
    # F combined
    comb = simulate(seeds, schedule_T("pulsed40"), pattern="correct",
                    gate="identity", dark="recal")
    out["combined"] = {"err": comb["err"], "step_anneal": step["err"],
                       "spread": comb["spread"], "max_r": comb["max_r"]}
    claims["L18"] = (comb["err"] < step["err"] and comb["spread"] > 0.50
                     and comb["max_r"] <= R_MEMB + 1e-9)
    return out, claims

if __name__ == "__main__":
    sets = {"A": list(range(2026144701, 2026144829)),
            "B": list(range(2026145701, 2026145829))}
    results = {}
    for name, seeds in sets.items():
        out, claims = run_set(seeds)
        results[name] = {"metrics": out, "claims": claims,
                         "score": f"{sum(claims.values())}/{len(claims)}"}
        print(name, results[name]["score"],
              [k for k, v in claims.items() if not v] or "all pass")
    with open("results.json", "w") as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))
