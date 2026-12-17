# UniformTailErasureLocality v0.1.0

When the location of a missing status bit is reported, its hardware class can matter as much as the number of missing bits. This offline exact calculation compares synthetic fixed-length status encodings for two to four statuses that must be distinguished. It extends [UniformTailProtectedStatusPrecision](../../RE-ATHOS-UNIFORMTAILPROTECTEDSTATUSPRECISION-001/v0.1.0/README.md), isolating the four pairwise-incompatible states exhibited there for the budget-9, width-5/128 benchmark. It does not recompute the upstream power or precision model.

For four mutually incompatible statuses, encoding with only ordinary bits takes six bits if an ordinary position can be erased, versus five when only protected positions can be erased. If all available positions are protected, two bits suffice when only ordinary positions can be erased (so two protected bits are effectively un-erased), versus three when any protected position can be erased. At fixed budget of one protected position, ordinary-only erasure requires four ordinary bits, whereas allowing protected-position erasure too requires five.

## Exact method

The receiver learns the erased position. At most one surviving ordinary bit may flip; surviving protected bits never flip. Two messages are distinguishable exactly when their radius-one received sets are disjoint under every permitted erased position and in the no-erasure case. If a differing protected bit survives, these sets are disjoint. Otherwise they are disjoint exactly when at least three differing ordinary bits survive. Write d_o,d_p for the ordinary and protected differences. The case d_p=0 requires d_o≥3, or d_o≥4 if ordinary erasure is allowed. The case d_p=1 requires d_o≥3 if protected erasure is allowed; d_p≥2 is always adequate. These conditions cover zero or one erasure on the named class, not simultaneous erasures.

Translate all codewords by a shared XOR so the first status is all zeros. This preserves disjointness. Enumerate all remaining bit-column patterns as multisets separately within each class; changing order within a class is immaterial. Monotonicity allows omission of dominated budgets. The independent verifier constructs literal received strings and searches their compatibility graph by cliques, checking 336 feasible/infeasible combinations across 112 mode/budget geometries, then checks every emitted witness disjointly.

Run `python erasure_locality.py EXAMPLE.json` and `python -m unittest discover -q` with Python 3.10+; no dependencies or network. The two classes are stipulated fault models, not proven properties of equipment, orbit or any physical data channel.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT; see LICENSE.
