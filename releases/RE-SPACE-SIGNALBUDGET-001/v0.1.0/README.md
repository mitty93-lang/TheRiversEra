# SignalBudget v0.1.0

Which demonstrated improvements to an orbital power observation system are worth their cost, when the resulting flight-work policy must still meet hard scheduled credit deadlines? SignalBudget extends AmbiguQuota's one-at-a-time sensitivity to all feasible portfolios of proposed profile–label clarifications. It compares their guaranteed rewards under a declared resource budget.

A clarification is conditional: an admissible pair may be removed only if independent project evidence establishes that it cannot occur. The program requires a caller-provided evidence label and records it in the selected portfolio. It does not read, validate, or manufacture that external evidence. Treat synthetic evidence labels as illustrative only.

## Results

In the synthetic zero-storage case, no clarification yields 6 guaranteed points. Either unit-cost clarification alone still yields 6; both together cost 2 and yield **10**. The two independent bottleneck labels explain the nonadditivity: eliminating only one ambiguity leaves the other limiting the common guarantee. Every portfolio obeys the same mandatory energy demand, reserve, rate limits and first-slot credit deadline. A portfolio that would remove every possible label for any true profile is inadmissible.

The timing-only comparison uses approximate 55-minute sunlight and 35-minute eclipse from [NASA's historical ISS battery-life study](https://ntrs.nasa.gov/citations/20050192330). The rest of the scenario, including subwindows, generation, storage, workloads, deadlines, and observation evidence labels, is synthetic. All four candidate portfolios yield 18 points, so the tie-break selects the zero-cost baseline. The numbers are not spacecraft performance or hardware readiness.

## Method and reproduction

Enumerate the finite portfolios within budget and invert their remaining possible profile–label pairs. For each menu and observation label, evaluate the worst ending charge over every compatible profile. A common initial charge returned by all labels certifies arbitrary repeated admitted profiles and labels. The earliest credited actions must respect their prefix deadlines, independent of which clarification portfolio was chosen. Use monotone charge maps and outward floor/ceiling grids: maximizing feasible lower reward over all portfolios gives an achievable plan, and maximizing upper reward gives a robust outer constraint; equal endpoints certify the exact optimum of the declared model. A deterministic lower-witness tie-break favors fewer costs, then lexical clarification IDs.

Python 3.10 or newer, standard library only. Run `python -I signalbudget.py EXAMPLE.json`, `python -I signalbudget.py NASA-TIMING.json`, and `python -B -m unittest -v`. Add `clarifications` rows (id, profile, label, cost, evidence) and integer `budget` to the AmbiguQuota input. At most eight clarifications, sixteen signal incidences and a bounded menu/grid workload are accepted. Seven tests include 972 independent direct state games and 2,430 explicit portfolio outcomes, strict nonadditivity, unsupported profiles, credit deadlines, invalid declarations, NASA timing and byte-exact isolated CLI output.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT; retained earlier orbital-energy dependency attribution.
