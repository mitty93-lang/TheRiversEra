# TerraCore Ledger v0.1.0

**The Rivers Era · Environmental measurement · RE-SOIL-001**

Turn weighed soil-core samples into a field-ready table of bulk density and water content. Use it to check your lab calculations, compare groups of samples, or find measurements that conflict with your assumed pore space. Everything runs locally.

**Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.**

## Use it

Extract the ZIP, then run with Python 3.10+:

```sh
python terracore_ledger.py usda-example.csv
python terracore_ledger.py sample-batch.csv
python -m unittest -q
```

Start from the CSV header in the example. Supply a unique core ID, a group, measured core volume in cm³, and net wet mass in grams. For a weighed whole core, supply net dry mass. For a subsample, leave whole-core dry mass blank and provide the wet and dry weights of a representative subsample. Remove container tare before entering any mass. Particle density is optional and is used only to estimate porosity and air-filled porosity; the tool does not presume a mineral-soil value when none is supplied.

Bulk density is dry mass divided by the measured sampling volume, with no adjustment for stones or compaction. Gravimetric water content is water mass per unit dry soil mass. Volumetric water is water volume per unit soil-core volume; water density defaults to 1 g/cm³. Group reports pool masses and volumes instead of averaging each core's fractions. These are measurements and pooled quantities, not prescriptions for irrigation or a soil diagnosis.

Exit 0 means all rows computed with no flagged pore inconsistency. Exit 1 still produces results but identifies an inferred pore-space conflict and withholds the contradictory air fraction. Exit 2 means the input is invalid and produces no report.

## Reference and validation

The [USDA-NRCS Soil Bulk Density, Moisture, and Aeration guide](https://www.nrcs.usda.gov/sites/default/files/2022-10/Soil%20Bulk%20Density%20Moisture%20Aeration.pdf#page=6), tables 2–4, provides the worked data: 485 g net wet core mass, 321 cm³ core, 34 g wet and 27 g dry subsample. The CLI reproduces bulk density 1.20 g/cm³ and gravimetric water 0.259 g/g (rounded), with volumetric water 0.3111 cm³/cm³ before worksheet intermediate rounding. The second CSV is an illustrative measured-input format, not field-collected data. Its pore-conflict case is deliberate.

See the included JSON outputs and test record. Rebuild with `python package.py rebuilt.zip`. Original source is MIT; external reference retains its own terms.
