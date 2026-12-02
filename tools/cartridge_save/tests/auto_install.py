"""Run the shipping installer with file-backed reader actions, without USB."""

from contextlib import redirect_stdout
import importlib.util
from io import StringIO
from pathlib import Path
import tempfile
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("installer", Path(__file__).resolve().parents[1] / "install-gbc.py")
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)
REPORT = "[WR   / AAA/AA] 01 7E 1A 00\n- " + installer.PROFILE + " ← selected\n"


def simulated_install(rom, before, sram, *, report=REPORT, unstable_sram=False,
                      damage_readback=False, expect_error=None):
    chip = bytearray(before)
    operations = []
    writes = []
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)

        def reader(backend, target, action, *args):
            operations.append(action)
            if action == "flash-info":
                return report
            path = Path(args[-1])
            if action == "backup-rom":
                path.write_bytes(chip)
            elif action == "backup-save":
                assert args[:-1] == ("--dmg-mbc", "5", "--dmg-savetype", "256k")
                data = sram
                if unstable_sram and operations.count(action) == 2:
                    data = bytes([data[0] ^ 1]) + data[1:]
                path.write_bytes(data)
            elif action == "flash-rom":
                assert args[:-1] == ("--flashcart-type", installer.PROFILE)
                assert next(root.rglob("original-32KiB.sav")).read_bytes() == sram
                assert next(root.rglob("original-4MiB.gbc")).read_bytes() == before
                payload = path.read_bytes()
                writes.append(len(payload))
                chip[:len(payload)] = payload
                if damage_readback:
                    chip[-1] ^= 1
            else:
                raise AssertionError(action)

        with patch.object(installer, "cartridge_action", reader), patch("builtins.input", return_value="INSTALL"), redirect_stdout(StringIO()):
            try:
                installer.install(rom, [], (0x101, 1, 2), root)
            except RuntimeError as error:
                assert expect_error and expect_error in str(error), str(error)
                if not damage_readback:
                    assert not writes
            else:
                assert not expect_error
        assert operations[:2] == ["backup-save", "backup-save"]
    return bytes(chip), writes


def checked_install(rom, blank, seed):
    fresh, writes = simulated_install(rom, blank, seed)
    assert writes == [0x210000]
    assert fresh[:0x200000] == rom
    assert fresh[0x200000:0x210000] == installer.PROFILE_SECTOR
    assert fresh[0x210000:] == blank[0x210000:]
    assert simulated_install(rom, fresh, seed) == (fresh, [])
    simulated_install(rom, blank, seed, report=REPORT.replace("7E", "7F"), expect_error="did not match")
    simulated_install(rom, blank, seed, report=REPORT.replace(installer.PROFILE, "other"), expect_error="did not match")
    other_mapper = bytearray(blank)
    other_mapper[0x147] = 3  # same advertised flash chip with an MBC1 game
    other_mapper[0x14d] = (-sum(other_mapper[0x134:0x14d]) - 25) & 255
    simulated_install(rom, bytes(other_mapper), seed, expect_error="confirm an MBC5")
    simulated_install(rom, blank, seed, unstable_sram=True, expect_error="SRAM reads differ")
    for address in (0x200200, 0x3E0100, 0x3FF000):
        other = bytearray(blank)
        other[address] = 0x42
        simulated_install(rom, bytes(other), seed, expect_error="sector")
    simulated_install(rom, blank, seed, damage_readback=True, expect_error="0x3FFFFF")
    print("PASS installer selects the red board, backs up SRAM and flash, refuses mismatches and verifies the journal range after programming", flush=True)
    return fresh
