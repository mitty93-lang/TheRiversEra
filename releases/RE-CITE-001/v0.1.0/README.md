# CiteGate v0.1.0

CiteGate is an offline DOI metadata gate for scholarly release and evidence packages. A research engineer enters the title, publication year, registry type and publisher they intend to cite, and provides saved public DOI records. CiteGate attaches a digest to the evidence and reports changes, missing entries, conflicts and unused metadata so a reviewer can catch mistakes before a report ships.

```sh
python -B citegate.py claims.json crossref.json datacite.json --strict
python -B -m unittest discover -v
```

Save records from the [Crossref REST API](https://www.crossref.org/documentation/retrieve-metadata/rest-api/) or the [DataCite Public REST API](https://support.datacite.org/docs/api), then provide one record per DOI. Start with the included claims JSON shape. Registry type labels are compared as recorded, not mapped across agencies. Case and whitespace in titles, type and publisher do not cause a mismatch; spelling and year differences do. Strict exit codes: 0 matched, 1 needs review, 2 malformed input. The program performs no network requests, writes no files unless the operator redirects stdout, and never submits a citation. A metadata match does not verify the cited claims, authorship, rights, or peer review.

Two authentic reduced metadata snapshots are included: [USGS report through Crossref](https://api.crossref.org/works/10.3133/sir20235108) and [UCI dataset through DataCite](https://api.datacite.org/dois/10.24432/C5RK5G). Both match four fields, giving eight comparisons. Fixtures preserve the required registry schema and metadata while excluding abstracts, contact information and other unused fields. Tests also exercise an incorrect year, missing metadata and duplicates.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT code; Crossref, DataCite and the public metadata depositors are credited for the registry data. Open publication lets researchers inspect exactly which metadata passed and reproduce the receipt from the included inputs.
