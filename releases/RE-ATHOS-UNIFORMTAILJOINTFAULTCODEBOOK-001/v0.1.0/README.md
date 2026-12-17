# UniformTailJointFaultCodebook v0.1.0

Choose the smallest installed bit-class combinations that can carry several mutually incompatible status messages. UniformTailErasureFlipFrontier classified whether a single candidate pair can share a receipt under a joint marked-erasure and surviving-flip menu. This extension asks whether enough mutually distinguishable words exist simultaneously, and returns an explicit codebook at each minimal feasible composition in a user-declared menu.

Each erasure or flip menu is a list of class-wise caps. A legal event is dominated by at least one cap in that menu. The receiver sees exactly which bits were erased; at surviving positions it does not know which bits flipped. The statuses in this study all require exact separation: one common receipt for any pair would make those two statuses ambiguous. Create a graph with each candidate binary word as a vertex and an edge precisely when that pair is separated under the exact prior class-distance criterion. A codebook for k statuses is a clique of size k. Translating all words by a shared XOR preserves every pair distance, so an arbitrary feasible clique has an equivalent one containing the all-zero word. The solver then exhaustively checks extensions inside its separated neighborhood. It keeps the nondominated feasible hardware compositions. A feasible codebook can be padded with identical bits for all words, so omitted dominated compositions are certified by a smaller codebook; no feasibility conclusion is drawn for compositions beyond the declared menu.

The worked comparison supplies all width pairs up to four ordinary and three protected positions, requires four statuses, and permits one marked erasure in each class. The only change is whether the single surviving flip is ordinary-only or allowed in either class. In ordinary/protected order, the exact frontier is (0,3) and (4,2) when flips are ordinary-only, but only (4,3) when a flip may occur in either class. The archived result includes all three witness codebooks. Both policies use at most one flip, so its class—not just its count—affects the installation frontier.

The independent verifier enumerates actual marked received strings for every word in 60 generated geometries, runs a literal compatibility graph search without a fixed zero word, and validates each worked boundary and every checked infeasible composition. The solver covers at most ten total bits, six statuses, and three classes. This finite design does not model receiver side information, partially compatible actions, or real equipment.

```sh
python -I -B joint_fault_codebook.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
