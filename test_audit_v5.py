#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import numpy as np
from audit import simulate, schedule_T
from audit_v4 import simulate4

def test_v4_replicates_v1_default():
    seeds = list(range(999301, 999317))
    a = simulate(seeds, schedule_T("step_anneal"))
    b = simulate4(seeds, schedule_T("step_anneal"), steps=300)
    assert np.abs(a["final"] - b["final"]).max() == 0.0

def test_health_gate_energy_and_centre():
    seeds = list(range(999401, 999433))
    g = simulate4(seeds, schedule_T("step_anneal"), steps=150,
                  heat_gate="stuck_ring")
    a = simulate4(seeds, schedule_T("step_anneal"), steps=150)
    assert g["energy"] < 0.10 * a["energy"]
    assert g["err"] < a["err"]

def test_identity_gate_exact_gamma20():
    seeds = list(range(999501, 999517))
    a = simulate4(seeds, schedule_T("step_anneal"), steps=150,
                  pattern="wrong", gamma=0.20, gate="identity")
    b = simulate4(seeds, schedule_T("step_anneal"), steps=150)
    assert np.abs(a["final"] - b["final"]).max() == 0.0

def test_capture_heat_pays():
    seeds = list(range(999601, 999665))
    kw = dict(repair=False, observer=False, steps=200)
    cont = simulate4(seeds, schedule_T("continuous"), **kw)
    none = simulate4(seeds, schedule_T("none"), **kw)
    assert cont["err"] < 0.60 * none["err"]

if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn(); print("PASS", name)
    print("all tests pass")
