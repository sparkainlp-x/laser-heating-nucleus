# PREREG-V5 — Laser heating consolidation (frozen before code)
2026-12-27. Classical toy only; "laser" = heating label, no physics
claim. Consolidates V4 passed mechanisms + corrected capture horizon
(V4 A1/A2 FAILs kept: at 300 steps weak drift crosses basin ~step 287
and erases heat benefit; capture measured at 200 steps).
Fresh disjoint seeds 128/set: A 2026152701..2026152828,
B 2026153701..2026153828.

## A. No-repair capture (repair OFF, observer OFF, heat 0-149, dark
150-199, total err at 200)
A1: continuous T=0.005 err < 0.60 * no-heat err (heat pays in capture).
A2: continuous err < pulsed40 equal-energy err (peak kicks out of basin;
    rest-after-pulse does NOT win in capture regime).
A3: pulsed8 err < pulsed40 err (finer pulses, less kick-out).
A4: anneal T grid {0.001,0.002,0.005,0.01,0.02}: argmin interior
    (not an endpoint) and best err < T=0.001 err and < T=0.02 err.

## B. Health-gated laser (repair+observer ON, 150 steps)
B1: health-gated (stuck ring only, centre never lit) err < all-heat err.
B2: health-gated energy < 0.10 * all-heat energy.
B3: sham healthy-only err > health-gated err.

## C. Pattern gamma (step heat, 150 steps)
C1: correct gamma0.20 err < correct gamma0.05 err.
C2: wrong gamma0.20 err > wrong gamma0.05 err.
C3: identity-gated wrong gamma0.20 final EXACTLY = no-pattern final.

## D. Combined best (300 steps)
Gated-combined = health-gated heat + correct pattern gamma0.20
identity-gated + dark recal. Prior-combined = pulsed40 + gamma0.10 +
dark recal (V4 D arm).
D1: gated-combined err <= 1.01 * prior-combined err AND gated-combined
    energy < 0.05 * prior-combined energy (same floor, ~no heat spent).
D2: gated-combined err < step-anneal err and spread > 0.50 and
    max_r <= 1.6+1e-9.
