# HeatRateLedger v0.1.0

Compare archived electricity-generation heat rates within each consistently defined series. HeatRateLedger converts Btu input per net kWh to EIA's apparent efficiency percentage and reports exact year-over-year percentage-point changes. It leaves a change blank when the immediately preceding year is absent.

Run `python3 -I -B heatrateledger.py EXAMPLE.json`. Supply [year, series key, Btu per net kWh] rows with integer rates. Use a separate key when source definitions or measurement bases change. No averaging of different fuels, operating advice, emissions estimate or plant-level analysis is performed. Duplicates and invalid rates exit 2 with no JSON.

The fixture selects the 2022–2024 coal, petroleum, and natural-gas values from [EIA Electric Power Annual, table 8.1](https://www.eia.gov/electricity/annual/html/epa_08_01.html); these are aggregate historical figures. The [EIA heat-rate FAQ](https://www.eia.gov/Tools/faqs/faq.php?id=107&t=7) uses 3,412 Btu per kWh and provides worked inputs 7,500 and 10,500. The program keeps exact conversion fractions rather than the rounded FAQ percentages. Independent tests use the inverse energy identity and rational change calculation.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT; EIA numerical data attributed above.
