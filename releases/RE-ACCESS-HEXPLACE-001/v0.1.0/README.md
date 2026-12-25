# HexPlace Cards Studio v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose
Offline elementary base-sixteen place-value paper-card exercise. Two invented digits 0–9,A–F (A=10 through F=15). Left place counts sixteens, right place counts ones. Compute decimal value, reverse the two positions, compare difference, and preserve leading zeros. This is small number-card arithmetic, not byte streams, executable data, color conversion, RGB, rendering, cryptography, security, hardware or operational use.

## Quickstart
Python 3.10+ standard library. Fresh extraction, no setup/network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review emits exact JSON. Open worksheet.txt and answer-key.txt separately from packet. 0A has zero sixteens and ten ones, value 10; A0 has ten sixteens and zero ones, value 160; original minus reverse = -150. 33 stays 51 when reversed; FF stays 255. A leading zero is retained as authored in the card, separate from its numerical value.

## Input and arithmetic
JSON title 1–100 printable chars no outer whitespace, cases list 1–32. Each unique id card-[0-9]{1,2}; card exactly two uppercase base-sixteen digits. Lowercase, prefixes, whitespace, additional symbols, any other length, bool/numbers, extra/duplicate keys, real data rejected. Input bounded16,000 bytes. Original exact int(s[i:i+2],16) expression invoked at fixed index zero on authored card and reversed card. Independently check 16*x+y and 16*y+x. Report contributions, decimal values, signed difference, equality and leading-zero flags. No arbitrary binary data processing.

## Output/replay
Packet contains source.json exact original, report.json exact integer quantities, worksheet.txt literal prompts, answer-key.txt complete results, manifest.json four member hashes. Inert text/JSON only. No browser, printer, database, network, hardware or external effects. Build refuses occupied output; verify reconstructs exact bytes and rejects differences. Exit 0 success, 2 invalid input/output/mismatch. Rebuild at new output from unchanged source if needed. No actual printing/human assessment.

## Qualification and provenance
`python -OB -m unittest -v` four local tests including all 256 two-digit card pairs, explicit repeated-sixteens arithmetic and signed reversal identity (512 numeric references), malformed inputs, literal title, actual native build/replay, occupied output, altered packet and strict regular manifest omission/nonregular guards. `python -OB package.py rebuilt.zip` from clean extraction reproduces exact source archive. See PROVENANCE.md, upstream LICENSE/NOTICE and canonical attribution grant. Prior ContrastWeave unchanged and only exact generic conversion expression included.
