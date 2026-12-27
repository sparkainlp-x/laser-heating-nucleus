# PREREG — Laser heating of Ripple Nucleus 9 (frozen before code)
2026-12-27. Classical toy only. "Laser" = a scheduled heating label:
per-node noise variance T_i(t) plus an optional pattern pull. No optics,
no physics, no nucleus/electron claim. Base = V5 best config: adjacent
pairs 4x2+centre, partner-to-anchor repair coupling, Wiener common-mode
observer (sigma_obs=0.15), membrane R=1.6, capture pinning (beta 0.25
inside d<0.45, 0.001 outside), start displaced +0.6 in x (wrong basin),
300 steps unless stated. Fresh disjoint seeds, 128/set:
A 2026144701..2026144828, B 2026145701..2026145828.
Energy = sum over steps and nodes of T_i(t). Compared arms equal-energy
unless a claim says same-peak. Metric: mean anchor error (all 9) at end,
plus node/centre/ring errors and spread where stated. FAILs kept.

## A. Pulsed vs continuous (heating steps 0-149, dark cool 150-299)
Average T = 0.005 all nodes while heating.
- continuous: T=0.005 every heating step.
- pulsed p40: on 10 / off 30, peak T=0.020 (duty 0.25, equal energy).
- pulsed p8: on 2 / off 6, peak 0.020. pulsed p120: on 30 / off 90, peak 0.020.
- no-heat: T=0 throughout.
L1: pulsed p40 err < continuous err.
L2: pulsed p40 err < 0.90 * no-heat err.
L3: p40 err < p120 err (too-slow pulses worse than mid period).

## B. Anneal schedules (all nodes, steps 0-299)
- step anneal: T=0.005 steps 0-149, then 0.
- linear anneal: T from 0.010 to 0 linearly over 0-299 (equal energy to step).
- constant equal-energy: T=0.0025 all 300 steps.
- reheat cycles: 3 cycles of (T=0.005 for 50, 0 for 50) (equal energy).
- constant same-peak: T=0.005 all 300 (double energy).
L4: step anneal err < constant equal-energy err.
L5: step anneal err <= linear anneal err.
L6: step anneal err < reheat cycles err.
L7: constant same-peak err > step anneal err (extra heat after capture harms).

## C. Targeted heating (step anneal timing, equal total energy)
Total per-step variance budget = 9*0.005 split over targeted nodes.
- all: 9 nodes T=0.005. ring: nodes1-8 T=9*0.005/8. centre: node0 T=9*0.005.
- pair: nodes1-2 T=9*0.005/2. one: node1 T=9*0.005.
L8: ring err < centre err.
L9: pair arm node1 err < all arm node1 err (concentration helps the lit pair).
L10: centre arm centre_err > all arm centre_err (cooking the centre harms it).

## D. Laser-carried pattern (step anneal heating + pattern pull gamma=0.05
toward pattern anchors during heating steps only)
- correct pattern: pull toward true anchors A.
- wrong pattern: pull toward A rotated 90 degrees (wrong symmetry).
- identity-bound gate: pattern applied only if pattern anchors match true
  labelled anchors exactly; wrong pattern blocked entirely.
- set gate (permutation-invariant): pattern applied if the SET of pattern
  anchors matches the set of true anchors (rotation passes this gate).
L11: correct pattern err < no-pattern (step anneal) err.
L12: wrong pattern ungated err > 1.5 * correct pattern err.
L13: identity-gated wrong pattern final state EXACTLY equals no-pattern
     final state (same seeds, max abs diff = 0.0).
L14: set-gated wrong pattern err > identity-gated wrong pattern err
     (permutation-invariant gate lets poison through).

## E. Dark cooling recalibration (heat step-anneal 0-149, then dark 150-299)
- dark wait: capture pinning unchanged in dark.
- dark recal: in dark, outside-basin beta raised 0.001 -> 0.05
  (recalibrated pinning parameter), no heating.
- light stays: T=0.005 continues 150-299, pinning unchanged (double energy).
- sham recal: dark, beta raised toward rotated anchors instead of true.
L15: dark recal err < dark wait err.
L16: dark recal err < light-stays err.
L17: sham recal err > dark wait err (recalibrating to wrong labels harms).

## F. Best combined
Pulsed p40 + correct pattern + dark recal vs V5-style step anneal alone.
L18: combined err < step anneal err and spread > 0.50 and max_r <= 1.6+1e-9.
