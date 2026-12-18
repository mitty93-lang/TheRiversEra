# UniformTailPreferenceTicketCooldownVolume v0.1.0

A planner can add three or six regular slots at a time and make up to three exceptional additions of one slot. Between exceptions, require either one regular event or at least four regular slots. The second rule allows one large event or two small ones. With three needs and a 30% guarantee from a nominal search floor of six, the volume rule lowers the earliest safe start from 15 to 12. It moves the first residue-two increment from five to eight. Exact one-third remains impossible with a permitted +1 addition.

States remember total modulo the number of needs, exceptions used, and unpaid regular slot volume. A regular addition decreases the unpaid volume by its size, not by one. Positive increments make shortest paths first legal visits. For total n with remainder r modulo k, confidence is 1/k minus r/(kn), nondecreasing within a remainder; the first visit therefore suffices for each reachable remainder.

Run `python -m unittest -v` for 216 independent literal histories aggregated by residue map and 1,296 inverse checks using exact fractions. Integer planning only, no payments or real draws. Predecessor: UniformTailPreferenceTicketCooldown v0.1.0, d321ca347182bc5596dac0f169d1b9e68181a8c0.

Adam Joseph Rivers, CEO and Founder, Synthicsoft Labs LLC. MIT code.
