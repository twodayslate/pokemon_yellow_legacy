#!/usr/bin/env python3
"""Build an offline, hash-locked Yellow Legacy cartridge image."""

import argparse
import binascii
import hashlib
import os
import struct
import subprocess
import tempfile
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent
DEFAULT = Path.home() / "Downloads/Pokemon_Yellow_Legacy.gbc"
FOLLOWERS = DEFAULT.with_name("Pokemon_Yellow_Legacy_Classic_Color_Followers.gbc")
PREVIOUS_FOLLOWERS = "332dcc1931510bc1179899be98f5841250b5ae27f506b92150b2d464303d9d68"
OPTIONS_FOLLOWERS = "ee42de69ab0d41e343b8528ca8f9865514362ab7394df85f96935ca6b95da86f"
TITLE_FOLLOWERS = "f6920a8c0099d789c23bf67f1e932628ccd5064620b68c75cfe9ef79176b4e16"
SHINY_FOLLOWERS = "85baaf7827aaf5cc87031973508973ac91401145fdc0fa7e494bbc1e14ef98b6"
TM_CASE_FOLLOWERS = "133ad3bb51e868e800ec13064926c1fdad19c6b7e95fc69db701103c44efdaef"
GIFT_TM_FOLLOWERS = "e7885747b7333bea1ff11e79fa1a199ea161adc380a4b0b75b331f29f0e49b79"
FIELD_FEATURES_FOLLOWERS = "0fddb27b72799271870885c38158fefab8bd620868a038b295597440c930540a"
BOX_LABEL_FOLLOWERS = "fa9c0b711266578eb3cc3113fabde257aeefd30032075c473e5bd4b31af56dba"
FOLLOWER_PALETTE_FIX = "cd73538323db08a63d33241db984387cc34063e70c5d721a979fdd35ee36a00b"
FIELD_COLOR_AUDIT = "6cb9cf09ea1c4d26b2a088a85e08c295f2d5bfa6e66ba9c964d7bc27a6de348d"
HEALING_COLORS = "0a9b8833b317b412fa1967b0cc6d0e588c34c8b4a66fe2391820ce42a394417d"
BATTLE_BALL_COLORS = "328fbc17cd0997c48c23a1424a6fde5c4c08facdff5e988bb5534cc1b8db8174"
OVERWORLD_CHARACTERS = "8733caa62ed9ca75acda0762083eae9971f03281d7403d2d3dcb45c49d5914bb"
TRAINER_PORTRAITS = "9ad2e3b1f00d9bd9b5a2cc1ead14a23540c4e3e182366a5a5feb2eec778a07a3"
CRYSTAL_CANOPY = "e17251adbb635053d11768e98c845eeeb916785c7cbfeaf1a5b7937ccfd1cd2a"
PC_BOXES = "f69125c13b824b9e75c32d736d0be759255354546283a05f3e939923b36c6d25"
BATTLE_EFFECT_COLORS = "47b5ae5fe0054a6a38d3164916218a826b495161ee824acf34e01b71e3373007"
CATCH_ODDS = "af8ef20d0fbf32cbdf7d1100eb1b54c308bb846366700be08257b0b54e303d89"
TRAINER_ALERT = "ebf34b842b0285805e3e72010f2228a4130d87b486a39a6918ca4eb8a7e07e7a"
HEALING_MACHINE = "cd94bbf706e9b77063c0df7575a8435db6807fa26f4f8778fb8f21e4a4086f3f"
SCRIPTED_EFFECTS = "816a1e005bf0f0abe76aab56d92ab798ec0cf421a16af2ae54a3a3512b8edfd1"
LEAF_PLAYER = "258580c8abb1624d99d44ba30c2ed4afc125309cf33f90f257f2ddb89e7c9b4b"
BATTLE_RULES = "25e33193b9ce018c4f3fe77c1b606ba0b689e9fdf845cd06143354d3f0130150"
BLUE_EXP_BAR = "65e5a65e8b56ef2e89a595283b02887a33884511909025f5ad1dec18707b832d"
CRYSTAL_BITE = "6dbd631ee347fbfe1727eae4b7226617789a76589a7354383b6d768c1ca00147"
CRYSTAL_MOVES = "b202b376fb860add14a9919e174cbbb25a5fa244c555e9a43118295454fb5e77"
FAST_CONNECTIONS = "12da64571361b04d8fcddfdbef4a874c0f1f102b0d8d88f86083b8ac79d2b016"
CAPTURE_STARS = "9509374d33baef8267b80b5fd26390dfc9e5a444e653ef108cacd88a7c91960f"
SHADED_BALLS = "299457510cec4ae6daf4c5fdf02a5fb1ca4ff261d5e24aa34909c64cc9400387"
GRAY_WALL = "8188da80eb166254958eb598c3002199264d83e86dbd34980923694357fd653e"
CRYSTAL_CENTER_WALL = "49d5b1d9aab3a22e570fda197aebef4336151316a233b1c60ac457dd8a4503bd"
MANUAL_FAINT_FOLLOWERS = "a756447c590a7f9c381588e21d596e71e1684a61644b89dc0e0d0dfdf931f2e1"
SHINY_EVOLUTION_FOLLOWERS = "dfe6d9bd5f28c1c532b9c27f1cd2b92718d873403d3e3b3208b80236c205ff4b"
CURRENT_FOLLOWERS = "a0a2ee09d6f4eb2ca8150a6e71ca681ccfe5a2f3770246f4d5fdfed9c3af2fb1"
SLOTS = (0x3E0000, 0x3F0000)
SECTOR = 65536


class Profile(NamedTuple):
    name: str
    boot_call: int
    dma: int
    full_save: int  # Immediately after SaveSAVtoSRAM2's final CALL/RET
    pad: int  # Immediately after ClearSAV's final CALL/RET
    close: int
    style_close: int  # zero for stock
    hall: int
    trade_address: int
    trade_instructions: str
    options_save: bool = False


PROFILES = {
    "ef8908fe2650f671160c89cebf4e361aa79a81ddca63e23eb9cd3132adb5c893": Profile(
        "Yellow Legacy v1.0.10",
        0x1CFB,
        0x4A84,
        0x7B06,
        0x7E06,
        0x7E1F,
        0,
        0x7DA3,
        0x5AC8,
        "21 b9 c4 11 f3 5a cd 2f 17 3e 50 cd b7 3e",
    ),
    "7c96e29e02ab49258bc9c8a586f245e7efa6abc2e016e8241be5a364303129fb": Profile(
        "Classic Color",
        0x1CCE,
        0x4AC3,
        0x602C,
        0x632C,
        0x6345,
        0x3E9D,
        0x62C9,
        0x5B7F,
        "21 b9 c4 11 aa 5b cd 58 17 3e 50 cd a8 3e",
    ),
    PREVIOUS_FOLLOWERS: Profile(
        "Classic Color Followers (4546dec)",
        0x1CD9,
        0x4AC9,
        0x5FC6,
        0x62C6,
        0x62DF,
        0x3EA8,
        0x6263,
        0x5BCC,
        "21 b9 c4 11 f7 5b cd 63 17 3e 50 cd b3 3e",
    ),
    SHINY_FOLLOWERS: Profile(
        "Classic Color Followers (Options Save)",
        0x1CD9, 0x4AC9, 0x6089, 0x6389, 0x63A2, 0, 0x6326, 0x5BCC,
        "21 b9 c4 11 f7 5b cd 63 17 3e 50 cd b3 3e", True,
    ),
}
# These releases share the same cartridge hook addresses.
PROFILES[TITLE_FOLLOWERS] = PROFILES[SHINY_FOLLOWERS]
PROFILES[OPTIONS_FOLLOWERS] = PROFILES[SHINY_FOLLOWERS]
PROFILES[GIFT_TM_FOLLOWERS] = PROFILES[SHINY_FOLLOWERS]._replace(
    name="Classic Color Followers (TM Case)",
    dma=0x4ACB, trade_address=0x5BCE,
    trade_instructions="21 b9 c4 11 f9 5b cd 63 17 3e 50 cd b3 3e",
)
PROFILES[TM_CASE_FOLLOWERS] = PROFILES[GIFT_TM_FOLLOWERS]
PROFILES[FIELD_FEATURES_FOLLOWERS] = PROFILES[GIFT_TM_FOLLOWERS]
PROFILES[BOX_LABEL_FOLLOWERS] = PROFILES[GIFT_TM_FOLLOWERS]
PROFILES[FOLLOWER_PALETTE_FIX] = PROFILES[BOX_LABEL_FOLLOWERS]._replace(
    name="Classic Color Followers (field palette fix)",
    trade_address=0x5BDF,
    trade_instructions="21 b9 c4 11 0a 5c cd 63 17 3e 50 cd b3 3e",
)
PROFILES[FIELD_COLOR_AUDIT] = PROFILES[FOLLOWER_PALETTE_FIX]
PROFILES[HEALING_COLORS] = PROFILES[FIELD_COLOR_AUDIT]._replace(
    name="Classic Color Followers (scripted follower colors)",
    dma=0x4AD0, trade_address=0x5BE4,
    trade_instructions="21 b9 c4 11 0f 5c cd 63 17 3e 50 cd b3 3e",
)
PROFILES[BATTLE_BALL_COLORS] = PROFILES[HEALING_COLORS]
PROFILES[OVERWORLD_CHARACTERS] = PROFILES[BATTLE_BALL_COLORS]._replace(
    name="Classic Color Followers (overworld color editions)",
    dma=0x4AC2, trade_address=0x5C34,
    trade_instructions="21 b9 c4 11 5f 5c cd 63 17 3e 50 cd b3 3e",
)
PROFILES[TRAINER_PORTRAITS] = PROFILES[OVERWORLD_CHARACTERS]
PROFILES[CRYSTAL_CANOPY] = PROFILES[TRAINER_PORTRAITS]
PROFILES[PC_BOXES] = PROFILES[CRYSTAL_CANOPY]._replace(
    name="Classic Color Followers (registered tools and PC boxes)",
    full_save=0x6096, pad=0x62A8, close=0x62C1, hall=0x6245,
)
PROFILES[BATTLE_EFFECT_COLORS] = PROFILES[PC_BOXES]
PROFILES[CATCH_ODDS] = PROFILES[BATTLE_EFFECT_COLORS]
PROFILES[TRAINER_ALERT] = PROFILES[CATCH_ODDS]
PROFILES[HEALING_MACHINE] = PROFILES[TRAINER_ALERT]._replace(
    name="Classic Color Followers (healing machine and later palette fixes)",
    full_save=0x60C1, pad=0x62D3, close=0x62EC, hall=0x6270,
)
PROFILES[SCRIPTED_EFFECTS] = PROFILES[HEALING_MACHINE]
PROFILES[LEAF_PLAYER] = PROFILES[SCRIPTED_EFFECTS]
PROFILES[BATTLE_RULES] = PROFILES[LEAF_PLAYER]
PROFILES[BLUE_EXP_BAR] = PROFILES[BATTLE_RULES]._replace(
    name="Classic Color Followers (battle EXP bar)",
    trade_instructions="21 b9 c4 11 5f 5c cd 63 17 3e 50 cd a3 3e",
)
PROFILES[CRYSTAL_BITE] = PROFILES[BLUE_EXP_BAR]
PROFILES[CRYSTAL_MOVES] = PROFILES[CRYSTAL_BITE]
PROFILES[FAST_CONNECTIONS] = PROFILES[CRYSTAL_MOVES]
PROFILES[CAPTURE_STARS] = PROFILES[FAST_CONNECTIONS]
PROFILES[SHADED_BALLS] = PROFILES[CAPTURE_STARS]
PROFILES[GRAY_WALL] = PROFILES[SHADED_BALLS]
PROFILES[CRYSTAL_CENTER_WALL] = PROFILES[GRAY_WALL]
PROFILES[MANUAL_FAINT_FOLLOWERS] = PROFILES[CRYSTAL_CENTER_WALL]
PROFILES[SHINY_EVOLUTION_FOLLOWERS] = PROFILES[MANUAL_FAINT_FOLLOWERS]
PROFILES[CURRENT_FOLLOWERS] = PROFILES[SHINY_EVOLUTION_FOLLOWERS]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def current_game(source):
    if sha(source) != PREVIOUS_FOLLOWERS:
        return source
    # The menu is native game code. Use the exact rebuilt edition when the
    # previous, verified Followers ROM is supplied to the cartridge builder.
    checkout = ROOT.parents[1]
    rom = checkout / "pokeyellow.gbc"
    if not rom.exists() or sha(rom.read_bytes()) != CURRENT_FOLLOWERS:
        subprocess.run(["make", "-C", str(checkout), "pokeyellow.gbc"], check=True)
    data = rom.read_bytes()
    if sha(data) != CURRENT_FOLLOWERS:
        raise ValueError("The rebuilt Followers game did not match the current release SHA-256")
    return data


def publish(out, data):
    # Link a complete, flushed file into place without overwriting any backup.
    with tempfile.NamedTemporaryFile(dir=out.parent) as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
        os.link(f.name, out)


def offset(bank, address):
    return bank * 0x4000 + address % 0x4000


def patch(original, profile, portable=False, *, install_marker=True, live_save=True):
    data = bytearray(original)
    if len(data) != 0x200000 or data[0x147:0x14A] != bytes([0x1B, 6, 3]):
        raise ValueError("Unsupported geometry; expected 2 MiB MBC5 + 32 KiB SRAM")
    with tempfile.TemporaryDirectory() as temp:
        t = Path(temp)
        live_save = live_save and profile.options_save
        defines = {
            "ORIGINAL_DMA": profile.dma,
            "ORIGINAL_CLOSE": profile.close,
            "ORIGINAL_HALL": profile.hall,
            "HAS_STYLE": bool(profile.style_close),
            "ORIGINAL_STYLE_CLOSE": profile.style_close,
            "PORTABLE": portable,
            "AUTO_INSTALL": portable and profile.options_save and install_marker,
            "LIVE_SAVE": live_save,
        }
        args = [f"-D{k}={int(v)}" for k, v in defines.items()]
        if live_save:
            # UpdateMusicCTimes(1) uses the native banked sound driver.
            if original[0x2180:0x218e] != bytes.fromhex("c5 e5 06 02 21 af 50 c7 e1 c1 0d 20 f3 c9"):
                raise ValueError("Unexpected native music update routine")
            table = [binascii.crc_hqx(bytes([n]), 0) for n in range(256)]
            (t / "crc-table.bin").write_bytes(bytes(n & 255 for n in table) + bytes(n >> 8 for n in table))
        if live_save or portable:
            args += ["-I", str(t) + "/", "-I", str(ROOT) + "/"]
        if portable:
            # Uppercase letters from the verified input's native 1bpp font.
            (t / "letters.1bpp").write_bytes(original[0x10600 : 0x10600 + 26 * 8])
        subprocess.run(
            [
                os.environ.get("RGBASM", "rgbasm"),
                *args,
                "-o",
                t / "journal.o",
                ROOT / "journal.asm",
            ],
            check=True,
        )
        subprocess.run(
            [
                os.environ.get("RGBLINK", "rgblink"),
                "-o",
                t / "overlay",
                "-n",
                t / "symbols",
                t / "journal.o",
            ],
            check=True,
        )
        overlay = (t / "overlay").read_bytes()
        symbols = {}
        for line in (t / "symbols").read_text().splitlines():
            words = line.split()
            if len(words) == 2 and ":" in words[0]:
                symbols[words[1]] = tuple(int(v, 16) for v in words[0].split(":"))

    def install(begin, end):
        bank, addr = symbols[begin]
        endbank, stop = symbols[end]
        if bank != endbank or not 0x4000 <= addr < stop <= 0x8000:
            raise ValueError(f"Overlay bounds: {begin}")
        a = offset(bank, addr)
        b = a + stop - addr
        if any(data[a:b]):
            raise ValueError(f"Occupied overlay region: {begin}")
        data[a:b] = overlay[a:b]

    def hook(bank, addr, old, label, tail=False):
        i = offset(bank, addr)

        def call(n):
            return b"\xcd" + struct.pack("<H", n)

        expected = call(old) + (b"\xc9" if tail else b"")
        if data[i : i + len(expected)] != expected or symbols[label][0] != (
            1 if bank == 0 else bank
        ):
            raise ValueError(f"Unexpected hook at {bank:02x}:{addr:04x}")
        data[i : i + 3] = call(symbols[label][1])

    install("Payload", "PayloadEnd")
    install("BootWrapper", "BootWrapperEnd")
    install("SaveWrapper", "SaveWrappersEnd")
    hook(0, profile.boot_call, profile.dma, "BootWrapper")
    hook(0x1C, profile.full_save - 4, profile.close, "SaveWrapper", True)
    hook(0x1C, profile.pad - 4, profile.close, "DeleteWrapper", True)
    # Only the Hall of Fame write calls this wrapper. Its read/display path
    # shares a copy routine with the writer and must never trigger an erase.
    i = offset(0x1C, 0x4273)
    if data[i : i + 6] != b"\x21" + struct.pack("<H", profile.hall) + b"\x06\x1c\xc7":
        raise ValueError("Unexpected Hall of Fame call")
    data[i + 1 : i + 3] = struct.pack("<H", symbols["HallWrapper"][1])
    # Complete the existing party save before displaying "Trade completed!".
    i = profile.trade_address
    expected = bytes.fromhex(profile.trade_instructions)
    if data[i : i + 14] != expected:
        raise ValueError("Unexpected trade completion call")
    data[i : i + 14] = expected[9:] + expected[:9]
    if profile.style_close:
        install("StyleWrapper", "StyleWrapperEnd")
        hook(0x10, 0x5E6B - 3, profile.style_close, "StyleWrapper")
    if not portable:
        data[0x143] = 0xC0  # The dedicated edition requires Color WRAM.
    data[0x14D] = (-sum(data[0x134:0x14D]) - 25) & 255
    data[0x14E:0x150] = bytes(2)
    data[0x14E:0x150] = struct.pack(">H", sum(data) & 65535)
    return bytes(data)


def build():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path, nargs="?")
    parser.add_argument(
        "--mode", choices=("sram", "red-cart", "portable"), default="sram"
    )
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--inspect-dump",
        type=Path,
        help="Check a baseline full-chip dump for erased journal sectors, offline",
    )
    a = parser.parse_args()
    rom = (a.rom or (FOLLOWERS if a.mode == "portable" else DEFAULT)).expanduser()
    original = rom.read_bytes()
    hashed = sha(original)
    if hashed not in PROFILES:
        parser.error(f"Unknown ROM SHA-256 {hashed}; no changes written")
    if a.inspect_dump:
        dump = a.inspect_dump.read_bytes()
        if len(dump) != 0x400000 or any(
            dump[s : s + SECTOR] != b"\xff" * SECTOR for s in SLOTS
        ):
            parser.error(
                "Baseline dump does not contain two erased journal sectors; preserve it for recovery"
            )
        print("Erased sectors verified in baseline dump", sha(dump))
    print(PROFILES[hashed].name, hashed)
    if a.mode == "sram" and a.output is None:
        print("Standard SRAM image ready:", rom)
        return
    suffix = "_PortableSave.gbc" if a.mode == "portable" else "_RedCart_FlashSave.gbc"
    out = a.output or rom.with_name(rom.stem + suffix)
    if a.mode != "sram":
        original = current_game(original)
        if sha(original) != hashed:
            hashed = sha(original)
            print("Building from updated source:", PROFILES[hashed].name, hashed)
    data = (
        original
        if a.mode == "sram"
        else patch(original, PROFILES[hashed], a.mode == "portable")
    )
    if out.resolve() == rom.resolve():
        parser.error("Choose a distinct output path")
    if out.exists():
        if out.read_bytes() != data:
            parser.error(
                "Output already exists with different content; choose another path"
            )
    else:
        # Publish only the finished file, never replace an existing file.
        publish(out, data)
    print(out, sha(data))


if __name__ == "__main__":
    build()
