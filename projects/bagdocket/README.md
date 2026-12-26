# BagDocket v0.1.0

Before accepting a dataset handoff, check every listed file against its SHA-256 manifest and compare the observed byte/file count with the sender’s Payload-Oxum. The report contains counts and no payload content. Reads the existing BagIt ZIP in place, using local read-only verification.

    python -I -B bagdocket.py EXAMPLE.zip

Python 3.10+, standard library only. Supply a ZIP with the BagIt 1.0 root at the top level, UTF-8 tag files, exactly covered nonempty data folder, and manifest-sha256.txt. Optional Payload-Oxum is verified if present. The example has 8 bytes across 2 files, reported as 8.2. INVALID.zip has intact payload but the wrong count and returns exit 2 with no partial report.

This is an offline SHA-256 payload review profile, not a general BagIt conformance suite: no fetch, encoded manifest paths, encrypted ZIPs, validation of alternate/tag manifests, or trust claims about the identity of a package sender. ZIPs are limited to 16 MB, 2,048 members and 32 MB declared expanded contents. The fixture uses original demonstration content and the file structure from [RFC 8493 §§2.1.1–2.2.2, 3](https://www.rfc-editor.org/rfc/rfc8493.html).

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
