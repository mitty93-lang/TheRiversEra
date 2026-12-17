# OrbitTieReserveDelivery v0.1.0

**Loss in opposite directions does not have the same storage consequence.** For the fixed B-first reserve agreement, with lossless delivery the cheapest storage costs 5 and needs sent-energy ratings (1,1). If only reverse delivery halves, cost 5 remains feasible with ratings (1,2). If only forward delivery halves, raising both rating menus through 3 cannot preserve cost 5; cost 7 and ratings (2,1) become the cheapest option. With A-first on identical physical rows and both tested directional outage calendars, cost 5 needs no transfer under all four efficiency settings.

The model treats slots as equal-length, storage and sent transfer as integers, and delivered energy as floor(efficiency × sent amount). This explicit integral underdelivery is an assumption, not a universal physical loss law. Each direction has its own rational efficiency and nameplate sending menu. It is forbidden to send in a direction when the tie is down. Demand is mandatory; local generation can be freely curtailed; one common initial inventory must be restored in every branch. The two site reserve durations, grace and physical rows are held fixed while comparing directional delivery. The finite menu does not establish a result outside the declared ratings, nor does it report hardware or operating conditions.

```sh
python -I -B tie_reserve_delivery.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

For each signed integer dispatch the backward verifier checks the exact local conservation equations using sent and delivered energy separately. It intersects feasible successor inventories across all future observable branches of the current history. A separate forward enumerator tracks online healthy-clock state and uses integer numerator/denominator arithmetic to compute delivered amounts for every generated transfer; it matches 144 exact frontiers and 5,184 defined capacity/rating choices, plus unit-efficiency and matched asymmetric-loss witnesses. This extends ReserveDirectional's static ratings and lossless transfer, rather than repeating the notice-route result.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
