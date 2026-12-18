# UniformTailPooledTagGrace v0.1.0

[UniformTailFailureTagDeadlines](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/98ed7bb0161bbb858eb3dd2bb01229a360a891ef/releases/RE-ATHOS-UNIFORMTAILFAILURETAGDEADLINES-001/UniformTailFailureTagDeadlines-v0.1.0.zip) required each missing-position tag to meet its own price limit. Here a designer can provision a limited reserve of extra price units across the whole codebook, wherever they yield useful savings. The grace budget counts extra units separately for every state and does not weight them by failure frequency. The expected tag price does use the supplied state weights.

## Worked example

On words 0000, 1000, 0100, 0010, 0001, allow four deletion positions with weights 8,1,1,1, binary costs 1 and 3, target deadlines (6,3,4,8), and a two-original shortlist. Exact pairs (grace, expected price) are (0,36/11), (1,30/11), and (4,26/11). In the one-grace solution, tags 00, 01, 10, 11 cost 2,4,4,6. Only the second state exceeds its target, by one. Buying two or three units does not improve upon that solution. For targets (3,2,6,6), no zero-grace code exists, and one unit restores feasibility at 36/11 without relaxing the shortlist.

## Exact method

Precompute every state's inverse receipt sets. At each binary prefix, a valid leaf must keep the union of original words per receipt within the shortlist cap. If a leaf is valid, stopping there cannot cost more or consume more grace than splitting. Otherwise try all ordered nonempty splits of its states. At a leaf with paid price P, add its states' max(0, P minus target) to the grace total. Add P times their weights to the weighted-price total. Both scores are additive over children. Retain all nondominated pairs for every set and paid price; replacing a dominated child by a better one cannot worsen any parent completion. Induction over state-set size proves the recurrence exact. This enumerates subsets and frontiers and does not claim polynomial complexity.

## Reproduction and scope

Run `python -B -m unittest -v test_pooled_grace.py`. The independent oracle enumerates permutations, literal consecutive groupings in those permutations, and every full binary tree shape, then filters actual transcripts and compares frontiers and witnesses. It checks 72 profiles against 207 distinct labeled trees apiece. `python package.py /path/to/new.zip` rebuilds the exact release. The model assumes a reliable auxiliary tag, one erased position, and supplied symbol costs and state weights; grace is a design budget, not observed latency.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT; inherited license and notice retained.
