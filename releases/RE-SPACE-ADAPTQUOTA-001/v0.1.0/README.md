# AdaptQuota v0.1.0

AdaptQuota selects an optional-work menu after the next full orbital power profile is known. Each menu must still satisfy the declared service quotas and preserve mandatory electrical load. The result certifies a reward for every admitted profile sequence and gives one menu per profile at a certified starting energy.

```sh
python -I adaptquota.py EXAMPLE.json
python -B -m unittest -v test_adaptquota
```

Use the same input as CommonQuota: a repeated sequence of slots with mandatory power, optional menu choices, service credits and rewards; an energy grid and storage limits; and alternative whole-orbit generation/retention profiles. At the orbit boundary, the profile is revealed before the menu is selected. A simultaneous unknown profile requires the earlier fixed-policy CommonQuota, not AdaptQuota.

For a candidate reward, each profile's available menus define the greatest ending energy as a function of starting energy. The method looks for a common state that survives every profile under at least one menu meeting that reward and all quotas. Downward rounding certifies an achievable policy; upward rounding provides an outer bound. Since transitions preserve energy order, the menus recorded at the certified threshold are safe for higher starting energy, too. Equal reward bounds certify a mathematical optimum only within the declared segment model.

In the paired sunlight example there is no storage: if sunlight is known to arrive in the first slot, do the work then; if it will arrive in the second, defer to that slot. Each adaptive menu earns five points, but no fixed menu achieves the quota across both profiles. The illustrative 55-minute/35-minute case returns 19 points with either method: knowing the profile first does not always improve the guaranteed reward. [NASA's historical paper](https://ntrs.nasa.gov/citations/20050192330) supplies timing only. Generation, loads, retention and work menus are declared examples; no forecast or flight qualification is implied.

Six tests include 243 independently enumerated finite-state games, an adaptive feasibility counterexample, a no-gain comparison, and exact CLI output.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT license.
