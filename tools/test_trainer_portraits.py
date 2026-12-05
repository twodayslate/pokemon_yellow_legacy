"""Compare trainer battle frames in PyBoy with a built Red Full Color checkout."""
import argparse
import re
from pathlib import Path
from struct import iter_unpack

from PIL import Image

from compare_title_portraits import symbol_addresses
from test_field_colors import hardware_colors
from test_shinies import Game, ROOT, SPECIES, packed_name

# Palette counterparts for Yellow/Legacy trainers without a Red portrait.
EXCLUSIVE = dict(SMITH="NOBODY", CRAIG="NOBODY", WEEBRA="BIRD_KEEPER",
                 JANINE="KOGA", JOY="NOBODY", JENNY="SAILOR")


def classes(tree):
    return re.findall(r"^\s*trainer_const (\w+)", (tree / "constants/trainer_constants.asm").read_text(), re.M)


def picture_names(tree):
    lines = (tree / "gfx/pics.asm").read_text()
    return dict(re.findall(r'^(\w+)::\s+INCBIN "(gfx/(?:gs)?trainers/[^"]+)\.pic"', lines, re.M))


def colored(png, palette):
    colors = [tuple(((word >> shift) & 31) * 8 for shift in (0, 5, 10))
              for word, in iter_unpack("<H", palette)]
    with Image.open(png) as image:
        grays = image.convert("RGBA").convert("L")
        pixels = [colors[round((255 - value) / 85)] for value in grays.tobytes()]
        result = Image.new("RGB", grays.size)
        result.putdata(pixels)
        return result


def encounter(g, field, class_id, trainer_no=1, link=False):
    g.restore(field)
    if link:
        g.put("wLinkState", 4)
        g.put("wLinkEnemyTrainerName", packed_name("BLUE"))
        g.put("wEnemyPartyCount", 1)
        g.put("wEnemyPartySpecies", [SPECIES["EEVEE"], 255])
        g.put("wEnemyMon1HP", [0, 30])
    g.put("wTrainerNo", trainer_no)
    g.put("wCurOpponent", 200 + class_id)
    for _ in range(32):
        g.tick(60)
        if "fight" in g.text().lower():
            g.tick(15)
            return g.gb.screen.image.convert("RGB")
    raise AssertionError((class_id, trainer_no, g.text()))


def audit(rom, reference, capture):
    ref_rom = (reference / "pokered.gbc").read_bytes()
    ref_symbols = symbol_addresses(reference / "pokered.sym")

    def read(label, offset, size):
        bank, address = ref_symbols[label]
        start = bank * 0x4000 + address % 0x4000 + offset
        return ref_rom[start:start + size]

    ref_classes = classes(reference)
    ours = classes(ROOT)
    pics = picture_names(ROOT)
    rows = re.findall(r"^\s*pic_money (\w+),", (ROOT / "data/trainers/pic_pointers_money.asm").read_text(), re.M)
    ref_pics = dict(re.findall(r'^(\w+)::\s+INCBIN "(gfx/gstrainers/[^"]+)\.pic"',
                               (reference / "gfx/pics.asm").read_text(), re.M))
    ref_rows = re.findall(r"^\s*pic_money (\w+),", (reference / "data/trainers/pic_pointers_money.asm").read_text(), re.M)

    def ref_palette(name):
        slot = read("TrainerPalettes", ref_classes.index(name), 1)[0]
        return read("SuperPalettes", 8 * slot, 8)

    def ref_picture(label, stem):
        packed = reference / (stem + ".pic")
        assert read(label, 0, packed.stat().st_size) == packed.read_bytes(), label
        return reference / (stem + ".png")

    g = Game(rom, True, None)
    try:
        field = g.state()
        hero = ref_palette("NOBODY")
        player = colored(ref_picture("RedPicBack", "gfx/gstrainers/redb"), hero)
        cases = [(name, name, 1) for name in ours[1:]]
        cases.extend([("JESSIE_JAMES", "ROCKET", 42), ("LINK", "RIVAL1", 1)])
        for label, name, number in cases:
            class_id = ours.index(name)
            frame = encounter(g, field, class_id, number, link=label == "LINK")
            palette = ref_palette("NOBODY" if label == "LINK" else EXCLUSIVE.get(name, name))
            if label == "LINK":
                png = ref_picture("RedPicFront", "gfx/gstrainers/red")
            elif name in EXCLUSIVE or label == "JESSIE_JAMES":
                ptr = "JessieJamesPic" if label == "JESSIE_JAMES" else rows[class_id - 1]
                png = ROOT / (pics[ptr] + ".png")
            else:
                ref_id = ref_classes.index(name)
                ptr = ref_rows[ref_id - 1]
                assert read("TrainerPicAndMoneyPointers", (ref_id - 1) * 5, 2) == ref_symbols[ptr][1].to_bytes(2, "little")
                png = ref_picture(ptr, ref_pics[ptr])
            assert hardware_colors(g, 0xff68, 2) == hero
            assert hardware_colors(g, 0xff68, 3) == palette, label
            assert frame.crop((96, 0, 152, 56)).tobytes() == colored(png, palette).tobytes(), label
            assert frame.crop((16, 48, 64, 96)).tobytes() == player.tobytes(), label
            if capture:
                frame.save(capture / (label + ".png"))
        g.restore(field)
        g.put("wBattleType", 1)  # Old Man catching tutorial
        g.put("wCurOpponent", SPECIES["RATTATA"])
        g.put("wCurEnemyLVL", 5)
        for _ in range(65):
            g.tick(18)
            if "appeared" in g.text().lower():
                break
        else:
            raise AssertionError(g.text())
        g.tick(12)
        tutorial = g.gb.screen.image.convert("RGB").crop((16, 48, 64, 96))
        expected = colored(ref_picture("OldManPicBack", "gfx/gstrainers/oldmanb"), hero)
        assert tutorial.tobytes() == expected.tobytes()
        print(f"All {len(ours)-1} trainer classes, Jessie & James, the link opponent, Red and the Old Man passed.")
    finally:
        g.gb.stop(False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("--capture", type=Path)
    args = parser.parse_args()
    if args.capture:
        args.capture.mkdir(parents=True, exist_ok=True)
    audit(args.rom, args.reference, args.capture)
