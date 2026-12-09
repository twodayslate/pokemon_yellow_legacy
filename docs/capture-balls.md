# Capture balls and three-star success

Every throwable ball now has its own native GBC artwork. The ball keeps its design during flight, both wobble directions, trainer deflection and the catch message.

| Ball | Design |
| --- | --- |
| Poké Ball | Red cap, white lower half, dark band and button |
| Great Ball | Blue cap with red shoulder marks |
| Ultra Ball | Black cap with two yellow bands |
| Master Ball | Purple cap, pink shoulders and a white M |
| Safari Ball | Green cap with camouflage patches |

![Actual before and after ball designs](screenshots/Capture_Balls/Ball_Designs_Before_After.png)

After a successful third shake, the ball settles upright and three gold stars rise outward with a short chime. The effect lasts 30 game frames, with particles visible for the first 24. The existing catch music and confirmation follow. Breakouts, dodged throws and trainer-blocked balls never play the success effect. Capture animation still runs with battle animations switched off, as in the existing game.

![All five success finishes before and after](screenshots/Capture_Balls/Capture_Before_After.gif)

Complete throws: [Poké](screenshots/Capture_Balls/Poke_Throw.gif), [Great](screenshots/Capture_Balls/Great_Throw.gif), [Ultra](screenshots/Capture_Balls/Ultra_Throw.gif), [Master](screenshots/Capture_Balls/Master_Throw.gif), [Safari](screenshots/Capture_Balls/Safari_Throw.gif). These are actual PyBoy 2.9.0 captures of the native SRAM builds, using disposable battle fixtures and a sleeping 1 HP Bulbasaur. The before build is `12da64571361b04d8fcddfdbef4a874c0f1f102b0d8d88f86083b8ac79d2b016`; the after build appears below. Magnified crops use nearest-neighbor scaling. GIF playback uses 20 ms per emulated frame for inspection. The Safari recording uses a Safari Ball supplied to the bag; the regression also tests the real Safari Zone battle menu and ball counter.

## Art and compatibility

The new ball art and stars are original pixel edits for this game's GBC presentation. They use small flat-color regions and dark outlines. Each ball needs six shell tiles and six accent tiles, shared between its upright and tilted poses. Shell and accent layers use two of the spare battle OBJ palettes; stars use a third. No scanline exceeds six sprites during the finish, below the hardware limit of ten. The graphics stay loaded across capture stages, avoiding a flash of the old sheet between a wobble and breakout. Other animations reload their usual sheet.

The editable grayscale sources are `gfx/battle/capture_*.png`, each 96×8 pixels. Tiles 0–5 contain the upright left half, then the four tilted quadrants; tiles 6–11 contain the matching accent layer. Grays 255, 170, 85 and 0 encode transparent, white, shell color and outline. Accent pixels use index 3 with their own palette. The ordinary RGBDS graphics rule creates the 192-byte 2bpp files. Monochrome hardware uses the same outlines and patterns, with dark accent marks.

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
| Native SRAM `pokeyellow.gbc` | `9509374d33baef8267b80b5fd26390dfc9e5a444e653ef108cacd88a7c91960f` |
| Portable `pokeyellow_portable.gbc` | `5d1a6c75b489301ccba5cbc965a85701933aab837f83266b7b036ac05e0f0c10` |
| Dedicated red-cart build | `41ed880cd41abbefb8dcdc2b92f1ee90acf013b4d155c53ab53ac423126b4fd1` |
| BPS patch | `cfbbe7f1e20214843ffb36ba3ba3840c46dbf8cdf0b5f0dddcfb84a1362437f1` |
