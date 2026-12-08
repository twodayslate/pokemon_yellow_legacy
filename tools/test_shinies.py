"""Exercise the built game's shiny paths using PyBoy and the offline save fixture."""
import argparse
import gzip
import io
import re
from pathlib import Path

from pyboy import PyBoy

ROOT = Path(__file__).resolve().parents[1]
STAR = 0xEB
SHINY = bytes.fromhex("ba aa")
ORDINARY = bytes.fromhex("bb aa")


def symbols():
    result = {}
    for line in (ROOT / "pokeyellow.sym").read_text().splitlines():
        fields = line.split()
        if len(fields) == 2 and ":" in fields[0]:
            result[fields[1]] = tuple(int(n, 16) for n in fields[0].split(":"))
    return result


SYMBOL = symbols()
SPECIES = {name: n for n, name in enumerate(re.findall(
    r"^\s*db (?:DEX_)?(\w+)", (ROOT / "data/pokemon/dex_order.asm").read_text(), re.M), 1)}
DEX = re.findall(r"^\s*const DEX_(\w+)", (ROOT / "constants/pokedex_constants.asm").read_text(), re.M)


def addr(name):
    return SYMBOL[name][1]


def packed_name(text):
    return bytes(128 + ord(c) - ord("A") for c in text).ljust(11, b"\x50")


def old_save():
    data = bytearray(gzip.decompress((ROOT / "tools/cartridge_save/tests/overworld.gz").read_bytes()))
    def party(name, value):
        start = addr("sPartyData") - 0x8000 + addr(name) - addr("wPartyCount")
        data[start:start + len(value)] = value
    party("wPartyCount", bytes([6]))
    party("wPartySpecies", bytes([SPECIES["LAPRAS"]] * 6 + [255]))
    for n, nick in enumerate(("TIDE", "WAVE", "FOAM", "MIST", "SURF", "PEARL"), 1):
        record = bytearray(44)
        record[0] = SPECIES["LAPRAS"]
        record[1:4] = bytes([0, 30, 8])
        record[5:7] = bytes([21, 25])  # water, ice
        record[8] = 33  # Tackle
        record[14:17] = (512).to_bytes(3, "big")
        record[27:30] = (SHINY if n == 6 else ORDINARY) + bytes([35])
        record[33:] = bytes([8, 0, 30, 0, 16, 0, 16, 0, 16, 0, 16])
        party(f"wPartyMon{n}", record)
        party(f"wPartyMon{n}Nick", packed_name(nick))
        party(f"wPartyMon{n}OT", packed_name("TEST"))
    data[0x3523] = (~sum(data[0x2598:0x3523])) & 255
    data[0x3524:0x3527] = b"YL\x01"
    return bytes(data)


class Game:
    def __init__(self, rom, cgb, capture, save=None):
        self.gb = PyBoy(str(rom), window="null", cgb=cgb, ram_file=io.BytesIO(save or old_save()))
        self.gb.set_emulation_speed(0)
        self.mem = self.gb.memory
        self.capture = capture
        self.tick(1500)
        self.tap("start", 170)
        # Replaying an interrupted PC transfer can delay the Continue menu.
        for _ in range(12):
            if "CONTINUE" in self.text():
                break
            self.tick(10)
        assert "CONTINUE" in self.text(), self.text()
        self.tap("a", 65)
        self.tap("a", 160)
        assert self.get("wPartyCount") == 6

    def tick(self, frames=1):
        if frames > 1:
            self.gb.tick(frames - 1, False)
        self.gb.tick()

    def tap(self, button, frames=18):
        self.gb.button(button, 3)
        self.tick(frames)

    def get(self, name, size=None):
        a = addr(name)
        return self.mem[a] if size is None else bytes(self.mem[a:a + size])

    def put(self, name, value):
        a = addr(name)
        if isinstance(value, int):
            self.mem[a] = value
        else:
            self.mem[a:a + len(value)] = value

    def text(self):
        def decode(c):
            if c == STAR:
                return "★"
            if 128 <= c < 154:
                return chr(65 + c - 128)
            if 160 <= c < 186:
                return chr(97 + c - 160)
            if 0xf6 <= c <= 0xff:
                return str(c - 0xf6)
            if c == 0xbd:
                return "'s"
            if c == 0xe7:
                return "!"
            return " "
        tiles = self.get("wTileMap", 360)
        return "\n".join("".join(map(decode, tiles[i:i + 20])) for i in range(0, 360, 20))

    def state(self):
        save = io.BytesIO()
        self.gb.save_state(save)
        return save.getvalue()

    def restore(self, save):
        self.gb.load_state(io.BytesIO(save))

    def snapshot(self, name):
        if self.capture:
            self.gb.screen.image.convert("RGB").save(self.capture / (name + ".png"))

    def choose(self, index):
        pos = self.get("wCurrentMenuItem")
        for _ in range(abs(index - pos)):
            self.tap("down" if index > pos else "up")
        assert self.get("wCurrentMenuItem") == index, self.text()

    def start_item(self, label):
        self.tap("start", 65)
        rows = [line.strip() for line in self.text().splitlines() if line.strip()]
        self.choose(next(i for i, line in enumerate(rows) if label in line))
        self.tap("a", 80)

    def party(self, slot):
        self.start_item("MON")
        assert "PEARL" in self.text(), self.text()
        self.choose(slot)
        self.tap("a", 60)

    def action(self, name, frames=100):
        row = next(i for i, line in enumerate(self.text().splitlines()) if name in line)
        self.choose((row - self.get("wTopMenuItemY")) // 2)
        self.tap("a", frames)

    def palette(self, slot):
        return int.from_bytes(self.get("wGBCBasePalPointers", 8)[slot * 2:slot * 2 + 2], "little")

    def obj_palette(self, slot):
        self.mem[0xFF6A] = slot * 8
        out = []
        for i in range(8):
            self.mem[0xFF6A] = slot * 8 + i
            out.append(self.mem[0xFF6B])
        return bytes(out)

    def table(self, name, dex):
        bank, address = SYMBOL[name]
        start = address + 8 * (dex - 1)
        return bytes(self.mem[bank, start:start + 8])

    def until(self, label):
        for _ in range(25):
            if label in self.text():
                return
            self.tap("a", 60)
        raise AssertionError((label, self.text()))

    def pc(self):
        # Warp to the square facing the Viridian Pokémon Center PC. From
        # there all storage operations use the normal buttons and menus.
        pattern = r"map_const\s+VIRIDIAN_POKECENTER,\s*(\d+),\s*\d+\s*;\s*\$(\w+)"
        width, map_id = re.search(pattern, (ROOT / "constants/map_constants.asm").read_text()).groups()
        width, map_id = int(width), int(map_id, 16)
        def place(_):
            view = addr("wOverworldMap") + 7 + width + (width + 6) * 2 + 6
            for name, val in dict(wCurMap=map_id, wDestinationWarpID=255, wXCoord=13,
                    wYCoord=4, wXBlockCoord=1, wYBlockCoord=0, wCurMapTileset=0,
                    wCurrentTileBlockMapViewPointer=view.to_bytes(2, "little"),
                    wWalkCounter=0, wd736=0, wPlayerMovingDirection=0,
                    wSpritePlayerStateData1FacingDirection=0).items():
                self.put(name, val)
        bank, address = SYMBOL["LoadMapData"]
        self.gb.hook_register(bank, address, place, None)
        self.put("hWarpDestinationMap", map_id)
        self.put("wd72d", self.get("wd72d") | 8)
        self.tick(210)
        self.gb.hook_deregister(bank, address)
        self.tap("up")
        self.tap("a", 100)
        self.until("LOG OFF")
        self.tap("a", 65)
        self.until("WITHDRAW")


def run(args, cgb):
    g = Game(args.rom, cgb, args.capture)
    g.gb.button_press("down")
    g.tick(26)
    g.gb.button_release("down")
    g.tick(25)
    field = g.state()
    name = "cgb" if cgb else "dmg"
    for slot, shiny in [(0, False), (5, True)]:
        g.restore(field)
        g.party(slot)
        g.action("STATS", 180)
        assert "STATUS" in g.text() and ("★" in g.text()) == shiny, g.text()
        if cgb:
            table = "ShinyBattlePalettes" if shiny else "GBCBasePalettes"
            normal_start = addr("ShinyBattlePalettes") - 151 * 8
            start = addr(table) if shiny else normal_start
            assert g.palette(1) == start + DEX.index("LAPRAS") * 8
        g.snapshot(f"{name}-stats-{'shiny' if shiny else 'normal'}")
    print(name, "legacy save recognized on Stats", flush=True)
    if cgb:
        check_tower(g, field)
        g.restore(field)
        dex = DEX.index("LAPRAS") + 1
        walking = g.table("FollowerColors", dex)
        shiny_walk = g.table("ShinyFollowerColors", dex)
        assert g.obj_palette(g.get("wFollowerPaletteSlot")) == walking
        g.snapshot("field-normal")
        g.start_item("MON")
        assert g.obj_palette(0) == walking
        assert g.obj_palette(5) == shiny_walk
        g.snapshot("party")
        g.choose(5)
        g.tap("a", 60)
        g.action("FOLLOW")
        g.action("THIS MON")
        assert g.get("wFollowerPartySlot") == 5 and g.get("wFollowerShiny") == 1
        assert g.obj_palette(g.get("wFollowerPaletteSlot")) == shiny_walk
        g.snapshot("field-shiny")
        # Swap only DVs in the active slot to exercise cache invalidation.
        g.put("wPartyMon6DVs", ORDINARY)
        g.tick(30)
        assert g.obj_palette(g.get("wFollowerPaletteSlot")) == walking
        g.put("wPartyMon6DVs", SHINY)
        for dex, species in enumerate(DEX, 1):
            g.put("wPartyMon6", SPECIES[species])
            g.mem[addr("wPartySpecies") + 5] = SPECIES[species]
            g.tick(16)
            assert g.get("wFollowerDex") == dex
            assert g.obj_palette(g.get("wFollowerPaletteSlot")) == g.table("ShinyFollowerColors", dex), species
        print("CGB slot 6 follower colors for all 151, duplicate species in the party", flush=True)
        g.restore(field)
        g.put("wPartyMon6", SPECIES["EEVEE"])
        g.mem[addr("wPartySpecies") + 5] = SPECIES["EEVEE"]
        g.put("wNumBagItems", 1)
        g.put("wBagItems", [0x20, 1, 255])  # Fire Stone
        g.start_item("ITEM")
        g.tap("a", 70)
        g.tap("a", 95)
        g.choose(5)
        g.tap("a", 320)
        for _ in range(30):
            if g.get("wPartyMon6") == SPECIES["FLAREON"]:
                break
            g.tap("a", 65)
        assert g.get("wPartyMon6") == SPECIES["FLAREON"] and g.get("wPartyMon6DVs", 2) == SHINY
        print("Shiny Eevee evolved into shiny Flareon", flush=True)
    g.restore(field)
    g.pc()
    g.choose(1)
    g.tap("a", 65)
    # Scroll past the first four names to the shiny sixth party member.
    for _ in range(5):
        g.tap("down")
    assert "PEARL" in g.text() and "★" in next(l for l in g.text().splitlines() if "PEARL" in l), g.text()
    g.tap("a", 65)
    g.tap("a", 90)
    g.until("WITHDRAW")
    g.choose(0)
    g.tap("a", 65)
    assert g.get("wBoxMon1DVs", 2) == SHINY and "★" in g.text(), g.text()
    g.snapshot(name + "-pc")
    withdraw = g.state()
    g.tap("a", 65)
    g.action("STATS", 170)
    assert "★" in g.text() and "STATUS" in g.text(), g.text()
    g.restore(withdraw)
    g.tap("a", 65)
    g.tap("a", 100)
    g.until("WITHDRAW")
    assert g.get("wPartyCount") == 6 and g.get("wPartyMon6DVs", 2) == SHINY
    print(name, "scrolled PC list, deposit, boxed Stats and withdrawal", flush=True)
    g.restore(field)
    g.put("wPartyMon1DVs", SHINY)
    g.put("wMonDVStreamReady", 1)
    g.put("wMonDVStream", next_seed(ORDINARY).to_bytes(2, "little"))
    g.put("wCurEnemyLVL", 8)
    g.put("wCurOpponent", SPECIES["GYARADOS"])
    positions = []
    hook = SYMBOL["PlayShinyEntrance.spark"]
    g.gb.hook_register(*hook, lambda _: positions.append(g.gb.register_file.HL), None)
    g.until("FIGHT")
    g.gb.hook_deregister(*hook)
    first = addr("wTileMap") + 7 * 20 + 1
    assert positions == [first, first - 37, first + 6], positions
    assert g.get("wEnemyMonDVs", 2) == ORDINARY
    if cgb:
        assert g.palette(2) == addr("ShinyBattlePalettes") + 8 * DEX.index("LAPRAS")
        assert g.palette(3) == addr("ShinyBattlePalettes") - 8 * (151 - DEX.index("GYARADOS"))
        g.tick(10)
        g.snapshot("cgb-player-shiny")
    g.restore(field)
    # Seed the encounter generator. Its actual routine must produce this
    # shiny Gyarados and the wild battle must carry the DVs through to catch.
    g.put("wMonDVStreamReady", 1)
    g.put("wMonDVStream", next_seed(SHINY).to_bytes(2, "little"))
    g.put("wCurEnemyLVL", 8)
    g.put("wCurOpponent", SPECIES["GYARADOS"])
    g.put("wNumBagItems", 1)
    g.put("wBagItems", [1, 3, 255])  # three Master Balls
    g.put("wPokedexOwned", bytes([255]) * 19)
    sparks = []
    tones = []
    def on_spark(_):
        sparks.append(g.gb.register_file.HL)
    def on_chime(_):
        tones.append(g.gb.register_file.A)
    hook = SYMBOL["PlayShinyEntrance.spark"]
    sound = SYMBOL["PlaySoundWaitForCurrent"]
    g.gb.hook_register(*hook, on_spark, None)
    g.gb.hook_register(*sound, on_chime, None)
    captured_spark = False
    for i in range(1600):
        g.tick()
        if not captured_spark and sparks and STAR in g.get("wTileMap", 360):
            g.tick(3)
            g.snapshot(name + "-sparkle")
            captured_spark = True
        if "FIGHT" in g.text():
            break
        if i > 160 and i % 17 == 0:
            g.gb.button("a", 3)
    assert "FIGHT" in g.text() and g.get("wEnemyMonDVs", 2) == SHINY, g.text()
    tink = (addr("SFX_Tink_1") - addr("SFX_Headers_1")) // 3
    assert len(sparks) == 3 and captured_spark and tink in tones, (sparks, tones)
    g.gb.hook_deregister(*hook)
    g.gb.hook_deregister(*sound)
    if cgb:
        assert g.palette(3) == addr("ShinyBattlePalettes") + 8 * DEX.index("GYARADOS")
    g.tick(12)
    g.snapshot(name + "-battle")
    print(name, "wild battle rolled shiny Gyarados, chime and three entrance sparkles", flush=True)
    g.tap("down")
    g.tap("a", 65)
    assert "MASTER BALL" in g.text(), g.text()
    g.tap("a", 200)
    for _ in range(45):
        if g.get("wIsInBattle") == 0 and g.get("wBoxCount"):
            break
        if "YES" in g.text() and "NO" in g.text():
            g.tap("b", 60)
        else:
            g.tap("a", 48)
    g.tick(120)
    assert g.get("wBoxMon1") == SPECIES["GYARADOS"] and g.get("wBoxMon1DVs", 2) == SHINY, g.text()
    g.start_item("SAVE")
    g.tap("a", 220)
    result = io.BytesIO()
    g.gb.stop(ram_file=result)
    g = Game(args.rom, cgb, args.capture, result.getvalue())
    assert g.get("wBoxMon1DVs", 2) == SHINY and g.get("wBoxMon1") == SPECIES["GYARADOS"]
    assert g.get("wPartyMon6DVs", 2) == SHINY
    print(name, "catch into full party's PC, in-game Save and cold Continue", flush=True)
    g.gb.stop(False)


def check_tower(g, field):
    # Start the normal tower battle on a known roll, with and without the Scope.
    source = (ROOT / "constants/map_constants.asm").read_text()
    tower = int(re.search(r"map_const\s+POKEMON_TOWER_6F,.*?;\s*\$(\w+)", source).group(1), 16)
    for species, scope in [("GASTLY", False), ("GASTLY", True), ("MAROWAK", True)]:
        g.restore(field)
        rolls, sparks = [], []
        hooks = {
            "InitBattleCommon": lambda _: g.put("wCurMap", tower),
            "RollNewMonDVs": lambda _: rolls.append(1),
            "PlayShinyEntrance.spark": lambda _: sparks.append(g.get("wEnemyPortraitIsGhost")),
        }
        for symbol, observe in hooks.items():
            g.gb.hook_register(*SYMBOL[symbol], observe, None)
        g.put("wNumBagItems", int(scope))
        g.put("wBagItems", [0x48, 1, 255] if scope else [255])
        g.put("wMonDVStreamReady", 1)
        g.put("wMonDVStream", next_seed(SHINY).to_bytes(2, "little"))
        g.put("wCurEnemyLVL", 22)
        g.put("wCurOpponent", SPECIES[species])
        for _ in range(65):
            if "FIGHT" in g.text():
                break
            g.tap("a", 42)
        assert "FIGHT" in g.text() and g.get("wEnemyMonDVs", 2) == SHINY
        assert len(rolls) == 1 and sparks == ([0, 0, 0] if scope else [])
        assert g.get("wEnemyPortraitIsGhost") == int(not scope)
        if scope:
            assert g.palette(3) == addr("ShinyBattlePalettes") + DEX.index(species) * 8
        for symbol in hooks:
            g.gb.hook_deregister(*SYMBOL[symbol])
    print("Tower disguise and both Silph Scope reveals preserve the original DV roll", flush=True)


def mix(x):
    low, high = x & 255, x >> 8
    high ^= low
    low = (low + ((high << 4 | high >> 4) & 255)) & 255
    high ^= (low >> 1) | ((low & 1) << 7)
    return bytes((high, low))


def next_seed(pair):
    return next((x - 0x9E37) % 65536 for x in range(65536) if mix(x) == pair)


def verify_machine_code(rom):
    # Run the unmodified production roll and predicate exhaustively. Only the
    # test driver below occupies unused ROM in the emulator's private overlay.
    gb = PyBoy(str(rom), window="null", cgb=True, ram_file=io.BytesIO(old_save()))
    gb.set_emulation_speed(0)
    gb.tick(150, False)
    bank, roll = SYMBOL["RollNewMonDVs"]
    start, buffer = 0x7FC0, 0xC200
    def word(value):
        return value.to_bytes(2, "little")
    program = (b"\xf3\x31\xfe\xdf"  # DI / LD SP,$dffe
               + b"\xcd" + word(roll)
               + b"\x7c\xea" + word(buffer) + b"\x7d\xea" + word(buffer + 1)
               + b"\x21" + word(buffer) + b"\xcd" + word(addr("IsShinyDVs")))
    checkpoint = start + len(program)
    program += b"\x00\xc3" + word(start + 4)
    assert not any(gb.memory[bank, start:start + len(program)])
    gb.memory[bank, start:start + len(program)] = program
    gb.memory[addr("wMonDVStreamReady")] = 1
    gb.memory[addr("wMonDVStream"):addr("wMonDVStream") + 2] = [0, 0]
    gb.memory[0x2000] = bank
    gb.register_file.PC = start
    outcomes = {}
    def observe(_):
        first, second = gb.memory[buffer:buffer + 2]
        outcomes[first, second] = bool(gb.register_file.F & 0x80)
    gb.hook_register(bank, checkpoint, observe, None)
    for _ in range(500):
        gb.tick(2, False)
        if len(outcomes) == 65536:
            break
    gb.stop(False)
    expected = {(attack << 4 | 10, 0xAA) for attack in (2, 3, 6, 7, 10, 11, 14, 15)}
    assert len(outcomes) == 65536
    assert {pair for pair, shiny in outcomes.items() if shiny} == expected
    print("Game Boy CPU generated all 65,536 DV pairs and recognized exactly eight", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("rom", type=Path, default=ROOT / "pokeyellow_portable.gbc", nargs="?")
    ap.add_argument("--capture", type=Path)
    args = ap.parse_args()
    if args.capture:
        args.capture.mkdir(parents=True, exist_ok=True)
    verify_machine_code(args.rom)
    run(args, True)
    run(args, False)
