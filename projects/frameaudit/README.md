# FrameAudit v0.1.0

FrameAudit checks coordinate handoffs between survey, GIS, and geoscience teams. It converts WGS 84 latitude, longitude and ellipsoidal height to Earth-centered Cartesian XYZ and back, or audits both coordinate encodings in a single CSV delivery. Audit output preserves point IDs, records component residuals, and distinguishes likely swapped-angle or kilometer-versus-meter errors from unexplained mismatches. The audit reports findings for explicit review while preserving the original delivery.

```sh
python -B frameaudit.py audit epsg-control.csv --strict
python -B -m unittest discover -v
```

For a geographic file use `id,latitude_deg,longitude_deg,ellipsoidal_height_m` and mode `forward`. For a Cartesian file use `id,x_m,y_m,z_m` and mode `inverse`. To compare both representations put all six coordinate fields on each row and use mode `audit`. The default residual gate is 0.02 m; change it with `--tolerance-m` to match a documented handoff. The JSON retains the input SHA-256. Strict mode emits the report and exits 1 if any row needs review; malformed files exit 2. At a pole the inverse longitude is null because the point does not define a unique longitude.

The tool converts geographic EPSG:4979 and Cartesian EPSG:4978 using [IOGP EPSG Guidance Note 7-2, §4.1.1 / method 9602](https://www.iogp.org/bookstore/wp-content/uploads/sites/2/woocommerce_uploads/2017/01/373-07-02.pdf#page=109). The test fixture transcribes IOGP's published benchmark and identifies its source; only the field representation was changed. Its published Cartesian coordinates are rounded to millimeters, and the demonstrated residual is 0.511 mm. An independent Bowring inverse and round trips check 252 controls across hemispheres, heights and near-polar latitudes. Separate negative controls detect swapped columns, kilometer values and invalid points.

This is a same-ellipsoid representation check; it does not transform NAD83 to WGS 84, correct datum epochs, or convert gravity-related elevations to ellipsoidal heights. A small number means the two representations are consistent, not that the underlying position was measured accurately. That distinction makes it useful for reproducing and auditing a delivery without conflating it with a field survey.

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT license for original code. IOGP credited for the documented control.
