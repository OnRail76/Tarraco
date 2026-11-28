#!/usr/bin/env python3
"""Stamp and verify the standard 32 KiB Sega Master System ROM header."""
import argparse
from pathlib import Path


HEADER_OFFSET = 0x7FF0
ROM_SIZE = 32 * 1024


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("rom", type=Path)
    args = parser.parse_args()

    data = bytearray(args.rom.read_bytes())
    if len(data) != ROM_SIZE:
        raise SystemExit(f"expected a 32 KiB ROM, got {len(data)} bytes")

    # TMR SEGA, checksum placeholder, product code 000, revision 0, Export/32K.
    data[HEADER_OFFSET:HEADER_OFFSET + 16] = b"TMR SEGA\xff\xff\xff\xff\0\0\0\x4c"
    checksum = sum(data[:HEADER_OFFSET]) & 0xFFFF
    data[HEADER_OFFSET + 10:HEADER_OFFSET + 12] = checksum.to_bytes(2, "little")
    args.rom.write_bytes(data)

    verify = args.rom.read_bytes()
    assert verify[HEADER_OFFSET:HEADER_OFFSET + 8] == b"TMR SEGA"
    assert int.from_bytes(verify[HEADER_OFFSET + 10:HEADER_OFFSET + 12], "little") == checksum
    assert verify[HEADER_OFFSET + 15] == 0x4C
    print(f"Valid SMS header: 32 KiB, checksum 0x{checksum:04X}")


if __name__ == "__main__":
    main()
