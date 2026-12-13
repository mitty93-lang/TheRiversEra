#!/usr/bin/env python3
"""Offline caption readability audit for local WebVTT files."""
import argparse
from dataclasses import dataclass
import html
import json
from pathlib import Path
import re
import sys
import unicodedata

MAX_BYTES = 4 * 1024 * 1024
MAX_CUES = 100_000
PROFILES = {"lower": 130, "middle": 140, "upper": 160}
TIME = re.compile(r"(?:(\d{2,9}):)?([0-5]\d):([0-5]\d)\.(\d{3})", re.ASCII)
TIMING = re.compile(r"([^ \t]+)[ \t]+-->[ \t]+([^ \t]+)(?:[ \t]+.*)?")
TAG = re.compile(r"<[^<>\r\n]*>")
WORD = re.compile(r"[^\W_]+(?:['’\-][^\W_]+)*", re.UNICODE)
HEADER = re.compile(r"WEBVTT(?:[ \t].*)?")

@dataclass(frozen=True)
class Cue:
    line: int
    start: int
    end: int
    payload: tuple[str, ...]

def timestamp(value):
    m = TIME.fullmatch(value)
    if not m:
        raise ValueError("invalid timestamp (expected MM:SS.mmm or HH:MM:SS.mmm)")
    h, minute, sec, ms = (int(g or "0") for g in m.groups())
    return ((h * 60 + minute) * 60 + sec) * 1000 + ms

def parse(text):
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if not HEADER.fullmatch(lines[0]) or "-->" in lines[0]:
        raise ValueError("line 1: expected a WEBVTT header")
    if "\x00" in text:
        raise ValueError("NUL not permitted")
    try:
        i = next(pos for pos in range(1, len(lines)) if not lines[pos].strip(" \t"))
    except StopIteration:
        raise ValueError("expected a blank line after WEBVTT header") from None
    if any("-->" in line for line in lines[1:i]):
        raise ValueError("expected a blank line before the first cue")
    cues = []
    while i < len(lines):
        while i < len(lines) and not lines[i].strip(" \t"):
            i += 1
        start = i
        while i < len(lines) and lines[i].strip(" \t"):
            i += 1
        block = lines[start:i]
        if not block:
            break
        first = block[0]
        if first == "NOTE" or first.startswith(("NOTE ", "NOTE\t")):
            continue
        if first in ("STYLE", "REGION") and not any("-->" in b for b in block):
            if cues:
                raise ValueError(f"line {start+1}: {first} must precede cues")
            continue
        # An optional identifier is never interpreted as text.
        j = 0 if "-->" in first else 1
        line_no = start + j + 1
        timing = TIMING.fullmatch(block[j]) if j < len(block) else None
        if not timing:
            raise ValueError(f"line {min(line_no,len(lines))}: expected cue timings")
        try:
            begin, end = map(timestamp,timing.groups())
        except ValueError as exc:
            raise ValueError(f"line {line_no}: {exc}") from None
        if end <= begin:
            raise ValueError(f"line {line_no}: end must be after start")
        if cues and begin < cues[-1].start:
            raise ValueError(f"line {line_no}: start times must not decrease")
        payload = block[j+1:]
        if any("-->" in item for item in payload):
            raise ValueError(f"line {line_no}: missing separator or literal cue delimiter in payload")
        cues.append(Cue(line_no,begin,end,tuple(payload)))
        if len(cues) > MAX_CUES:
            raise ValueError("cue limit exceeded")
    if not cues:
        raise ValueError("no caption cues found")
    return cues

def visible(raw):
    # Keep annotation contents as text, but not voice/class/ruby tags themselves.
    stripped = html.unescape(TAG.sub("",raw)).replace("\u200b","").replace("\u200e","").replace("\u200f","")
    return unicodedata.normalize("NFC",stripped).strip()

def inspect(cues, *, wpm, max_cpl, max_lines, min_ms, max_ms):
    end = 0
    union = 0
    overlap_cues = 0
    total_words = 0
    every_ms = 0
    peak = 0.0
    findings = []
    for cue in cues:
        duration = cue.end - cue.start
        lines = [visible(line) for line in cue.payload]
        words = sum(len(WORD.findall(line)) for line in lines)
        width = max(map(len,lines), default=0)
        speed = words * 60_000 / duration
        total_words += words
        every_ms += duration
        peak=max(peak,speed)
        rules=[]
        if not any(lines):
            rules.append("empty")
        if words * 60_000 > wpm * duration:
            rules.append("reading_rate")
        if width > max_cpl:
            rules.append("line_length")
        if len(lines) > max_lines:
            rules.append("line_count")
        if duration < min_ms:
            rules.append("short_duration")
        if duration > max_ms:
            rules.append("long_duration")
        if cue.start < end:
            overlap_cues += 1
            rules.append("overlap")
        union += max(0,cue.end-max(end,cue.start))
        end=max(end,cue.end)
        if rules:
            findings.append({"timeline_line":cue.line,"start_ms":cue.start,"end_ms":cue.end,
                             "duration_ms":duration,"words":words,"wpm":round(speed,2),
                             "longest_line":width,"lines":len(lines),"rules":rules})
    return {"schema":"cuepace.audit.v1","cue_count":len(cues),"total_words":total_words,
            "summed_cue_duration_ms":every_ms,"covered_duration_ms":union,
            "overlap_cues":overlap_cues,"peak_wpm":round(peak,2),"findings":findings,
            "criteria":{"wpm":wpm,"max_codepoints_per_line":max_cpl,"max_lines":max_lines,
                        "min_ms":min_ms,"max_ms":max_ms}}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("file",type=Path)
    group=p.add_mutually_exclusive_group()
    group.add_argument("--profile",choices=PROFILES,default="upper")
    group.add_argument("--wpm",type=int)
    p.add_argument("--max-cpl",type=int,default=42)
    p.add_argument("--max-lines",type=int,default=2)
    p.add_argument("--min-ms",type=int,default=1000)
    p.add_argument("--max-ms",type=int,default=7000)
    p.add_argument("--strict",action="store_true",help="exit 1 if editorial findings are present")
    p.add_argument("--summary",action="store_true",help="show concise text instead of JSON")
    a=p.parse_args()
    threshold = a.wpm if a.wpm is not None else PROFILES[a.profile]
    if not (1<=threshold<=5000 and 1<=a.max_cpl<=1000 and 1<=a.max_lines<=100
            and 0<=a.min_ms<=a.max_ms<=3_600_000 and a.max_ms>0):
        p.error("invalid threshold range")
    try:
        with a.file.open("rb") as inp:
            raw = inp.read(MAX_BYTES+1)
        if len(raw) > MAX_BYTES:
            raise ValueError("input exceeds 4 MiB")
        cues = parse(raw.decode("utf-8-sig"))
        result = inspect(cues,wpm=threshold,max_cpl=a.max_cpl,max_lines=a.max_lines,min_ms=a.min_ms,max_ms=a.max_ms)
    except (OSError,ValueError) as exc:
        p.exit(2,f"cuepace: {exc}\n")
    if a.summary:
        print(f"{result['cue_count']} cues; {len(result['findings'])} flagged; peak {result['peak_wpm']:g} wpm; {result['overlap_cues']} overlapping cues")
        for item in result["findings"]:
            print(f"line {item['timeline_line']}: {', '.join(item['rules'])} ({item['wpm']:g} wpm)")
    else:
        print(json.dumps(result,sort_keys=True,indent=2))
    return int(a.strict and bool(result["findings"]))

if __name__=="__main__":
    sys.exit(main())

