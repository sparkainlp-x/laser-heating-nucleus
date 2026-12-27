#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Laser heating V5 consolidation per PREREG-V5.md (frozen before code)."""
import json
import numpy as np
from audit import schedule_T, R_MEMB
from audit_v4 import simulate4

def anneal_sched(T, steps=300):
    s = np.zeros(steps); s[:150] = T; return s

def run_set(seeds):
    out, claims = {}, {}
    kw = dict(repair=False, observer=False, steps=200)
    a_none = simulate4(seeds, schedule_T("none"), **kw)
    a_cont = simulate4(seeds, schedule_T("continuous"), **kw)
    a_p40 = simulate4(seeds, schedule_T("pulsed40"), **kw)
    a_p8 = simulate4(seeds, schedule_T("pulsed8"), **kw)
    grid = [0.001, 0.002, 0.005, 0.01, 0.02]
    sweep = {T: simulate4(seeds, anneal_sched(T), **kw)["err"] for T in grid}
    best_T = min(grid, key=lambda T: sweep[T])
    out["capture"] = {"no_heat": a_none["err"], "continuous": a_cont["err"],
                      "pulsed40": a_p40["err"], "pulsed8": a_p8["err"],
                      "sweep": {str(k): v for k, v in sweep.items()},
                      "best_T": best_T}
    claims["A1"] = a_cont["err"] < 0.60 * a_none["err"]
    claims["A2"] = a_cont["err"] < a_p40["err"]
    claims["A3"] = a_p8["err"] < a_p40["err"]
    claims["A4"] = (best_T not in (grid[0], grid[-1])
                    and sweep[best_T] < sweep[0.001]
                    and sweep[best_T] < sweep[0.02])
    sched = schedule_T("step_anneal")
    b_all = simulate4(seeds, sched, steps=150)
    b_gate = simulate4(seeds, sched, steps=150, heat_gate="stuck_ring")
    b_sham = simulate4(seeds, sched, steps=150, heat_gate="healthy_ring")
    out["health_gate"] = {"all": b_all["err"], "gated": b_gate["err"],
                          "sham_healthy": b_sham["err"],
                          "energy_all": b_all["energy"],
                          "energy_gated": b_gate["energy"]}
    claims["B1"] = b_gate["err"] < b_all["err"]
    claims["B2"] = b_gate["energy"] < 0.10 * b_all["energy"]
    claims["B3"] = b_sham["err"] > b_gate["err"]
    c_ok05 = simulate4(seeds, sched, steps=150, pattern="correct", gamma=0.05)
    c_ok20 = simulate4(seeds, sched, steps=150, pattern="correct", gamma=0.20)
    c_wr05 = simulate4(seeds, sched, steps=150, pattern="wrong", gamma=0.05)
    c_wr20 = simulate4(seeds, sched, steps=150, pattern="wrong", gamma=0.20)
    c_id = simulate4(seeds, sched, steps=150, pattern="wrong", gamma=0.20,
                     gate="identity")
    maxdiff = float(np.abs(c_id["final"] - b_all["final"]).max())
    out["gamma"] = {"correct05": c_ok05["err"], "correct20": c_ok20["err"],
                    "wrong05": c_wr05["err"], "wrong20": c_wr20["err"],
                    "identity_gate_maxdiff": maxdiff}
    claims["C1"] = c_ok20["err"] < c_ok05["err"]
    claims["C2"] = c_wr20["err"] > c_wr05["err"]
    claims["C3"] = maxdiff == 0.0
    gated_comb = simulate4(seeds, sched, steps=300, pattern="correct",
                           gamma=0.20, gate="identity", dark="recal",
                           heat_gate="stuck_ring")
    prior_comb = simulate4(seeds, schedule_T("pulsed40"), steps=300,
                           pattern="correct", gamma=0.10, gate="identity",
                           dark="recal")
    d_step = simulate4(seeds, sched, steps=300)
    out["combined"] = {"gated_err": gated_comb["err"],
                       "gated_energy": gated_comb["energy"],
                       "prior_err": prior_comb["err"],
                       "prior_energy": prior_comb["energy"],
                       "step_anneal": d_step["err"],
                       "spread": gated_comb["spread"],
                       "max_r": gated_comb["max_r"]}
    claims["D1"] = (gated_comb["err"] <= 1.01 * prior_comb["err"]
                    and gated_comb["energy"] < 0.05 * prior_comb["energy"])
    claims["D2"] = (gated_comb["err"] < d_step["err"]
                    and gated_comb["spread"] > 0.50
                    and gated_comb["max_r"] <= R_MEMB + 1e-9)
    return out, claims

if __name__ == "__main__":
    sets = {"A": list(range(2026152701, 2026152829)),
            "B": list(range(2026153701, 2026153829))}
    results = {}
    for name, seeds in sets.items():
        out, claims = run_set(seeds)
        results[name] = {"metrics": out, "claims": claims,
                         "score": f"{sum(claims.values())}/{len(claims)}"}
        print(name, results[name]["score"],
              [k for k, v in claims.items() if not v] or "all pass")
    json.dump(results, open("results_v5.json", "w"), indent=2)
    print(json.dumps(results, indent=2))
