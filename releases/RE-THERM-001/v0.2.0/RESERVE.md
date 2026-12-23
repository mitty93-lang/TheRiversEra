# HeatBuffer finite service reserve
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

Given a fictional multi-day heat-power schedule with interval retention,
charge/delivery rate limits and a desired ending stock, calculate the
smallest initial thermal stock that fulfills every modeled delivery.
Backward propagation in exact rational arithmetic inverts each monotone
stock interval, treating maximum capacity and zero retention explicitly.
A full forward replay tests both the minimum and a smaller starting stock.
Infeasibility is checked at full initial capacity. This adds a finite
service requirement to the prior periodic equilibrium and startup study.

    python -B heat_reserve.py reserve-example.json
    python -B -m unittest -v test_heat_reserve test_heat_startup

Illustrative 540 Wh store: minimum initial stock 200 Wh, zero unmet modeled
demand and terminal stock 60 Wh. 4,104 independent forward service cases
and 4,860 legacy startup comparisons passed in six focused tests.
Inputs use the existing bounded fictional HeatBuffer accounting; no real
material specification, heating safety or installation qualification.
Private candidate; parent SHA-256
8abdc317d197a9b1d4d28a1895d6116ee90666e9ad2c42d2a92c2a98676f924f.
