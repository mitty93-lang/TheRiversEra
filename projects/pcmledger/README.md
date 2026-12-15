# PCMLedger v0.1.0

Check the structure and exact duration of an archived PCM WAVE file before ingestion. Reports channels, sample width, sample rate, complete sample frames, data bytes and top-level chunk count without reading or outputting audio samples.

    python -I -B pcmledger.py EXAMPLE.wav

Use Python 3.10+; no external dependencies. The original silent fixture has 48 stereo frames at 48,000 Hz and a padded auxiliary chunk, giving exactly 1/1000 second. Invalid size, padding and layout return exit 2 and no partial report. INVALID.wav has an inconsistent block alignment.

Implements a strict, offline subset: little-endian RIFF, integer PCM format tag 1, 8/16/24/32-bit samples, one format chunk and one top-level data chunk. No RF64, compressed audio, extensible format, trailing bytes, playback or repair. [IBM/Microsoft Multimedia Programming Interface and Data Specifications 1.0](https://mmsp.ece.mcgill.ca/Documents/AudioFormats/WAVE/Docs/riffmci.pdf) defines RIFF chunk layout and WAVE PCM. [Library of Congress preservation notes](https://www.loc.gov/preservation/digital/formats/fdd/fdd000001.shtml) explain the application context.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. See LICENSE and NOTICE.
