# RemainderGrid v0.1.0

Find the repeating integer pattern that satisfies several remainder rules. RemainderGrid combines the rules one at a time, returns the smallest nonnegative solution and its repeat period, or explains exactly why the rules conflict. It works with shared factors and negative remainders.

Use this classroom worksheet for number theory or repeating-cycle puzzles. Everything is exact integer arithmetic. Nothing is transmitted, scheduled, or changed.

Python 3.10+, no dependencies:

    python remaindergrid.py 2:5 3:7
    python remaindergrid.py 0:6 1:9
    python -m unittest -v

The first command returns 17 modulo 35. The second returns status 3 because the difference of the remainders is not divisible by gcd(6,9)=3. Invalid input exits 2.

[Stanford's number theory notes](https://crypto.stanford.edu/pbc/notes/numbertheory/crt.html) supply the 17 modulo 35 benchmark. [Devalapurkar and Misterka](https://math.mit.edu/research/highschool/primes/materials/2022/Devalapurkar-Misterka.pdf#page=17) provide the generalized compatibility condition. Tests independently enumerate 13,824 small three-rule systems across one complete repeat period.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
