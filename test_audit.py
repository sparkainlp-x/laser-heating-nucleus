#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import numpy as np
from audit import schedule_T, energy, simulate, anchors, rot90

def test_equal_energy_pulsed_continuous():
    assert abs(energy(schedule_T("continuous")) -
               energy(schedule_T("pulsed40"))) < 1e-9
    assert abs(energy(schedule_T("pulsed8")) -
               energy(schedule_T("pulsed120"))) < 0.5  # grid rounding

def test_equal_energy_anneal_arms():
    e = energy(schedule_T("step_anneal"))
    for k in ("linear_anneal", "const_equal", "reheat"):
        assert abs(energy(schedule_T(k)) - e) < 0.05, k
    assert energy(schedule_T("const_peak")) > 1.9 * e

def test_identity_gate_exact():
    seeds = list(range(999001, 999017))
    a = simulate(seeds, schedule_T("step_anneal"), pattern="wrong", gate="identity")
    b = simulate(seeds, schedule_T("step_anneal"))
    assert np.abs(a["final"] - b["final"]).max() == 0.0

def test_set_gate_passes_rotation():
    A = anchors()
    assert sorted(map(tuple, np.round(rot90(A), 9))) == \
           sorted(map(tuple, np.round(A, 9)))
    assert not np.array_equal(rot90(A), A)

def test_membrane_bound():
    r = simulate(list(range(999101, 999117)), schedule_T("const_peak"))
    assert r["max_r"] <= 1.6 + 1e-9

def test_deterministic_same_seeds():
    seeds = list(range(999201, 999217))
    a = simulate(seeds, schedule_T("pulsed40"))
    b = simulate(seeds, schedule_T("pulsed40"))
    assert a["err"] == b["err"]

if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn(); print("PASS", name)
    print("all tests pass")
