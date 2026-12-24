# ContrastWeave v0.1.0

**The Rivers Era · Accessibility engineering · Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC**

Run directed contrast checks on your design-system tokens before shipping a theme. Define which text and visual indicators actually appear over which surfaces; ContrastWeave resolves those pairings in the default theme and each override, applies the selected WCAG 2.2 contrast threshold, and reports the unrounded comparison and a readable ratio. Use the offline JSON CLI for review or a CI gate. Python 3.10+, no dependencies or network.

## Quick start

```sh
python contrastweave.py example.json
python contrastweave.py example.json --fail
python -m unittest -q
```

The example checks five pairs in two themes. The default theme has two failures; the night theme has none. One intentionally borderline pair displays **4.50:1** but has an unrounded ratio of **4.4988045853:1**, below the 4.5:1 requirement. The exit code is 1 only when `--fail` is set and a pair fails. Invalid input exits 2 without emitting a result. See [expected JSON](EXAMPLE-RESULT.json).

## Manifest

- `tokens`: values in `#RRGGBB` or `#RRGGBBAA`, mapped by reusable token name.
- `pairs`: each has a unique `id`, a `foreground` token name, a `background` token name, and a `rule`. A translucent background requires an explicit opaque `canvas` token underneath. Foreground is composited over the effective background.
- `themes` (optional): named dictionaries overriding only declared tokens. The default identity is reserved and checked first. All pairs are checked in every theme.
- `rules`: `aa-text` 4.5:1, `aa-large-text` 3:1, `aaa-text` 7:1, `aaa-large-text` 4.5:1, or `aa-nontext` 3:1. The reviewer chooses the applicable category; the tool does not classify content. Input is capped at 1 MB, 512 tokens, 2,000 pairs and 16 override themes.

## Evidence and limits

The implementation uses the [WCAG 2.2 definitions of contrast ratio and relative luminance](https://www.w3.org/TR/WCAG22/#dfn-contrast-ratio), the [unrounded contrast guidance for SC 1.4.3](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html), and the normative thresholds for [enhanced text](https://www.w3.org/TR/WCAG22/#contrast-enhanced) and [non-text](https://www.w3.org/TR/WCAG22/#non-text-contrast). The tests verify the normative black/white 21:1 and identical-color 1:1 endpoints, the sRGB transfer branches, the unrounded gate with a near-threshold fixture, and known alpha-equivalent opaque colors. The manifest and reported pair checks are illustrative rather than a survey of actual websites.

ContrastWeave evaluates only the specified simple sRGB stacks, using source-over mixing in encoded sRGB followed by WCAG luminance conversion. It does not render browser pixels, discover actual adjacency, check keyboard or focus behavior, infer exemptions, handle gradients or filters, or certify WCAG conformance. Check rendered screens and all other relevant success criteria separately.

Original code and example: MIT. From this folder, rebuild the archive with `python package.py ../ContrastWeave-v0.1.0.zip`.
