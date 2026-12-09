# Capture balls and three-star success

Every throwable ball has rounded, shaded artwork adapted to native GBC sprite palettes. The ball keeps its design during flight, both wobble directions, trainer deflection and the catch message.

| Ball | Design |
| --- | --- |
| Poké Ball | Red cap, white lower half, dark band and button |
| Great Ball | Blue cap with red shoulder marks |
| Ultra Ball | Black cap with two yellow bands |
| Master Ball | Purple cap and pink shoulders |
| Safari Ball | Green cap with camouflage patches |

![Actual before and after ball designs](screenshots/Capture_Balls/Ball_Designs_Before_After.png)

After a successful third shake, the ball settles upright and three gold stars rise outward with a short chime. The effect lasts 30 game frames, with particles visible for the first 24. The existing catch music and confirmation follow. Breakouts, dodged throws and trainer-blocked balls never play the success effect. Capture animation still runs with battle animations switched off, as in the existing game.

![All five success finishes before and after](screenshots/Capture_Balls/Capture_Before_After.gif)

Full current throws through the **“caught!” confirmation**: [Poké](screenshots/Capture_Balls/Full/Poke.gif), [Great](screenshots/Capture_Balls/Full/Great.gif), [Ultra](screenshots/Capture_Balls/Full/Ultra.gif), [Master](screenshots/Capture_Balls/Full/Master.gif), [Safari](screenshots/Capture_Balls/Full/Safari.gif), or [all five together](screenshots/Capture_Balls/Full/All_Five.gif).

These full recordings show actual PyBoy 2.9.0 playback of the current portable release, using a disposable save and a sleeping 1 HP Bulbasaur. The capture result is calculated by the game. The Safari clip uses the real Safari Zone battle menu and Safari Ball counter. Each recording contains 491 consecutive game frames: the throw, absorption, three shakes, three-star finish, catch confirmation and a brief hold. Individual clips use 3× nearest-neighbor enlargement, and the combined view uses 2×. Two game frames per GIF sample, timed at alternating 30/30/40 ms, give approximately normal-speed playback. GIFs are silent. [Recording metadata](screenshots/Capture_Balls/Full/recording.json).

The earlier before/after comparisons above use the native SRAM builds and the same easy target. Their before build is the first distinct-ball release, `9509374d33baef8267b80b5fd26390dfc9e5a444e653ef108cacd88a7c91960f`; the after build appears below. Those comparison GIFs use 20 ms per emulated frame for inspection. Their Safari recording supplied the ball to the ordinary bag; the full Safari clip linked above records the real Safari encounter.

## Art and compatibility

The closed-ball shapes come from FireRed's native 16×16 artwork, adapted to six visible colors per ball: white, outline, shell color, lower-shell shade, cap highlight and accent. The smaller rounded shells have a curved band, specular cap highlights and a shaded underside. Custom tilted poses support the existing GBC wobble animation. The three-star effect remains the original native GBC effect from the preceding release. Each ball uses eight shell tiles and eight shading/accent tiles. Shell and accent layers use two of the spare battle OBJ palettes; stars use a third. No scanline exceeds six sprites during the finish, below the hardware limit of ten. The graphics stay loaded across capture stages, avoiding a flash of the old sheet between a wobble and breakout. Other animations reload their usual sheet.

The editable grayscale sources are `gfx/battle/capture_*.png`, each 128×8 pixels. Tiles 0–7 contain the upright left half, four tilted quadrants, then the upright right half. Tiles 8–15 contain four shading/accent quadrants for each pose. The upright right half has its own tiles, allowing directional lighting. In the shell layer, grays 255, 170, 85 and 0 encode transparent, white, shell color and outline; in the overlay they encode transparent, lower-shell shade, cap highlight and accent. The ordinary RGBDS graphics rule creates the 256-byte 2bpp files. Each sprite layer respects the three-visible-color limit. Monochrome hardware uses the same outlines and patterns.

The three new work bytes occupy existing battle scratch padding. Existing RAM and SRAM symbols retain their addresses. Saves, capture odds, quantities and item prices keep their existing formats and behavior. Party/status Poké Ball icons and trade-scene graphics use their existing separate artwork.

## Validation

`tools/test_capture_balls.py` passes on both native and portable builds in CGB and DMG modes. It exercises all five ball designs with animations on and off, the real Safari Zone menu, zero-through-three-shake failure branches, and trainer deflection. It checks all three shell poses, each shell/accent palette, exact settled-screen colors, one tile load per throw, unchanged ball tile bytes on every frame between stages, all 30 success frames, three rising particles on frames 0–23, and complete particle cleanup while the shell remains intact during the catch text. Failure outcomes are supplied at animation dispatch; successful throws and the Safari counter use the ordinary game calculation and menus.

The battle-effects regression passes all 165 move scripts on both turns, CGB and DMG catches, Bite with animations enabled/disabled, and all eight Ghost Marowak reveal phases. The SameBoy v1.0.3 save suite passes on both final portable and dedicated red-cart images, including native SRAM save/reload, Options saves, interrupted flash writes, corrupt-newest recovery, intentional deletion, PC boxes, transfers, trades, Hall of Fame, and save-preserving reinstall. These checks ran in emulation and a simulated NOR bus; no physical cartridge or personal save was written.

The BPS patch was reapplied to the original Yellow Legacy ROM and reproduced the portable image byte for byte. A clean archive of the staged source also rebuilt both native and portable images byte for byte. The installer recognizes both new releases with `--check`.

```sh
make RGBDS=/path/to/rgbds-0.6.1/ yellow_portable
python3 tools/test_capture_balls.py pokeyellow_portable.gbc
python3 tools/test_battle_effect_colors.py pokeyellow.gbc
```

| Artifact | SHA-256 |
| --- | --- |
| Native SRAM `pokeyellow.gbc` | `299457510cec4ae6daf4c5fdf02a5fb1ca4ff261d5e24aa34909c64cc9400387` |
| Portable `pokeyellow_portable.gbc` | `ec803bf816d2d6a9ace1d73ad5877d485ec438727d3bb13782995f769541953d` |
| Dedicated red-cart build | `38e9234fc638c78741fd9256dd530fca5f27cd5580520014d2d8dde191b4c700` |
| BPS patch | `ee547c24b05a7696c781681b4f0c48ecdbde62d422ea77c7c1a583fb2eafa196` |

## Artwork source

FireRed closed-ball artwork, source revision `ce6406d8c2eaf46d543c8a2606de0c3cb1951982`: [Poké](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/graphics/interface/ball/poke.png), [Great](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/graphics/interface/ball/great.png), [Ultra](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/graphics/interface/ball/ultra.png), [Master](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/graphics/interface/ball/master.png), [Safari](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/graphics/interface/ball/safari.png).
