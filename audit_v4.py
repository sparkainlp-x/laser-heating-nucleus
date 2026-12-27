#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Laser heating V4 make-100% per PREREG-V4.md (frozen before code).
Classical toy; 'laser' = heating-schedule label, no physics claim.
Generalized simulator; default arm replicates audit.simulate exactly."""
import json, math
import numpy as np
from audit import anchors, rot90, schedule_T, R_MEMB, ADJ_PAIRS, GROUPS

def simulate4(seeds, T_sched=None, steps=300, repair=True, observer=True,
              obs_sigma=0.15, pattern=None, gamma=0.05, gate=None,
              dark=None, heat_gate=None):
    """heat_gate: None|'stuck_ring'|'healthy_ring' (peak = T_sched[t])."""
    rngs = [np.random.default_rng(s) for s in seeds]
    n = len(seeds)
    A = anchors()
    x = np.tile(A, (n, 1, 1)).astype(float) + np.array([0.6, 0.0])
    if T_sched is None:
        T_sched = schedule_T("step_anneal", steps)
    pat = None
    if pattern == "correct":
        pat = A
    elif pattern == "wrong":
        pat = rot90(A)
    if pat is not None and gate == "identity" and not np.array_equal(pat, A):
        pat = None
    max_r, energy_used = 0.0, 0.0
    for t in range(steps):
        dx = np.zeros_like(x)
        if repair:
            for i, j in ADJ_PAIRS:
                for node, partner in ((i, j), (j, i)):
                    d_p = np.linalg.norm(x[:, partner] - A[partner], axis=1)
                    health = np.exp(-d_p**2 / (2 * 0.3**2))
                    dx[:, node] += 0.18 * health[:, None] * (A[node] - x[:, node])
        d = np.linalg.norm(A[None] - x, axis=2, keepdims=True)
        beta_out, pin_target = 0.001, A
        if t >= 150 and dark == "recal":
            beta_out = 0.05
        elif t >= 150 and dark == "sham":
            beta_out, pin_target = 0.05, rot90(A)
            d = np.linalg.norm(pin_target[None] - x, axis=2, keepdims=True)
        beta = np.where(d < 0.45, 0.25, beta_out)
        dx += beta * (pin_target[None] - x)
        if pat is not None and t < 150:
            dx += gamma * (pat[None] - x)
        Tt = T_sched[t] if t < len(T_sched) else 0.0
        noise = np.stack([r.normal(0, 1, (9, 2)) for r in rngs])
        if Tt > 0:
            if heat_gate is None:
                scale = np.full((n, 9), math.sqrt(Tt))
            else:
                dd = np.linalg.norm(x - A[None], axis=2)
                lit = (dd > 0.45) if heat_gate == "stuck_ring" else (dd <= 0.45)
                lit[:, 0] = False  # never cook the centre
                scale = np.where(lit, math.sqrt(Tt), 0.0)
            energy_used += float((scale**2).sum() / n)
            x = x + dx + scale[:, :, None] * noise
        else:
            x = x + dx
        if observer:
            est = (x[:, 1:] - A[None, 1:]).mean(axis=1) + np.stack(
                [r.normal(0, obs_sigma, 2) for r in rngs])
            e2 = (est**2).sum(axis=1, keepdims=True)
            corr = 0.5 * (e2 / (e2 + 2 * obs_sigma**2)) * est
            x[:, 1:] -= corr[:, None, :]
        rad = np.linalg.norm(x, axis=2, keepdims=True)
        x = np.where(rad > R_MEMB, x * (R_MEMB / np.maximum(rad, 1e-12)), x)
        max_r = max(max_r, float(np.linalg.norm(x, axis=2).max()))
    err = np.linalg.norm(x - A[None], axis=2)
    gmeans = np.stack([x[:, g].mean(axis=1) for g in GROUPS], axis=1)
    spread = gmeans.std(axis=1).mean(axis=1)
    return {"err": float(err.mean()), "centre_err": float(err[:, 0].mean()),
            "ring_err": float(err[:, 1:].mean()),
            "spread": float(spread.mean()), "max_r": max_r,
            "energy": energy_used, "final": x}

def hot_sched(T=0.04, steps=300):
    s = np.zeros(steps); s[:150] = T; return s

def run_set(seeds):
    out, claims = {}, {}
    # A no-repair capture
    kw = dict(repair=False, observer=False, steps=300)
    a_cont = simulate4(seeds, schedule_T("continuous"), **kw)
    a_p40 = simulate4(seeds, schedule_T("pulsed40"), **kw)
    a_none = simulate4(seeds, schedule_T("none"), **kw)
    a_hot = simulate4(seeds, hot_sched(), **kw)
    out["capture"] = {"continuous": a_cont["err"], "pulsed40": a_p40["err"],
                      "no_heat": a_none["err"], "hot": a_hot["err"]}
    best_a = min(a_cont["err"], a_p40["err"])
    claims["A1"] = a_p40["err"] < a_cont["err"]
    claims["A2"] = best_a < 0.90 * a_none["err"]
    claims["A3"] = a_hot["err"] > best_a
    # B health-gated
    sched = schedule_T("step_anneal")
    b_all = simulate4(seeds, sched, steps=150)
    b_gate = simulate4(seeds, sched, steps=150, heat_gate="stuck_ring")
    b_sham = simulate4(seeds, sched, steps=150, heat_gate="healthy_ring")
    b_none = simulate4(seeds, schedule_T("none"), steps=150)
    out["health_gate"] = {"all": b_all["err"], "gated": b_gate["err"],
                          "sham_healthy": b_sham["err"], "no_heat": b_none["err"],
                          "energy_all": b_all["energy"],
                          "energy_gated": b_gate["energy"],
                          "energy_sham": b_sham["energy"]}
    claims["B1"] = b_gate["err"] < b_all["err"]
    claims["B2"] = b_gate["energy"] < 0.70 * b_all["energy"]
    claims["B3"] = b_sham["err"] > b_gate["err"]
    claims["B4"] = b_gate["err"] <= 1.02 * b_none["err"]
    # C gamma sweep
    gammas = [0.0, 0.01, 0.05, 0.10, 0.20]
    c_ok, c_wrong = {}, {}
    for g in gammas:
        if g == 0.0:
            c_ok[g] = simulate4(seeds, sched, steps=150)["err"]
        else:
            c_ok[g] = simulate4(seeds, sched, steps=150, pattern="correct",
                                gamma=g)["err"]
            c_wrong[g] = simulate4(seeds, sched, steps=150, pattern="wrong",
                                   gamma=g)["err"]
    c_id = simulate4(seeds, sched, steps=150, pattern="wrong", gamma=0.20,
                     gate="identity")
    c_none = simulate4(seeds, sched, steps=150)
    maxdiff = float(np.abs(c_id["final"] - c_none["final"]).max())
    out["gamma"] = {"correct": {str(k): v for k, v in c_ok.items()},
                    "wrong": {str(k): v for k, v in c_wrong.items()},
                    "identity_gate_maxdiff": maxdiff}
    claims["C1"] = c_ok[0.05] < c_ok[0.0]
    claims["C2"] = c_ok[0.20] < c_ok[0.05]
    claims["C3"] = c_wrong[0.20] > c_wrong[0.05]
    claims["C4"] = maxdiff == 0.0
    # D combined
    comb = simulate4(seeds, schedule_T("pulsed40"), steps=300,
                     pattern="correct", gamma=0.10, gate="identity",
                     dark="recal")
    d_pulse = simulate4(seeds, schedule_T("pulsed40"), steps=300)
    d_step = simulate4(seeds, sched, steps=300)
    out["combined"] = {"err": comb["err"], "pulsed_only": d_pulse["err"],
                       "step_anneal": d_step["err"], "spread": comb["spread"],
                       "max_r": comb["max_r"]}
    claims["D1"] = comb["err"] < d_pulse["err"]
    claims["D2"] = (comb["err"] < d_step["err"] and comb["spread"] > 0.50
                    and comb["max_r"] <= R_MEMB + 1e-9)
    return out, claims

if __name__ == "__main__":
    sets = {"A": list(range(2026150701, 2026150829)),
            "B": list(range(2026151701, 2026151829))}
    results = {}
    for name, seeds in sets.items():
        out, claims = run_set(seeds)
        results[name] = {"metrics": out, "claims": claims,
                         "score": f"{sum(claims.values())}/{len(claims)}"}
        print(name, results[name]["score"],
              [k for k, v in claims.items() if not v] or "all pass")
    json.dump(results, open("results_v4.json", "w"), indent=2)
    print(json.dumps(results, indent=2))
