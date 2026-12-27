#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Laser heating V2 ring-isolated per PREREG-V2.md."""
import json
import numpy as np
from audit import simulate, schedule_T, R_MEMB

def run_set(seeds):
    kw = dict(ring_displaced=True)
    sched = schedule_T("step_anneal")
    cont = simulate(seeds, schedule_T("continuous"), **kw)
    p40 = simulate(seeds, schedule_T("pulsed40"), **kw)
    p8 = simulate(seeds, schedule_T("pulsed8"), **kw)
    p120 = simulate(seeds, schedule_T("pulsed120"), **kw)
    noheat = simulate(seeds, schedule_T("none"), **kw)
    ceq = simulate(seeds, schedule_T("const_equal"), **kw)
    reh = simulate(seeds, schedule_T("reheat"), **kw)
    lin = simulate(seeds, schedule_T("linear_anneal"), **kw)
    t_ring = simulate(seeds, sched, target=list(range(1,9)), **kw)
    t_pair = simulate(seeds, sched, target=[1,2], **kw)
    pat_ok = simulate(seeds, sched, pattern="correct", **kw)
    pat_wrong = simulate(seeds, sched, pattern="wrong", **kw)
    pat_id = simulate(seeds, sched, pattern="wrong", gate="identity", **kw)
    pat_set = simulate(seeds, sched, pattern="wrong", gate="set", **kw)
    d_recal = simulate(seeds, sched, dark="recal", **kw)
    d_sham = simulate(seeds, sched, dark="sham", **kw)
    comb = simulate(seeds, schedule_T("pulsed40"), pattern="correct",
                    gate="identity", dark="recal", **kw)
    R = lambda r: r["ring_err"]
    out = {"ring_err": {"continuous": R(cont), "p40": R(p40), "p8": R(p8),
           "p120": R(p120), "no_heat": R(noheat), "const_equal": R(ceq),
           "reheat": R(reh), "linear": R(lin), "ring_target": R(t_ring),
           "pair_target_pair12": t_pair["pair12_err"],
           "all_pair12": cont["pair12_err"],
           "pattern_correct": R(pat_ok), "pattern_wrong": R(pat_wrong),
           "wrong_identity_gate": R(pat_id), "wrong_set_gate": R(pat_set),
           "dark_recal": R(d_recal), "dark_sham": R(d_sham),
           "combined": R(comb), "combined_spread": comb["spread"],
           "combined_max_r": comb["max_r"],
           "identity_maxdiff": float(np.abs(pat_id["final"]-cont["final"]).max())}}
    claims = {
      "M1": R(p40) < R(cont), "M2": R(p40) < R(noheat),
      "M3": R(cont) < R(ceq), "M4": R(reh) < R(cont),
      "M5": R(t_ring) < R(cont),
      "M6": t_pair["pair12_err"] < cont["pair12_err"],
      "M7": R(pat_ok) < R(cont), "M8": R(pat_wrong) > R(pat_ok),
      "M9": out["ring_err"]["identity_maxdiff"] == 0.0,
      "M10": R(pat_set) > R(pat_id), "M11": R(d_recal) < R(cont),
      "M12": R(d_sham) > R(cont),
      "M13": R(comb) < R(cont) and comb["spread"] > 0.50
             and comb["max_r"] <= R_MEMB + 1e-9}
    return out, claims

if __name__ == "__main__":
    sets = {"A": list(range(2026146701, 2026146829)),
            "B": list(range(2026147701, 2026147829))}
    results = {}
    for name, seeds in sets.items():
        out, claims = run_set(seeds)
        results[name] = {"metrics": out, "claims": claims,
                         "score": f"{sum(claims.values())}/{len(claims)}"}
        print(name, results[name]["score"],
              [k for k,v in claims.items() if not v] or "all pass")
    json.dump(results, open("results_v2.json","w"), indent=2)
    print(json.dumps(results, indent=2))
