"""Audit CSV logical row boundaries without printing table contents."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

TOKEN = re.compile(r'\r\n|[,"\r\n]|[^,"\r\n]+')

def rows(text):
    state, width, line, start = 'start', 1, 1, 1
    pending = False
    for m in TOKEN.finditer(text):
        token = m[0]
        newline = token in ('\r', '\n', '\r\n')
        if state == 'quoted':
            pending = True
            if token == '"':
                state = 'endquote'
            elif newline:
                line += 1
            elif token != ',' and any(ord(ch) < 32 or ord(ch) == 127 for ch in token):
                raise ValueError(f'line {line}: control character in field')
        elif state == 'endquote' and token == '"':
            state = 'quoted'
        elif token == ',':
            state, width, pending = 'start', width+1, True
        elif newline:
            if token != '\r\n':
                raise ValueError(f'line {line}: record separator must be CRLF')
            yield start, line, width
            line += 1
            state, width, start, pending = 'start', 1, line, False
        elif token == '"':
            if state != 'start':
                raise ValueError(f'line {line}: unexpected quote')
            state, pending = 'quoted', True
        else:
            if state == 'endquote':
                raise ValueError(f'line {line}: unexpected text after closing quote')
            if any(ord(ch) < 32 or ord(ch) == 127 for ch in token):
                raise ValueError(f'line {line}: control character in field')
            state, pending = 'bare', True
    if state == 'quoted':
        raise ValueError(f'line {line}: unclosed quoted field starting in record on line {start}')
    if pending:
        yield start, line, width

def audit(raw):
    if not raw:
        raise ValueError('empty CSV')
    if raw.startswith(b'\xef\xbb\xbf'):
        raise ValueError('UTF-8 BOM is not part of this archive profile')
    try:
        text = raw.decode('utf-8')
    except UnicodeDecodeError as exc:
        raise ValueError(f'invalid UTF-8 at byte offset {exc.start}') from None
    details = []
    width = None
    for i, (start, end, w) in enumerate(rows(text), 1):
        if i > 25000:
            raise ValueError('record count exceeds 25000')
        if width is None:
            width = w
        if w != width:
            raise ValueError(f'line {start}: expected {width} fields; found {w}')
        details.append(dict(record=i, start_line=start, end_line=end))
    return dict(sha256=sha256(raw).hexdigest(), records=len(details), fields_per_record=width, spans=details)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv', type=Path)
    ns = p.parse_args()
    try:
        with ns.csv.open('rb') as stream:
            raw = stream.read(2_000_001)
        if len(raw) > 2_000_000:
            raise ValueError('file exceeds 2 MB')
        result = audit(raw)
    except (OSError, ValueError) as exc:
        p.exit(2, f'rowdocket: {exc}\n')
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()
