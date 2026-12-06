"""Check Leaf's portraits and field actions on a disposable save in both Game Boy modes."""
import argparse
from pathlib import Path

from PIL import Image

from test_field_colors import rom_bytes
from test_field_effect_colors import run_field_animation
from test_machines import legacy_bag, return_to_field, warp
from test_shinies import Game, ROOT, addr
from test_trainer_portraits import classes, encounter


def tiles(image):
    """Pack an RGBDS grayscale image into 2bpp, one tile column at a time."""
    image = image.convert("L")
    result = bytearray()
    for x in range(0, image.width, 8):
        for y in range(0, image.height, 8):
            for dy in range(8):
                row = [(255 - image.getpixel((x + dx, y + dy))) // 85 for dx in range(8)]
                for plane in (0, 1):
                    result.append(sum(((p >> plane) & 1) << (7 - i) for i, p in enumerate(row)))
    return bytes(result)


def vram(g, label, length):
    start = addr(label)
    return bytes(g.mem[0, start:start + length])


def audit(rom, cgb, captures):
    save = bytearray(legacy_bag([(6, 1), (0x4c, 1)]))
    offset = addr("sMainData") - 0x8000 + addr("wPlayerGender") - addr("wMainDataStart")
    save[offset] = 1
    save[0x3523] = (~sum(save[0x2598:0x3523])) & 255
    g = Game(rom, cgb, None, save)

    def snap(name):
        if captures:
            g.gb.screen.image.save(captures / (name + ".png"))

    try:
        assert g.get("wPlayerGender") == 1
        warp(g, "PALLET_TOWN", 7, 8)
        field = g.state()
        assert vram(g, "vNPCSprites", 192) == rom_bytes(g, "GreenSprite", 0, 192)
        g.put("wRegisteredTool", [6, 6 ^ 255])
        g.tap("select", 120)
        return_to_field(g)
        assert g.get("wWalkBikeSurfState") == 1
        g.tap("left", 30)
        assert vram(g, "vNPCSprites", 192) == rom_bytes(g, "GreenBikeSprite", 0, 192)
        assert vram(g, "vNPCSprites2", 192) == rom_bytes(g, "GreenBikeSprite", 192, 192)
        snap("bike")
        g.restore(field)
        warp(g, "PALLET_TOWN", 5, 13)
        g.tap("down", 32)
        g.put("wRegisteredTool", [0x4c, 0xb3])
        g.gb.button("select", 3)
        for frame in range(450):
            if frame and frame % 40 == 0:
                g.gb.button("a", 3)
            g.tick()
            if g.mem[0xfe9e] == 0xfd and 0 < g.mem[0xfe9c] < 160:
                break
        else:
            raise AssertionError(g.text())
        for facing, tile in (("Front", 2), ("Back", 6), ("Side", 10)):
            start = addr("vNPCSprites") + 16 * tile
            assert bytes(g.mem[0, start:start + 32]) == rom_bytes(g, "GreenFishingTiles" + facing, 0, 32)
        g.tick(8)
        snap("fish")
        g.restore(field)
        g.put("hTileAnimations", 0)  # AnimateHallOfFame takes over the map tile memory.
        run_field_animation(g, ["HoFLoadPlayerPics"], lambda: None)
        front = Image.open(ROOT / "gfx/player/green.png")
        canvas = Image.new("L", (56, 56), 255)
        canvas.paste(Image.open(ROOT / "gfx/player/greenb.png"), (8, 8))
        assert vram(g, "vFrontPic", 784) == tiles(front)
        assert vram(g, "vBackPic", 784) == tiles(canvas)
        encounter(g, field, classes(ROOT).index("YOUNGSTER"))
        assert vram(g, "vBackPic", 784) == tiles(canvas)
        g.restore(field)
        g.start_item("YELLOW")
        g.tick(35)
        snap("card")
        card = Image.open(ROOT / "gfx/player/leaf_card.png").convert("L")
        assert vram(g, "vChars2", 28 * 16) == tiles(card.crop((8, 0, 40, 56)))
        # Every inked pixel fits within the four columns and six rows shown on the card.
        x0, y0, x1, y1 = card.point(lambda p: 255 - p).getbbox()
        assert 8 <= x0 < x1 <= 40 and 0 <= y0 < y1 <= 48
    finally:
        g.gb.stop(False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("--capture", type=Path)
    args = parser.parse_args()
    for mode in (True, False):
        output = args.capture / ("cgb" if mode else "dmg") if args.capture else None
        if output:
            output.mkdir(parents=True, exist_ok=True)
        audit(args.rom, mode, output)
        print("PASS Leaf's saved gender, bicycle, rod, Trainer Card, battle and Hall of Fame", "CGB" if mode else "DMG")
