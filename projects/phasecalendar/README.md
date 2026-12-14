# PhaseCalendar v0.1.0

Convert a saved annual US Naval Observatory Moon phase archive into a local iCalendar file for planetarium staff, educators, and archive users. The converter checks ordering and phase continuity and outputs precise minute labels in UTC calendar syntax with stable event identifiers. It writes only stdout and never opens a calendar, sends an invite, or forecasts viewing conditions.

Run with Python 3.10+: `python -B phasecalendar.py usno2024.json > lunar.ics`. This release contains the exact [USNO 2024 annual JSON](https://aa.usno.navy.mil/api/moon/phases/year?year=2024) with 50 entries and the deterministic output. Four September event times agree with the [separately rendered official USNO table](https://aa.usno.navy.mil/calculated/moon/phases?date=2024-08-31&format=p&nump=8&submit=Get+Data). The two interfaces are from the same publisher and are not separate astronomical measurements. File construction uses UTC DATE-TIME and CRLF conventions from [RFC 5545](https://www.rfc-editor.org/info/rfc5545/). Pass an annual JSON export from the [USNO API](https://aa.usno.navy.mil/data/api.html); the UTC calendar preserves the source's Universal Time labels to their minute of precision.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. USNO credited for source data. See LICENSE and NOTICE.
