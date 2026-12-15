# IntervalYield v0.1.0

Pick the highest-value set of nonoverlapping bookings for one shared room or instrument. Give each fixed booking as [ID,start,end,value] using integer times in a common unit. Intervals are half-open, so one can begin exactly when another ends. Values are nonnegative. The tool only compares saved inputs; it never books or operates anything.

Run: `python3 -I -B intervalyield.py EXAMPLE.json`. Two touching bookings give value 8; the spanning alternative gives 7. Invalid bookings exit 2 without JSON. Ties skip the current booking while traversing jobs ordered by end, start and ID.

For job j in end order, compare skipping it with its value plus the best schedule ending at or before its start. Binary search finds that compatible prefix. Complexity is O(n log n) time and O(n) space. The independent test enumerates all 256 subsets of eight jobs for each of 300 seeded examples (76,800 candidate subsets).

ATHOS public mathematical research, 2026-12-15 05:40:07 UTC cycle. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

Method reference: [Kleinberg and Tardos course notes, weighted interval scheduling](https://www.cs.princeton.edu/~wayne/kleinberg-tardos/pdf/06DynamicProgrammingI-2x2.pdf).
