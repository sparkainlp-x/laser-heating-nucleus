# PREREG V3 — Laser heating, short horizon (frozen before V3 code)
2026-12-27. V1/V2 kept. Diagnosis: 150 dark steps of capture+repair
contraction erase heating history exactly (ring_err identical across arms);
observer noise sets the floor. V3 measures at end of heating (150 steps)
and after short dark (200 steps), ring-displaced, ring_err primary.
Fresh seeds 128/set: A 2026148701..2026148828, B 2026149701..2026149828.
Equal-energy arms as before.

At 150 steps:
N1: pulsed p40 ring_err < continuous.
N2: continuous ring_err < no-heat.
N3: p40 ring_err < p120 ring_err.
N4: ring-targeted ring_err < all-targeted.
N5: pair-targeted pair12_err < all-targeted pair12_err.
N6: correct pattern ring_err < no-pattern.
N7: wrong pattern ring_err > correct pattern ring_err.
N8: identity-gated wrong = no-pattern exactly.
N9: set-gated wrong ring_err > identity-gated wrong.
At 200 steps (50 dark):
N10: dark recal ring_err < dark wait.
N11: sham recal ring_err > dark wait.
N12: combined (p40+correct pattern+dark recal) ring_err < step anneal
     dark wait, spread>0.50, max_r<=1.6+1e-9.
