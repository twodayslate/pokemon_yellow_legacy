#!/usr/bin/env python3
"""Inspect a full red-cart flash backup or extract its newest committed SRAM image."""

import argparse
import binascii
import hashlib
import struct
from pathlib import Path

SLOTS = (0x3E0000, 0x3F0000)
PAYLOAD = 32768


def inspect(dump, base):
    data = dump[base : base + PAYLOAD]
    header = dump[base + PAYLOAD : base + PAYLOAD + 9]
    if header[:4] != b"YLS1" or header[8] != 0xA5:
        return None
    generation, crc = struct.unpack("<HH", header[4:8])
    if binascii.crc_hqx(header[4:6] + data, 0xFFFF) != crc:
        return None
    return generation, data


def newest(dump):
    if len(dump) != 0x400000:
        raise ValueError("Supply a 4 MiB full-chip backup")
    best = None
    for base in SLOTS:
        record = inspect(dump, base)
        if record and (best is None or (record[0] - best[0]) % 65536 < 32768):
            best = record
    return best


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dump", type=Path)
    parser.add_argument("--output", type=Path, help="Create a new 32 KiB .sav file")
    args = parser.parse_args()
    try:
        dump = args.dump.read_bytes()
        best = newest(dump)
        for name, base in zip("AB", SLOTS):
            record = inspect(dump, base)
            status = "no valid record" if record is None else f"generation {record[0]}"
            print(f"Sector {name} at 0x{base:06x}: {status}")
        if best is None:
            if args.output:
                parser.error(
                    "Neither sector is valid. Raw cartridge SRAM may still hold a save."
                )
            return
        print(
            f"Selected generation {best[0]}, SRAM SHA-256 {hashlib.sha256(best[1]).hexdigest()}"
        )
        if args.output:
            with args.output.open("xb") as out:
                out.write(best[1])
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
