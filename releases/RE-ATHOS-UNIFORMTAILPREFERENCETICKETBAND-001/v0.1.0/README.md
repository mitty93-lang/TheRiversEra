# UniformTailPreferenceTicketBand v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

If a deployment only promises that the ticket budget is somewhere from 13 through 16, does the 30% confidence guarantee survive for a three-quote cover? Both endpoints pass: 4/13 and 5/16. But the interior budget 14 gives 4/14 = 2/7 and fails. The largest safe cover size on that band is two. On 18 through 24, a three-quote cover is safe.

For fixed k, write N=kq+r. Within each quotient block confidence q/N is smallest at the block's rightmost budget. After the first partial block, complete-block minima q/(kq+k-1) are nondecreasing. The last partial block, if any, has minimum no smaller than its own complete-block minimum. Thus only the first block's last budget and the next block's last available budget need be evaluated. To invert, confidence is nonincreasing in cover size, allowing integer binary search. Two tests independently enumerate all budgets and compare 3,588 band cases and 1,104 inverse cases. Run python -m unittest -v. This is mathematical planning, not actual allocation.

Previous eventual-stability study: https://github.com/mitty93-lang/TheRiversEra/tree/b498a8df281dc6666892e65b350df207174e5e89 .
