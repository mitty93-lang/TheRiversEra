#!/usr/bin/env python3
"""Offline host reference for an expandable Möbius media library."""
import argparse
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

STATIONS = 24
BLOCK_BYTES = 4096

def parse_address(raw):
    if not raw or len(raw) > 1024 or any(ch not in '0123456789abcdefABCDEF' for ch in raw):
        raise ValueError('address must be 1–1024 hexadecimal digits')
    value = int(raw, 16)
    return value

def route(n):
    cartridge, offset = divmod(n, 2 * STATIONS)
    edge, position = divmod(offset, STATIONS)
    return format(cartridge, 'x'), 'AB'[edge], position

def db_open(path, initialize):
    if initialize:
        with path.open('xb'):
            pass
    db = sqlite3.connect(path.resolve().as_uri() + '?mode=rw', uri=True, timeout=8)
    db.execute('PRAGMA foreign_keys=ON')
    db.execute('PRAGMA synchronous=FULL')
    if initialize:
        db.executescript("""
            CREATE TABLE cartridge (id TEXT PRIMARY KEY);
            CREATE TABLE data (
                cartridge TEXT REFERENCES cartridge(id), edge TEXT CHECK(edge IN ('A','B')),
                station INTEGER CHECK(station>=0 AND station<24), payload BLOB NOT NULL,
                digest TEXT NOT NULL, PRIMARY KEY(cartridge,edge,station));
            PRAGMA user_version=1;
        """)
    if db.execute('PRAGMA user_version').fetchone() != (1,):
        raise ValueError('store format mismatch')
    return db

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('store',type=Path)
    operation = p.add_subparsers(dest='operation',required=True)
    operation.add_parser('init')
    add = operation.add_parser('add'); add.add_argument('cartridge')
    locate = operation.add_parser('locate'); locate.add_argument('address')
    read = operation.add_parser('read'); read.add_argument('address')
    write = operation.add_parser('write'); write.add_argument('address'); write.add_argument('file',type=Path)
    a = p.parse_args()
    try:
        if a.operation == 'locate':
            c, e, s = route(parse_address(a.address))
            print(json.dumps({'cartridge_hex':c,'edge':e,'station':s}))
            return
        db = db_open(a.store, a.operation == 'init')
        try:
            with db:
                if a.operation == 'init':
                    return
                if a.operation == 'add':
                    c = format(parse_address(a.cartridge), 'x')
                    db.execute('INSERT OR IGNORE INTO cartridge VALUES (?)',(c,))
                    return
                c,e,s = route(parse_address(a.address))
                key = (c,e,s)
                if db.execute('SELECT id FROM cartridge WHERE id=?',(c,)).fetchone() is None:
                    raise ValueError(f'MEDIA_MISSING: provision cartridge {c}')
                if a.operation == 'read':
                    row = db.execute('SELECT payload,digest FROM data WHERE cartridge=? AND edge=? AND station=?',key).fetchone()
                    if row is None:
                        raise ValueError('BLOCK_UNWRITTEN')
                    data, digest = row
                    if len(data) > BLOCK_BYTES or hashlib.sha256(data).hexdigest() != digest:
                        raise ValueError('INTEGRITY_FAIL')
                    sys.stdout.buffer.write(data)
                else:
                    with a.file.open('rb') as f:
                        data = f.read(BLOCK_BYTES+1)
                    if len(data) > BLOCK_BYTES:
                        raise ValueError(f'block exceeds {BLOCK_BYTES} bytes')
                    db.execute('INSERT INTO data VALUES (?,?,?,?,?) ON CONFLICT(cartridge,edge,station) DO UPDATE SET payload=excluded.payload,digest=excluded.digest',key+(data,hashlib.sha256(data).hexdigest()))
        finally:
            db.close()
    except (ValueError, OSError, sqlite3.Error) as exc:
        p.exit(1, f'{exc}\n')

if __name__ == '__main__':
    main()
