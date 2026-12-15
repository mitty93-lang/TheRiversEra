# TetherSegments v0.1.0

Builds on TetherForge by screening a series of material segments, each with its own taper, and an explicit axial load at each lower interface. The output gives tension, area, mass, and a safety-factor sweep. It is an Earth-equatorial static screening calculation. It does not establish a feasible complete elevator, dynamic climber or load-bearing joint.

    python -I -B tethersegments.py EXAMPLE.json

Input specifies anchor_tension_n, safety_factors (1–5), and segments with increasing top_altitude_km below GEO, material (t1100g or zylon-hm), and entry_payload_n. An interface load is a specified downward point force. In its absence tension is continuous but the area can jump where the allowable stress changes. The report gives load immediately below and above each interface, first and last area and mass for each segment, total mass, and mass-integration refinement. INVALID.json extends beyond GEO and exits 2 without JSON.

With g(r)=μ/r²−ω²r nonnegative over the modeled span, T′=ρgA and A≥T/σ. For positive fixed anchor tension and specified positive jumps, the equality solution minimizes T and thus area pointwise by the scalar comparison principle. In each segment T(b)=T(a) exp[(ρ/σ)∫g dr], after adding the entry force. The effective potential integral is computed analytically; total mass is separately integrated as ∫ρA dr with bounded Simpson refinement and independently checked using fourth-order Runge–Kutta on the coupled tension/mass equations. The model compares fixed profiles; it does not optimize material ordering, joints, counterweight, damping, degradation, or actual composite allowables.

Primary assumptions: [NASA/JPL Earth GM and sidereal day](https://ssd.jpl.nasa.gov/astro_par.html), [NASA Earth radius](https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html), [Toray T1100G](https://www.toraycma.com/wp-content/uploads/T1100G-Data-Sheet.pdf), and [Toyobo Zylon HM](https://cn.toyobo-global.com/seihin/kc/pbo/zylon-p/bussei-p/technical.pdf). The nominal values are factory fiber figures, not qualified tether cable values. Anchor, payload, material ordering and safety factors are illustrative research scenarios. This model describes no hardware deployment.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
