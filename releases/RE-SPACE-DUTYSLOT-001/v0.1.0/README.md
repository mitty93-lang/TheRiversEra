# DutySlot v0.1.0

DutySlot answers a different question from OrbitBracket: how much optional work can a platform schedule in declared windows while still covering its mandatory electrical load through every permitted orbit sequence? Give it power, storage and profile transitions. It returns a certified range for the optional power rating, an energy budget for every allowed profile and the first whole-milliwatt rating excluded by the model.

```sh
python -I dutyslot.py EXAMPLE.json
python -B -m unittest -v test_dutyslot
```

Each directed edge contains equal total profile time. Each segment lists duration in seconds, generation in watts, retention fraction, mandatory power in watts and an optional load fraction from zero to one. Power drawn is mandatory power plus the optional rating times that fraction. A zero fraction keeps the optional work off. For a reported rating, useful energy is the rating multiplied by the sum of duration times fraction on each edge. The fraction is a constant multiplier over that segment, not a promise that a high instantaneous pulsed load is feasible.

The model uses the bounded charge/discharge, retention and capacity of OrbitBracket. Its pessimistic grid rounds stored energy down, and the optimistic grid rounds it up. Both include the exact capacity. The model starts with a full store and must survive every reachable edge and continuation, so it checks storage and rate limits before rounding and excludes unrelated graph components. The output distinguishes mandatory-load infeasibility from a grid that is simply too coarse to certify the mandatory load. A reported upper bound follows from optimistic viability and the exact instantaneous discharge ceiling over reachable slots.

The small two-phase case has an independent exact 4.000 W optional day-window ceiling: 8 W generated minus 2 W mandatory daytime load and 2 W reserved for eclipse. The 0.01 J grid certifies 4.000–4.009 W. An illustrative 55-minute/35-minute profile certifies 696.677–698.651 W of rated optional work with 350 W mandatory power. Work is enabled at full rating in the nominal sun window and at half in the dim sun window; it is off in eclipse. The lower certificate gives 2.299 MJ and 1.150 MJ of optional work for those profiles. [NASA's historical paper](https://ntrs.nasa.gov/citations/20050192330) is the timing reference only. All generation, load, retention and storage parameters are declared examples, not flight measurements.

Seven tests include 48 independent analytic balance cases, exact discharge-limit and energy-billing checks, rejection controls and an archived timing replay. This is an electrical design-research tool; it does not model transient loads, heat rejection or actual mission certification.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT license.
