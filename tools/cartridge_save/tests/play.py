"""Run the shipping machine code in SameBoy with an independent simulated NOR bus."""

import argparse
import binascii
import ctypes as C
import gzip
import struct
import sys
from pathlib import Path
from random import Random

from auto_install import checked_install, installer, simulated_install
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build import CURRENT_FOLLOWERS, PROFILES
from recover import newest
from retention import MARKS, PROBE, TAG, TAG_OFFSET, assess, stage

ap = argparse.ArgumentParser()
ap.add_argument("board", type=Path)
ap.add_argument("boot", type=Path)
ap.add_argument("rom", type=Path)
ap.add_argument(
    "seed", type=Path, nargs="?", help="Optional 32 KiB overworld emulator save"
)
args = ap.parse_args()
lib = C.CDLL(str(args.board.resolve()))
for name, types in {
    "start": [C.c_char_p] * 3,
    "start_as": [C.c_char_p] * 3 + [C.c_uint] * 2,
    "dump_rom": [C.c_void_p],
    "dump_ram": [C.c_void_p],
    "set_ram": [C.c_char_p],
    "frames": [C.c_uint],
    "key": [C.c_uint, C.c_int],
    "invoke": [C.c_uint] * 4,
    "peek": [C.c_uint],
    "vram": [C.c_uint],
    "poke": [C.c_uint] * 2,
    "stat": [C.c_uint],
    "run_until": [C.c_uint] * 2,
    "set_fault": [C.c_uint],
    "slow_erase": [C.c_uint],
}.items():
    getattr(lib, name).argtypes = types
rom = args.rom.read_bytes()
portable = rom[0x143] == 0x80
live_save = installer.digest(rom) in (installer.RESPONSIVE_PORTABLE | installer.RESPONSIVE_DEDICATED)
if portable and installer.INSTALL_MARK in rom:
    assert installer.digest(rom) in installer.AUTO_RELEASES, "Installer SHA-256 differs from the built portable ROM"
image = rom.ljust(0x400000, b"\xff")
fixture = Path(__file__).with_name("overworld.gz")
seed = args.seed.read_bytes() if args.seed else gzip.decompress(fixture.read_bytes())
assert len(seed) == 32768
empty = bytes([255]) * 32768
A, B = 0x3E0000, 0x3F0000


def start(x, r):
    lib.start(x, str(args.boot).encode(), r)


def dump(what, n):
    buf = C.create_string_buffer(n)
    getattr(lib, what)(buf)
    return buf.raw


def flash():
    return dump("dump_rom", 0x400000)


def ram():
    return dump("dump_ram", 32768)


def record(x, a):
    h = x[a + 32768 : a + 32768 + 9]
    data = x[a : a + 32768]
    if h[:4] != b"YLS1" or h[8] != 165:
        return None
    gen, crc = struct.unpack("<HH", h[4:8])
    if binascii.crc_hqx(h[4:6] + data, 65535) != crc:
        return None
    return gen, data


def press(k, n=20):
    lib.key(k, 1)
    lib.frames(3)
    lib.key(k, 0)
    lib.frames(n)


def screen():
    def char(x):
        return (
            chr(65 + x - 128)
            if 128 <= x <= 153
            else chr(97 + x - 160)
            if 160 <= x <= 185
            else " "
        )

    return [
        "".join(char(lib.peek(0xC3A0 + y * 20 + x)) for x in range(20))
        for y in range(18)
    ]


def wait_text(s, tries=180):
    for _ in range(tries):
        if any(s in line for line in screen()):
            return
        lib.frames(5)
    raise AssertionError((s, screen(), hex(lib.stat(6))))


def title_menu():
    # Boot without a save-state; the original ROM's selected intro may vary.
    for _ in range(95):
        if any("NEW GAME" in line for line in screen()):
            return
        press(7, 29)
    raise AssertionError(("main menu", screen(), hex(lib.stat(6))))


def call(addr, bank=127, until=0xFF90):
    return lib.invoke(bank, addr, 25_000_000, until)


def success(addr, bank=127, until=0xFF90):
    assert call(addr, bank, until) == until, (hex(lib.stat(6)), lib.stat(0))
    assert lib.stat(2) == 0, "a ROM fetch occurred while NOR was busy"


def finish_boot():
    # On the first instruction after the real boot hook, bank 0 still contains
    # exactly what was restored. Later, decompression reuses its sprite buffer.
    after_hook = p.boot_call + 3
    assert lib.run_until(after_hook, 25_000_000) == after_hook, hex(lib.stat(6))
    assert lib.stat(2) == 0


def continue_to_start_menu():
    press(4, 80)
    press(4, 165)
    press(7, 60)
    menu = screen()
    assert any("SAVE" in line for line in menu), menu
    return menu


def power_restore(x, expected):
    start(x, bytes([0x69]) * 32768)
    finish_boot()
    assert ram() == expected and lib.stat(0) == 0
    title_menu()
    assert any("CONTINUE" in line for line in screen())
    assert ram()[8192:] == expected[8192:]
    continue_to_start_menu()
    assert bytes(lib.peek(0xD157 + i) for i in range(11)) == expected[0x2598:0x25A3]
    for address in (0xD3AB, 0xD3AE, 0xD3AF):  # current map, Y, X
        assert lib.peek(address) == expected[0x25A3 + address - 0xD2F6]
    lib.stop()


def direct_restore(x, expected):
    start(x, bytes([0x69]) * 32768)
    finish_boot()
    assert ram() == expected and lib.stat(0) == 0
    lib.stop()


# Machine-code entry offsets come from three adjacent public entry points.
# Verify the opcodes too, so a moved entry cannot accidentally pass a test.
code = image[127 * 16384 : 127 * 16384 + 16]
assert code[:2] == b"\xaf\x18" and code[3:5] == b"\x3e\x01" and code[7:9] == b"\x3e\x02"
COMMIT, DELETE = 0x4003, 0x4007
(p,) = [
    p
    for p in set(PROFILES.values())
    if image[p.trade_address : p.trade_address + 14]
    == bytes.fromhex(p.trade_instructions)[9:] + bytes.fromhex(p.trade_instructions)[:9]
    and image[0x1C * 0x4000 + p.full_save % 0x4000 - 4:
              0x1C * 0x4000 + p.full_save % 0x4000] == bytes.fromhex("cd 80 7f c9")
]


def select_save():
    menu = continue_to_start_menu()
    save_y = next(i for i, s in enumerate(menu) if "SAVE" in s)

    # Menu rows are two tiles apart; the first visible item starts on row 2.
    def cursor():
        return 2 + 2 * lib.peek(0xCC26)

    for _ in range(9):
        if cursor() == save_y:
            break
        press(3)
    assert cursor() == save_y, (menu, cursor(), save_y)
    press(4, 4)


def native_start(data, dmg, capacity):
    boot = args.boot.with_name("dmg_boot.bin") if dmg else args.boot
    lib.start_as(image, str(boot).encode(), data, dmg, capacity)


def diagnostic(data, dmg=False):
    native_start(data, dmg, 0x200000)
    for k in (5, 6):
        lib.key(k, 1)  # B + SELECT held before bootstrap

    def displayed():
        # Inspect the actual VRAM tile map, independent of the PPU access window.
        for _ in range(500):
            lib.frames(1)
            tiles = [lib.vram(0x9881 + i) for i in range(12)]
            label = "".join(chr(64 + n) if 1 <= n <= 26 else " " for n in tiles).strip()
            if label in ("A", "B", "NONE", "WRITE FAILED"):
                return label
        raise AssertionError(("diagnostic", hex(lib.stat(6)), tiles))

    result = displayed()
    for k in (5, 6):
        lib.key(k, 0)
    lib.frames(2)
    assert lib.stat(7) == 0
    return result, displayed



def open_title_options():
    # MainMenu renders the list before the input cursors are initialized.
    wait_text("NEW GAME")
    lib.frames(35)
    target = 2 if any("CONTINUE" in line for line in screen()) else 1
    for _ in range(3):
        if lib.peek(0xCC26) == target:
            break
        press(3)
    press(4)
    wait_text("INTRO")
    lib.frames(12)
    assert "SAVE" in screen()[16] and "CANCEL" in screen()[16]


def open_field_options(menu):
    target = next(i for i, row in enumerate(menu) if "OPTION" in row)
    for _ in range(8):
        if 2 + 2 * lib.peek(0xCC26) == target:
            break
        press(3)
    press(4)
    wait_text("INTRO")
    lib.frames(12)


def edit_options(action):
    # Count actual bus writes, including any writes that repeat the same byte.
    before = tuple(lib.stat(i) for i in (0, 7, 8))
    press(1)  # Stage a text-speed change as well.
    for _ in range(5):
        press(3)
    assert lib.peek(0xCD3D) == 5
    lib.key(0, 1)
    lib.frames(64)
    lib.key(0, 0)
    lib.frames(8)
    intros = ("YELLOW", "RED", "BLUE")
    index = next(i for i, name in enumerate(intros) if name in screen()[12])
    for key, step in ((0, 1), (0, 1), (1, -1)):
        index = (index + step) % len(intros)
        press(key, 7)
        assert intros[index] in screen()[12], (intros[index], screen())
    while index != 1:
        press(0, 7)
        index = (index + 1) % len(intros)
    assert "RED" in screen()[12]
    press(3)
    assert lib.peek(0xCD3D) == 6 and lib.peek(0xC3A0 + 321) == 0xED
    if action == "cancel":
        press(0)
        assert lib.peek(0xCD3D) == 7 and lib.peek(0xC3A0 + 330) == 0xED
    assert tuple(lib.stat(i) for i in (0, 7, 8)) == before
    press({"back": 5, "start": 7}.get(action, 4), 4)


def verify_options_commit(message, slow_erase=False):
    wait_text("Saving")
    for _ in range(600):
        if lib.stat(4):
            break
        lib.frames(2)
    assert lib.stat(4) == 1 and lib.stat(3) == 0
    # Options and field dialogs can use the window or background map.
    lcdc = lib.peek(0xFF40)
    window = lcdc & 0x20 and lib.peek(0xFF4A) == 0 and lib.peek(0xFF4B) == 7
    bg = 0x9C00 if lcdc & (0x40 if window else 0x08) else 0x9800
    visible = [bytes(lib.vram(bg + 32*y + x) for x in range(20)) for y in range(18)]
    saving = bytes([0x92, 0xA0, 0xB5, 0xA8, 0xAD, 0xA6])  # Saving
    assert any(saving in row for row in visible), (hex(bg), screen())
    if live_save:
        observed, while_busy = set(), set()
        for _ in range(1600):
            if lib.stat(3):
                break
            dots = bytes(lib.vram(bg + 14*32 + x) for x in (7, 8, 9))
            observed.add(dots)
            if lib.stat(14):
                while_busy.add(dots)
            lib.frames(2)
        animation = {b"\xe8\x7f\x7f", b"\xe8\xe8\x7f", b"\xe8\xe8\xe8"}
        assert animation <= observed, observed
        if slow_erase:
            assert len(while_busy & animation) >= 2 and lib.stat(11) == 1
    wait_text(message, 1000)
    assert lib.stat(3) == lib.stat(4) == 1 and lib.stat(2) == 0
    if live_save:
        assert lib.stat(9) > 0 and lib.stat(10) >= lib.stat(9) * (0.7 if slow_erase else 0.9)
        assert lib.stat(12) > 0


def test_options_menu():
    start(image, empty)
    title_menu()
    for action in ("cancel", "back", "start", "save"):
        open_title_options()
        assert "YELLOW" in screen()[12] and "MID" in screen()[2]
        before = ram()
        edit_options(action)
        if action != "save":
            wait_text("NEW GAME")
            assert ram() == before and lib.stat(0) == 0
    verify_options_commit("Options saved")
    first = flash()
    settings = ram()
    assert settings[0x3524:0x352B] == b"YL\x01OP\x01\x40"
    assert settings[8192:0x3524] == empty[8192:0x3524]
    lib.stop()
    start(first, empty)
    title_menu()
    assert not any("CONTINUE" in line for line in screen())
    open_title_options()
    assert "FAST" in screen()[2] and "RED" in screen()[12]
    lib.stop()
    print("PASS title Options: held/tapped arrows do zero cartridge writes; Cancel, B and Start discard; Save commits once and survives reboot without creating an adventure", flush=True)

    start(image, seed)
    title_menu()
    open_title_options()
    before = ram()
    edit_options("save")
    verify_options_commit("Options saved")
    assert ram()[8192:0x3524] == before[8192:0x3524]
    assert ram()[0x352B:] == before[0x352B:]
    lib.stop()

    start(image, seed)
    title_menu()
    open_field_options(continue_to_start_menu())
    # Change a real adventure field so the test distinguishes a full save.
    lib.poke(0xD3AF, 9)
    if live_save:
        lib.slow_erase(40000)
    edit_options("save")
    verify_options_commit("saved", slow_erase=live_save)
    if live_save:
        assert lib.stat(13) > 0, "music did not resume on an audible channel after the erase"
    progress = flash()
    payload = record(progress, A)[1]
    assert payload[0x25A3 + 0xD3AF - 0xD2F6] == 9
    assert payload[0x3524:0x3527] == b"YL\x01"
    lib.stop()
    power_restore(progress, payload)
    print("PASS title Save preserves an existing adventure; field Options Save shows progress and commits the adventure once", flush=True)

    start(image, seed)
    title_menu()
    open_field_options(continue_to_start_menu())
    before = ram()
    # Trigger the game's real 'older file' confirmation by changing trainer ID.
    lib.poke(0xD3A6, lib.peek(0xD3A6) ^ 0xFF)
    old_options = (lib.peek(0xD3A2), lib.peek(0xFFEF))
    edit_options("save")
    wait_text("older file")
    for _ in range(15):
        if any("YES" in row for row in screen()):
            break
        press(4, 20)
    wait_text("YES")
    lib.frames(12)
    press(5, 45)
    wait_text("OPTION")
    assert ram()[8192:] == before[8192:] and lib.stat(0) == 0
    assert (lib.peek(0xD3A2), lib.peek(0xFFEF)) == old_options
    lib.stop()
    print("PASS declining the field overwrite prompt discards the edit and leaves the adventure intact", flush=True)

    start(image, seed)
    title_menu()
    open_field_options(continue_to_start_menu())
    before = ram()
    lib.poke(0xD72D, lib.peek(0xD72D) | 0x40)  # Cable Club restricts progress saves
    lib.poke(0xD3AF, 9)
    edit_options("save")
    verify_options_commit("Options saved")
    assert ram()[8192:0x3524] == before[8192:0x3524]
    assert ram()[0x3524:0x3527] == b"YL\x01"
    lib.stop()
    print("PASS field Options respects the Cable Club progress-save restriction", flush=True)


if portable:
    for dmg, capacity in ((False, 0x200000), (True, 0x200000), (False, 0x400000)):
        native_start(seed, dmg, capacity)
        title_menu()
        select_save()
        wait_text("saved", 500)
        native_ram = ram()
        assert lib.stat(7) == lib.stat(0) == 0
        lib.stop()
        native_start(native_ram, dmg, capacity)
        title_menu()
        continue_to_start_menu()
        assert (
            bytes(lib.peek(0xD157 + i) for i in range(11)) == native_ram[0x2598:0x25A3]
        )
        assert lib.stat(7) == 0
        lib.stop()
    print(
        "PASS native in-game save/reload on DMG and CGB, mirrored 2 MiB and unmarked 4 MiB, zero NOR unlocks",
        flush=True,
    )
    if p.options_save:
        for dmg in (True, False):
            native_start(empty, dmg, 0x200000)
            title_menu()
            open_title_options()
            edit_options("save")
            wait_text("Options saved")
            native_ram = ram()
            assert native_ram[0x3524:0x352B] == b"YL\x01OP\x01\x40"
            assert lib.stat(0) == lib.stat(7) == 0
            lib.stop()
            native_start(native_ram, dmg, 0x200000)
            title_menu()
            open_title_options()
            assert "FAST" in screen()[2] and "RED" in screen()[12]
            lib.stop()
        print("PASS DMG and CGB native Options Saves survive a cold reboot with zero NOR commands", flush=True)
    native_start(empty, False, 0x400000)
    title_menu()
    assert not any("CONTINUE" in line for line in screen()) and lib.stat(7) == 0
    lib.stop()
    for dmg in (False, True):
        shown, displayed = diagnostic(seed, dmg)
        assert shown == "NONE" and ram() == seed
        press(4, 10)
        assert displayed() == "A"
        tagged = ram()
        assert (
            tagged[PROBE] == MARKS["A"]
            and tagged[: PROBE.start] == seed[: PROBE.start]
            and tagged[PROBE.stop :] == seed[PROBE.stop :]
        )
        assert lib.stat(7) == 0
        lib.stop()
        shown, displayed = diagnostic(tagged, dmg)
        assert shown == "A" and ram() == tagged
        assert assess(seed, "A", shown, True) == "retained"
        press(4, 10)
        assert displayed() == "B" and ram()[PROBE] == MARKS["B"] and lib.stat(7) == 0
        lib.stop()
        shown, _ = diagnostic(empty, dmg)
        assert shown == "NONE" and lib.stat(7) == 0
        assert assess(seed, "A", shown, True) == "lost"
        lib.stop()
    print(
        "PASS boot diagnostic, read-only view, verified A/B writes limited to 16 spare bytes, retained and lost SRAM on reboot",
        flush=True,
    )
    chip = {
        "id_hex": "01 7E 1A 00",
        "capacity_bytes": 0x400000,
        "primary_command_set": 2,
        "erase_regions": [
            {"sectors": 8, "bytes_per_sector": 8192},
            {"sectors": 63, "bytes_per_sector": 65536},
        ],
    }
    enrolled_backup = stage(image, seed, rom, chip)
    assert enrolled_backup[:A] == image[:A] and record(enrolled_backup, B) == (2, seed)
    power_restore(enrolled_backup, seed)
    # A misplaced old record, including one in a multicart, cannot overwrite SRAM.
    unmarked = bytearray(enrolled_backup)
    for base in (A, B):
        unmarked[base + TAG_OFFSET : base + TAG_OFFSET + len(TAG)] = bytes(len(TAG))
    start(bytes(unmarked), empty)
    finish_boot()
    assert ram() == empty and lib.stat(7) == 0
    lib.stop()
    assert assess(seed, "A", "NONE", False) == "inconclusive"
    assert assess(seed, "FAILED", "NONE", True) == "inconclusive"
    try:
        unknown = bytearray(image)
        unknown[B + 0x9000] = 0x42
        stage(bytes(unknown), seed, rom, chip)
    except ValueError as error:
        assert "unrecognized" in str(error)
    else:
        raise AssertionError("would overwrite an unrecognized sector")
    print(
        "PASS enrolled cold boot restores the backup; unmarked older journal ignored; unknown sectors refused",
        flush=True,
    )
    if installer.digest(rom) in installer.RESPONSIVE_PORTABLE:
        # Identical firmware, blank journal: only the installer's board marker
        # distinguishes this save path from the native SRAM tests above.
        image = checked_install(rom, image, seed)
    else:
        enrolled = bytearray(image)
        for base in (A, B):
            enrolled[base + TAG_OFFSET : base + TAG_OFFSET + len(TAG)] = TAG
        image = bytes(enrolled)

if p.options_save:
    test_options_menu()

start(image, seed)
title_menu()
wait_text("CONTINUE")
assert ram()[8192:] == seed[8192:] and lib.stat(0) == 0
select_save()
for _ in range(70):
    if lib.stat(3):
        break
    press(4, 35)
assert lib.stat(3) == 1, (screen(), lib.stat(0), hex(lib.stat(6)))
wait_text("saved", 400)
assert lib.stat(2) == 0
one = flash()
r = record(one, A)
assert r and r[0] == 1 and record(one, B) is None
assert r[1][0x3523] == (~sum(r[1][0x2598:0x3523]) & 255)
lib.stop()
power_restore(one, r[1])
direct_restore(one, r[1])
if live_save:
    start(one, seed)
    finish_boot()
    success(COMMIT)
    redundant = flash()
    assert record(redundant, B) == (2, r[1]) and record(redundant, A) == r
    lib.stop()
    start(redundant, seed)
    finish_boot()
    success(COMMIT)
    assert lib.stat(0) == 0 and flash() == redundant
    lib.stop()
    print("PASS identical save restores missing redundancy and skips flash writes with two valid copies", flush=True)
if installer.digest(rom) in installer.RESPONSIVE_PORTABLE:
    start(one, r[1])
    finish_boot()
    assert ram() == r[1] and lib.stat(8) == 0
    lib.stop()
    partly_lost = bytearray(r[1])
    partly_lost[0x2345] ^= 0xFF
    start(one, bytes(partly_lost))
    finish_boot()
    assert ram() == r[1] and lib.stat(8) == 1
    lib.stop()
    assert simulated_install(rom, one, seed) == (one, [])
    legacy_record = bytearray(one)
    legacy_record[A + TAG_OFFSET:A + TAG_OFFSET + len(TAG)] = b"\xff" * len(TAG)
    direct_restore(bytes(legacy_record), r[1])
    older_game = bytearray(one)
    older_game[0x4000] ^= 1
    # A different installed game with a journal must not implicitly claim
    # the previous save. Both captures remain available.
    simulated_install(rom, bytes(older_game), seed, expect_error="does not own")
    # A recognized reinstall can replace game bytes without including either
    # slot in the programming operation.
    recognized, writes = simulated_install(rom, bytes(0x200000) + image[0x200000:], seed)
    assert writes == [0x200000] and recognized == image
    print("PASS first normal Save survives total SRAM loss, matching SRAM is untouched, one damaged byte is repaired, and reinstall preserves the committed record", flush=True)
print(
    "PASS in-game SAVE, saved message, cold Continue, all four restored banks",
    flush=True,
)
rng = Random(12)
second = bytes(rng.randrange(256) for _ in range(32768))
third = bytes(rng.randrange(256) for _ in range(32768))
start(one, seed)
finish_boot()
lib.set_ram(second)
success(COMMIT)
two = flash()
assert record(two, B) == (2, second) and record(two, A) == r
lib.stop()
direct_restore(two, second)
# Test interruption with the target already containing a previously valid record.
start(two, seed)
finish_boot()
lib.set_ram(third)
success(COMMIT)
total = lib.stat(0)
three = flash()
assert record(three, A) == (3, third) and record(three, B) == (2, second)
lib.stop()
for n in (1, 2, total // 2, total - 1, total):
    start(two, seed)
    finish_boot()
    lib.set_ram(third)
    lib.set_fault(n)
    call(COMMIT)
    assert lib.stat(1) and lib.stat(2) == 0
    torn = flash()
    lib.stop()
    assert record(torn, B) == (2, second)
    direct_restore(torn, second)
print(
    "PASS torn erase, first/mid payload, metadata and final marker; old record recovered",
    flush=True,
)
for pos in (0, 32768 + 4, 32768 + 6, 32768 + 8):
    corrupt = bytearray(two)
    corrupt[B + pos] ^= 1
    direct_restore(bytes(corrupt), r[1])
print(
    "PASS corrupt newest payload, generation, checksum and completion marker",
    flush=True,
)
start(two, seed)
finish_boot()
lib.set_ram(second)
success(p.pad - 17, 0x1C)  # ClearSAV
deleted = flash()
assert record(deleted, A) == (3, empty) and record(deleted, B) == (4, empty)
lib.stop()
direct_restore(deleted, empty)
corrupt = bytearray(deleted)
corrupt[B + 32768 + 8] = 0
direct_restore(bytes(corrupt), empty)
start(deleted, seed)
title_menu()
assert not any("CONTINUE" in s for s in screen())
lib.stop()
print("PASS deletion survives reboot and corrupt newest copy; no Continue", flush=True)
first_delete_writes = (
    1
    + (len(TAG) if portable else 0)
    + sum(b != 255 for b in deleted[A + 32768 : A + 32777])
)
for cut_at, expected in ((1, second), (first_delete_writes + 1, empty)):
    start(two, seed)
    finish_boot()
    lib.set_fault(cut_at)
    call(p.pad - 17, 0x1C)
    assert lib.stat(1) and lib.stat(2) == 0
    interrupted_delete = flash()
    lib.stop()
    direct_restore(interrupted_delete, expected)
print("PASS power cut before and after first deletion record commits", flush=True)
# Two valid generations astride 16-bit rollover.
wrap = bytearray(two)
for base, gen in [(A, 65534), (B, 65535)]:
    h = base + 32768
    wrap[h + 4 : h + 6] = struct.pack("<H", gen)
    wrap[h + 6 : h + 8] = struct.pack(
        "<H", binascii.crc_hqx(wrap[h + 4 : h + 6] + wrap[base:h], 65535)
    )
start(bytes(wrap), seed)
finish_boot()
lib.set_ram(third)
success(COMMIT)
rolled = flash()
lib.stop()
assert record(rolled, A) == (0, third)
direct_restore(rolled, third)
print("PASS generation wrap", flush=True)


# Exercise the native data-writing paths as well as the shared journal engine.
def setup_entry():
    start(one, seed)
    finish_boot()
    lib.set_ram(r[1])


def check_commit():
    assert lib.stat(3) == 1
    result = flash()
    assert record(result, B) == (2, ram())
    assert newest(result) == (2, ram())  # offline rescue agrees with machine code
    lib.stop()
    return result[B : B + 32768]


setup_entry()
box = bytes((i + 7) & 255 for i in range(0x462))
for i, b in enumerate(box):
    lib.poke(0xDA7F + i, b)
lib.poke(0xD5ED, 0x80)  # old box 1
lib.poke(0xCC26, 6)  # new box 7, on the other SRAM bank
bank_start = 0x1C * 0x4000
box_lookup = p.full_save + 0x33
signature = b"\xcd" + struct.pack("<H", box_lookup) + bytes.fromhex("5d 54 21 7f da")
box_entry = (
    image.index(signature, bank_start, bank_start + 0x4000) - bank_start + 0x4000
)
success(box_entry, 0x1C)  # after the user has confirmed the switch
result = check_commit()
assert result[0x4000:0x4462] == box and result[0x6000:0x6002] == b"\x00\xff"
print("PASS PC box switch across SRAM banks 2 and 3", flush=True)

# Stop at the instruction after the confirmed move's ordinary save returns.
# Older releases have no direct transfer command.
move_signature = bytes.fromhex("3e 01 ea 2b cf 06 1c 21")
move_offset = rom.find(move_signature)
if p == PROFILES[CURRENT_FOLLOWERS] or move_offset >= 0:
    assert move_offset >= 3 and rom.count(move_signature) == 1
    assert rom[move_offset - 3] == 0xcd and rom[move_offset + 10] == 0xc7
    setup_entry()
    source = bytearray(0x462)
    source[:3] = bytes([1, 0x13, 0xff])
    source[22:55] = bytes([0x13, *range(1, 33)])
    source[682:693] = bytes([0x93, 0x84, 0x92, 0x93] + [0x50] * 7)
    source[902:913] = bytes([0x96, 0x80, 0x95, 0x84] + [0x50] * 7)
    for i, value in enumerate(source):
        lib.poke(0xda7f + i, value)
    before = bytearray(ram())
    before[0x6000:0x6462] = bytes(0x462)
    before[0x6001] = 0xff
    lib.set_ram(bytes(before))
    lib.poke(0xd5ed, 0x80)  # active source box 1
    lib.poke(0xcf25, 0)
    lib.poke(0xcf26, 6)  # destination box 7
    lib.poke(0xcf27, 0)
    entry = 0x4000 + move_offset % 0x4000 - 3
    success(entry, move_offset // 0x4000, entry + 14)
    result = check_commit()
    assert result[0x30c0:0x30c2] == bytes([0, 255])
    assert result[0x6000:0x6462] == source
    assert result[0x35b1] == 0  # the internal transfer record is retired
    print("PASS confirmed Pokémon transfer commits both boxes in one flash generation", flush=True)

setup_entry()
lib.poke(0xD162, 3)  # identifiable party data for the post-trade save
success(p.trade_address, 1, p.trade_address + 5)
result = check_commit()
assert result[0x2F2C] == 3
print("PASS post-trade party save before completion text", flush=True)

setup_entry()
hall_entry = struct.unpack_from("<H", image, bank_start + 0x274)[0]
lib.poke(0xD5EF, 1)
for i in range(16):
    lib.poke(0xCC5B + i, 0x31 + i)
success(hall_entry, 0x1C)
assert check_commit()[0x598:0x5A8] == bytes(range(0x31, 0x41))
print("PASS Hall of Fame record committed at induction", flush=True)

if p.style_close:
    setup_entry()
    lib.poke(0xFFB5, 0x10)  # right button on the Options screen
    lib.poke(0xFFEF, 0)  # current intro is Yellow
    success(0x5E3E, 0x10)
    assert check_commit()[0x3524:0x3527] == b"YL\x01"
    print(
        "PASS Options intro selection commits without saving an adventure", flush=True
    )

start(image, seed)
finish_boot()
lib.set_ram(second)
success(0x4000)
assert ram() == second
lib.bad_chip()
assert lib.invoke(127, COMMIT, 1_000_000, 0xFF90) != 0xFF90 and lib.stat(0) == 0
assert bytes(lib.vram(a) for a in range(0x98E4, 0x98EF)) == bytes(
    [1, 2, 3, 4, 5, 0, 7, 8, 9, 10, 8]
)
lib.stop()
print(
    "PASS blank journal preserves all SRAM; unsupported chip displays FLASH ERROR",
    flush=True,
)
