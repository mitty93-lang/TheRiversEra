# UniformTailPreferenceStableTickets v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

Sometimes deployment can promise only a minimum ticket supply, not its exact size. The previous finite-ticket guarantee for a cover of size k is floor(N/k)/N. This standalone increment finds the first size after which every size works. For k=3 and confidence 30%, 17 fails (5/17), but every count from 18 onward works. At the limiting target 1/3 only multiples of three work, so no finite lower bound makes every size acceptable.

Write N=kq+r with 0 <= r <= k-1. A failure occurs exactly when q(1-kg) < gr, for requested confidence g. Below 1/k the highest failing residue is k-1 and the largest failing q is ceil(g(k-1)/(1-kg))-1. This gives the exact last failure. For k=1 every budget works; above 1/k none can work. The unit suite independently scans finite budgets using disjoint witness counts and checks literal balanced assignment. This is synthetic arithmetic, not a real choice execution.

Exact predecessor source: https://github.com/mitty93-lang/TheRiversEra/tree/a6675dba6d4298df4789f407090d79e838287a9f .
