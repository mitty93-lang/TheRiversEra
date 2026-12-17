# OrbitTieReserveTimedDelivery v0.1.0

**Two experiments can lose the same efficiency for one slot and require different storage.** Under the same synthetic B-first reserve agreement, halving forward delivery in slot 1 raises the least storage price to 7 and requires sent-energy ratings (2,1). Moving that exact loss to slot 2 preserves price 5 with ratings (1,1). If its time is only known to be one of slots 1 or 2, the robust frontier still starts at price 7. If it can be slot 2 or 3 instead, price 5 is attainable. The A-first control stays at price 5 and no transfer in each matched case.

Each scenario has the same integer energy state model, directional rational efficiencies, exact floor-rounded delivered energy and one isolated low-efficiency slot. The site sees the current loss condition and actual directional tie health, with no foreknowledge of a later low slot. The condition is declared observable even in a slot when the tie is inactive. A scenario also includes the selected contiguous tie outage or no tie outage. Because both dates are fixed before control, the two scenario menus are checked jointly under a common initial inventory and nonanticipative actions. Reserve requirements, physical rows and sustained healthy-slot windows are unchanged.

```sh
python -I -B tie_reserve_timed_delivery.py EXAMPLE.json
python -B -m unittest -v
sha256sum -c SHA256SUMS
```

Backward exact inventory viability uses the current sending/receiving equations and refines available history classes by the loss flag. In a shared class it intersects future branches before selecting actions. The independent forward checker tracks the outage clock and observed efficiency online, uses exact integer division for delivered energy, and enumerates 120 complete timing frontiers across 4,320 storage/rating choices plus the worked matched controls. Unlike constant-efficiency ReserveDelivery, this isolates placement and uncertainty of equal-count losses. All results are synthetic and scoped to the stated slot/rating menus, not physical telemetry or assurance.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
