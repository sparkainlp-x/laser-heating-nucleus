# PREREG-V4 — Laser heating make-100% (frozen before code)
2026-12-27. Classical toy only; "laser" = heating-schedule label, no
optics/physics claim. Base dynamics as V1 (adjacent pairs, capture
pinning beta 0.25 inside d<0.45 / 0.001 outside, membrane R=1.6, start
displaced +0.6, Wiener observer sigma 0.15 unless stated off).
Fresh disjoint seeds 128/set: A 2026150701..2026150828,
B 2026151701..2026151828. Old FAILs untouched, bars unmoved.

## A. No-repair capture regime (repair OFF, observer OFF, 300 steps,
heat 0-149 then dark; total err). Heat must do the capturing.
- continuous T=0.005; pulsed40 equal-energy (on10/off30, peak norm);
  no-heat; hot anneal T=0.04 steps 0-149 then dark.
A1: pulsed40 err < continuous err (rest-after-pulse in capture regime).
A2: min(pulsed40, continuous) err < 0.90 * no-heat err (heat pays here).
A3: hot anneal err > min(pulsed40, continuous) err (too hot harms).

## B. Health-gated laser (repair+observer ON, 150 steps, total err).
Same peak T=0.005 while lit; gated arms use less total energy.
- all-heat: every node lit steps 0-149.
- health-gated: ring node lit only while stuck (d>0.45); centre never
  lit (don't-cook-centre law).
- sham healthy-only: ring node lit only while healthy (d<=0.45).
- no-heat.
B1: health-gated err < all-heat err.
B2: health-gated actual energy < 0.70 * all-heat energy.
B3: sham healthy-only err > health-gated err.
B4: health-gated err <= 1.02 * no-heat err (near tax-free).

## C. Pattern gamma sweep (step heat 0-149, 150 steps, total err).
Correct/wrong pattern pull gamma in {0, 0.01, 0.05, 0.10, 0.20}.
C1: correct gamma0.05 err < gamma0 err.
C2: correct gamma0.20 err < correct gamma0.05 err.
C3: wrong gamma0.20 err > wrong gamma0.05 err (harm grows with gamma).
C4: identity-gated wrong gamma0.20 final state EXACTLY = no-pattern.

## D. Combined consolidation (300 steps).
Combined = pulsed40 + correct pattern gamma0.10 identity-gated +
dark recalibration (beta_out 0.05 from step 150).
D1: combined err < pulsed40-only err.
D2: combined err < step-anneal err and spread > 0.50 and
    max_r <= 1.6+1e-9.
