# Color audit

The December 5, 2026 build fixes a visible roof color change during doorway fades. In Cerulean City, the Pokémon Center roof turned green just before the screen went dark. The game had already selected the indoor destination while the outdoor tiles were still on screen. Fades now use the palette of the scene being displayed.

At full blackout, NPCs and the player also left silhouettes because different palettes had different darkest shades. The field renderer now gives every background and sprite palette the same black or white at the corresponding fade endpoint.

The north side of the Route 6 gate now uses Saffron’s yellow roof. The Vermilion side retains its red roof. Celadon Department Store now uses blue beyond the rooftop railing and yellow for the first-floor benches. These map-specific assignments match the Full Color reference for the corresponding tiles.

![Emulator screenshots comparing the previous and fixed ROMs](screenshots/Field_Color_Audit.png)

## Bite

Bite now closes two rows of Crystal teeth around the defender twice. Each snap has a sound and a brief impact flash. The jaws fit within Yellow’s battle portrait area on either side of the screen. [Squirtle using Bite on Rattata](screenshots/Crystal_Bite_in_Yellow.gif)

The port uses the tooth from Crystal’s cut sheet, four tiles from its hit sheet, the gray sprite palette and the original two-snap timing. PyBoy exercised player and enemy attacks on Color and monochrome Game Boy, including battles with animations disabled. [Crystal move scripts](https://github.com/pret/pokecrystal/blob/master/data/moves/animations.asm) · [Battle regression](../tools/test_battle_effect_colors.py)

These earlier comparisons show the moves before the ports below. Each pair uses the same attacker, target and move in the two games. Both columns play at game speed, with the shorter clip holding its last frame. [Bonemerang](screenshots/Crystal_Move_Comparisons/Bonemerang.gif) · [Tri Attack](screenshots/Crystal_Move_Comparisons/Tri_Attack.gif) · [Surf](screenshots/Crystal_Move_Comparisons/Surf.gif)

## Bonemerang, Tri Attack and Surf

These recordings show the previous Yellow Legacy build, the updated portable ROM and Pokémon Crystal during the same matchup. Each column runs at game speed and holds its final frame while the others finish.

| Move | What to watch |
| --- | --- |
| [Bonemerang](screenshots/Crystal_Move_Ports/Bonemerang.gif) | Cubone throws a spinning bone. It strikes the target and returns along an arc fitted to Yellow’s battle screen. Each successful hit plays its own flight. |
| [Tri Attack](screenshots/Crystal_Move_Ports/Tri_Attack.gif) | Four pairs of flames circle the target, ice crystals appear around it, and a yellow lightning bolt grows down one side. The background inverts twice as the bolt descends. |
| [Surf](screenshots/Crystal_Move_Ports/Surf.gif) | A blue crest rolls up the field and recedes. A small vertical ripple distorts the submerged picture while the text box stays still. |

The artwork and motion are adapted from Crystal’s battle animation sheets and move scripts. Yellow supplies the sounds, damage calculation and hit response. [Crystal graphics](https://github.com/pret/pokecrystal/tree/master/gfx/battle_anims) · [Crystal move scripts](https://github.com/pret/pokecrystal/blob/master/data/moves/animations.asm) · [Gameplay regression](../tools/test_crystal_moves.py)

## More Crystal move previews

These emulator recordings compare the current portable build on the left with Pokémon Crystal on the right. The Crystal column previews the proposed animation. Each pair uses the same attacking species, move, and target species and level. Both columns run at game speed, and the shorter recording holds its final frame.

| Move | Comparison |
| --- | --- |
| Thunderbolt | [Pikachu using Thunderbolt](screenshots/Crystal_Move_Previews/Thunderbolt.gif) |
| Ice Beam | [Lapras using Ice Beam](screenshots/Crystal_Move_Previews/Ice_Beam.gif) |
| Flamethrower | [Charizard using Flamethrower](screenshots/Crystal_Move_Previews/Flamethrower.gif) |
| Hyper Beam | [Dragonite using Hyper Beam](screenshots/Crystal_Move_Previews/Hyper_Beam.gif) |

Thunderbolt and Ice Beam share much of their artwork between the two games. Flamethrower and Hyper Beam show the larger differences in motion. The current portable recording uses SHA-256 `61dccded9f032657398490d402b5fb0e50780dee1f017ecb18f473bdedf8d400`. The reference is English Pokémon Crystal v1.0 with SHA-1 `f4cd194bdee0d04ca4eac29e09b8e4e9d818c133`.

## Battle experience bar

The EXP strip stays blue as the player's HP crosses the green, amber and red thresholds. On Game Boy Color, the eight EXP tiles have their own background palette. On Super Game Boy, which has four palettes, the player's HUD uses one shade for experience and another for health. Both bars still participate in screen-wide flashes. The monochrome Game Boy uses the original EXP graphics.

These PyBoy captures show the same level 8 Lapras with the same experience at 30, 12 and 5 HP. Only the 66 filled EXP pixels differ between the two releases at each HP value. The battle regression also follows Super Fang damage, a visit to the party stats screen, BubbleBeam's flash and a level-up. [Emulator test](../tools/test_battle_exp_bar.py)

![Battle HUD before and after at three HP levels](screenshots/Battle_EXP_Bar.png)

## Scripted field and battle effects

During the S.S. Anne departure, all 212 water tiles in the comparison frame use the dock’s blue palette. Previously, 43 were gray and four were brown. The smoke now uses the reference’s brown accent. Cut uses the green tree palette, Strength dust uses the cave rock colors in Seafoam, and all eight field reactions use a white bubble. These animations borrow an unused sprite palette until their last visible frame. The field tests compare the other seven palettes throughout the animation and check all eight after it ends.

In both Game Boy modes, PyBoy also replayed Cut at the Viridian tree using the field prompt, Cut on Route 1 grass using the party menu, and a Strength boulder push in Seafoam.

Ghost Marowak now draws its eight reveal phases with the enemy portrait palette. An Ultra Ball or Master Ball exchanges the shell’s red and white shades in flight, then settles back to its usual colors. Poké Balls and Great Balls keep their steady colors. The battle test follows each ball from the Bag through the catch text in Game Boy and Game Boy Color modes.

The columns show emulator frames from the previous portable release, the fixed release and Red Full Color. The two Ultra Ball crops track successive positions in flight. [Side-by-side screenshots](screenshots/Scripted_Effect_Colors.png)

## Battle moves and captures

In the old build, a Poké Ball could pick up the defending Pokémon’s green when the catch text appeared. The shell now holds the same red, white and outline colors from the throw through the success message. Battle effects use the two original 79-tile sheets with Red Full Color’s tile palette assignments. Shared particles follow the move type, with overrides for effects such as Stun Spore, Toxic and Mist. Moves that shake the screen or blink a battler keep those effects.

The PyBoy regression ran all 165 move animation scripts on both turns and checked representative effect palettes. It also followed an ordinary Poké Ball through the throw, shakes and success text on CGB and DMG, and checked the final CGB shell pixels. With battle animations switched off, catches of Bulbasaur, Charmander and Gyarados still showed the red-and-white ball.

The comparison shows Lapras facing Bulbasaur in four games. The three Gen I columns show matching animation phases. Crystal has its own choreography. The frames come from PyBoy running the previous portable release, the updated portable release, Red Full Color, and English Pokémon Crystal. The test fixture supplies the party, encounter and moves. All four games run their own animation code. [Still comparison](screenshots/Battle_Animation_Colors.png) · [Animated comparison](screenshots/Battle_Animation_Colors.gif) · [Red Full Color tile-color source](https://github.com/dannye/pokered-gbc/blob/c1a3b6c5a7591472241036d0cf09c3817f841f93/color/sprites.asm)

## Overworld characters

Viridian’s west Youngster wears blue and the east Youngster wears brown. Both have Red Full Color’s skin tone. The two frames in each row come from the previous and updated portable ROMs in PyBoy. The disposable fixture holds each Youngster facing the camera for comparison.

![Both Viridian Youngsters in the previous and updated ROMs](screenshots/Viridian_Youngsters_Before_After.png)

The gallery uses the standing tiles and palettes from each compiled ROM. It covers all 70 human sprite entries, including five unused entries. Characters with multiple outfits show the colors worn at their different map placements. Jessie wears red, James and Officer Jenny wear blue, Janine wears purple, and Kris wears blue. These Yellow and Legacy characters use the reference clothing colors. Legacy’s custom Gym Leader drawings use their counterparts’ outfit assignments. [All overworld characters before and after](screenshots/All_Overworld_Characters_Before_After.png)

PyBoy loaded all 227 named maps in each build and checked the hardware colors for 752 human placements and 221 map Pokémon and props. For 705 human placements, the test also compared the returning NPC directly with the corresponding Red object. It checked the player’s palette on every map, the special assignment at Bill’s house, the darkened palettes in Rock Tunnel, and all eight occupied slots in Fuchsia City. A separate 520-frame check for each Viridian Youngster sampled standing and walking tiles in OAM. The regular and shiny healing, map-crossing and party tests also passed. [Red Full Color sprite assignments](https://github.com/dannye/pokered-gbc/blob/c1a3b6c5a7591472241036d0cf09c3817f841f93/color/sprites.asm)

## Trainer alerts

When a trainer spotted the player, the alert used the player's clothing palette and the bubble filled with peach. The field renderer now loads Red Full Color's emotion palette into unassigned sprite palette slots. The alert uses one of those slots for all four tiles.

In the Route 3 encounter below, all 205 visible alert pixels match Red Full Color. The 148 fill pixels changed from peach to white. The black mark, outline and surrounding scene matched the previous build pixel for pixel. The map audit checked that every map with trainer objects has a free palette for the alert.

![Route 3 trainer alert in the previous build, updated build and Red Full Color](screenshots/Trainer_Alert.png)

## Leaf as the player

Choosing Girl now plays as Leaf. An existing save uses the same stored player choice. Her front portrait and six walking frames come from Polished Crystal. Her 48 × 48 battle back adapts the FireRed throwing pose to four shades. The bicycle and fishing poses carry her wide-brimmed hat onto Yellow's field animations. A smaller version of the front portrait keeps her hat and boots inside the Trainer Card. [Polished Crystal portrait](https://github.com/Rangi42/polishedcrystal/blob/cfeb944619031596a0008f89ae736624bf7a3831/gfx/trainers/leaf.png) · [Walking frames](https://github.com/Rangi42/polishedcrystal/blob/cfeb944619031596a0008f89ae736624bf7a3831/gfx/sprites/leaf.png) · [FireRed throwing animation](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/graphics/trainers/back_pics/leaf_back_pic.png)

![Leaf in Oak’s introduction, a Youngster battle, on her Trainer Card, walking, cycling and fishing](screenshots/Leaf_Player.png)

## Trainer battle portraits

The 45 trainer classes shared with Red Full Color use the portraits and class palettes from its default Gen II graphics build. The link opponent’s portrait of Red and all three rival portraits already used the reference drawings. Red and the Old Man now have native 48 × 48 battle backs. Professor Oak uses his Yellow Legacy back sprite. [Reference artwork](https://github.com/dannye/pokered-gbc/tree/c1a3b6c5a7591472241036d0cf09c3817f841f93/gfx/gstrainers) · [Reference palettes](https://github.com/dannye/pokered-gbc/blob/c1a3b6c5a7591472241036d0cf09c3817f841f93/data/sgb/sgb_palettes.asm)

![Youngster and player in battle, before and after](screenshots/Youngster_Battle_Before_After.png)

Six trainer classes and the Jessie & James encounter retain their Legacy or Yellow artwork. Smith, Craig and Nurse Joy use the hero palette, Weebra uses Bird Keeper blue, Janine uses Koga purple, Officer Jenny uses Sailor blue, and Jessie & James use Rocket red. [All 52 battle-opening comparisons](screenshots/All_Trainer_Battles_Before_After.png)

PyBoy compared the rendered opponent and player portraits and their hardware palettes for all 51 trainer classes, Jessie & James and a link opponent with a seeded remote party. It also checked the Old Man’s tutorial frame and the Youngster’s palette after victory. The compiled overworld sheets and all 151 follower sheets matched the previous release byte for byte.

## Pikachu at the Pokémon Center

The striped back wall uses Crystal's two darker gray shades and one-pixel
alternating rows. The initial gray correction retained Yellow's lighter, wider
bands; this version also replaces the exposed wall pixels inside the PC tiles,
so the pattern stays continuous around the equipment. Four graphics tiles change
88 source pixels. The counter stays blue and the equipment keeps its colors.
The shared Mart wall and its corner use the same pattern.

![Previous gray wall, updated Crystal wall and actual Crystal reference](screenshots/Pokecenter_Crystal_Wall.png)

PyBoy compared the old and new scenes in all 11 Pokémon Centers, Indigo Plateau's
lobby and eight Marts, in both CGB and DMG modes. Every changed screen pixel was
part of the wall. The CGB wall pattern matched the reference Crystal emulator's
RGB values exactly: `(104, 104, 104)` and `(56, 56, 56)`. The equipment, floor,
characters and counter were unchanged. The darker pattern also appears in DMG.
The full 227-map palette audit, 11 doorway transitions, healing pulses and 151
Pokédex palette checks passed. SameBoy with a simulated flash bus passed the
portable and red-cart save suites, including interrupted writes, corrupt copies
and reinstall preservation. The BPS patch reproduced the portable ROM exactly.
No physical cartridge was written during these checks.

| Crystal-wall release | SHA-256 |
| --- | --- |
| Native SRAM | `49d5b1d9aab3a22e570fda197aebef4336151316a233b1c60ac457dd8a4503bd` |
| Portable | `2703bc0ab4924cee5239cb060253f94b0b6e6922d6e61ad53fef8188fb3894b7` |
| Dedicated red cartridge | `c9f11c4e5d8076d3a0ba0d96618b4386351da26c8fae0bae4cce33f208e8ecd7` |
| BPS patch | `fea93c3554d430566c88d232ca3b5c9611275fecdbbed16a82fdb89c0ae20676` |

The healing machine adds one Poké Ball per party member. During the jingle, the balls and the monitor now brighten and dim together four times. In Viridian, the previous build showed the same frame throughout. With six Pokémon, all 154 pixels that change between the two phases now match Red Full Color in both states. The comparison uses emulator captures and shows the original ten-frame interval between changes.

![Viridian healing machine blinking in the updated game and Red Full Color, alongside the previous build](screenshots/Healing_Machine.gif)

In Viridian City, the starter Pikachu turned green for 68 frames while jumping onto the counter. The trainer turned yellow at the same time. The healing script swaps their sprite records to animate the jump. The renderer now identifies the follower by the tiles it draws, so both characters keep their colors throughout the swap.

![Same frame in the Viridian Pokémon Center before and after the fix](screenshots/Pikachu_Healing_Colors.png)

PyBoy checked the colors of both sprites on every visible frame, from speaking to the nurse until control returned. An ordinary lead Pikachu in Viridian and a shiny Pikachu selected from party slot six in Saffron both recovered full HP and kept their walking colors.

## Party Poké Balls in battle

The party icons at the start of battle used the HP-bar palettes, giving healthy Poké Balls a green top and yellow bottom. Both trainers’ rows now use a dedicated red-and-white palette on Game Boy Color. A solid ball indicates a status condition, a crossed ball indicates a fainted Pokémon, and a hollow ring marks an empty slot.

![Trainer battle before and after the fix, with the player’s party row enlarged](screenshots/Battle_Party_Balls.png)

PyBoy checked the displayed colors in wild battles, trainer battles, and the link VS screen, and checked that the HP bars still used green, yellow, and red at the corresponding HP levels. The link screen test supplied the opponent’s party on one emulated console. The monochrome tests verified the original four icon tiles and their Game Boy palette selection.

## Coverage

| Check | Result |
| --- | --- |
| Map backgrounds | PyBoy loaded one view on each of the 227 named maps with nonzero dimensions, covering all 25 tilesets. Visible tile attributes and all eight hardware background palettes matched the selected map. |
| Doorways | Directional input took the player into a building and back outside in each of the 11 towns. Both intermediate roof fade steps retained the town’s colors. All eight background and eight sprite palettes reached black. |
| Menus | The transition from the field to the party reached white across all background and sprite palettes. The Start menu window, the underlying Viridian City map and the map after closing the menu matched their tile color assignments. |
| Pokémon | All 151 Pokédex DATA screens used their species palettes. The shiny suite checked all 151 shiny follower palettes, ordinary and shiny party icons, stats screens, and selected battle encounters on CGB. The field and shiny suites also passed in monochrome Game Boy mode. |
| Titles | All 16 rotating portraits on each classic title matched the corresponding Red or Blue Full Color reference. The sampled Yellow title frame matched the previous release pixel for pixel. |

The map sweep checks the renderer against the authored palettes. Scripted scenes and animations were sampled through the doorway, menu and battle tests. All checks used emulation, with physical Chromatic verification pending.

## Reproduce

Build with RGBDS 0.6.1 and run these commands from the repository root with PyBoy installed. The tests use a disposable save fixture.

```sh
make yellow_portable
python3 tools/test_field_colors.py pokeyellow_portable.gbc
python3 tools/test_field_effect_colors.py pokeyellow_portable.gbc
python3 tools/test_leaf_player.py pokeyellow_portable.gbc
python3 tools/test_battle_balls.py pokeyellow_portable.gbc
python3 tools/test_battle_effect_colors.py pokeyellow_portable.gbc
python3 tools/test_field_features.py pokeyellow_portable.gbc
python3 tools/test_shinies.py pokeyellow_portable.gbc
```

The character and classic-title comparisons additionally require the built Red and Blue Full Color ROMs and their matching symbol files in the reference checkout.

```sh
python3 tools/test_overworld_characters.py pokeyellow_portable.gbc /path/to/full-color-checkout
python3 tools/test_trainer_portraits.py pokeyellow_portable.gbc /path/to/full-color-checkout
python3 tools/compare_title_portraits.py pokeyellow_portable.gbc pokeyellow.sym /path/to/full-color-checkout
```
