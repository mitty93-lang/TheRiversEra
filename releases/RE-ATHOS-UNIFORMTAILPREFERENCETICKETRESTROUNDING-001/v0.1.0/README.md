# UniformTailPreferenceTicketRestRounding v0.1.0

Should the entire safeguard budget go early? In the earlier three-need example, concentrating it was best. With four needs, ordinary actions of four slots, rare additions of one, and a 22.5% guarantee, a four-unit safeguard budget is better split across both intervals. Starts at least six are permitted: placing all four units in either interval needs start 24, while any positive split requires only 20. Two positive requirements each round up to a full regular action.

For fixed stride s, requiring v regular slots is equivalent to requiring ceil(v/s) ordinary actions. With exactly j exceptions, the legal increments are the j exceptional increments plus the minimum rounded rest volumes for their intervening intervals, then any number of additional regular increments. Visit one period k/gcd(k,s) for each exact exception count and take the earliest increment in each residue. This is the same first-visit certificate without a remaining-volume state.

Run `python -m unittest -v` for 1,350 cases against the preceding exact graph and 216 separate literal event-count profiles. CLI: `python tail_preference_ticket_rest_rounding.py`. Prior RestBudget: cee9667d970152f274ae53f14a14eec7fab8f52f. Synthetic allocation only. Adam Joseph Rivers, CEO and Founder, Synthicsoft Labs LLC. MIT.
