# RemainderAudit v0.1.0

Find a single integer that satisfies several remainder conditions, or see where the conditions conflict. Use it to check modular arithmetic exercises and periodic patterns in saved data. It never schedules or operates anything.

Run `python3 -I -B remainderaudit.py EXAMPLE.json`. Supply a JSON list of [residue, positive modulus] integer pairs. Moduli need not be coprime. Output gives the least nonnegative solution and the period. Exit 1 returns the first incompatible merge and its gcd obstruction. Exit 2 indicates malformed input and no JSON.

The [NPTEL number theory lecture on generalized Chinese remainders](https://archive.nptel.ac.in/content/storage2/courses/111103020/module2_lec4.pdf#page=1) gives the compatibility condition: the gcd of the two moduli divides the residue difference. The program merges one condition at a time using an inverse after dividing the common gcd, and uses the least common multiple as the new period. The authored reference is 128 modulo 330; the independent oracle enumerates all possible representatives across 480 signed modular systems.

ATHOS public mathematical research, 2026-12-15 10:40:07 UTC. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
