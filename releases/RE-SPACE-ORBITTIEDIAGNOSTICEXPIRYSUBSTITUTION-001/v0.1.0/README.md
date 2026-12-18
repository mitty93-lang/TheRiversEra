# OrbitTieDiagnosticExpirySubstitution v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

Compare buying one extra validity tick on each of diagnostics 2 and 4 versus giving grace to diagnostic 2 and speeding diagnostic 4. At expiry six both actions recover exactly the same 66 reference orders, with or without robust timing reports. At expiry five with no reports, two grace changes recover 24 orders, all of which also work with the mixed change; that option recovers six additional orders. At expiry seven both designs work on the same 72 blind or 76 with reports. These results concern exact order sets, not just equal totals.

The independent literal oracle computes both order sets for each expiry/reporting combination and compares exact membership. Diagnostics are identities, not checklist positions. Synthetic primary fixture inherited from the published diagnostic research. Run python -m unittest -v.
