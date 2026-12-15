"""Normalize historical offset timestamps without losing fractional precision."""
import argparse
import datetime as dt
import json
import re
from pathlib import Path

PATTERN = re.compile(r'([0-9]{4})-([0-9]{2})-([0-9]{2})[Tt]([0-9]{2}):([0-9]{2}):([0-9]{2})(?:\.([0-9]{1,18}))?([Zz]|[+-][0-9]{2}:[0-9]{2})')

def normalize(value):
    if not isinstance(value, str) or not (m := PATTERN.fullmatch(value)):
        raise ValueError('expected supported RFC 3339 timestamp')
    year, month, day, hour, minute, second = map(int, m.groups()[:6])
    if second == 60:
        raise ValueError('leap seconds require a separate time scale')
    stamp = dt.datetime(year, month, day, hour, minute, second)
    fraction, zone = m.groups()[6:]
    zone = zone.upper()
    if zone != 'Z':
        h, mm = int(zone[1:3]), int(zone[4:])
        if h > 23 or mm > 59:
            raise ValueError('offset outside supported range')
        stamp -= dt.timedelta(minutes=(1 if zone[0] == '+' else -1)*(60*h + mm))
    suffix = (fraction or '').rstrip('0')
    utc = stamp.isoformat(timespec='seconds') + ('.' + suffix if suffix else '') + 'Z'
    return utc, zone

def audit(rows):
    if not isinstance(rows, list) or not 0 < len(rows) <= 25000:
        raise ValueError('expected a JSON array of 1–25000 timestamps')
    records, keys = [], {}
    for i, val in enumerate(rows, 1):
        try:
            utc, zone = normalize(val)
        except (ValueError, OverflowError) as exc:
            raise ValueError(f'row {i}: {exc}') from exc
        records.append({'row': i, 'utc': utc, 'source_zone': zone,
                        'local_offset_signal': {'Z': 'utc_designator', '-00:00': 'negative_zero'}.get(zone, 'numeric_offset')})
        keys.setdefault(utc, []).append(i)
    return {'records': records, 'same_instant': [
        {'utc': utc, 'rows': indexes} for utc, indexes in keys.items() if len(indexes) > 1
    ]}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    a = parser.parse_args()
    try:
        with a.input.open('rb') as handle:
            data = handle.read(2_000_001)
        if len(data) > 2_000_000:
            raise ValueError('input exceeds 2 MB')
        result = audit(json.loads(data))
    except (ValueError, OSError, RecursionError) as exc:
        parser.exit(2, f'offsetfolio: {exc}\n')
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()
