# CuePace v0.1.0

**The Rivers Era · Accessibility · RE-ACCESS-003**

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## About

CuePace helps educators and caption editors find sections of a WebVTT file that
read too quickly, stay on screen too briefly, wrap onto too many lines, or
overlap. It runs offline against the caption file you choose, preserves the
original, and reports the line number and a reason for each finding. Use it
while editing course videos, public meetings, tutorials or conference recordings.
The MIT-licensed code and reproducible example let an editor or publication team
inspect the scoring rules and rerun checks without exporting private transcripts.

## Start here

Use Python 3.10+. Extract the ZIP, open a terminal in the extracted folder, and run:

```sh
python cuepace.py example.vtt --summary
python cuepace.py example.vtt --profile middle
python -m unittest -q
```

The example has three cues. Line 9 displays 18 words in 750 ms (1,440 wpm),
overlaps the preceding cue by 250 ms, and exceeds the default line-length
threshold. The JSON report includes per-finding timing and rules and distinguishes
the union of caption-covered time (7,500 ms) from summed cue time (7,750 ms).

## Set editorial thresholds

`--profile lower|middle|upper` selects 130, 140 or 160 words per minute;
`--wpm` overrides those choices. The default is `upper`, following the upper
educational media recommendation in the DCMP reference. Use `--max-cpl`,
`--max-lines`, `--min-ms` and `--max-ms` to adjust house rules; their separate
defaults are 42 normalized Unicode code points, 2 lines, 1,000 ms and 7,000 ms.
Those house rules are local defaults, not a claim of conformance to another
standard. Time comparisons use integer milliseconds; one cue ending exactly when
the next begins does not overlap. `--strict` exits 1 for any finding, while 2
means unreadable input, invalid structure or invalid options.

## Input and scope

WebVTT files must be UTF-8 and no larger than 4 MiB. The tool reads up to
100,000 time-ordered cues and handles identifiers, position settings,
leading style and region blocks, and comments. Text is interpreted for
counting, never rendered; tags and timing markers are omitted, and visible
punctuation/entities count toward line length. Counts use separated word
tokens and are best suited to English-like spacing. Line length counts
characters after NFC normalization, not physical screen width. Overlaps
may be intentional speaker layers. CuePace does not check caption accuracy,
placement against video, speaker identification, or synchronization against
audio; review those directly.

## Evidence

- [W3C WebVTT: cue timing and text format](https://www.w3.org/TR/webvtt1/)
- [Described and Captioned Media Program: Captioning Key presentation rate](https://dcmp.org/learn/captioningkey/601)
- [Exact sample JSON](EXAMPLE-RESULT.json) and [test evidence](TEST-RESULTS.txt)
