# ServiceRestore

ServiceRestore extends ReserveReturn and RecoveryBound beyond a constant reduced load. It chooses one discrete service level per known time segment, in a civilian orbital power simulation. It maximizes cumulative service while preserving the required terminal usable energy. Given historical 55-minute illumination / 35-minute shadow planning lengths and explicit illustrative inputs, it answers when more service is possible without exhausting the recovery budget. It is an offline planning model, not autonomous control or hardware qualification.

Supply `segments` as [seconds, generation in watts] and `modes` as [load in watts, service reward per second]. The output gives zero-based mode indices, summed reward, and terminal usable joules. Energy uses the same idealized charge/discharge rate and efficiency balance as EclipseBuffer. Mode choices are available during every segment; there are no transition costs or minimum mode durations. With fixed segment, time and energy, future options do not depend on past choices. The dynamic program keeps the highest reward for each exactly reachable energy and therefore returns the optimum over the supplied discrete modes. It refuses instances beyond its exact state limit rather than silently approximating. Tie-breaking prefers higher final energy then earlier mode indices.

Run `python -I -B servicerestore.py EXAMPLE.json`. An impossible terminal capacity specification exits 2, and well-formed infeasible schedules return feasible=false. Independent tests exhaustively enumerate every candidate mode sequence on bounded comparison cases.

Reference for orbital timing context: https://ntrs.nasa.gov/citations/20050192330 .
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
