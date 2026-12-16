# OrbitCapacityExact

OrbitCapacityExact answers the inverse storage question to [OrbitWalkLimit](../orbitwalklimit/README.md). Given a fixed load, it determines the least usable capacity when all graph transitions must work and storage is lossless. If a reachable cycle drains the store indefinitely, it returns that witness instead.

[Version 0.1.0: exact proof, example and tests](../../releases/RE-ATHOS-ORBITCAPACITYEXACT-001/v0.1.0/README.md) · [Download ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/d1d1361c5d46ebd612e512b5b5f161197f2f00b0/releases/RE-ATHOS-ORBITCAPACITYEXACT-001/OrbitCapacityExact-v0.1.0.zip).

At a steady 2/3 W, the example needs exactly 2 J. Testing used 6,156 independent forward-state checks, plus an explicit 64-node exercise. Segment-boundary mathematics, not hardware qualification.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
