"""Audit all 151 rendered Stats portraits and both contexts of the back loader.

Uses only disposable emulator SRAM. Before images require their matching .sym.
Front images are crops of real Stats frames. Back images decode the VRAM written
by the real Hall of Fame back loader; they are not full Hall of Fame screenshots.
"""
import argparse
import base64
import hashlib
import json
import re
from pathlib import Path
from struct import iter_unpack

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps

from test_field_colors import hardware_colors, remap, rom_bytes
from test_field_effect_colors import run_field_animation
from test_shinies import DEX, Game, ORDINARY, ROOT, SHINY, SPECIES, SYMBOL, addr


def load_symbols(rom):
    symbols = rom.with_suffix('.sym')
    if not symbols.exists():
        symbols = ROOT / 'pokeyellow.sym'  # cartridge overlays preserve native symbols
    SYMBOL.clear()
    for line in symbols.read_text().splitlines():
        fields = line.split()
        if len(fields) == 2 and ':' in fields[0]:
            SYMBOL[fields[1]] = tuple(int(n, 16) for n in fields[0].split(':'))


def palette(g, index, shiny=False):
    offset = 8 * (index - (0 if shiny else 151))
    data = rom_bytes(g, 'ShinyBattlePalettes', offset, 8)
    colors = [tuple(((color >> shift) & 31) * 8 for shift in (0, 5, 10))
              for color, in iter_unpack('<H', data)]
    return data, colors


def asset(index, back=False):
    names = re.findall(r'INCBIN "([^"]+\.pic)"', (ROOT / 'gfx/red_portraits.asm').read_text())
    return ROOT / Path(names[index * 2 + int(back)]).with_suffix('.png')


def expected_image(index, colors, back=False, flipped=False):
    im = Image.open(asset(index, back)).convert('L')
    im = im.point(lambda pixel: (255 - pixel) // 85)
    canvas = Image.new('L', (56, 56))
    canvas.paste(im, (((8 - im.width // 8) // 2) * 8, 56 - im.height))
    if flipped:
        canvas = ImageOps.mirror(canvas)
    result = Image.new('RGB', canvas.size)
    result.putdata([colors[pixel] for pixel in canvas.get_flattened_data()])
    return result


def decode_vram(data, colors):
    result = Image.new('RGB', (56, 56))
    for col in range(7):
        for row in range(7):
            tile = data[(col * 7 + row) * 16: (col * 7 + row + 1) * 16]
            for y in range(8):
                for x in range(8):
                    shift = 7 - x
                    value = ((tile[2*y] >> shift) & 1) | (((tile[2*y+1] >> shift) & 1) << 1)
                    result.putpixel((col*8+x, row*8+y), colors[value])
    return result


def assert_image(actual, expected, path, description):
    if actual.tobytes() != expected.tobytes():
        actual.save(path.with_name(path.stem + '-actual.png'))
        expected.save(path.with_name(path.stem + '-expected.png'))
        ImageChops.difference(actual, expected).save(path.with_name(path.stem + '-diff.png'))
        raise AssertionError(description)


def collect(rom, output, baseline=False, species=None, cgb=True):
    output.mkdir(parents=True, exist_ok=True)
    load_symbols(rom)
    g = Game(rom, cgb, None)
    results = []
    try:
        field = g.state()
        for index, name in enumerate(DEX):
            if species and name not in species:
                continue
            slug = f'{index+1:03d}-{name.lower()}'
            data, colors = palette(g, index)
            for shiny in ([False] if baseline or not cgb else [False, True]):
                g.restore(field)
                g.put('wPartyMon6', SPECIES[name])
                g.mem[addr('wPartySpecies') + 5] = SPECIES[name]
                g.put('wPartyMon6DVs', SHINY if shiny else ORDINARY)
                g.tick(70)
                g.party(5)
                g.action('STATS', 180)
                image = g.gb.screen.image.convert('RGB')
                suffix = '-shiny' if shiny else ''
                path = output / f'{slug}-stats{suffix}.png'
                image.save(path)
                crop = image.crop((8, 0, 64, 56))
                crop.save(output / f'{slug}-front{suffix}.png')
                if not baseline:
                    current_data, current_colors = palette(g, index, shiny)
                    if cgb:
                        pointer = addr('ShinyBattlePalettes') + 8 * (index - (0 if shiny else 151))
                        assert g.palette(1) == pointer, (name, shiny, 'palette pointer')
                        assert hardware_colors(g, 0xff68, 1) == remap(current_data, g.mem[0xff47])
                        assert_image(crop, expected_image(index, current_colors, flipped=True), path, (name, shiny, 'Stats pixels'))
                    # Verify the loaded picture even on original monochrome hardware.
                    raw = bytes(g.mem[0, addr('vFrontPic'):addr('vFrontPic')+784])
                    # The decompressor and interlacer reverse each tile byte;
                    # the tilemap reverses column order to finish the flip.
                    unflipped = bytes(int(f'{byte:08b}'[::-1], 2) for byte in raw)
                    decoded = decode_vram(unflipped, [(i, i, i) for i in range(4)])
                    expected = expected_image(index, [(i, i, i) for i in range(4)])
                    assert_image(decoded, expected, path, (name, 'front VRAM'))

            back_data = []
            for battle in ([0] if baseline else [0, 1]):
                g.restore(field)
                g.put('wcf91', SPECIES[name])
                g.put('wBattleMonSpecies2', SPECIES[name])
                g.put('wSpriteFlipped', 0)
                g.put('wIsInBattle', battle)
                run_field_animation(g, ['GetMonHeader', 'LoadMonBackPic'], lambda: None)
                raw = bytes(g.mem[0, addr('vBackPic'):addr('vBackPic')+784])
                back = decode_vram(raw, colors)
                if not battle:
                    back.save(output / f'{slug}-back.png')
                if not baseline:
                    assert_image(back, expected_image(index, colors, back=True), output / f'{slug}-back.png', (name, battle, 'back VRAM'))
                back_data.append(raw)
            if not baseline:
                assert back_data[0] == back_data[1], (name, 'Hall of Fame vs battle')
            results.append(dict(number=index+1, species=name, front=True, back=True, shiny=cgb and not baseline))
            if len(results) % 10 == 0 or species:
                print(('BEFORE' if baseline else 'PASS'), len(results), name, flush=True)
    finally:
        g.gb.stop(False)
    report = dict(rom=str(rom.resolve()), sha256=hashlib.sha256(rom.read_bytes()).hexdigest(),
                  runtime='PyBoy', cgb=cgb, baseline=baseline, species=results)
    (output / 'audit.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


def comparison(before, after, output):
    output.mkdir(parents=True, exist_ok=True)
    def monospace(size):
        for path in ('/System/Library/Fonts/Monaco.ttf', 'DejaVuSansMono.ttf'):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
        return ImageFont.load_default(size=size)
    font, small = monospace(16), monospace(12)
    changed = []
    for index, name in enumerate(DEX):
        slug = f'{index+1:03d}-{name.lower()}'
        paths = [folder / f'{slug}-{kind}.png' for kind in ('front', 'back') for folder in (before, after)]
        if not all(path.exists() for path in paths):
            continue
        images = [Image.open(path).convert('RGB') for path in paths]
        front_changed = images[0].tobytes() != images[1].tobytes()
        back_changed = images[2].tobytes() != images[3].tobytes()
        if front_changed or back_changed:
            changed.append((index, name, images, front_changed, back_changed))
    cols, cw, ch, header = 5, 260, 296, 100
    canvas = Image.new('RGB', (cols*cw, header + ((len(changed)+cols-1)//cols)*ch), '#e9edf2')
    draw = ImageDraw.Draw(canvas)
    draw.text((18, 12), 'Yellow Legacy: all corrected Pokemon portraits', font=font, fill='#172433')
    draw.text((18, 39), 'Top: Stats screen crops. Bottom: Hall of Fame back-loader VRAM.', font=small, fill='#33465a')
    draw.text((18, 60), 'Each pair: BEFORE (left) / AFTER (right). Original palette; nearest-neighbor enlargement.', font=small, fill='#33465a')
    for n, (index, name, images, front_changed, back_changed) in enumerate(changed):
        x, y = (n % cols)*cw, header + (n//cols)*ch
        draw.rounded_rectangle((x+5,y+3,x+cw-5,y+ch-3), radius=8, fill='white')
        draw.text((x+12,y+9), f'{index+1:03d} {name.replace("_", " ").title()}', font=font, fill='#172433')
        draw.text((x+26,y+34), 'BEFORE', font=small, fill='#7a3e36')
        draw.text((x+151,y+34), 'AFTER', font=small, fill='#226449')
        for k, im in enumerate(images):
            canvas.paste(im.resize((112,112), Image.Resampling.NEAREST), (x+12+(k%2)*124,y+52+(k//2)*118))
    canvas.save(output / 'All_Pokemon_Portrait_Fixes.png', optimize=True)
    rows = [dict(number=i+1, species=name, front_changed=fc, hof_back_changed=bc) for i,name,_,fc,bc in changed]
    (output / 'changed.json').write_text(json.dumps(rows, indent=2)+'\n')
    print('CHANGED', len(changed), 'front', sum(row['front_changed'] for row in rows), 'back', sum(row['hof_back_changed'] for row in rows), flush=True)
    # Compact examples retain the full screenshots, not reassembled sprites.
    examples = ['CATERPIE', 'METAPOD', 'BUTTERFREE', 'PIKACHU', 'CHARIZARD', 'GYARADOS']
    preview = Image.new('RGB', (660, len(examples)*320+55), '#e9edf2')
    pen = ImageDraw.Draw(preview)
    pen.text((15,12), 'Stats: BEFORE                       AFTER', font=font, fill='#172433')
    for row, name in enumerate(examples):
        slug = f'{DEX.index(name)+1:03d}-{name.lower()}'
        y = 55 + row*320
        pen.text((12,y), name.title(), font=font, fill='#172433')
        for col, folder in enumerate((before,after)):
            pic = Image.open(folder / f'{slug}-stats.png').convert('RGB')
            preview.paste(pic.resize((320,288),Image.Resampling.NEAREST), (10+col*330,y+25))
    preview.save(output/'Pokemon_Portrait_Fixes_Examples.png', optimize=True)
    cards = []
    for index, name, _, _, _ in changed:
        slug = f'{index+1:03d}-{name.lower()}'
        pictures = []
        for kind, title in (('stats', 'Stats screenshot'), ('back', 'Hall of Fame back VRAM')):
            for folder, label in ((before, 'Before'), (after, 'After')):
                uri = base64.b64encode((folder / f'{slug}-{kind}.png').read_bytes()).decode()
                pictures.append(f'<figure><figcaption>{label} · {title}</figcaption><img alt="{name} {label} {title}" src="data:image/png;base64,{uri}"></figure>')
        cards.append(f'<article data-name="{index+1:03d} {name.lower()}"><h2>#{index+1:03d} {name.replace("_", " ").title()}</h2><div class="pair">'+''.join(pictures)+'</div></article>')
    html = '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>All 151 Pokemon portrait fixes</title><style>
body{margin:24px;background:#e9edf2;color:#172433;font:16px system-ui}h1{font-size:24px}h2{font-size:19px;margin:8px 0 18px}
input{padding:12px;font:inherit;width:min(90%,420px);margin:12px 0 24px;border:1px solid #789;border-radius:6px}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:20px}article{background:white;padding:16px;border-radius:12px}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:12px}figure{margin:0}figcaption{font-size:12px;margin:0 0 6px}
img{width:100%;image-rendering:pixelated;background:#f8f8f8}figure:nth-child(n+3) img{width:112px;max-width:100%}article[hidden]{display:none}
</style><h1>Yellow Legacy: all 151 portrait fixes</h1><p>Each pair is BEFORE (left) / AFTER (right). Stats panels are real PyBoy screenshots.<br>Back panels decode VRAM written by the native Hall of Fame back loader; they are not full scene screenshots.</p>
<label>Find a Pokemon<br><input id="search" type="search" placeholder="Name or Pokedex number" autocomplete="off"></label><main>'''+''.join(cards)+'''</main><script>
document.querySelector('#search').addEventListener('input',e=>{const q=e.target.value.trim().toLowerCase();document.querySelectorAll('article').forEach(card=>card.hidden=!card.dataset.name.includes(q))});
</script></html>'''
    (output / 'All_Pokemon_Portrait_Fixes.html').write_text(html)

def check_scenes(rom, output):
    """Exercise native movie/menu callers, rather than only their shared loader."""
    output.mkdir(parents=True, exist_ok=True)
    load_symbols(rom)
    g = Game(rom, True, None)
    try:
        field = g.state()
        for name in ('CATERPIE', 'PIKACHU', 'MEW'):
            index = DEX.index(name)
            for scene, routine, flipped in (
                ('hall-of-fame', 'HoFShowMonOrPlayer', False),
                ('league-pc', 'LeaguePCShowMon', False),
                ('trade', 'Trade_LoadMonSprite', True),
                ('printer-preview', 'Printer_GetMonStats', True),
            ):
                g.restore(field)
                g.put('hTileAnimations', 0)
                g.put('wUpdateSpritesEnabled', 0)
                g.put('wSpriteFlipped', 0)
                g.put('wHoFMonSpecies', SPECIES[name])
                g.put('wHoFMonOrPlayer', 0)
                g.put('wHallOfFame', [SPECIES[name], 8] + [0x50]*11)
                g.put('wHoFTeamNo', 1)
                g.put('wPartyMon6', SPECIES[name])
                g.mem[addr('wPartySpecies')+5] = SPECIES[name]
                g.put('wPartyMon6DVs', ORDINARY)
                g.put('wWhichPokemon', 5)
                g.put('wMonDataLocation', 0)
                g.put('wcf91', SPECIES[name])
                g.put('hAutoBGTransferEnabled', 0 if scene == 'trade' else 1)
                if scene == 'hall-of-fame':
                    g.mem[0xff40] |= 8
                if scene == 'trade':
                    def set_species(_):
                        g.gb.register_file.A = SPECIES[name]
                    g.gb.hook_register(*SYMBOL[routine], set_species, None)
                try:
                    run_field_animation(g, ['ClearSprites', routine], lambda: None)
                    g.tick(6)
                finally:
                    if scene == 'trade':
                        g.gb.hook_deregister(*SYMBOL[routine])
                raw = bytes(g.mem[0, addr('vFrontPic'):addr('vFrontPic')+784])
                if flipped:
                    raw = bytes(int(f'{byte:08b}'[::-1], 2) for byte in raw)
                decoded = decode_vram(raw, [(i,i,i) for i in range(4)])
                path = output / f'{name.lower()}-{scene}.png'
                assert_image(decoded, expected_image(index, [(i,i,i) for i in range(4)]), path, (name, scene))
                g.gb.screen.image.save(path)
                if scene == 'hall-of-fame':
                    raw = bytes(g.mem[0, addr('vBackPic'):addr('vBackPic')+784])
                    assert_image(decode_vram(raw, [(i,i,i) for i in range(4)]),
                                 expected_image(index, [(i,i,i) for i in range(4)], back=True), path, (name, scene, 'back'))
                print('PASS native scene', name, scene, flush=True)
        # Credits deliberately display black silhouettes, with imported art.
        g.restore(field)
        g.put('hTileAnimations', 0)
        g.put('wNumCreditsMonsDisplayed', 0)
        run_field_animation(g, ['GetNextCreditsMon'], lambda: None)
        name = next(name for name in DEX if SPECIES[name] == g.get('wcf91'))
        raw = bytes(g.mem[0, addr('vFrontPic'):addr('vFrontPic')+784])
        assert_image(decode_vram(raw, [(i,i,i) for i in range(4)]),
                     expected_image(DEX.index(name), [(i,i,i) for i in range(4)]),
                     output/'credits.png', 'credits front')
        print('PASS native credits portrait', name, flush=True)
    finally:
        g.gb.stop(False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rom', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--baseline', action='store_true')
    parser.add_argument('--species', nargs='+', choices=DEX)
    parser.add_argument('--dmg', action='store_true')
    parser.add_argument('--scenes-only', action='store_true')
    parser.add_argument('--compare', type=Path, help='Directory with baseline captures')
    args = parser.parse_args()
    if args.scenes_only:
        check_scenes(args.rom, args.output)
    else:
        collect(args.rom, args.output, args.baseline, args.species, not args.dmg)
    if args.compare:
        comparison(args.compare, args.output, args.output.parent)
