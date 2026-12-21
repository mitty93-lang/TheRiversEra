# Expandable Möbius Storage · Rev B

**Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC**

Rev B extends the Rev A edge-encoded Möbius strip into a cartridge library. Each half-twisted cartridge presents two address runs past one fixed head. Add cartridges to grow capacity without renumbering existing data. The architecture has no fixed cartridge count; usable capacity grows with installed media. The offline host controller is included. Its SQLite store models cartridge insertion and data persistence on the host filesystem.

## Quick start

Requires Python 3.9+ and the standard library. Addresses and cartridge IDs are hexadecimal, without a prefix.

```sh
python3 mobius.py lab.db init
python3 mobius.py lab.db add 0
python3 mobius.py lab.db add 1
printf 'Möbius storage block' > payload.txt
python3 mobius.py lab.db locate 30
python3 mobius.py lab.db write 30 payload.txt
python3 mobius.py lab.db read 30
```

Address `30` (48 decimal) maps to cartridge 1, edge A, station 0. Reading emits exact stored bytes. An absent cartridge or unwritten block returns an explicit error.

[Engineering design](DESIGN.md) · [Data path diagram](mobius-data-path.svg) · [Attribution license](LICENSE-SYNTHICSOFT-ATTRIBUTION)

The package contains Rev B source and design files. [Rev A mechanical CAD, printable coupon, assembly and reader drawings](https://github.com/mitty93-lang/TheRiversEra/tree/0a046ef0b9e51d5c218ddff66ab56e32ff4c0f0c/projects/mobius-storage-medium) provide the unchanged physical baseline.
