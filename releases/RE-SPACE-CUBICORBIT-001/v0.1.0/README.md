# CubicOrbit v0.1.0

A bounded extension of ParamOrbit: enclose the lowest and highest first-shortfall risk for one fixed, globally shared affine transition parameter over at most three completed orbital energy transitions. The implementation returns rational enclosures and independently attainable sample witnesses; it does not label the outer bounds as exact extrema unless the corresponding interval collapses.

For the bundled synthetic risk p²(1−p), the maximum is independently known analytically to be 4/27 at p=2/3. The program does not use that fact. After eight subdivisions per branch, it proves the maximum lies in **[2485485/16777216, 1242771/8388608]**, with gap **57/16777216**. The lower endpoint is attained at p=171/256. That enclosure certifies a 3/20 tolerance; depth zero correctly leaves it unresolved rather than treating the few sampled values as a risk guarantee.

## Exact arithmetic and proof

The model tracks each profile and current integer joules. A transition assigns a signed net draw and probability a+bp. The entire mission uses a single p from the declared closed interval. Every row sums identically to one; endpoint checks ensure valid affine probabilities everywhere in the interval. A surplus is clipped at capacity, and first overdraw is absorbing. Three transition factors give a polynomial of degree at most three. Propagate its coefficients through exact surviving probability mass to get the risk as one minus total survival.

On each finite subinterval, express the polynomial in the degree-three Bernstein basis. Its basis weights are nonnegative and sum to one, so the minimum and maximum control coefficients enclose all values on that cell. Midpoint de Casteljau subdivision takes exact rational averages and produces the control values of two restrictions; repeated subdivision refines the enclosure without invalidating it. Global minima are bounded by the smallest lower control bound and the smallest attained vertex value; maxima use the largest attained vertex value and largest upper control bound. Return a certified maximum no greater than the requested threshold only if the upper bound meets it. An attained vertex exceeding the threshold instead proves failure of that model claim. Otherwise return unresolved.

Background: Rida T. Farouki, *The Bernstein polynomial basis: A centennial retrospective*, Computer Aided Geometric Design 29(6), 379–419 (2012), https://doi.org/10.1016/j.cagd.2012.03.001. This is numerical-method background, not a source for the example probabilities. The orbital-energy application, risk decision example and implementation are original.

## Reproduce

Python 3.10+, standard library only. Run `python -I cubicorbit.py EXAMPLE.json` and `python -B -m unittest -v`. Input declares capacity, horizon, parameter interval, subdivision depth (0–10), risk tolerance, and outcome rows `[source,destination,net_draw_j,intercept,slope]`. Four extracted tests verify 1,200 independent directly enumerated weighted-path cases, nested enclosures, all three risk-limit decisions, degenerate intervals and actual exact CLI output. Scope is one scalar, three full transitions and lossless integer energy only. This does not infer transition probabilities, qualify hardware, or give full-mission safety assurance.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
