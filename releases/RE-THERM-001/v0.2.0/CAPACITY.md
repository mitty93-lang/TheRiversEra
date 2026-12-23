# HeatBuffer continuous finite-service capacity threshold
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

For explicitly supplied fictional finite thermal service scenarios, compute
the exact minimum capacity rather than requiring a list of sampled masses.
Backward stock requirements are independent of capacity until the maximum
required stock is imposed. Their maximum is the smallest feasible modeled
capacity. The maximum initial requirement is the common starting reserve.
A forward replay at the threshold and a smaller-capacity control verify
the result. Fixed delivery-rate and zero-retention barriers remain
infeasible even with arbitrarily larger capacity. Assumes the supplied
rates and retention remain fixed as capacity changes.

    python -B heat_capacity.py capacity-example.json
    python -B -m unittest -v test_heat_capacity test_heat_sizing

Sample: 480 Wh exact modeled minimum capacity, 360 Wh common initial
stock, equivalent to 80/9 kg for the fictional 54 Wh/kg material profile.
240 independent sampled-capacity comparisons and 15,624 prior scenario
stock checks passed across five tests. No actual design qualification,
temperature prediction, installation or safety claims.
Private checkpoint; parent SHA-256
40e5ee02fe844c31870e20bf98dbdc4b4d991b0c1e1135bac4b1c04a948fafe3.
