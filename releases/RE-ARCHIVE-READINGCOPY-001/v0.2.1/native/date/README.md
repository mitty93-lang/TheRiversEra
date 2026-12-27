# ArchiveWindow v0.1.0

Keep uncertain archival dates uncertain. ArchiveWindow checks date-only metadata and distinguishes all dates an expression might cover from dates it must cover. An isolated month remains a range of possible dates rather than being converted into an invented first-of-month timestamp.

Run `python3 -I -B archivewindow.py EXAMPLE.json`. Supply a JSON list of year, year-month and year-month-day strings, or closed start/end intervals using those forms. Valid years are 0001–9999. Dates use the proleptic Gregorian calendar. Time of day, unknown or open ends, qualifiers and other EDTF forms are outside this subset. Invalid values exit 2 without JSON.

The [Library of Congress EDTF specification](https://www.loc.gov/standards/datetime/edtf.html) supplies the month-precision example 2004-06/2006-08 and day-precision example 2004-02-01/2005-02-08. ArchiveWindow's possible and guaranteed bounds are derived audit outputs, not additional EDTF syntax. Tests independently enumerate all 899 pairs of dates for a leap-February to March interval to verify its guaranteed core.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
