# ATHOS MatrixRelations Workbook v0.2.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | The Rivers Era, ATHOS Math and Geometry Tranche 4

MatrixRelations is a complete educational rational linear algebra workbench. Students can inspect exact rank, dependencies, row and column bases, the row-operation certificate, determinants, inverses and multiple simultaneous right-hand-side worksheets. It shows a particular solution and homogeneous basis for compatible systems or an exact left-null witness for an inconsistent system. It works entirely offline using standard Python rational arithmetic.

## Quickstart

Extract, then run Python 3.10+:

```sh
python -B matrix_workbook.py workbook-example.json
python -B matrixlab.py example.json
python -B -m unittest discover -v
```

The three-by-four example has rank 2, right nullity 2 and left nullity 1. The first right-hand-side column has an affine family of solutions; the second is inconsistent. The output gives the actual operation sequence, reduced row-echelon form and the exact row-transform matrix E satisfying EA=R. The original rank/dependency entry point and fixture remain intact.

## Worksheet and results

Set matrix to a rectangular array of 1–16 rows and columns. Entries are integers or quoted fractions/decimals (32 character limit; no exponential literals). Optional rhs is a rectangular array with the same number of rows as matrix. Each RHS column is a separate system. Indices are zero-based. The input SHA-256 identifies the submitted worksheet.

- rank, nullity, pivot/free column indices, independent right/left null vectors
- actual independent original columns and nonzero reduced rows
- RREF, elementary row operations and composed row-transform certificate
- determinant and inverse for square matrices; null inverse for singular or rectangular matrices
- consistent systems with particular solution and homogeneous basis; rejected systems include a witness w for which wA=0 but wb is nonzero.

The workbook verifies its row-transform product and compares RREF and pivots against the original MatrixRelations solver. All solutions and inverse products are checked with exact fractions. The complete expected sample report is WORKBOOK-EXPECTED.json. Tests compare 729 original ternary 2×3 cases and 81 new ternary 2×2 cases against independent determinant/rank references, including inconsistent systems and rational inputs.

This small bounded classroom numerical worksheet has no network, physical, or deployment functions. It is not a cryptographic solver. The original tool remains under its historical MIT grant; see LICENSE-LEGACY-MIT, NOTICE-LEGACY and the exact additional first-party LICENSE-SYNTHICSOFT-ATTRIBUTION.

