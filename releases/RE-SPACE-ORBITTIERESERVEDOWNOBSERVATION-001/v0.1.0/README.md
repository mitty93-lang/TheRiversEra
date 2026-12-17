# OrbitTieReserveDownObservation v0.1.0

Can a storage controller make better reserve decisions if it receives a delivery-efficiency signal while the tie is down? This study compares two information regimes on the same declared outage-and-delivery histories. In both regimes the controller observes current loads and tie availability. Only the visible regime also learns whether the low-efficiency event occurred during an outage. No energy can pass through the tie during an outage; the observation instead changes which future histories the controller can distinguish.

The exact finite solver finds nondominated combinations of storage price, forward rating, and reverse rating. A common cyclic starting inventory is selected before the contingency; decisions are shared wherever observed histories match. Ratings are measured in sent integer energy units, and delivered energy is rounded down after multiplying by the exact directional efficiency. Site-specific reserve floors apply after each designated restored slot.

In the worked six-comparison fixture, both observation regimes produce the same frontiers. For B-first restoration, the minimum storage price is 5 at ratings (1,1) for the coincident-event support and 7 at ratings (2,1) for the separated and crossed supports. A-first uses price 5 without transfer in all three cases. More information cannot worsen the frontier because the visible controller can ignore the extra observation; equality in the fixture is not a general equality theorem.

An independent chronological state oracle checked 288 generated frontiers (10,368 menu choices) as well as the six worked combinations in both observation modes. It enumerates generation and signed transfer actions and updates the observed branch partition and healthy-slot count separately from the test subject's backward solver. These are bounded synthetic cases, not a claim about the behavior or costs of a particular grid.

```sh
python -I -B tie_reserve_down_observation.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Change the Boolean `visible_while_down` in a copy of the example to compare observation modes.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
