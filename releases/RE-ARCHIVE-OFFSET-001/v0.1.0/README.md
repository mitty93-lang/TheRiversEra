# OffsetFolio v0.1.0

Museum archive staff and data engineers often receive records written at several local UTC offsets. OffsetFolio turns a batch into canonical UTC, marks which rows refer to the same instant, and retains each original offset token. It preserves up to 18 fractional digits without rounding.

Run with Python 3.10 or later, with no install or network:

    python -I -B offsetfolio.py EXAMPLE.json

Supply a JSON array of timestamp strings; output is JSON in input order, with duplicate groups indexed by one-based row number. December 19 16:39:57 at −08:00 matches December 20 00:39:57Z. The negative-zero offset is recorded explicitly, not rewritten as a numeric local offset. Leap seconds, missing offsets, invalid calendar dates and out-of-range UTC year results are rejected with exit 2 and no partial JSON. No local timezone, daylight-saving guesses or named-zone extensions are applied. To audit a failed workflow run the same command with INVALID.json.

Primary examples: [RFC 3339 §§4.3, 5.6, 5.8](https://www.rfc-editor.org/rfc/rfc3339.html). [RFC 9557 §2](https://www.rfc-editor.org/rfc/rfc9557.html#section-2) updates offset conventions; this implementation retains the source spelling classification rather than assigning a claim about the local time zone.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
