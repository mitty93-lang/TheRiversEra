# UniformTailPreferenceTicketCooldown v0.1.0

## Why order matters
A reserve planner gives equal weight to each abstract choice slot and wants every one of three regions to receive at least 30 percent. Regular funding adds three slots; at most two exceptions add one each. Starting from nominal floor 14, allowing consecutive exceptions requires 18 slots. Requiring one regular action between exceptions permits 15: the first residue-two total becomes 20 instead of 17. Exact one-third remains impossible because even one exception reaches an unbalanced residue.

## Exact method
Represent an event history by its total modulo the region count, its used exception count, and how many regular actions remain before the next exception. Every successful sequence is a path in this finite graph, and every path is legal. Positive increments make shortest paths first visits. For residue r and total n the confidence is 1/k - r/(kn), which is nondecreasing in n within its residue. Checking those first visits is sufficient. For a target below 1/k, invert every first-visit bound separately in each possible initial remainder class.

Run `python -m unittest -v` in the extracted directory. Independent literal event-history comparisons cover 216 residue maps and 1,296 inverse cases. The model is synthetic integer planning, with no payments, actual draws, or external systems. Companion: UniformTailPreferenceTicketExceptionQuota v0.1.0, indexed at commit 78d06dad94c54bddb522aebc6dc79c5cd808c073.

Adam Joseph Rivers, CEO and Founder, Synthicsoft Labs LLC. MIT source.
