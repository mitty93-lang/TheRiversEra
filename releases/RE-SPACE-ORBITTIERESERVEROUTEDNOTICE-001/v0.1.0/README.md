# OrbitTieReserveRoutedNotice v0.1.0

**Confirmation can be late because of its route, even when it is sent on time.** In the controlled space-energy fixture, a notice scheduled at slot 0 and delivered through the first available forward slot eliminates the need for reverse transfer at storage cost 5. The same anticorrelated contract information on the reverse route instead requires reverse transfer at cost 5, or storage cost 7 if reverse rating is unavailable. Putting both confirmation components on that slower route does not help. With the components on different routes, sending them at slot 1 still reaches the cost-five no-reverse design; sending at slot 2 does not. All costs, routes and calendars are synthetic.

The model fixes known physical rows, lossless cyclic energy stores and directional transfer bounds. Each abstract notice carries one exact contract lag. A notice with route 0 or 1 becomes available at the first forward or reverse availability flag at or after its send time. Route 2 is dedicated and delivers at its send slot, and −1 means no notice. Slots are zero-indexed; a delivery recorded at horizon length means absent. Notice transport depends on the availability flags, not installed energy rating: a zero power-transfer allowance does not itself block this abstract notice. No real communications topology or flight infrastructure is prescribed.

```sh
python -I -B tie_reserve_routed_notice.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Exact backward viability refines history classes as delivered components become observable. It imposes the maximum live floor on shared actions and never exposes future route recovery. The independent forward checker updates notice arrivals online and exhausts local generation, transfer and inventory moves, comparing 96 exact frontiers over 1,536 capacity/rating choices. It also checks the reported delivery slots and sharp latest-send contrast. Unlike the preceding ReserveDisclosure study, a send time need not equal a receipt time; this matters even with deterministic routing and perfect delivered values.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
