# Save verification

## All-species portrait consistency

Portable SHA-256: `2e8bfe2880873432220bba694e771c6b460b440cf673a124f2bc71b8599266ee`. Dedicated red-cart SHA-256: `771f284c4fb6faf9cba08546a510cb7be09b90bfd6c704fafaba0530496f51b8`. The BPS applied to Yellow Legacy v1.0.10 reproduces the portable ROM exactly. Both files pass offline installer validation.

Both outputs pass the full SameBoy v1.0.3 suite, including native SRAM with zero NOR unlocks, Options saves, interrupted flash writes, corrupt-newest recovery, deletion, generation wrap, PC changes/transfers, the post-trade save call, Hall of Fame and save-preserving simulated reinstall. Save hooks and the save layout are unchanged.

PyBoy verified all 151 ordinary/shiny CGB Stats portraits and both back-loader contexts, all 151 ordinary DMG portraits, native trade/Hall-of-Fame/League-PC/printer/credits callers, and actual ordinary/shiny/canceled evolutions with pixel and palette assertions. Existing shiny, Leaf and Ghost Marowak regressions pass. [Full chart, scope and commands](../../docs/portrait-consistency.md)

All checks were emulated or simulated. No physical cartridge or personal save was changed.

## Evolution colors and manual follower fainting

Portable SHA-256: `5185a611a23046c35afe13a0f43a4012c5a2e5acf8b23fcbb85a75a0ff091809`. Dedicated red-cart SHA-256: `b9c49bf251278eac3bebfcd481630d53f414ffcce77354d754780325c60ac68f`. The BPS applied to Yellow Legacy v1.0.10 reproduces the portable output exactly. Both files pass the installer's offline check.

Both outputs passed the full SameBoy v1.0.3 cartridge suite. This includes in-game Save and cold Continue, native SRAM with zero flash unlocks, title and field Options saves, interrupted erase/payload/metadata/completion writes, corrupt-newest recovery, intentional deletion, generation wrap, PC changes and transfers, the post-trade save call, Hall of Fame, and a save-preserving simulated reinstall. No storage code or save layout changed.

PyBoy separately passed the actual enemy-knockout/forced-switch follower regression on native and portable builds in CGB and DMG modes, plus the existing healing, save/reload and selection tests. Evolution tests cover ordinary/shiny Caterpie and Metapod, cancellation, and a real battle experience award. [Evolution screenshots and validation](../../docs/evolution-colors.md)

All checks were emulated or simulated. No physical cartridge or personal save was changed for this release.

## Bonemerang, Tri Attack and Surf, December 6, 2026

The portable SHA-256 is `61dccded9f032657398490d402b5fb0e50780dee1f017ecb18f473bdedf8d400`. The dedicated red-cart SHA-256 is `72e51e01fa8412f4750400fb7b4c6517f80c64a3da9e1f6135bfef56b7d102d4`. The BPS applied to Yellow Legacy v1.0.10 reproduces the portable build.

PyBoy played each move from both sides in Color and monochrome battles, with animations enabled and disabled. The regression checks damage, both Bonemerang hits, fire/ice/lightning order, wave travel, and display state at the end. SameBoy also ran Surf in Super Game Boy mode and confirmed that the message box pixels stayed steady while the field rippled. Both release ROMs passed the existing cartridge simulations, including a cold restore, interrupted writes and a corrupt newest record. [Emulator recordings](../../docs/color-audit.md#bonemerang-tri-attack-and-surf)

## Crystal Bite, December 6, 2026

A clean RGBDS build and the BPS applied to Yellow Legacy v1.0.10 produced portable SHA-256 `8d1cf62eafe338cf9c4f6a07357eb6578ac873a1c6aff6081bcf35ea0f5dc13e`. The dedicated red-cart SHA-256 is `036907e62b076dfbd7f01976dd7342a2fd0cb68b72dfe3756f430e8df593eca5`. Both builds passed the SameBoy cartridge simulation for save, cold restore, interrupted writes, corrupt records, deletion, PC transfers, trades and Hall of Fame. PyBoy exercised all 165 moves from both sides of a Color battle. [Bite animation and gameplay tests](../../docs/color-audit.md#bite)

## Battle experience bar, December 6, 2026

A clean RGBDS build and the BPS applied to Yellow Legacy v1.0.10 both produced portable SHA-256 `59634d957bc37a63bd9db4f9cb417c5ffdede6905f44bcdd13dfdb5e07c6fe95`. The dedicated red-cart SHA-256 is `bedcdd98792dede1830444f4e50e637a43b5bf83a66faaa387add60ff02901c0`. Both editions passed the offline SameBoy cartridge tests for save, cold restore, interrupted writes, corrupt records, deletion, PC transfers, trades and Hall of Fame.

PyBoy tested the EXP strip during damage, menu redraw, a move flash and level-up. SameBoy rendered the blue strip at all three HP thresholds in Super Game Boy mode. All checks used emulation or simulation. [Before and after](../../docs/color-audit.md#battle-experience-bar)

## Battle rules and field fixes, December 5, 2026

The clean RGBDS build and the BPS applied to Yellow Legacy v1.0.10 produced the same portable ROM, SHA-256 `855225b969f3f4fd7ce1c1c3b8ca7e863636901cb5c6cfc26bc5ddcc0b5a4b0a`. The dedicated red-cart ROM has SHA-256 `8fe38d659f15dd450cbbe4ba66c5ad80d0709135ccfe3a2272623db790264271`. PyBoy loaded two previous-release adventures with their original trainers and parties. A simulated cold boot with empty SRAM also restored the complete 32 KiB adventure from a copy of an enrolled cartridge. The SameBoy cartridge simulation passed for both builds, including interrupted writes, corrupt saves, deletion, trades and Hall of Fame induction.

PyBoy checked trainer move selection, each badge boost, link battle exemptions, the Cerulean Badge House, the S.S. Anne reward, PC lists and both Hall of Fame ceremonies. In a five-member party, EXP.ALL displayed a shared total of 380 after the participant's separate 396 EXP award. The cases also cover traded and fainted Pokémon, shared level-ups, Hard Mode caps and battles without EXP.ALL. [Regression checks](../test_upstream_fixes.py)

## Leaf player sprites, December 5, 2026

Portable SHA-256 is `f2456a1dd6cf1242ffe331afc27198c7a7db0101b9bf931fcc765428b42f56ec`. Dedicated red-cart SHA-256 is `236b5fef2f9b9fbbc69d55a66529fd88cd3686f134f0d5c6ca12cc9722e7e3cf`. Both editions passed the SameBoy cartridge simulation, including saving, cold restore, interrupted writes, corrupt flash records and deletion. In PyBoy, an adventure saved on the previous portable release continued with Leaf at its saved position with its six party members. [Graphics tests and screenshots](../../docs/color-audit.md#leaf-as-the-player)

## Scripted field and battle effects, December 5, 2026

The clean RGBDS build and the release BPS applied to Yellow Legacy v1.0.10 produced portable SHA-256 `1da61458bbff4843e22e1d35f05ea8e0c4205a86a59bc14c52ef19ff73a86b53`. The dedicated red-cart ROM has SHA-256 `793c5807266107ad32c86224d901d96efa6cc3bd63f9cf67afa6ef309b77e522`. Both passed the SameBoy cartridge simulation, including normal saves, cold restore, interrupted flash writes, corrupt records, deletion, trades and Hall of Fame. PyBoy exercised Cut, Strength, field reactions, the S.S. Anne, Ghost Marowak and all four capture balls. [Graphics checks and screenshots](../../docs/color-audit.md#scripted-field-and-battle-effects)

Simulated upgrades from both previous healing-machine releases preserved every byte in both committed flash save sectors.

## Pokémon Center healing machine, December 5, 2026

The clean RGBDS build and the release BPS applied to Yellow Legacy v1.0.10 produced portable SHA-256 `4e83ecae30c2bbd66e388f01d4b643b7e0cda49e74b268102758e3211ea01636`. The dedicated red-cart ROM has SHA-256 `a1bb2315e785928c449abe3b81fc2a0b44d8d3eabcd65594e633887c45a70c34`. Both passed the SameBoy cartridge simulation, including saving, cold restore, interrupted flash writes, corrupt records, deletion, trades and Hall of Fame.

In PyBoy, the healing lights pulsed four times at all 12 healing counters, including Indigo Plateau, with party sizes ranging from one to six. Both monochrome phases matched the previous build pixel for pixel. [Animated comparison](../../docs/screenshots/Healing_Machine.gif)

## Trainer alert colors, December 5, 2026

The clean build and the BPS applied to Yellow Legacy v1.0.10 produced portable SHA-256 `2e52bdd818e07e404483cd913d347b2bccd615bd3aa528c1934ddd655ab70ba7`. The dedicated red-cart ROM has SHA-256 `7a85af91fa591afd56c1831bb0485a30fb0fd53dcd49971149a369727cc13d57`. Both passed the SameBoy cartridge simulation for saving, cold reload, interrupted writes, corrupt records and deletion. PyBoy exercised the Route 3 trainer alert in both Game Boy and Game Boy Color modes. [Route 3 comparison](../../docs/color-audit.md#trainer-alerts)

## Wild catch odds, December 5, 2026

The clean build and the BPS applied to Yellow Legacy v1.0.10 both produced portable ROM `d5307c27c2f6a5ed0a16e506bfe3211c11ba1f7199ec2658820d4d6cdd80537c`. The dedicated red-cart ROM is `edc263da671b75efdadd1b91c2a6df5ef94fcfcfc879326252fc7673b5c248df`. Both passed the SameBoy cartridge simulation, including normal saves, interrupted writes, corrupt records and deletion. The PyBoy field suite also exercised failed throws and caught Pokémon sent to a PC box.

## Battle animation colors, December 5, 2026

The clean build and the BPS round trip both produced portable ROM `bbcd60bf981d023b5fdeb03a44e4d6fb8777760ae5c1d084a2276e807ee35f6a`. The dedicated red-cart ROM is `faf11e286c6f072acb94dd79fbfe4cccc087e04316f8c6b0911a726ef6e7b739`. Both passed the SameBoy cartridge simulation, including cold load, interrupted writes, corrupt copies, deletion, box changes, trades and Hall of Fame. The installer identified both files in its offline check.

## Registered field tools and PC storage, December 5, 2026

The clean RGBDS build and the BPS applied to Yellow Legacy v1.0.10 produced the same portable SHA-256, `dcc0d71c08f06c8754e869e64c75457fe8cfeffe1fad75ccfab13fd298513ab6`. The dedicated red-cart image has SHA-256 `6f307651f2d894cc76e4dd799bba048cd0910cac1a7e4b02e98fce73e1de6e8c`.

Run `python tools/test_registered_tools_and_boxes.py pokeyellow_portable.gbc` with PyBoy after `make yellow_portable`. Starting from older 32 KiB saves, both Game Boy and Game Boy Color modes exercised registration, replacement, removal, field use for all eight tools and cold reload. The PC tests entered a ten-character name, canceled edits, displayed the custom name after a catch, on the Celadon Eevee gift and on the printer page and moved Pokémon with a full party. They compared species, boxed data, original trainer and nickname byte for byte. Resets between the two box writes recovered the transfer with an active source and with two inactive boxes.

Both shipping images passed the SameBoy red-cartridge simulation. A confirmed transfer committed the active and inactive box together in one flash generation. The suite also checked normal saving, cold restore, interrupted writes, corrupt copies, save deletion, trades and Hall of Fame. Hardware testing for this release was limited to simulation.

## Crystal tree canopy, December 5, 2026

The clean build and applied BPS patch both produced portable SHA-256 `9cab27c32f59db6b15335860d6df33e542236b4399022a0e7ba089243631e110`. The dedicated red-cart SHA-256 is `f195bd7dd0ceb5f87a19d161ad3bc8c4340703121877e27477bf2d34c937f521`. Both editions passed the SameBoy save and recovery suite. In PyBoy, the four tree tiles loaded in Game Boy and Game Boy Color modes, and the Viridian canopy matched the approved color preview. [Viridian before and after](../../docs/screenshots/Crystal_Tree_Canopy.png)

## Trainer battle portraits, December 5, 2026

The clean build and the patch applied to Yellow Legacy v1.0.10 produced portable SHA-256 `b4eeb4715b372b39571fe62d06374040ff1710824778fd9299795ad225de935e`. The dedicated red-cart image has SHA-256 `57600606f73ca61d679a57182605505b2934494904c7c56cd6185decb7eac032`. Both passed the SameBoy cartridge simulation for normal saves, interrupted writes, corrupt-copy recovery, intentional deletion, PC box changes, trades and Hall of Fame saves. The graphics were checked in PyBoy. [Trainer battle comparisons](../../docs/color-audit.md#trainer-battle-portraits)

## Overworld character colors, December 5, 2026

A clean build and the BPS round trip from Yellow Legacy v1.0.10 both produced portable SHA-256 `2cd8a1da6046298f13ee91a07acc6cc9d14a80dc3e97e66f2804e9e0544cd073`. The dedicated red-cart SHA-256 is `74516ff7be586840d2838aabf961db96e9152d76b8bdb51b08b1ce73c3164ed4`. Both images passed the SameBoy save and flash-journal tests, including interrupted writes, corruption, intentional deletion, trade saves and Hall of Fame saves. [Overworld character checks and comparison images](../../docs/color-audit.md#overworld-characters)

## Battle party indicators, December 5, 2026

A clean RGBDS build and the release BPS applied to Yellow Legacy v1.0.10 both produced portable SHA-256 `cf6e46324bc18b0602fbcaea9cea8b97c09cf8596e3a0c11e182691af656a9fa`. The dedicated red-cart SHA-256 is `8db1cd30e0ae9567d7cf62a76fb053af816f93f2101fc2d594364966cd6fe064`. Both passed the SameBoy cartridge simulation, including cold save and reload, power cuts, corrupt-copy recovery, trade saves and Hall of Fame saves. [Battle color checks and screenshots](../../docs/color-audit.md#party-poké-balls-in-battle)

## Pokémon Center follower colors, December 5, 2026

A clean RGBDS build and the release BPS applied to Yellow Legacy v1.0.10 both produced portable SHA-256 `823eecce8ccd30e44dcf2f4372de6e19d2959de574dc403e48bb76a62efdd0e8`. The dedicated red-cart image has SHA-256 `f40f6f638cf57f37391a98c307271a840bd3dbc1db45c15ae2ff8d8a9a64f30f`. Both passed the SameBoy cartridge simulation, including cold save and reload, interrupted flash writes, corrupt-copy recovery, trades and Hall of Fame saves. The two healing sequences were checked in PyBoy. [Healing animation screenshots and results](../../docs/color-audit.md#pikachu-at-the-pokémon-center)

## Map color audit, December 5, 2026

The release BPS and a clean RGBDS build both produced portable SHA-256 `9dbaedcd89e178f16c03fd1eaab668623dac989c0b13b2f3f4d091d358a208a3`. The dedicated red-cart image has SHA-256 `8172faaad6376da6a4a5b1a0caa416064e8648886d57811fcfc42160294a1d76`. Both images passed the SameBoy cartridge simulation, including save/reload, interrupted writes, corrupt-copy recovery, trades and Hall of Fame persistence. [Color checks and screenshots](../../docs/color-audit.md)

## Follower palette fix, December 5, 2026

PyBoy reproduced a 12-frame switch to the player's palette while the starter Pikachu walked from Route 1 into Pallet Town. The release kept the expected walking colors on every visible frame in that crossing and in both directions between Route 8 and Lavender Town. The checks covered ordinary and shiny starters. A clean build and the BPS round trip from Yellow Legacy v1.0.10 produced portable SHA-256 `123ef7ebb5b69a1d1ad9bd854f41627df17d876a4a2e58e407ea01e2a4fbf105`. The dedicated red-cart SHA-256 is `9cc68373e1fb584b3bd74ef138ac70c8c1d7a86860435a5bdd1ab17de118b501`.

The SameBoy cartridge simulation passed the save, interrupted-write recovery, trade and Hall of Fame checks for both images. Physical cartridge testing remains pending.

## Catch destination text, December 5, 2026

On the previous portable release, a full-party catch reached Box 1 and the transfer message displayed stray tiles after “PC BOX”. The corrected text was checked for all 12 destinations in PyBoy, both before and after meeting Bill, on Game Boy and Game Boy Color. The rollover tests also checked the displayed destination and the caught Pokémon after a cold Continue.

A clean build and a round trip from Yellow Legacy v1.0.10 through the release BPS produced the same portable ROM (SHA-256 `93fe721c0fb96927fc5f41725017b84f83958a8e64c20d11e82c0df018f807d3`). The dedicated red-cart ROM has SHA-256 `8fe1aee7567ede8c2869b3aa3b6c8bb9e3aeaf9264a10120b0f48933e3fa22b9`.

## Catch storage, followers and the local Pokédex, December 3, 2026

The portable SHA-256 is `4f4ef502c1c4fe356dc788e10374f6c4af389e386cad433c715e4131cd878704`. The dedicated red-cart SHA-256 is `a16088ab663f9bb79b16822545c76a4d54a9a09b29c4f2cd8aa5ed3d32efaab5`. A clean RGBDS build and applying the BPS to the original v1.0.10 image each reproduced the portable ROM byte for byte.

Run `python3 tools/test_field_features.py pokeyellow_portable.gbc` with PyBoy after building. On CGB and DMG, a six-member party caught a Gyarados with a full active box. Tests covered first-time box initialization, wrapping past box 12, skipping full boxes, retaining a Krabby already in the destination, and cold Continue. Resetting before the overworld save restored the previous active box. A missed throw kept the original box active. Twelve full boxes and a different trainer's existing save each blocked the throw before it consumed a ball.

Controller input opened HERE from an empty Pokédex, cycled through the encounter methods and returned to the species list. The tests checked the species, caught icons and distinct totals on Routes 1 and 19, fishing in Cerulean Gym and an empty checklist in Oak's Lab. The emulator resolved all 151 follower reactions, exercised low HP in party slot six, and checked the water, Power Plant and Pokémon Tower reactions. Talking to Lapras displayed its nickname and played its cry. Talking to the original Pikachu entered its expression routine. The existing shiny and TM/HM suites also passed.

In SameBoy with the simulated S29GL032 board, the portable ROM caught a Gyarados, switched boxes and committed the adventure after returning to the overworld. Erasing all simulated SRAM and cold-booting restored the Gyarados, the Krabby and the outgoing full box. A simulated installer upgrade from the preceding portable release preserved both journal sectors. The cartridge suite also exercised interrupted writes and a corrupt newest record. Physical cartridge writes and power cycling were not part of this release test.

## Post-League TM pricing, December 3, 2026

PyBoy charged ₽19,600 for two copies of Counter and for two copies of Softboiled after the first Hall of Fame entry. The pre-League purchases still cost ₽100,000 each. The TM Case regression suite passed, including the gift unlocks and a cold Continue.

The portable ROM has SHA-256 `da33471df5192bfc7ae585e5c37c395b3f1675ad5b7c4a0643b8894a7fb1fe81`. The dedicated red-cart ROM has SHA-256 `101891b34179b5f30a6d558e35a2b70d1d592aca24cac5954a830bd633fa7c1a`. Both ROMs differ from the preceding release only in the price byte and global checksum. Applying the BPS to Yellow Legacy v1.0.10 reproduced the portable ROM byte for byte. A simulated installer upgrade from the previous portable release preserved both committed flash save sectors.

## TM Case and Celadon gifts, December 3, 2026

The portable ROM has SHA-256 `f3281f8b0019deb36f7618efc86a0ead525a7407dbac0e210405d615af66bca3`. The dedicated red-cart ROM has SHA-256 `ba7fe6b70d11b17ecd4a775d7fa380a108ff1f2a4ccbf6aee2fdb853d29d8ba0`. A clean RGBDS 0.6.1 build and applying the distributed BPS to Yellow Legacy v1.0.10 both reproduced the portable ROM byte for byte.

Run `python3 tools/test_machines.py` with PyBoy installed after building the portable ROM. The tests collect Counter and Softboiled from their original NPCs in either order, check the 2F clerk's stock, and buy repeat copies at both prices. A full bag prevented the first gift from unlocking its TM. Spending the last copy left its purchase unlock intact after a cold Continue. The tests also exercised resale, PC deposit and withdrawal, and migration of 297 Ice Beam TMs from three stacks. Teaching Ice Beam consumed one copy and a fresh emulator loaded 296 copies and the taught move.

The compiled field logic checked all five HMs with the badge missing, the HM missing, an incompatible party, a compatible selected follower, and a compatible fallback in the last slot. In the normal controls the player crossed the Pallet Town shoreline on a Lapras that knew only Tackle, and used Flash directly from the case. The shiny regression suite also passed on Game Boy Color and Game Boy.

The offline SameBoy cartridge suite passed on both the portable and dedicated builds. Tests covered interrupted saves, recovery from a corrupt newest record, intentional deletion, box switching, trades and Hall of Fame. The simulated installer preserved both save sectors on reinstall. All gameplay and cartridge checks for this release ran in an emulator or simulation. The physical cartridge was not written or power-cycled.

## Shiny Pokémon release, December 3, 2026

The portable ROM has SHA-256 `8e42a498d419f9542a7f302b7de234d4f7ef1ffb0cbcb3ab14faeff1379944ab`. The dedicated red-cart ROM has SHA-256 `dc72e25380fa38fd7fd8fb6264aaf2abf68c3aa2bc2b4ee9e6593a7b00cab591`. A clean RGBDS 0.6.1 build and a BPS round trip against Yellow Legacy v1.0.10 reproduced the portable ROM byte for byte.

With PyBoy 2.x installed, run `python3 tools/test_shinies.py` after `make yellow_portable`. The test runs the compiled DV generator and shiny check through all 65,536 pairs, then exercises both sides of a battle, capture into the PC, deposit and withdrawal, and an in-game Save followed by a cold Continue. A seeded legacy-format save puts an ordinary Lapras in slot 1 and a shiny Lapras in slot 6. The field and party checks read the CGB palette registers directly and exercise all 151 species as the selected follower. The battle, Stats and storage checks also run in monochrome. The encounter tests select known generator seeds to make the results reproducible. A Fire Stone evolution preserved the DVs of a shiny Eevee. The Pokémon Tower check verified that the disguised Gastly gave no shiny cue, and that revealing Gastly or the scripted Marowak used the original DV roll.

The offline SameBoy suite passed on both release images. It covered native SRAM, red-board identification and reinstallation, interrupted flash writes, corruption of the newest copy, deletion, PC box switching, trades and Hall of Fame saves. The 32 rotating Red and Blue title portraits also matched the Full Color reference in PyBoy. Hardware testing remains pending.

## Classic title portrait update, December 2, 2026

The portable release has SHA-256 `c55c56c10274eff390c451882d7a54c15434b311dd6022ac1cdcf8ba69a3d839`. The dedicated Followers release has SHA-256 `6b556ebf783e41261cb353979e7a7945386aa29182c4d5f48277c892eea6ef48`. A clean RGBDS 0.6.1 build and applying the published BPS to Yellow Legacy v1.0.10 produced identical portable ROMs.

PyBoy compared all 16 settled Red title portraits and all 16 Blue title portraits against the corresponding Full Color ROMs. Every pixel in each 56 × 56 portrait matched. To repeat the comparison after building both reference ROMs, run `python3 tools/compare_title_portraits.py pokeyellow_portable.gbc pokeyellow.sym /path/to/pokered-gbc` from the game checkout with PyBoy 2.x installed.

The offline SameBoy cartridge suite passed on the portable and dedicated releases, including Options, cold reload, interrupted writes, corrupt newest records, deletion, box switches, trades and Hall of Fame. These results are from emulation and the simulated flash bus.

## Music and animation during a flash save

The portable SHA-256 is `c44657168a53457f340aec32e57b06dc5552aaa317843b75ebd3bb24230337dc`. The dedicated Followers SHA-256 is `971a64e0a99e56626370e7541260e5f063790e32ad4107b3f85d7a643810b6f1`.

SameBoy ran a title-screen Options save on the simulated red board with initially empty flash slots. The frame counts cover the flash writer and exclude the confirmation sound. The older build was commit `10ffb8c`.

| Initial SRAM | Previous frames | Updated frames | Previous music updates | Updated music updates |
|---|---:|---:|---:|---:|
| Blank | 688 | 257 | 0 | 257 |
| Existing adventure | 915 | 571 | 0 | 569 |

The displayed dots cycled through all three states. In a separate field Options test, a deliberately slow erase kept the flash busy for 40,000 status reads. The dots continued animating while the chip was busy. The mixer muted the held note, then the native sound driver resumed updating the APU. The bus recorded zero unexpected ROM accesses during busy periods. An unchanged 32 KiB snapshot required zero erase or program commands once both backup records were valid. Repeating a save with only one valid record created the second copy.

Cold reload, interrupted writes, a corrupt newest copy, deletion, box switching, trades and Hall of Fame were tested using the same on-cartridge journal format. Timing on the physical reproduction has not been measured for this build.

## Previous release with automatic selection for Classic Color Followers

The distributed 2 MiB portable ROM has SHA-256 `3b76111d02e928bb581a0fcd12d80973da51e3c2da3595af1ff4d20e3e20509d`. The BPS patch applied to the original Yellow Legacy v1.0.10 ROM reproduced these bytes. Both the clean ROM and the installer support ordinary in-game Save without choosing a storage mode.

| Check | Observed result |
|---|---|
| Native cart or emulator | The same game saved and reloaded in SameBoy on DMG and CGB with retained SRAM, on a mirrored 2 MiB board and on an unmarked 4 MiB board. The bus counted zero NOR commands. |
| First red-cart save | The simulated Chromatic installer identified the supported board and installed the same game. Both journal sectors started empty. The first in-game SAVE committed exactly once. A fresh emulator with all 32 KiB of SRAM discarded restored the snapshot and loaded Continue. |
| Retained or partially lost SRAM | With a committed snapshot and identical SRAM, startup wrote zero SRAM bytes. When one byte differed, startup repaired exactly one byte. |
| Install and reinstall | File-backed reader tests saved two matching reads of SRAM and flash. The first install used 0x210000 bytes. A marked-board game update used 0x200000 bytes, and reinstalling the identical game skipped programming. An induced change to the final byte of the journal during programming failed readback verification. |
| Identification and existing saves | Wrong IDs, wrong profiles, differing SRAM reads, unrelated sector contents and inactive journals stopped the install before writing. Previous dedicated and portable journals kept their original bytes and save-selection behavior. |
| Four archived dumps | Each full read from the red board had an erased marker sector and erased journal sectors. Simulated installations using each dump and a separate test SRAM fixture preserved every byte past 0x20FFFF. |
| Regression checks | Save and Options menus, interrupted erase and programming, corrupt newest copy, deletion, box changes, post-trade saves and Hall of Fame passed on the installed ROM in SameBoy. |

The Chromatic reader and NOR bus were simulated. The archived dumps were read from disk. Physical power-off retention and a live install of this release remain untested.

## Classic Color Followers with the Options Save button

| Release | SHA-256 |
|---|---|
| Native SRAM | `ee42de69ab0d41e343b8528ca8f9865514362ab7394df85f96935ca6b95da86f` |
| Portable | `96f42259d9ff1ec80983f7284c17abe4fdf16a515fc46db73b24071cd1c39365` |
| Dedicated red cart | `f1b078baf6b604b4b047d3e880296e2a3353af5716ea9a20043591c84287e418` |

SameBoy executed the game ROM through the title and in-game Options menus. The test cartridge counted writes to the SRAM address range and flash commands. Results for the Options Save release follow.

| Check | Observed result |
|---|---|
| Arrow input | Tapping and holding Left or Right changed the displayed intro. Editing options and moving the cursor issued zero SRAM writes and zero flash commands. |
| Cancel | CANCEL, B and Start discarded changes. Reopening the menu showed the previous preferences. Declining the adventure overwrite prompt also discarded the edits. |
| Title menu | SAVE committed once. New Game remained the only adventure choice on a fresh file. On an existing adventure, the adventure data and checksum stayed intact. Red and the changed text speed loaded after a cold boot. |
| Field menu | The active display tile map contained “Saving” when the simulated erase began. The save confirmation appeared after the record completed. A cold Continue restored the changed player position. The restricted Cable Club path saved only preferences. |
| Ordinary SRAM | Preferences survived cold restarts on simulated Game Boy and Game Boy Color with retained SRAM. Both issued zero NOR commands. |
| Compatibility | The Followers fixture made with the previous three-byte intro format loaded and saved. Normal saving, interrupted commits, corrupt newest records, and intentional deletion passed on both flash-capable ROMs. |

Applying that release’s BPS file to Yellow Legacy v1.0.10 reproduced its portable SHA-256. Both 2 MiB outputs passed the Chromatic installer's offline file check. These tests used emulation and a simulated flash bus. Physical cartridge timing and retention remain unverified.

## Earlier portable Classic Color Followers edition

The 2 MiB output SHA-256 is `3b249cc96726b1352edfbb331bca2124ddf9e1dfcd6e13217fe1407b660ec210`. RGBDS 0.6.1 and 1.0.4 produced identical bytes from the original Followers input. The existing installer's offline file check passed.

| Check | Observed result |
|---|---|
| Native SRAM | In-game save and cold reload passed in SameBoy on a DMG with 2 MiB mapped, a CGB with a 2 MiB mirror, and a CGB with an unenrolled 4 MiB board. The simulated bus saw zero NOR unlocks, erases or writes. |
| Battery-test screen | On both emulated models, Select + B displayed the current mark without changing SRAM. Pressing A verified mark A, then a separate visit verified B. Only the 16 spare bytes could differ. Retained SRAM showed its mark on cold boot; deliberately lost SRAM showed NONE. |
| Flash activation | The offline helper refused retained SRAM, a warm-only restart, or a failed probe write. A simulated lost-SRAM result prepared a same-board snapshot with two verified copies of the pre-test save. A cold boot loaded that adventure. An unenrolled old journal left native SRAM intact, and the helper rejected an unknown occupied sector. |
| Legacy migration | When the previous journal and SRAM differed, the helper required an explicit choice. Each choice recovered the selected full payload and preserved all bytes outside the reserved sectors. |
| Enrolled writer | The portable game passed the in-game save/reload, interrupted erase/program, corrupt newest record, deletion and interrupted deletion, rollover, PC box, post-trade, Hall of Fame, intro preference and incorrect-chip tests. |

The cartridge bus and power loss were simulated. No physical cartridge access, writes, power cycles or battery-retention verdict for the user's board were part of this run. [Portable build and test instructions](PORTABLE.md)

## Earlier dedicated red-cart editions


The three red-cart outputs were built independently from the three SHA-256-identified inputs. A second build produced identical output bytes for each edition. The ordinary SRAM outputs matched the respective original ROMs byte for byte. The [build guide](README.md) lists all six hashes and the commands to repeat the checks.

## SameBoy CGB CPU with simulated cartridge flash

| Check | Observed result |
|---|---|
| In-game Save and cold reload | Passed on all three. Used START → SAVE, observed the save confirmation, and started a new emulator with all 32 KiB of SRAM overwritten. The real boot hook restored all 32,768 bytes. Continue loaded the saved player, map and coordinates, and the overworld START menu opened. |
| Interrupted save with both sectors previously occupied | Passed on all three. Simulated a partial sector erase, interrupted the first and middle payload programming operations, and interrupted the penultimate and final programming operations. In every case a fresh console restored the preceding generation byte for byte. |
| Corrupt newest copy | Passed on all three. Separately damaged a payload byte, generation, CRC and completion marker in the newer sector. Each cold boot recovered the older copy. |
| Intentional deletion | Passed on all three. Ran the original ClearSAV routine. Both committed payloads became 32 KiB of 0xFF. The next boot showed New Game without Continue. Corrupting the newest deletion record still restored an empty save. |
| Interrupted deletion | Passed on all three. A cut during the first erase retained the preceding save. A cut during the second erase recovered the already committed deletion. |
| Empty journal and generation rollover | Passed on all three. Blank flash preserved an existing SRAM image. Generation 0 correctly followed generation 65535. |
| PC box change | Passed on all three. Ran the native post-confirmation switch from box 1 to box 7 and verified changes in both box SRAM banks against the committed snapshot. |
| Link trade | Passed on all three. Ran the native post-trade party save from its call site. The snapshot contained the updated party before execution reached the completion text. A second console and live link were outside this test. |
| Hall of Fame | Passed on all three. The induction writer committed the supplied team to the correct offset of SRAM bank 0. |
| Intro preference | Passed on Classic Color and Followers. The Options routine changed Yellow to Red and committed the independent SRAM preference. |
| Unrecognized chip | Passed on all three. The writer displayed FLASH ERROR and issued zero program/erase operations. |

The fixture was generated in an emulator. The flash model implements the observed ID/unlock protocol, 1-to-0 byte programming, sector erase, status polling and deliberate partial operations. It rejects writes outside the two sectors and counts unexpected reads while flash is busy. Timing and analog power-failure behavior on the actual PCB remain unmeasured.

## Other offline checks

- **Standard saves.** PyBoy ran the original SRAM save and load routines on all three input ROMs. A fresh instance loaded the saved player name and rejected a deliberately corrupted game checksum.
- **Installer.** The existing installer's offline `--check` passed for all three outputs. Exercising the pinned FlashGBX sector planner with the installed profile and a 2 MiB input selected 39 sectors from 0x000000 through 0x1FFFFF. It selected sector erase. The two journal sectors start at 0x3E0000 and 0x3F0000. This was an offline check of the installer and backend.
- **Recovery.** The offline extractor selected generation 0 over generation 65535 in a constructed full-chip backup. The extracted file matched the 32 KiB fixture byte for byte. Both archived physical-cart images had entirely erased journal sectors. The Red backup's original save windows also contained only 0xFF.

## Physical cartridge

No hardware access, flash programming, live SRAM write, USB disconnection or power cycling was performed in this task. Battery retention, live SRAM contents, end-to-end saving on the physical PCB and a physical reinstall remain unverified. The attached guide describes the backup and power-off procedure for an explicitly authorized hardware test.
