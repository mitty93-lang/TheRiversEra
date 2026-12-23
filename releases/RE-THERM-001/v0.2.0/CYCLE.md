# HeatBuffer repeating-profile fixed state
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
LicenseRef-NULLIFY-Attribution-1.0.

Extends the fictional exact retention-and-rate model to fixed initial
stocks over a repeated sequence of supplied day profiles. Every interval
maps existing thermal stock x to clip(r*x+d,0,C), with r the stated
retention, d the signed rate-limited request and C modeled capacity.
Their composition on [0,C] is clip(a*x+b,L,U); L and U are the exact
end-state images of 0 and C. For a<1 the fixed state is the clipped
b/(1-a); if a=1, nonzero b fixes the corresponding endpoint and zero b
leaves the full interval [L,U] fixed. No iterative approximation required.

    python -B heat_cycle.py cycle-example.json
    python -B -m unittest -v

Example two-day profile: capacity 540 Wh, slope 54/125, offset 828/5 Wh,
unique periodic stock 20700/71 Wh. Exact recurrence replay verifies
both extrema and each identified fixed endpoint. 9,072 independent
sampled start-state forward comparisons; 18 tests including regressions.
Fictional assumptions only, not physical thermal engineering qualification.
