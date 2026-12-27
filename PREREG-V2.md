# PREREG V2 — Laser heating, ring-isolated (frozen before V2 code)
2026-12-27. V1 kept untouched (11/18 + 12/18). Diagnosis: centre has no
repair partner and its anchor (0,0) is rotation-invariant, so centre error
dominated total err and wrong-pattern pull still centred it. V2 isolates
the ring: centre starts AT its anchor, ring displaced +0.6 x, primary
metric ring_err. Same dynamics otherwise. Fresh seeds 128/set:
A 2026146701..2026146828, B 2026147701..2026147828. Equal-energy arms as V1
(peak-normalized pulses; linear anneal over heating window — V1 prereg
text said 0-299 but equal-energy governed, implemented 0-149, noted).

M1: pulsed p40 ring_err < continuous ring_err.
M2: pulsed p40 ring_err < no-heat ring_err.
M3: step anneal ring_err < const equal-energy ring_err.
M4: reheat cycles ring_err < step anneal ring_err (V1 total-err split).
M5: ring-targeted ring_err < all-targeted ring_err (don't cook centre).
M6: pair-targeted pair12_err < all-targeted pair12_err.
M7: correct pattern ring_err < no-pattern ring_err.
M8: wrong pattern ungated ring_err > correct pattern ring_err.
M9: identity-gated wrong = no-pattern exactly (max diff 0.0).
M10: set-gated wrong ring_err > identity-gated wrong ring_err.
M11: dark recal ring_err < dark wait ring_err.
M12: sham recal ring_err > dark wait ring_err.
M13: combined (p40+correct pattern identity gate+dark recal) ring_err <
     step anneal ring_err, spread>0.50, max_r<=1.6+1e-9.
