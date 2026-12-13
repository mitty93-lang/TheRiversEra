# ReverbBudget v0.1.0

**The Rivers Era · Room acoustics · Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC**

Estimate how long sound takes to decay by 60 dB in a rectangular room, then compare an acoustical surface treatment against band-specific targets. Enter six surfaces with absorption by frequency band. The tool returns Sabine and Eyring estimates and the minimum modeled replacement area to meet every declared target, or identifies the bands that cannot reach their target within the allowed area. No dependency or network required.

## Quick start

```sh
python reverbbudget.py example-reference.json
python reverbbudget.py example-treatment.json
python -m unittest -q
```

Python 3.10+. The reference case yields 0.55517 seconds, rounding to 0.56, for 1,200 m³ and 348 m² equivalent absorption. A separate illustrative three-band case meets the 500/1,000 Hz targets with 16.9064 m² of ceiling treatment under the Sabine model. At that area, modeled RT60 is 0.6275 s at 500 Hz and 0.55 s at 1,000 Hz. This is a simplified worksheet result, not a measured room. See [expected example output](EXAMPLE-RESULT.json).

## Input and method

- `dimensions_m` are [length, width, height]. `bands_hz` is a sorted list of unique integer frequency labels.
- Define `floor`, `ceiling`, `wall_l_1`, `wall_l_2`, `wall_w_1`, and `wall_w_2` in `surfaces`. Each is an object mapping every frequency label to a dimensionless 0–1 coefficient. The area of each is derived from the geometry.
- Optional `treatment`: select one surface and enter available area in m², `sabine` or `eyring` as the decision model, one or more band targets in seconds, and the replacement coefficient for each band. Treatment may not reduce absorption in any declared band. Replaced area is subtracted from the existing material when adding replacement absorption.
- Equivalent absorption A is the sum of each surface area times its coefficient. Sabine gives 0.161V/A. The Eyring estimate uses the mean absorption a=A/S and gives 0.161V/(-S ln(1−a)). For zero absorption, reports are null as there is no finite decay in this model. Eyring tends to zero at perfect absorption; that mathematical limit is not a measured RT60.
- The tool inverts the selected equation to find required absorption per target band, divides each deficit by the gain per treated square meter, and chooses the largest required area if it fits. Otherwise it evaluates the largest allowed area and lists blockers. Infeasibility is reported as data; malformed input exits 2.

## Qualification and limits

The [Montana State University EELE 217 worked example](https://ougfc.montana.edu/rmaher/eele217_fl18/sabine_calc_example_FL18.pdf) supplies the room dimensions and hypothetical coefficients for the reference check. Its demonstration is unbanded; the editable example uses 500 Hz only as a label. The independent [Georgia State University HyperPhysics treatment](https://www.hyperphysics.phy-astr.gsu.edu/hbase/Acoustic/revmod.html) describes the mean-absorption Eyring model. Inputs in the multiband example are assumptions; do not treat them as product specifications.

Both formulas assume a diffuse sound field. The tool omits room modes, atmospheric absorption, irregular geometry, furniture, people, directional reflections, treatment mounting effects, and acoustic isolation. It does not establish code compliance or predict listener experience. Use measured band coefficients from the intended installation and actual acoustic measurements where needed.

Original source and example files are MIT. Rebuild with `python package.py ../ReverbBudget-v0.1.0.zip`.
