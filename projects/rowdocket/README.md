# RowDocket v0.1.0

Before handing a CSV to a data workflow, check whether rows have consistent field counts and where a quoted, multiline record actually starts and ends. RowDocket returns a file fingerprint and a line-range map. Fields themselves stay out of the report.

    python -I -B rowdocket.py EXAMPLE.csv

Use Python 3.10+; no install or network. The example has three three-field records in four physical lines. Attach the JSON report to your import or preservation notes. The digest identifies the original file, not a rewritten copy. Invalid input returns exit 2 with a structural error and no partial JSON; try INVALID.csv for the failure workflow.

The UTF-8 archival profile accepts optional final CRLF, requires CRLF between records, preserves quoting and accepts CR/LF inside quotes. It rejects BOM, nonrectangular rows and unsupported control characters. First line is a logical record, regardless of whether your data uses it as a header. The bounded profile processes up to 2 MB and 25,000 records; it reports structural findings and preserves the source data and supplied field values.

Primary source and specimen: adapted from [RFC 4180 §2](https://www.rfc-editor.org/rfc/rfc4180.html#section-2), points 1, 6 and 7. The [Library of Congress format description](https://www.loc.gov/preservation/digital/formats/fdd/fdd000323.shtml) explains the archival context.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
