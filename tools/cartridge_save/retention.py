#!/usr/bin/env python3
"""Evaluate the game's cold-boot SRAM test and prepare an opt-in red-cart image offline."""

import argparse
import binascii
import json
import struct
from pathlib import Path

from build import FOLLOWERS, PREVIOUS_FOLLOWERS, PROFILES, SECTOR, SLOTS, current_game, patch, publish, sha
from recover import PAYLOAD, inspect, newest

PROBE = slice(0x3FF0, 0x4000)
MARKS = {"A": b"YL-SRAM-A-7gH92!", "B": b"YL-SRAM-B-9vQ65?"}
TAG = b"YL/S29GL032/RAM1"
TAG_OFFSET = 0x8020
# Earlier portable editions built from the original Followers input.
ARCHIVED_OPTIONS_ROMS = {
    "8d1cf62eafe338cf9c4f6a07357eb6578ac873a1c6aff6081bcf35ea0f5dc13e",
    "59634d957bc37a63bd9db4f9cb417c5ffdede6905f44bcdd13dfdb5e07c6fe95",
    "855225b969f3f4fd7ce1c1c3b8ca7e863636901cb5c6cfc26bc5ddcc0b5a4b0a",
    "f2456a1dd6cf1242ffe331afc27198c7a7db0101b9bf931fcc765428b42f56ec",
    "1da61458bbff4843e22e1d35f05ea8e0c4205a86a59bc14c52ef19ff73a86b53",
    "4e83ecae30c2bbd66e388f01d4b643b7e0cda49e74b268102758e3211ea01636",
    "2e52bdd818e07e404483cd913d347b2bccd615bd3aa528c1934ddd655ab70ba7",
    "d5307c27c2f6a5ed0a16e506bfe3211c11ba1f7199ec2658820d4d6cdd80537c",
    "bbcd60bf981d023b5fdeb03a44e4d6fb8777760ae5c1d084a2276e807ee35f6a",
    "dcc0d71c08f06c8754e869e64c75457fe8cfeffe1fad75ccfab13fd298513ab6",
    "9cab27c32f59db6b15335860d6df33e542236b4399022a0e7ba089243631e110",
    "b4eeb4715b372b39571fe62d06374040ff1710824778fd9299795ad225de935e",
    "2cd8a1da6046298f13ee91a07acc6cc9d14a80dc3e97e66f2804e9e0544cd073",
    "cf6e46324bc18b0602fbcaea9cea8b97c09cf8596e3a0c11e182691af656a9fa",
    "823eecce8ccd30e44dcf2f4372de6e19d2959de574dc403e48bb76a62efdd0e8",
    "9dbaedcd89e178f16c03fd1eaab668623dac989c0b13b2f3f4d091d358a208a3",
    "123ef7ebb5b69a1d1ad9bd854f41627df17d876a4a2e58e407ea01e2a4fbf105",
    "93fe721c0fb96927fc5f41725017b84f83958a8e64c20d11e82c0df018f807d3",
    "4f4ef502c1c4fe356dc788e10374f6c4af389e386cad433c715e4131cd878704",
    "da33471df5192bfc7ae585e5c37c395b3f1675ad5b7c4a0643b8894a7fb1fe81",
    "f3281f8b0019deb36f7618efc86a0ead525a7407dbac0e210405d615af66bca3",
    "8e42a498d419f9542a7f302b7de234d4f7ef1ffb0cbcb3ab14faeff1379944ab",
    "c55c56c10274eff390c451882d7a54c15434b311dd6022ac1cdcf8ba69a3d839",
    "96f42259d9ff1ec80983f7284c17abe4fdf16a515fc46db73b24071cd1c39365",
    "3b76111d02e928bb581a0fcd12d80973da51e3c2da3595af1ff4d20e3e20509d",
    "c44657168a53457f340aec32e57b06dc5552aaa317843b75ebd3bb24230337dc",
}


def assess(before, written, cold, power_off):
    if len(before) != PAYLOAD:
        raise ValueError(
            "Expected the original 32 KiB SRAM backup from before the test"
        )
    if not power_off or written == "FAILED":
        return "inconclusive"
    expected = "B" if before[PROBE] == MARKS["A"] else "A"
    if written != expected:
        raise ValueError(
            "The verified on-screen write disagrees with the pre-test SRAM backup"
        )
    return "retained" if written == cold else "lost"


def stage(backup, original_sram, portable_rom, chip, save_source=None):
    geometry = [
        {"sectors": 8, "bytes_per_sector": 8192},
        {"sectors": 63, "bytes_per_sector": 65536},
    ]
    if (
        chip.get("id_hex"),
        chip.get("capacity_bytes"),
        chip.get("primary_command_set"),
        chip.get("erase_regions"),
    ) != ("01 7E 1A 00", 0x400000, 2, geometry):
        raise ValueError(
            "This enrollment is only for the identified bottom-boot S29GL032 board"
        )
    if len(backup) != 0x400000 or len(original_sram) != PAYLOAD:
        raise ValueError(
            "Expected a full 4 MiB flash backup and a pre-test 32 KiB SRAM backup"
        )
    if len(portable_rom) != 0x200000 or backup[:0x200000] != portable_rom:
        raise ValueError(
            "Use a current full-chip dump taken after installing the matching 2 MiB portable game"
        )
    if backup[0x200000:0x200010] == b"YL/S29GL/MBC5/v1":
        raise ValueError("The installer already configured this red board for automatic saves")
    for base in SLOTS:
        sector = backup[base : base + SECTOR]
        if sector[TAG_OFFSET : TAG_OFFSET + len(TAG)] == TAG:
            raise ValueError(
                "This board is already enrolled; use the ordinary 2 MiB game for reinstalls"
            )
        # Never claim a sector containing unrelated data, including after a
        # recognizable legacy record. Preserve all such bytes for recovery.
        if sector != b"\xff" * SECTOR and not (
            inspect(backup, base)
            and sector[PAYLOAD + 9 :] == b"\xff" * (SECTOR - PAYLOAD - 9)
        ):
            raise ValueError(f"Sector 0x{base:06X} contains unrecognized data")
    prior = newest(backup)
    if prior and prior[1] != original_sram and not save_source:
        raise ValueError(
            "The SRAM and previous journal differ. Choose --save-source sram or journal."
        )
    if save_source == "journal" and prior is None:
        raise ValueError("No valid previous journal record to import")
    payload = prior[1] if save_source == "journal" else original_sram
    generation = prior[0] if prior else 0
    result = bytearray(backup)
    for base in SLOTS:
        generation = (generation + 1) & 65535
        g = struct.pack("<H", generation)
        crc = struct.pack("<H", binascii.crc_hqx(g + payload, 0xFFFF))
        result[base : base + PAYLOAD + 9] = payload + b"YLS1" + g + crc + b"\xa5"
        result[base + TAG_OFFSET : base + TAG_OFFSET + len(TAG)] = TAG
        if inspect(result, base) != (generation, payload):
            raise ValueError("Failed to verify prepared record")
    return bytes(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--before", type=Path, required=True, help="Original 32 KiB SRAM backup"
    )
    parser.add_argument(
        "--written",
        choices=("A", "B", "FAILED"),
        required=True,
        help="Mark verified after pressing A",
    )
    parser.add_argument(
        "--cold",
        choices=("A", "B", "NONE"),
        required=True,
        help="Mark shown at next boot before pressing A",
    )
    parser.add_argument(
        "--usb-off",
        action="store_true",
        help="Confirm same cartridge, USB disconnected and actual power off between observations",
    )
    parser.add_argument(
        "--flash-backup",
        type=Path,
        help="Fresh verified full-chip dump of the portable game on your red cart",
    )
    parser.add_argument(
        "--chip-report", type=Path, help="Identification JSON for that physical board"
    )
    parser.add_argument(
        "--game-source",
        type=Path,
        default=FOLLOWERS,
        help="Original unmodified-by-this-tool game variant",
    )
    parser.add_argument("--save-source", choices=("sram", "journal"))
    parser.add_argument(
        "--enroll-output",
        type=Path,
        help="Create a separate, cartridge-specific 4 MiB installation snapshot",
    )
    args = parser.parse_args()
    try:
        before = args.before.read_bytes()
        result = assess(before, args.written, args.cold, args.usb_off)
        print("SRAM power-off test:", result)
        if not args.enroll_output:
            return
        if result != "lost":
            parser.error(
                "Flash enrollment requires a verified mark lost after a confirmed power-off"
            )
        if not (args.flash_backup and args.chip_report):
            parser.error("Enrollment requires --flash-backup and --chip-report")
        backup = args.flash_backup.read_bytes()
        chip = json.loads(args.chip_report.read_text())["flash_chip"]
        source = args.game_source.read_bytes()
        profile = PROFILES.get(sha(source))
        if profile is None:
            parser.error("Unknown source ROM SHA-256")
        portable_rom = patch(source, profile, portable=True)
        installed_game = backup[:0x200000]
        if sha(source) == PREVIOUS_FOLLOWERS and sha(installed_game) in ARCHIVED_OPTIONS_ROMS:
            portable_rom = installed_game
        elif installed_game != portable_rom:
            source = current_game(source)
            portable_rom = patch(source, PROFILES[sha(source)], portable=True)
            # Recognize archived portable builds before the live save display
            # and before automatic board detection, respectively.
            for marked in (True, False):
                if backup[:0x200000] == portable_rom:
                    break
                portable_rom = patch(source, PROFILES[sha(source)], portable=True,
                                     install_marker=marked, live_save=False)
        data = stage(
            backup,
            before,
            portable_rom,
            chip,
            args.save_source,
        )
        # Publication is exclusive and atomic, just like the ROM builder.
        publish(args.enroll_output, data)
        print("Original full-chip SHA-256:", sha(backup))
        print("One-time install file:", args.enroll_output, sha(data))
    except (KeyError, ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
