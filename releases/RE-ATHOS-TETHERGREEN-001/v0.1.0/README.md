# TetherInfluence v0.1.0

Separates the effects of point loads on terminal tension and modeled tapered mass in a civil static tether study. This is a mathematical companion to TetherSegments: piecewise constant signed acceleration makes the two influence coefficients closed-form. No physical deployment or dynamic claim.

    python -I -B tetherinfluence.py EXAMPLE.json

Input: anchor_n; sequential segments [end_m,density_kg_m3,allowable_pa,acceleration_m_s2]; and loads [position_m,downward_force_n]. Positive loads sharing a coordinate are separate additive contributors. At a material boundary their contribution starts in the next material. At the very top they add directly to terminal tension and contribute zero tether mass. INVALID.json shows an out-of-domain position and exits 2 without JSON.

For k=ρ/σ, a unit tension jump at x contributes G(x,r)=exp(∫x^r k g) at any r≥x. Terminal weight is G(x,L), and mass weight is ∫x^L k(r)G(x,r)dr. For a constant cell of length ℓ with incoming gain G0, the mass contribution per newton is G0 k ℓ expm1(k g ℓ)/(k g ℓ), taking ratio 1 at zero. The equality ODE is linear: independently sum the weights times the anchor and each load. Hence both weights are nonnegative even with changing signs. For x<y, terminal weights differ by the positive factor exp(∫x^y k g). Earlier loads never have smaller terminal influence for nonnegative g, but negative g reverses that ordering locally; the signed demo exhibits it. The mass weight is always nonnegative as a load derivative, but its ordering by position cannot in general be assumed for a varying signed field.

Equal stress minimizes area where axial acceleration is nonnegative, as in the nominal TetherSegments profile. In a negative field, choosing extra cross-section can lower downstream tension, so equality does not by itself establish a global lower bound over all area profiles. This tool makes only a fixed equality-profile claim for signed inputs. An independent direct coupled RK4 solve replays jumps without referring to influence coefficients. Use the positive-profile influence weights to prioritize which uncertain point loads dominate the terminal tension and mass budgets.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
