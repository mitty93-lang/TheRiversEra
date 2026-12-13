# TetherForge
**RE-SPACE-001 | Space structures | Analytic model + numerical verification**

TetherForge answers one question: what top-to-base area ratio would a constant-stress Earth tether need to carry its own weight from the equator to geostationary altitude? It gives research teams and students a repeatable way to compare materials, safety factors and taper assumptions before studying a complete system.

![The published model's taper curves for T1100G carbon fiber and Zylon HM.](../../assets/tetherforge-taper.svg)

## Compare the cases

At roughly 35,786 km altitude and a strength safety factor of two:

| Fiber-property preset | Nominal tensile strength | Density | Rotating top/base area | Same path without rotation |
| --- | ---: | ---: | ---: | ---: |
| Toray T1100G | 7.0 GPa | 1,790 kg/m³ | 5.69 × 10¹⁰ | 6.04 × 10¹¹ |
| Zylon HM | 5.8 GPa | 1,560 kg/m³ | 2.05 × 10¹¹ | 2.46 × 10¹² |

Rotation lowers the required taper on the same path. In this screening model, it does not bring either preset under a 1,000× cap. These are calculated values based on fiber properties, not measurements of a full-scale tether.

## Releases

[Download v0.1.0 ZIP](https://raw.githubusercontent.com/mitty93-lang/TheRiversEra/d0c3d14101aefba9e2d3eb791e46181e429481b4/releases/RE-SPACE-001/TetherForge-v0.1.0.zip) · SHA-256 `6dee9cb30cdae96e44aa42e4abd00048e8fe561dfcc5b10833b63e29449885ab`.

- [v0.1.0](../../releases/RE-SPACE-001/v0.1.0/README.md): Python CLI, published material inputs, rotating and zero-rotation comparisons, independent numerical check, and source tests.
- [Versioned source](../../releases/RE-SPACE-001/v0.1.0/) · [Provenance](../../releases/RE-SPACE-001/v0.1.0/PROVENANCE.md) · [Programme directory](../../README.md)

**Creator:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
