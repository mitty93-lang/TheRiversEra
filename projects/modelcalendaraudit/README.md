# ModelCalendarAudit v0.1.0

Review daily climate-model coordinates without interpreting them as dates on the Gregorian calendar. This tool decodes exported whole-day offsets, preserves their input order, reports duplicates, and lists missing ranges between the earliest and latest observations.

Run `python3 -I -B modelcalendaraudit.py EXAMPLE.json`. Supply the declared `calendar`, midnight-origin `units` in days since YYYY-MM-DD and integer `offsets`. Supported calendars: 360_day, noleap/365_day, all_leap/366_day. This is an offline JSON audit, not a NetCDF parser or a converter to real-world timestamps. Subdaily coordinates, time zones, years outside 1–9999 and invalid dates are rejected with exit 2 and no JSON.

The [CF conventions 1.13, §4.4](https://cfconventions.org/cf-conventions/release/v1.13.0/cf-conventions.html#calendar) define these model calendars; their 2025-01-31 cannot occur in 360_day. That exact date is the negative reference fixture. The authored control crosses January and February in the 360-day model, explicitly reports February 30 and identifies the missing 28-day interval and duplicate coordinate. A separate oracle takes 1,800 real calendar day steps with leap days removed to check the noleap boundary logic.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
