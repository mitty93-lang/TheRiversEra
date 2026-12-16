# CommonQuota v0.1.0

CommonQuota chooses an optional-work plan that can be repeated unchanged even when the solar profile switches from orbit to orbit. Give it the mandatory power draw, the permitted work choices and minimum service quotas for each orbit, and the possible generation profiles. It returns a schedule with certified reward and an upper bound on what any fixed schedule can deliver.

```sh
python -I commonquota.py NASA-TIMING.json
python -B -m unittest -v test_commonquota
```

Slots define duration, mandatory draw and alternatives with extra draw, quota credits and reward. Each profile specifies generation and retention for the same slots. The operator picks one fixed menu before an arbitrary sequence of profiles, not separately after learning the next one. Mandatory draw stays on. Both grids contain the exact usable capacity. Pessimistic downward rounding witnesses a common storage reserve; optimistic upward rounding supplies a bound on what the exact segment model could achieve. If they agree, the reward is exact for the submitted menu and model. If no menu passes the pessimistic check but one survives the optimistic check, output preserves that uncertainty rather than declaring infeasibility.

Run `python -I commonquota.py SWITCH-EXAMPLE.json` for the two-slot demonstration where the individually sustainable plans fail after switching: one profile ends with too little energy for the next profile's early deficit. In the illustrative 55-minute/35-minute orbit, the common plan earns 19 points and delivers 1.4985 MJ of optional work across either profile, down from 22 points and 1.7175 MJ when the nominal profile can be assumed to repeat. [NASA's historical paper](https://ntrs.nasa.gov/citations/20050192330) supplies the timing only; power, retention and quotas are declared examples. This is not a flight model or an adaptive scheduler.

Six tests include a direct finite-state oracle across 72 integer cases, a separately feasible but jointly failing switch, rate rejection, coarse-grid uncertainty, and archived CLI replay.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT license.
