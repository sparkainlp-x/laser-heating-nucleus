#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Laser heating V3 short horizon per PREREG-V3.md."""
import json
import numpy as np
from audit import simulate, schedule_T, R_MEMB

def run_set(seeds):
    kw = dict(ring_displaced=True, steps=150)
    sched = schedule_T("step_anneal")
    cont = simulate(seeds, schedule_T("continuous"), **kw)
    p40 = simulate(seeds, schedule_T("pulsed40"), **kw)
    p8 = simulate(seeds, schedule_T("pulsed8"), **kw)
    p120 = simulate(seeds, schedule_T("pulsed120"), **kw)
    noheat = simulate(seeds, schedule_T("none"), **kw)
    t_ring = simulate(seeds, sched, target=list(range(1,9)), **kw)
    t_pair = simulate(seeds, sched, target=[1,2], **kw)
    t_centre = simulate(seeds, sched, target=[0], **kw)
    pat_ok = simulate(seeds, sched, pattern="correct", **kw)
    pat_wrong = simulate(seeds, sched, pattern="wrong", **kw)
    pat_id = simulate(seeds, sched, pattern="wrong", gate="identity", **kw)
    pat_set = simulate(seeds, sched, pattern="wrong", gate="set", **kw)
    kw2 = dict(ring_displaced=True, steps=200)
    d_wait = simulate(seeds, sched, **kw2)
    d_recal = simulate(seeds, sched, dark="recal", **kw2)
    d_sham = simulate(seeds, sched, dark="sham", **kw2)
    comb = simulate(seeds, schedule_T("pulsed40"), pattern="correct",
                    gate="identity", dark="recal", **kw2)
    R = lambda r: r["ring_err"]
    out = {"ring_err_150": {"continuous": R(cont), "p40": R(p40), "p8": R(p8),
           "p120": R(p120), "no_heat": R(noheat), "ring_target": R(t_ring),
           "centre_target": R(t_centre),
           "pair_target_pair12": t_pair["pair12_err"],
           "all_pair12": cont["pair12_err"],
           "pattern_correct": R(pat_ok), "pattern_wrong": R(pat_wrong),
           "wrong_identity_gate": R(pat_id), "wrong_set_gate": R(pat_set),
           "identity_maxdiff": float(np.abs(pat_id["final"]-cont["final"]).max())},
           "ring_err_200": {"dark_wait": R(d_wait), "dark_recal": R(d_recal),
           "dark_sham": R(d_sham), "combined": R(comb),
           "combined_spread": comb["spread"], "combined_max_r": comb["max_r"]}}
    claims = {"N1": R(p40) < R(cont), "N2": R(cont) < R(noheat),
      "N3": R(p40) < R(p120), "N4": R(t_ring) < R(cont),
      "N5": t_pair["pair12_err"] < cont["pair12_err"],
      "N6": R(pat_ok) < R(cont), "N7": R(pat_wrong) > R(pat_ok),
      "N8": out["ring_err_150"]["identity_maxdiff"] == 0.0,
      "N9": R(pat_set) > R(pat_id), "N10": R(d_recal) < R(d_wait),
      "N11": R(d_sham) > R(d_wait),
      "N12": R(comb) < R(d_wait) and comb["spread"] > 0.50
             and comb["max_r"] <= R_MEMB + 1e-9}
    return out, claims

if __name__ == "__main__":
    sets = {"A": list(range(2026148701, 2026148829)),
            "B": list(range(2026149701, 2026149829))}
    results = {}
    for name, seeds in sets.items():
        out, claims = run_set(seeds)
        results[name] = {"metrics": out, "claims": claims,
                         "score": f"{sum(claims.values())}/{len(claims)}"}
        print(name, results[name]["score"],
              [k for k,v in claims.items() if not v] or "all pass")
    json.dump(results, open("results_v3.json","w"), indent=2)
    print(json.dumps(results, indent=2))
