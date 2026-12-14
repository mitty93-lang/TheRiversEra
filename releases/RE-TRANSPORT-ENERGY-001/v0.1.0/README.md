# MixMileage v0.1.0

MixMileage compares liquid fuel use for a chosen trip on the basis of published city and highway labels. Enter distance and the fraction driven in the city; it calculates fuel used in each segment, total U.S. gallons, mixed MPG and litres per 100 km. It also checks whether a published combined rating is consistent with rounding of the underlying city and highway ratings.

```sh
python -B mixmileage.py epa-corolla-2020.csv --city-fraction 0.70 --miles 1000 --require-label-consistency
python -B -m unittest discover -v
```

The CSV schema is shown in the supplied fixture. Use one row per configuration, not just one per model name. The inputs are whole-number U.S. MPG label values for gasoline or diesel; electric and mixed-fuel energy equivalents are rejected. The trip estimate adds gallons from each segment before dividing total distance. That implements the harmonic method described by the [EPA Automotive Trends Report](https://www.epa.gov/system/files/documents/2026-02/420r26001.pdf#page=101). The equal-distance 20/30 MPG worked example yields 24 MPG rather than the misleading arithmetic 25 MPG.

The bundled four records transcribe the city, highway and combined fields from the official [DOE/EPA 2020 Fuel Economy Guide, printed page 17](https://fueleconomy.gov/feg/pdfs/guides/FEG2020.pdf#page=19). Configuration labels were shortened but numeric label values are unchanged. Under a 1,000-mile 70%-city scenario, the 2.0L automatic example yields 33.243968 MPG and 30.080645 U.S. gallons. Each original combined rating falls within the range permitted by rounding for the EPA 55/45 mix; this check does not certify an official rating. Direct independent Decimal calculations match all four consumption results.

`--require-label-consistency` writes JSON and returns exit 1 on a label inconsistency. Invalid inputs exit 2. This models the supplied label rates; actual trip fuel use depends on conditions and driving. It does not recommend a purchase, predict cost, or model hybrid battery use.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT code. U.S. Department of Energy and Environmental Protection Agency credited for the source ratings.
