# ATHOS CommonFactor Cards v0.1.0
Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

## Purpose and workflow
Offline elementary arithmetic lesson with two invented signed integers on paper cards. List their positive common divisors, identify the greatest when one exists, and divide both signed values by that divisor. Distinguish exactly one zero from two zeros: every positive integer divides zero, so there is no greatest positive common divisor of zero and zero. This is bounded toy arithmetic; no geometry, cryptography, actual data, optimization, modelling, operational calculation or hardware.

## Quickstart
Python 3.10+ standard library. Extract fresh; no setup/network.
```sh
python -B studio.py review examples/lesson.json
python -B studio.py build examples/lesson.json lesson.zip
python -B studio.py verify examples/lesson.json lesson.zip
```
Review shows JSON; open worksheet.txt and answer-key.txt separately from packet. For -12 and 18, positive common divisors are 1,2,3,6; greatest 6; divided signed pair -2,3. For zero and -8, common divisors 1,2,4,8; divided pair 0,-1. For zero and zero, list/greatest/divided pair null; native gcd convention 0 explicitly separate.

## Input and method
JSON object title (1–100 printable characters no outer whitespace), cases list 1–32. Each unique id of form card-[0-9]{1,2}, left and right exact signed integers -24..24. No booleans, floats, real records, additional fields, duplicate keys or nonfinite values. Input max16,000 bytes. Native original pure expression uses gcd(abs(x-0),abs(y-0)); independently enumerate positive divisors within toy bounds using integer remainder and check greatest. All operations literal on small classroom numbers only. Neither cryptographic algorithms nor actual factorization tasks are part of this product.

## Output and recovery
Packet contains source.json (exact original), report.json (magnitudes, positive common divisors, greatest where defined, native gcd, zero flags, divided pair), worksheet.txt (literal prompts), answer-key.txt (complete arithmetic results), manifest.json (four hashes). Inert text and JSON only. No printer, browser, network, database or external action. Build refuses occupied output; verify reproduces exact bytes from same source and rejects mismatches. Exit 0 success, 2 invalid input/output or mismatch. To recover rebuild from original source at fresh output. No actual printing or human review tested.

## Qualification and rights
`python -OB -m unittest -v` executes 2,401 exhaustive toy signed-integer pairs with independent multiplication witnesses for divisibility, zero cases, malformed input, literal title, native build/replay, occupied output, altered packet, strict nonregular and omission manifest checks. `python -OB package.py rebuilt.zip` reproduces exact source ZIP from a clean extraction. Exact original fragment/rights in PROVENANCE.md and upstream LICENSE/NOTICE; canonical attribution grant included. LatticeCount remains unchanged and is not bundled.
