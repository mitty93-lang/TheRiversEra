# QuotaLoom

Split a fixed number of indivisible units, such as workshop time slots, among weighted categories. QuotaLoom prints each category's exact fractional quota, initial whole-unit floor, and any extra unit it receives. It conserves the total without floating-point rounding.

Run `python -B quota.py example.json` from the extracted folder. Run `python -B -m unittest -v` to verify. 

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
