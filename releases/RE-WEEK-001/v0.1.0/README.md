# WeekLedger v0.1.0

Translate ordinary Gregorian dates into ISO week dates and back. WeekLedger catches nonexistent week 53 and explains a common year-end reporting surprise: a January date may belong to the previous week-year. Use it for teaching and checking date labels from files or reports without changing them.

    python weekledger.py 1995-01-01 2020-W53-4
    python -m unittest -v

Week 1 contains January 4 and begins on Monday. The published ISO working-draft example January 1, 1995 maps to 1994-W52-7. The worksheet implements this subset only, with calendar years 1600–9900 and no dates with times or time zones.

[ISO working draft hosted by the Library of Congress](https://www.loc.gov/standards/datetime/iso-tc154-wg5_n0038_iso_wd_8601-1_2016-02-16.pdf#page=17) gives the example and rule. An independent Python calendar oracle checks all 146,097 days in a complete Gregorian cycle. Python 3.10+, no network or dependencies.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
