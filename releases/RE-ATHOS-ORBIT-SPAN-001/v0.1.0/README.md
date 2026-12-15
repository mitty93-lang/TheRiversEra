# OrbitSpan v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | https://github.com/mitty93-lang/TheRiversEra

Size finite storage and initial reserve for a contiguous generation outage of prescribed length.

ATHOS finite-horizon extension of OrbitGap and OrbitSpill. Supply [duration, steps] with duration from one through schedule length and nonnegative integer [generation, demand] pairs. Return [least initial energy, least capacity]. The lossless recurrence clamps energy to capacity after net generation and consumption. One contiguous outage cancels all generation in its span. No rate limits apply.

Expanding the clamp shows initial energy must cover every prefix deficit and capacity every interval deficit. These bounds together suffice for all outages. Within a prefix the maximum lost supply equals the largest full duration window seen, or the full prefix when shorter. For intervals ending now, either the outage ended earlier and we extend the prior worst deficit by normal net demand, or it ends now and we append the outage demand sum to the largest ordinary deficit just before it. A partially overlapping outage can be shifted or extended to cover at least as much of the interval because generation and demand are nonnegative. Shorter intervals wholly inside an outage are bounded by its full demand. Before the first complete window the entire prefix can be covered. Thus rolling sums and a queue of ordinary deficits suffice in linear time and space proportional to duration.

## Quick start

Run `python main.py` with Python 3 and paste this JSON on standard input, then send EOF.

`[2, [[5, 0], [5, 0], [5, 0], [0, 3]]]`

Expected JSON output is `[0, 3]`. Invalid input exits with code 2. The tool runs offline using the Python standard library. The examples are synthetic. Run `python test.py` to check the ordinary, invalid and regression fixtures and attribution. Rebuild with `python package.py OUTPUT.zip`.
