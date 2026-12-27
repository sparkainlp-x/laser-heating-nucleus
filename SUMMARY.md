# Laser heating of Ripple Nucleus 9 — classical toy simulation

Jean's idea: laser heating the nucleus. **Classical toy only. "Laser" is a
heating-schedule label** (per-node noise variance T_i(t) + optional pattern
pull). No optics, physics, nucleus, or electron claim. Base = Ripple
Nucleus 9 V5 best config (adjacent pairs, partner-to-anchor repair, Wiener
observer sigma 0.15, membrane R=1.6, capture pinning), start displaced
+0.6 (wrong basin). Preregs frozen before code (PREREG.md/V2/V3 +
PREREG.sha256), fresh disjoint seeds 128/set/version, equal-energy arms
(peak-normalized pulses), FAILs kept, tests 6/6. Local only, nothing pushed.
Note: V1 prereg linear-anneal text said steps 0-299 but equal-energy
governed; implemented over heating window 0-149.

## Scores
- V1 (total err, 300 steps): **11/18 + 12/18**. FAILs L1 L2 L3 L9 L12 L14
  both sets, L6 set A.
- V2 (ring-isolated, 300 steps): **5/13 + 4/13** — diagnosis version:
  150 dark steps of capture+repair contraction erase heating history
  exactly (ring_err identical across arms, observer-noise floor).
- V3 (ring-isolated, measured at heating end 150 / short dark 200):
  **7/12 + 7/12**, identical verdicts. FAILs N2 N4 N5 N10 N12.
- V4 make-100% (capture / health-gate / gamma / combined):
  **11/13 + 11/13**, FAILs A1 A2 both sets, kept.
- V5 consolidation: **12/12 + 12/12, 100% both fresh seed sets.**
  Tests 10/10 (6 V1 + 4 V5). Stopping rule honoured.

## Laws measured
1. **Rest after the pulse is the mechanism, not the heat.** At equal total
   energy, ring_err at heating end: pulsed p40 0.059/0.064 ≈ no-heat
   0.059/0.064 < p8 0.064/0.071 < continuous 0.124/0.126 < p120
   0.187/0.185. Pulsed beats continuous 2x (N1) and too-slow pulses are
   worst (N3) because p120 is still heating at measurement; p40's last
   pulse ends ~20 steps before, so the ring re-settles. But heating never
   beats no-heat here (N2 FAIL): with repair coupling already recovering
   the ring, added heat is pure tax. Heat only paid in the earlier
   capture-basin regime without repair (V5 temperature window).
2. **Anneal shape:** step anneal 0.095/0.088 total err < linear
   0.100/0.096 < const equal-energy 0.132/0.127; constant same-peak
   (double energy) 0.150/0.146 worst — heat after capture harms (L4 L5 L7).
   Reheat cycles split across sets (L6 FAIL A, pass B).
3. **Targeting: don't cook the centre, don't concentrate.** Centre-only
   heating: centre_err 0.884/0.896 vs all-heated 0.347/0.292 (L10), total
   err worst 0.155. Ring-targeted beats centre-targeted (L8) but not
   all-targeted on ring metric (N4 FAIL — equal budget split over 8 vs 9
   nodes barely differs, centre heating doesn't reach ring). Pair
   concentration harms the lit pair: pair12_err 0.284/0.257 vs all-heated
   0.125/0.120 (N5/L9 FAIL). Centre-targeted ring = no-heat ring exactly.
4. **Pattern identity gate exact; set gate leaks.** Correct pattern helps
   vs heated no-pattern (0.119/0.122 vs 0.124/0.126, N6/L11) but not vs
   no-heat. Wrong pattern ring_err 0.208 both sets (N7). Identity-bound
   gate blocks wrong pattern with final state EXACTLY = no-pattern,
   max diff 0.0 (L13/N8). Permutation-invariant set gate passes the
   rotated pattern (same anchor set) and lets the poison through
   (N9; V1 L14 FAIL because centre anchor is rotation-invariant and
   dominated total err). Check labelled homes, not the set — same law as
   light-carried symmetry, now in the nucleus.
5. **Dark recalibration: label is everything.** V1 total err: dark recal
   0.057/0.056 < dark wait 0.095/0.088 < light-stays 0.150/0.146
   (L15 L16) — recalibrated pinning rescues the unrepaired centre.
   Ring-only: recal = wait exactly (ring already captured, N10 FAIL).
   Sham recalibration to rotated labels catastrophic: 1.258 total /
   1.410 ring (L17/N11). Recalibrating to wrong labels is worse than
   never recalibrating.
6. **Combined** (pulsed + correct pattern + dark recal) total err
   0.057/0.056 < step anneal 0.095/0.088, spread 0.585, membrane exact
   (L18); ring-only combined = dark wait (N12 FAIL, floor reached).

## Make-100% laws (V4-V5)
7. **Capture regime reverses the pulse law.** No repair, no observer,
   heat 0-149, measured at 200: continuous T=0.005 err 0.222/0.222
   << no-heat 0.491 (heat pays, A1) and << pulsed40 equal-energy
   0.492/0.510 (A2) — pulse peak kicks nodes out of the capture basin;
   rest-after-pulse wins only when repair/observer already hold the
   ring. Finer pulses recover partway: pulsed8 0.385/0.394 < pulsed40
   (A3). Anneal T sweep plateau 0.001-0.005 (~0.21-0.22), argmin
   interior (A: 0.005, B: 0.002 — plateau, not a sharp optimum),
   T=0.01 0.36/0.34, T=0.02 0.90/0.89 (A4). V4 A1/A2 FAILs kept:
   at 300 steps weak drift (beta_out=0.001) crosses the basin ~step
   287 unaided, erasing heat's advantage — horizon is part of the law.
8. **Health-gated laser: heat only stuck ring nodes, never centre.**
   Gated err 0.114/0.110 < all-heat 0.155/0.156 (B1) at energy
   0.046/0.048 vs 6.75 — 0.7% of the heat budget (B2). Sham
   healthy-only 0.165/0.166 > gated (B3) and worse than all-heat.
   Gated final state = no-heat exactly by step 150 (contraction
   erases the brief early heating; V4 B4).
9. **Gamma: stronger pattern, stronger truth and stronger poison.**
   Correct gamma 0.20 err 0.109/0.108 < gamma0.05 0.119/0.119 (C1,
   V4 sweep monotone 0.165 -> 0.112 over gamma 0 -> 0.20). Wrong
   gamma0.20 1.270/1.267 >> wrong gamma0.05 0.192/0.198 (C2; cliff
   between gamma 0.05 and 0.10 in V4: 0.194 -> 1.265). Identity gate
   blocks wrong pattern exactly at gamma0.20, max diff 0.0 (C3).
10. **Best combined spends almost no heat.** Health-gated heat +
    correct pattern gamma0.20 identity-gated + dark recal: err
    0.049/0.053, exactly = prior pulsed combined floor, at energy
    0.042 vs 6.75 (0.6%, D1); < step anneal 0.080/0.084, spread
    0.585, membrane exact (D2). Pattern + recalibration do the work;
    the laser's job is only to touch stuck nodes early.

## Honest limits
Toy parameters ours; heating benefit regime-dependent (repair present =>
heat is tax; capture without repair/observer => continuous heat opens
basin, pulsed peak kicks out). Equal-energy peak normalization means
pulse peaks differ by period. Observer noise floors final ring error;
dark-recal contraction erases heating history at long horizons, so
several equalities are floor effects, disclosed. Health gate assumes
stuck/healthy state is observable (d to true anchor). Zero external
replication. Next falsifiable: noisy stuck-state sensing for the gate;
capture with observer-only (no repair) pulsed vs continuous; gamma
cliff location for wrong pattern; pulsed capture with lower peak /
longer duty at equal energy.
