#!/usr/bin/env python3
"""Install a GB/GBC image using a USB Chromatic and a 4 MiB bottom-boot S29GL032 cart."""
import argparse
import binascii
import fcntl
import hashlib
import os
import plistlib
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

CAPACITY = 4 * 1024 * 1024
PROFILE = "GBFlash RTC with S29GL032 (bottom boot)"
VERSION = "v5.2.1+fredemmott.1"
RELEASE = "https://github.com/fredemmott/FlashGBX/releases/tag/v5.2.1%2Bfredemmott.1"
APP = Path("FlashGBX.app/Contents/MacOS/FlashGBX")
LOCAL_BACKEND = Path(__file__).resolve().parent.parent / "work/flashgbx-runtime" / APP
LOGO_SHA1 = "0745fdef34132d1b3d488cfbdf0379a39fd54b4c"
DUMP = ("--dmg-mbc", "5", "--dmg-romsize", "4mb")
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
AUTO_ROM = "2e8bfe2880873432220bba694e771c6b460b440cf673a124f2bc71b8599266ee"
RESPONSIVE_PORTABLE = {AUTO_ROM, "1d5f3a24aa08af21c38eaf90fad1fac067806406fc8d2223fcf2029331eb9ba7", "ec803bf816d2d6a9ace1d73ad5877d485ec438727d3bb13782995f769541953d", "5d1a6c75b489301ccba5cbc965a85701933aab837f83266b7b036ac05e0f0c10", "3007de979209fea6b358aae59970be225414a74d62c8100c7a9fd7f0c43b5b28", "61dccded9f032657398490d402b5fb0e50780dee1f017ecb18f473bdedf8d400", "8d1cf62eafe338cf9c4f6a07357eb6578ac873a1c6aff6081bcf35ea0f5dc13e", "59634d957bc37a63bd9db4f9cb417c5ffdede6905f44bcdd13dfdb5e07c6fe95", "855225b969f3f4fd7ce1c1c3b8ca7e863636901cb5c6cfc26bc5ddcc0b5a4b0a", "f2456a1dd6cf1242ffe331afc27198c7a7db0101b9bf931fcc765428b42f56ec", "1da61458bbff4843e22e1d35f05ea8e0c4205a86a59bc14c52ef19ff73a86b53", "4e83ecae30c2bbd66e388f01d4b643b7e0cda49e74b268102758e3211ea01636", "2e52bdd818e07e404483cd913d347b2bccd615bd3aa528c1934ddd655ab70ba7", "d5307c27c2f6a5ed0a16e506bfe3211c11ba1f7199ec2658820d4d6cdd80537c", "bbcd60bf981d023b5fdeb03a44e4d6fb8777760ae5c1d084a2276e807ee35f6a", "dcc0d71c08f06c8754e869e64c75457fe8cfeffe1fad75ccfab13fd298513ab6", "9cab27c32f59db6b15335860d6df33e542236b4399022a0e7ba089243631e110", "b4eeb4715b372b39571fe62d06374040ff1710824778fd9299795ad225de935e", "2cd8a1da6046298f13ee91a07acc6cc9d14a80dc3e97e66f2804e9e0544cd073", "cf6e46324bc18b0602fbcaea9cea8b97c09cf8596e3a0c11e182691af656a9fa", "823eecce8ccd30e44dcf2f4372de6e19d2959de574dc403e48bb76a62efdd0e8", "9dbaedcd89e178f16c03fd1eaab668623dac989c0b13b2f3f4d091d358a208a3", "123ef7ebb5b69a1d1ad9bd854f41627df17d876a4a2e58e407ea01e2a4fbf105", "93fe721c0fb96927fc5f41725017b84f83958a8e64c20d11e82c0df018f807d3", "4f4ef502c1c4fe356dc788e10374f6c4af389e386cad433c715e4131cd878704", "da33471df5192bfc7ae585e5c37c395b3f1675ad5b7c4a0643b8894a7fb1fe81", "f3281f8b0019deb36f7618efc86a0ead525a7407dbac0e210405d615af66bca3", "8e42a498d419f9542a7f302b7de234d4f7ef1ffb0cbcb3ab14faeff1379944ab", "c55c56c10274eff390c451882d7a54c15434b311dd6022ac1cdcf8ba69a3d839", "c44657168a53457f340aec32e57b06dc5552aaa317843b75ebd3bb24230337dc"}
RESPONSIVE_PORTABLE.add("2703bc0ab4924cee5239cb060253f94b0b6e6922d6e61ad53fef8188fb3894b7")
RESPONSIVE_PORTABLE.add("cd73f327ea01e5a1223a0fe1c95c56e4bb18647058b0a7dfbe734bf1b82aa60c")
RESPONSIVE_PORTABLE.add("5185a611a23046c35afe13a0f43a4012c5a2e5acf8b23fcbb85a75a0ff091809")
AUTO_RELEASES = RESPONSIVE_PORTABLE | {"3b76111d02e928bb581a0fcd12d80973da51e3c2da3595af1ff4d20e3e20509d"}
GAME_SIZE = 0x200000
SECTOR = 0x10000
INSTALL_MARK = b"YL/S29GL/MBC5/v1"
PROFILE_SECTOR = INSTALL_MARK.ljust(SECTOR, b"\xff")
SLOTS = (0x3e0000, 0x3f0000)
SAVE_TAG = b"YL/S29GL032/RAM1"
EARLIER_PORTABLE = {
    "3b249cc96726b1352edfbb331bca2124ddf9e1dfcd6e13217fe1407b660ec210",
    "96f42259d9ff1ec80983f7284c17abe4fdf16a515fc46db73b24071cd1c39365",
}
RESPONSIVE_DEDICATED = {
    "771f284c4fb6faf9cba08546a510cb7be09b90bfd6c704fafaba0530496f51b8",
    "b9c49bf251278eac3bebfcd481630d53f414ffcce77354d754780325c60ac68f",
    "3bfb47a40c6759ae9a22f37710929edbae6a62e63e56657ee3598f96c6f94659",
    "c9f11c4e5d8076d3a0ba0d96618b4386351da26c8fae0bae4cce33f208e8ecd7",
    "f5882fc426971b579ce4fb00b78ca9f42a002ceae75c1e2856963a69ed78c3f3",
    "38e9234fc638c78741fd9256dd530fca5f27cd5580520014d2d8dde191b4c700",
    "41ed880cd41abbefb8dcdc2b92f1ee90acf013b4d155c53ab53ac423126b4fd1",
    "8704c3b7786ce9cd9ad197ab6813ba3a0c5d5089c4583e9daa7b9ef6b2c94470",
    "72e51e01fa8412f4750400fb7b4c6517f80c64a3da9e1f6135bfef56b7d102d4",
    "036907e62b076dfbd7f01976dd7342a2fd0cb68b72dfe3756f430e8df593eca5",
    "bedcdd98792dede1830444f4e50e637a43b5bf83a66faaa387add60ff02901c0",
    "8fe38d659f15dd450cbbe4ba66c5ad80d0709135ccfe3a2272623db790264271",
    "236b5fef2f9b9fbbc69d55a66529fd88cd3686f134f0d5c6ca12cc9722e7e3cf",
    "793c5807266107ad32c86224d901d96efa6cc3bd63f9cf67afa6ef309b77e522",
    "a1bb2315e785928c449abe3b81fc2a0b44d8d3eabcd65594e633887c45a70c34",
    "7a85af91fa591afd56c1831bb0485a30fb0fd53dcd49971149a369727cc13d57",
    "edc263da671b75efdadd1b91c2a6df5ef94fcfcfc879326252fc7673b5c248df",
    "faf11e286c6f072acb94dd79fbfe4cccc087e04316f8c6b0911a726ef6e7b739",
    "6f307651f2d894cc76e4dd799bba048cd0910cac1a7e4b02e98fce73e1de6e8c",
    "f195bd7dd0ceb5f87a19d161ad3bc8c4340703121877e27477bf2d34c937f521",
    "57600606f73ca61d679a57182605505b2934494904c7c56cd6185decb7eac032",
    "74516ff7be586840d2838aabf961db96e9152d76b8bdb51b08b1ce73c3164ed4",
    "8db1cd30e0ae9567d7cf62a76fb053af816f93f2101fc2d594364966cd6fe064",
    "f40f6f638cf57f37391a98c307271a840bd3dbc1db45c15ae2ff8d8a9a64f30f",
    "8172faaad6376da6a4a5b1a0caa416064e8648886d57811fcfc42160294a1d76",
    "9cc68373e1fb584b3bd74ef138ac70c8c1d7a86860435a5bdd1ab17de118b501",
    "8fe1aee7567ede8c2869b3aa3b6c8bb9e3aeaf9264a10120b0f48933e3fa22b9",
    "a16088ab663f9bb79b16822545c76a4d54a9a09b29c4f2cd8aa5ed3d32efaab5",
    "101891b34179b5f30a6d558e35a2b70d1d592aca24cac5954a830bd633fa7c1a",
    "ba7fe6b70d11b17ecd4a775d7fa380a108ff1f2a4ccbf6aee2fdb853d29d8ba0",
    "dc72e25380fa38fd7fd8fb6264aaf2abf68c3aa2bc2b4ee9e6593a7b00cab591",
    "6b556ebf783e41261cb353979e7a7945386aa29182c4d5f48277c892eea6ef48",
    "971a64e0a99e56626370e7541260e5f063790e32ad4107b3f85d7a643810b6f1",
}
DEDICATED = {
    *RESPONSIVE_DEDICATED,
    "afb16daef69a0efa3be45c0dd72b6c6d68a47ff1020a988412121b29f3e48112",
    "30433f998abaf3b7639de0d8c99e7552a1646a73138e91c243d89905b0de2223",
    "4c0c4aa37ae779816bc4be4891449aa5bc397000fb815ef2f27b7c53d30ac6c9",
    "f1b078baf6b604b4b047d3e880296e2a3353af5716ea9a20043591c84287e418",
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load_image(path):
    with path.open("rb") as stream:
        data = stream.read(CAPACITY + 1)
    if len(data) > CAPACITY:
        raise ValueError("This cartridge holds at most 4 MiB.")
    if len(data) < 32768 or len(data) % 16384:
        raise ValueError("Expected a Game Boy ROM containing whole 16 KiB banks (at least 32 KiB).")
    if hashlib.sha1(data[0x104:0x134]).hexdigest() != LOGO_SHA1:
        raise ValueError("The Game Boy boot logo is invalid. Supply the finished ROM image.")
    if (-sum(data[0x134:0x14d]) - 25) & 255 != data[0x14d]:
        raise ValueError("The Game Boy header checksum is invalid.")
    size_code = data[0x148]
    odd_sizes = {0x52: 72, 0x53: 80, 0x54: 96}
    declared = 32768 << size_code if size_code <= 8 else odd_sizes.get(size_code, 0) * 16384
    if not declared or len(data) < declared:
        raise ValueError("The file is shorter than its declared ROM size or has an unknown size code.")
    end = 0x143 if data[0x143] & 0x80 else 0x144
    title = data[0x134:end].split(b"\0")[0].decode("ascii", "replace")
    print(f"{path}\nTitle {ascii(title)} | {len(data):,} bytes | mapper 0x{data[0x147]:02X}")
    image_hash = digest(data)
    print(f"SHA-256 {image_hash}")
    if data[0x147] not in (0, 8, 9, 0x19, 0x1a, 0x1b):
        print("This ROM requests mapper features beyond those established on this MBC5 board.")
    if image_hash in AUTO_RELEASES:
        print("Automatic saves: ordinary cartridge SRAM, with a flash backup on the verified red board.")
    elif image_hash in DEDICATED:
        print("Dedicated red-cart edition with flash-backed saves on the S29GL032 board.")
    elif data[0x149]:
        print("The existing game saves to flash. Persistence for a new game's save depends on its save code and the board.")
    return data


def find_backend():
    override = os.environ.get("FLASHGBX")
    candidates = [override] if override else [LOCAL_BACKEND, Path("/Applications") / APP, shutil.which("FlashGBX")]
    for candidate in candidates:
        if candidate and Path(candidate).is_file() and os.access(candidate, os.X_OK):
            binary = Path(candidate).resolve()
            config = "subdir" if binary == LOCAL_BACKEND else "appdata"
            cmd = [str(binary), "--cli", "--no-plugins", "--cfgdir", config, "--language", "en"]
            help_text = subprocess.check_output(cmd + ["--help"], text=True)
            if f"FlashGBX {VERSION}" not in help_text.splitlines():
                raise RuntimeError(f"This installer uses FlashGBX {VERSION}. Download it from {RELEASE}")
            return cmd
    raise RuntimeError(f"Install the Mac build from {RELEASE} or set FLASHGBX to its executable.")


def usb_target():
    if sys.platform != "darwin":
        raise RuntimeError("This installer uses macOS USB discovery.")
    tree = plistlib.loads(subprocess.check_output(["/usr/sbin/ioreg", "-a", "-l", "-p", "IOUSB"]))
    pending = tree if isinstance(tree, list) else [tree]
    players, bridges = [], []
    while pending:
        node = pending.pop()
        pending.extend(node.get("IORegistryEntryChildren", []))
        vid, pid = node.get("idVendor"), node.get("idProduct", 0)
        if vid == 0x374e and 0x101 <= pid <= 0x108:
            players.append((pid, node.get("locationID")))
        if (vid, pid) == (0x33aa, 0x120):
            bridges.append(node.get("locationID"))
    if len(players) != 1 or len(bridges) != 1:
        raise RuntimeError("Connect one powered Chromatic by USB. Its player interface and one FPGA bridge must be visible.")
    return players[0] + (bridges[0],)


def cartridge_action(backend, target, action, *options):
    if usb_target() != target:
        raise RuntimeError("The connected Chromatic changed. Stopping.")
    # The installed game's header can be blank or damaged. The hardware ID
    # gates programming independently, and load_image validates the new header.
    cmd = backend + ["--device-port", f"libusb:374e:{target[0]:04x}", "--mode", "dmg",
                     "--ignore-bad-header", "--action", action]
    proc = subprocess.run(cmd + list(map(str, options)), stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    report = ANSI.sub("", proc.stdout.decode("utf-8", "replace"))
    if proc.returncode or not re.search(r"^Connected to Chromatic\b", report, re.M):
        raise RuntimeError(f"FlashGBX {action} failed.\n{report[-3500:]}")
    return report


def require_chip(report):
    profile = re.search(r"^- " + re.escape(PROFILE) + r"(?: ← selected)?[ \t]*$", report, re.M)
    flash_id = re.search(r"^\[WR\s*/\s*AAA/\s*AA\] 01 7E 1A 00[ \t]*$", report, re.M)
    if not (profile and flash_id):
        raise RuntimeError(f"Cartridge identification did not match {PROFILE} (01 7E 1A 00).\n{report[-2200:]}")


def read_chip(run, path):
    run("backup-rom", *DUMP, path)
    data = path.read_bytes()
    if len(data) != CAPACITY:
        raise RuntimeError(f"Incomplete cartridge read ({len(data):,} of {CAPACITY:,} bytes).")
    return data


def backup_sram(run, folder, tmp):
    # This is the first reader operation. Save even a short/unstable first
    # capture for recovery. A reader reset may already have lost volatile RAM.
    path = folder / "original-32KiB.sav"
    for dest in (path, tmp / "second.sav"):
        run("backup-save", "--dmg-mbc", "5", "--dmg-savetype", "256k", dest)
        if dest.stat().st_size != 32768:
            raise RuntimeError(f"Incomplete SRAM backup at {dest}.")
    with path.open("rb+") as stream:
        os.fsync(stream.fileno())
    if path.read_bytes() != (tmp / "second.sav").read_bytes():
        raise RuntimeError(f"The two SRAM reads differ. First capture: {path}")
    print(f"Verified SRAM backup: {path}", flush=True)


def committed(sector):
    header = sector[0x8000:0x8009]
    return (header[:4] == b"YLS1" and header[8] == 0xa5 and
            binascii.crc_hqx(header[4:6] + sector[:0x8000], 0xffff)
            == int.from_bytes(header[6:8], "little"))


def automatic_image(image, original):
    """Called only after live chip ID/profile validation and two full reads."""
    if len(original) != CAPACITY or digest(image) not in AUTO_RELEASES:
        raise ValueError("Unexpected game or cartridge size for automatic installation.")
    erased = b"\xff" * SECTOR
    profile = original[GAME_SIZE:GAME_SIZE + SECTOR]
    if profile not in (erased, PROFILE_SECTOR):
        raise RuntimeError("The board marker sector at 0x200000 contains other data. Kept the backup.")
    if profile == erased:
        # The flash ID identifies the memory chip. Also corroborate the
        # expected mapper and high address line before assigning blank space.
        good_header = (hashlib.sha1(original[0x104:0x134]).hexdigest() == LOGO_SHA1 and
                       ((-sum(original[0x134:0x14d]) - 25) & 255) == original[0x14d])
        if not good_header or original[0x147] not in (0x19, 0x1a, 0x1b):
            raise RuntimeError("Could not confirm an MBC5 game on this unmarked board. Kept the backups.")
    slots = [original[i:i+SECTOR] for i in SLOTS]
    old_game = digest(original[:GAME_SIZE])
    previously_marked = old_game in AUTO_RELEASES and profile == PROFILE_SECTOR
    tagged = [s[0x8020:0x8030] == SAVE_TAG for s in slots]
    previous_portable = old_game in EARLIER_PORTABLE or old_game in AUTO_RELEASES
    if any(s != erased for s in slots):
        # An inactive journal from another installation must not replace a
        # current native save, even if its CRC happens to be valid.
        if not (previously_marked or old_game in DEDICATED or (previous_portable and any(tagged))):
            raise RuntimeError("The current game does not own the occupied save sectors. Kept the backups.")
        for sector in slots:
            if sector[0x8009:0x8020] != erased[0x8009:0x8020] or sector[0x8030:] != erased[0x8030:]:
                raise RuntimeError("Unrecognized data in the reserved save sectors. Kept the backups.")
        if not (previously_marked or any(tagged) or any(committed(s) for s in slots)):
            raise RuntimeError("Occupied save sectors lack a recognizable journal. Kept the backups.")
        if previous_portable and any(tagged) and not previously_marked:
            # Keep the earlier portable selection rules. It intentionally
            # ignored any untagged copy, even one with a later generation.
            if any(committed(s) and not tag for s, tag in zip(slots, tagged)):
                if profile == PROFILE_SECTOR:
                    raise RuntimeError("A board marker conflicts with the previous portable save. Kept the backups.")
                return image
    # A reinstall programs only the game. First use adds a single sector
    # directly after it. Neither length can reach the save sectors.
    return image if profile == PROFILE_SECTOR else image + PROFILE_SECTOR


def install(image, backend, target, backup_root):
    def run(action, *options):
        return cartridge_action(backend, target, action, *options)

    print(f"Chromatic Player {target[0] - 0x100}. Keep this cartridge inserted and USB connected throughout.")
    print("Save your game now. The reader restarts the Chromatic. Installing replaces the game and can replace its save.")
    if input("Type INSTALL to back up and install this ROM: ").strip() != "INSTALL":
        print("Canceled before accessing the cartridge.")
        return
    backup_root.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix=datetime.now().strftime("%Y%m%d-%H%M%S-"), dir=backup_root))
    backup = folder / "original-4MiB.gbc"
    print(f"Backup directory: {folder}", flush=True)
    with tempfile.TemporaryDirectory(dir=folder) as scratch:
        tmp = Path(scratch)
        automatic = digest(image) in AUTO_RELEASES
        if automatic:
            backup_sram(run, folder, tmp)
        print("Reading the full flash chip twice for a verified backup…", flush=True)
        original = read_chip(run, tmp / "first.gbc")
        if read_chip(run, tmp / "second.gbc") != original:
            raise RuntimeError("The two cartridge reads differ. Check the cartridge contacts.")
        # Flush the backup before giving the writer access to the cartridge.
        with (tmp / "first.gbc").open("rb+") as stream:
            os.fsync(stream.fileno())
        (tmp / "first.gbc").replace(backup)
        print(f"Backup: {backup}\nSHA-256 {digest(original)}", flush=True)
        print("Checking the flash chip ID and write profile…", flush=True)
        require_chip(run("flash-info"))
        if automatic:
            image = automatic_image(image, original)
            print("Recognized red board. In-game Save will also back up to flash.", flush=True)
        if image == original[:len(image)]:
            print("The cartridge already contains the supplied ROM byte for byte.")
            return
        snapshot = tmp / "install.gbc"
        snapshot.write_bytes(image)
        print("Writing the ROM. Leave the cartridge and USB cable connected…", flush=True)
        try:
            run("flash-rom", "--flashcart-type", PROFILE, snapshot)
            print("Reading back the cartridge to verify the installed image…", flush=True)
            actual = read_chip(run, tmp / "readback.gbc")
            expected = image + original[len(image):] if automatic else image
            if actual[:len(expected)] != expected:
                offset = next(i for i, (a, b) in enumerate(zip(actual, expected)) if a != b)
                raise RuntimeError(f"Readback differs at ROM offset 0x{offset:X}.")
        except (OSError, RuntimeError, KeyboardInterrupt) as error:
            raise RuntimeError(f"Installation unverified. The cartridge may be partially written. Backup: {backup}\n{error}") from error
    print(f"Installed and verified {len(image):,} bytes. SHA-256 {digest(image)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path, help="Finished .gbc or .gb image")
    parser.add_argument("--check", action="store_true", help="Validate and identify the input file offline")
    parser.add_argument("--backup-dir", type=Path, help="Backup parent (default: cartridge-backups beside the input ROM)")
    args = parser.parse_args()
    path = args.rom.expanduser().resolve()
    image = load_image(path)
    if args.check:
        return
    backend = find_backend()
    root = (args.backup_dir or path.parent / "cartridge-backups").expanduser().resolve()
    lock_path = Path(tempfile.gettempdir()) / f"chromatic-install-{os.getuid()}.lock"
    with lock_path.open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError("Another cartridge installation is running.")
        target = usb_target()
        try:
            install(image, backend, target, root)
        finally:
            print("If the handheld is in reader mode, power it off and back on to play.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        sys.exit("Canceled.")
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as exc:
        sys.exit(str(exc))
