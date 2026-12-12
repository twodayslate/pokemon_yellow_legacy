# Pokémon Yellow Legacy

## Classic openings and Game Boy Color edition

In **OPTION → INTRO**, press Left or Right to choose **YELLOW**, **RED**, or **BLUE**. On the bottom row, choose **SAVE** and press **A** to keep your changes. **CANCEL** or **B** discards them. Saving from the title menu stores your preferences. Saving during an adventure also saves your progress. Return from the main menu with **B** to see the selected title, or reset to see its full opening movie. Yellow is the default.

The rotating Pokémon on the Red and Blue title screens use Red Full Color’s front portraits and species palettes. Both title rotations were checked against the corresponding Full Color ROM. [Three starters side by side](docs/screenshots/Title_Starter_Comparison.png?raw=1) · [Full title screens across editions](docs/screenshots/Title_Screen_References.png?raw=1)

On Game Boy Color, all 25 field tilesets use per-tile colors. Town roofs, NPCs and the following Pokémon have separate palettes. For all 151 species, battles use Red Full Color’s opponent fronts and player backs. Evolution, Stats, trades, the Hall of Fame and the Pokédex use the matching portraits too. The sprites use Red Full Color’s species palettes on Game Boy Color. Original Game Boy mode displays the artwork in monochrome. [Portrait artwork and palettes](https://github.com/dannye/pokered-gbc/tree/c1a3b6c5a7591472241036d0cf09c3817f841f93)

[Before/after for all 151 corrected portraits](docs/portrait-consistency.md) · [Full-resolution chart](docs/screenshots/All_Pokemon_Portrait_Fixes.png?raw=1) · [Searchable viewer](docs/screenshots/All_Pokemon_Portrait_Fixes.html?raw=1)

The border trees in towns and on routes use the Kanto canopy from Pokémon Crystal with our existing field colors. [Compare the canopy in Viridian City](docs/screenshots/Crystal_Tree_Canopy.png?raw=1) · [Crystal’s Kanto artwork](https://github.com/pret/pokecrystal/blob/96e5274b540c3b7f82be6622c18b6c419ea81f72/gfx/tilesets/kanto.png)

Choosing **Girl** plays as Leaf, including on existing saves. [In-game screenshots](docs/color-audit.md#leaf-as-the-player)

The 45 opposing trainer classes shared with Red Full Color use its battle portraits and individual palettes. Red and the Old Man also use its native-resolution back sprites. [Compare every trainer battle portrait](docs/screenshots/All_Trainer_Battles_Before_After.png?raw=1)

All 151 Pokémon can follow you on foot. The party list shows each Pokémon’s walking sprite and uses its field colors on Game Boy Color. Open **POKéMON**, select any party member, and choose **FOLLOW → THIS MON**. Your battle lead stays in place. Choose **FOLLOW → AUTO** to follow the first healthy party member, or **FOLLOW → NONE** to walk alone. **B** or **CANCEL** leaves the setting unchanged. Your next game save keeps the choice, including **NONE**, and party HMs still work without a follower. [See Lapras follow while Charmander leads in battle](docs/screenshots/Follower_Selection.png)

Connected outdoor areas reuse their existing color attributes, reducing the tested boundary pauses from 13–14 frames to 2 frames on Game Boy Color. Buildings and other scene changes still rebuild their colors. [Follower menu and transition test results](docs/follower-and-transitions.md)

In the **Pokédex**, press **Select** on the species list to open **HERE**. Use **Left** or **Right** to browse land, Surf and fishing encounters available on the current map. A Poké Ball marks each species you have caught. The caught total counts each species once across all methods. **B** returns to the species list.

When your party and current PC box are full, a successful wild catch goes to the next box with room. The message names the destination box. As with a manual box change, the game saves the adventure. For a catch, it saves when you return to the overworld. If every box is full, you keep your ball.

Poké, Great, Ultra, Master and Safari Balls have rounded, shaded capture sprites adapted from FireRed to GBC palettes. After the third successful shake, the ball settles upright and three gold stars rise away with a chime before the catch confirmation. [Before/after artwork and animations](docs/capture-balls.md)

All 151 species can be shiny. The game recognizes the Generation II shiny DVs already stored in each Pokémon, so existing saves work immediately. Newly generated wild and gift Pokémon have the classic 1 in 8,192 rate. On Game Boy Color, a shiny uses its Crystal colors in battles, on Stats, in the party list and while following you. On both Game Boy models, watch for three sparkles and a chime when it enters battle, or look for the ★ next to its name on Stats and in Bill’s PC. [In-game screenshots](docs/screenshots/Shiny_Pokemon.png?raw=1) · [Crystal palette source](https://github.com/pret/pokecrystal/tree/96e5274b540c3b7f82be6622c18b6c419ea81f72/gfx/pokemon)

If your manually chosen companion faints, it stops following until healed and stays selected. **AUTO** follows the first healthy party member. Depositing, trading away, or leaving your companion at Day Care returns following to **AUTO**. Face your follower and press **A** to interact. Each species has its own reaction. A tired companion can ask for a rest, and some react to their surroundings. Try Lapras beside water or Magnemite at the Power Plant. Starter Pikachu keeps its original expressions. [Walking sprite credits](gfx/followers/CREDITS.md)

Open **ITEM → TM CASE** to browse your machines by number. Each card shows the move name, type, base power, accuracy, PP and number of copies. Press **A** to teach the move and see which party members can learn it or already know it. Teaching a TM uses one copy. The first machine you collect creates the case, and continuing an older save moves loose machines from your bag into it. You can sell individual TMs or transfer copies to and from your PC.

Once you have the HM and its badge, a compatible party member can use Cut, Fly, Surf, Strength or Flash in the field with all four battle move slots free for other moves. Face a tree, water or boulder and press **A**. The game checks your chosen follower first and then the rest of the party. You can also choose a field action from the party menu or open the HM in the case and press **Select**.

The TM clerk on **Celadon Department Store 2F** starts stocking **TM18 Counter** after you receive it from the **3F clerk**, and **TM41 Softboiled** after you receive it from the **man across the pond in Celadon City**. Each gift unlocks its own repeat purchases, including on older saves where you already claimed it. These two TMs cost **₽100,000 per copy** before your first Hall of Fame entry and **₽9,800** afterward, the same price as the vitamins on 5F.

In **ITEM**, choose the Bicycle, Town Map, Coin Case, Itemfinder, Poké Flute or any fishing rod and select **REGISTER**. Press **SELECT** in the field to use it. Registering another tool replaces the shortcut. Choose **UNREGISTER** to clear it. Your next game save keeps the choice.

In **Bill’s PC**, choose **RENAME BOX** to give any of the 12 boxes a name of up to ten characters. Choose **MOVE** to pick a source box, a Pokémon and a destination box, even with a full party. The box name also appears when you catch or receive a Pokémon and on box printouts. Left and Right jump through longer lists. Confirming a rename or move saves your game.

Badge boosts add 25% to the affected stat for Pikachu and 12.5% for other species. Link battles skip badge boosts. EXP.ALL displays the total experience it distributes to the party after the participants receive their own awards.

Evolution keeps each Pokémon's shiny colors before and after the silhouette animation, including when canceled. A selected follower remains hidden while fainted and returns when healed; only AUTO chooses another healthy party member. [Evolution color comparison and battle regression results](docs/evolution-colors.md)

Apply the BPS patch to a Yellow Legacy v1.0.10 ROM to get the portable edition. Press **SAVE** normally on a compatible cartridge, EverDrive or emulator. On the supported red reproduction, the Chromatic installer automatically enables a flash backup from the first save. [Download the patch](patches/Yellow_Legacy_Classic_Color_Followers.bps?raw=1) · [Cartridge save instructions](tools/cartridge_save/PORTABLE.md)

See all 151 front sprites side by side in Pokédex order. Each trio shows retail Yellow with its Game Boy Color palette, retail Red/Blue with their shared Super Game Boy palette, and this build’s battle sprite. [Open the full-resolution front sprite chart](docs/screenshots/Kanto_Front_Sprites_Yellow_Red_Blue_Ours.png?raw=1)

Compare all 151 Pokémon in one image, ordered by Pokédex number. Each row shows the opponent’s battle front, the player’s battle back, and the Pokédex portrait. Each group runs left to right from unmodified Yellow Legacy to Red Full Color to this build. [Open the full-resolution sprite comparison](docs/screenshots/Kanto_Sprite_Comparison.png?raw=1)

Compare every follower with the artwork Red Full Color uses on its maps. The chart shows front, back and side poses for all 151. Download the animated viewer and open it locally to turn any Pokémon in four directions. [Walking sprite chart](docs/screenshots/Kanto_Walking_Sprites.png?raw=1) · [Animated viewer](docs/screenshots/Walking_Sprites.html?raw=1) · [Six examples in motion](docs/screenshots/Walking_Sprite_Preview.gif)

The gallery compares 15 scenes, including Bulbasaur facing Gyarados and Bulbasaur’s Pokédex entry. Download the HTML and open it locally to browse all 51 captures. [Screenshot gallery](docs/screenshots/Gallery.html?raw=1) · [Three-way map comparison](docs/screenshots/Kanto.png) · [Follower screenshots](docs/screenshots/Following_Pokemon.png) · [Follower animation](docs/screenshots/Followers_Preview.gif)

Build the distributed ROM with RGBDS 0.6.1 and `make yellow_portable`. Use `make yellow` for the native SRAM-only build. Its base is Yellow Legacy v1.0.10, whose unmodified ROM has SHA-1 `2ac87de42afc70ef6016805acb3b206644417f97`. To continue an adventure in a file-based emulator, copy the original battery save and give the copy the same base filename as the new ROM.

The classic animation, title sequences and artwork come from [pret/pokered](https://github.com/pret/pokered/tree/1982c0c7c5fee5ce28c6e3406cca1f4dc6b2b9c7). The field assignments, map palettes and species colors were adapted from the colorization by FroggestSpirit, Drenn and dannye. [pokered-gbc source](https://github.com/dannye/pokered-gbc/tree/c1a3b6c5a7591472241036d0cf09c3817f841f93)


The Yellow Legacy project is the prequel to [Crystal Legacy](https://github.com/cRz-Shadows/Pokemon_Crystal_Legacy) by content creator Patrick Smith ([TheSmithPlays](https://www.youtube.com/@TheSmithPlays)), and the second project in his planned Legacy series. It is based on [the Pokémon Yellow Disassembly](https://github.com/pret/pokeyellow). The Legacy project is focused on changing the base game in a way that adds quality of life additions and better balancing with the benefit of twenty years of hindsight. The primary goal of each mod is to keep the original feeling of the game while still making meaningful improvements for the player. This means that certain idiosyncrasies of the first generation of Pokémon games will remain, as they are considered an essential aspect to the core experience.

Pokémon Yellow exists in a unique role in the Pokémon franchise – it was the first truly significant revision of existing Pokémon games, and it still exists as the only core Pokémon game to be influenced by the anime. Furthermore, Pokémon Yellow introduced greater use of color, more challenging boss fights, availability for all three starters, and Pikachu as your companion. As a project to improve this game, Yellow Legacy seeks to find balance between furthering the unique niche of anime-influence while still representing the first generation of Pokémon as a whole.

Yellow Legacy aims to give each Pokémon a special niche. Balance changes were made with the intent to keep the first generation of Pokémon feeling similar to their original incarnations, while also guaranteeing that using your favorite Pokémon will not significantly handicap your journey through Kanto. As the intent is to maintain the feeling of the Generation 1 games, Yellow Legacy will not change core aspects of the battle system such as the sleep status, critical hit chance being based off of speed, or the overpowered functionality of trapping moves such as Wrap or Fire Spin. 

While Yellow Legacy is not designed as a “Kaizo” project, Pokémon trainer fights (especially bosses) throughout the game have been made more difficult. Difficulty is used as a tool to make the game as engaging as possible to the most amount of players. It will not be difficult for the sake of being difficult, but rather, to provide you with a challenge that gives reaching the title of Champion a feeling of genuine earned satisfaction. Major trainers will have Pokémon and attacks designed to counter players attempting to easily sweep through the fight with a single super-effective Pokémon. However, players will also have more opportunities to create unique teams of stellar Pokémon to tackle each major fight. Pokémon availability has also been altered throughout the world to provide appropriately-powerful Pokémon based on your progression through the game. Finally, all 151 Pokémon will be obtainable in a single playthrough, and a small amount of post-game content has been added as well.


## Wild catch odds

Each ordinary throw uses the lowest chance from Yellow Legacy, Pokémon Yellow and Pokémon Crystal for that species, ball, HP and status. A healthy Pidgey at 20/20 HP has a 33.59% chance with a Poké Ball. At 10/20 HP the chance is 66.80%, and at 1/20 HP it is 96.48%. Putting that 1 HP Pidgey to sleep guarantees the catch. Master Balls and scripted encounters keep their original rules. [Related upstream issue](https://github.com/cRz-Shadows/Pokemon_Yellow_Legacy/issues/48)

Safari bait and rocks apply to both sets of species rates, using Crystal’s programmed Safari Ball multiplier. At 342 or 683 maximum HP, Crystal’s capture routine divides by zero. The game uses the lower defined Gen I chance for those two cases. [Crystal capture routine](https://github.com/pret/pokecrystal/blob/96e5274b540c3b7f82be6622c18b6c419ea81f72/engine/items/item_effects.asm#L271-L381)

## Download and Play

* ### **You should use RGBDS version 0.6.1.**
* To set up the repository, see [**INSTALL.md**](INSTALL.md).


## A complete list of features can be found here:
- Full doc: 
    - [Make a Copy (Recommended)]( https://docs.google.com/document/d/1oVDn9-gGBJsxE4bZcrgGL3gvvouPuNeNlGBEOvPEIJU/copy)
    - [Download as PDF](https://docs.google.com/document/d/1oVDn9-gGBJsxE4bZcrgGL3gvvouPuNeNlGBEOvPEIJU/export?format=pdf)

These videos also provide an overview of the hack and the ideology behind it:
- Release 1.0: https://youtu.be/jTH2fVqHPwc
- Prerelease: https://www.youtube.com/playlist?list=PLyv5bsGgaxonXuHoUUsv3mM7xzTwENccO


## Our Other Projects
* Pokemon Crystal Legacy: https://github.com/cRz-Shadows/Pokemon_Crystal_Legacy
* Pokemon Cursed Yellow: https://github.com/cRz-Shadows/Pokemon_Cursed_Yellow
* Pokemon Battle Simulator: https://github.com/cRz-Shadows/Pokemon_Trainer_Tournament_Simulator


## Discussion and Community
* YouTube: https://www.youtube.com/@smithplayspokemon
* Discord: https://discord.gg/Wupx8tHRVS
* Reddit: https://www.reddit.com/r/PokemonLegacy
* Twitter: https://twitter.com/TheSmithPlays
* Instagram: https://www.instagram.com/thesmithplays/


## Pret Stuff
- **All Pret Projects:** [pret.github.io](https://pret.github.io/).
- [**FAQ**](FAQ.md)
- [**Wiki**][wiki] (includes [tutorials][tutorials])
- **Discord:** [pret][discord]
- **IRC:** [libera#pret][irc]


## Credits For Yellow Legacy:

### Creators:
- TheSmithPlays - Developer
- cRz Shadows - Devoloper
- Weebra - Video Editor


### Playtesters:
- Aerogod
- Disq
- Karlos
- ZuperZACH
- Regi
- Isona
- Obelisk
- JanitorOPplznerf
- Sable
- Alakadoof
- ReaderDragon
- Rwne
- Talos
- Tiberius
- SoulXCross
- Mogul


### Sprite Artists:
- Backsprites - Anyone is welcome to use any of our backsprites so long as you **credit the artists** listed here
    - ZuperZACH
    - Isona
    - Karlos
    - Reader Dragon
    - Alakadoof
- Pokemon overworld sprites - Anyone is welcome to use any of our overworld sprites so long as you **credit the artists** listed here
    - Isona
    - Alakadoof
    - Karlos
- Pokemon party sprites
    - Chamber
    - Soloo993
    - Blue Emerald
    - Lake
    - Neslug
    - Pikachu25
- Green sprite
    - Madame Frog/Hatun
    - Ghost-MissingNo
- Porygon Front Sprite - Zeta_Null
- Nurse Joy Battle Sprite - ZuperZACH
- Officer Jenny Battle Sprite - Karlos
- Misty overworld sprite - Isona
- (Removed) Leaf sprite - Longlostsoul


### Where you can find all Pret Tutorials:
* https://github.com/pret/pokeyellow/wiki/Tutorials
* https://github.com/pret/pokered/wiki/Tutorials


### Code Credits:
- Rangi42:
    - [Talk to Surf water, Cut trees, and Strength boulders](https://github.com/Rangi42/redstarbluestar/commit/050aae8aa99c33df803f945b8138f9a94c838908)
    - [Item Descriptions (Tutorial written by YakiNeen)](https://github.com/pret/pokered/wiki/Item-Descriptions)
- PlagueVonKarma:
    - KEP’s AI is based on Vortyne’s PureRGB AI, with elements from Jojobear13’s Shinred AI
        - https://github.com/PlagueVonKarma/kep-hack/blob/0af5bd126bd1d1b69bfd9b7fe3da20e1b14f094c/engine/battle/trainer_ai.asm
        - https://github.com/PlagueVonKarma/kep-hack/commit/0af5bd126bd1d1b69bfd9b7fe3da20e1b14f094c
        - https://github.com/PlagueVonKarma/kep-hack/commit/e6763371e4fcb26da70709fe0566ab4a8d1d2083
        - https://github.com/PlagueVonKarma/kep-hack/commit/c8f27d8bce0a0708d347f510694be4fba8158c65
    - [Already Caught Icon](https://github.com/PlagueVonKarma/kep-hack/commit/00efe3c6b461773a20b424fbf548cb38c880c9ac)
    - [Move Relearner & Move Deleter](https://github.com/pret/pokered/wiki/Adding-a-Move-Relearner-&-Move-Deleter)
    - [Safari zone rock buff](https://github.com/PlagueVonKarma/kep-hack/blob/7cd95d15616fb04b2a386b9f4df5e190dbda9a0c/engine/battle/core.asm#L4)
    - [DV / Stat Exp display in stat menu](https://github.com/PlagueVonKarma/kep-hack/commit/98110eddc82ff056a0c8420dc96fe5d9bbd9cb79)
    - [Overworld Strength](https://github.com/PlagueVonKarma/kep-hack/blob/dd5f64ad0644684bf35228362c6edebf37fa51db/home/overworld_text.asm#L4)
    - [Faster Spinners](https://github.com/PlagueVonKarma/kep-hack/commit/7c5c2a3047dd74b9ed014053172e0222b49d486b)
    - [Shorter Exp All Message](https://github.com/pret/pokered/wiki/Experience-System-&-Exp.-All-Enhancements-(Single-message,-etc))
- Jojobear13:
    - [Box full reminder ](https://github.com/jojobear13/shinpokered/commit/7223a046997168913e67444b509ec15462bc7ec1)
    - [Player animation is faster when running](https://github.com/jojobear13/shinpokered/commit/34b1776a54c7617f749e8ca2757721d58a59c150)
    - [Pokemon can now learn more than 1 move per level](https://github.com/jojobear13/shinpokered/commit/d3357ca3b68af11a66e4f60459cd354f65e99e39)
    - [TM names display on pick up](https://github.com/jojobear13/shinpokered/commit/34c4a36a581769a59e45449fd2bdcad31ee54a99)
- YakiNeen:
    - [Item Descriptions (Code by Rangi42)](https://github.com/pret/pokered/wiki/Item-Descriptions)
    - [Remove Redundant TrainerNamePointers](https://github.com/pret/pokered/wiki/Remove-Redundant-TrainerNamePointers)
    - [Remove Redundant Card Key Function](https://github.com/pret/pokered/wiki/Remove-Redundant-Card-Key-Function)
    - [Remove Some Japanese Text Grammar Functions](https://github.com/pret/pokered/wiki/Remove-Some-Japanese-Text-Grammar-Functions)
    - [Remove Unused Tile in gfx overworld fishing_rod.png](https://github.com/pret/pokered/wiki/Remove-Unused-Tile-in-gfx-overworld-fishing_rod.png)
    - [Remove Dakutens and Handakutens feature](https://github.com/pret/pokered/wiki/Remove-Dakutens-and-Handakutens-feature)
    - [Remove Japanese Opening Quote and put BOLD P in gfx font font_battle_extra.png](https://github.com/pret/pokered/wiki/Remove-Japanese-Opening-Quote-and-put-BOLD-P-in-gfx-font-font_battle_extra.png)
    - [Remove Blank Leader Names](https://github.com/pret/pokered/wiki/Remove-Blank-Leader-Names)
    - [Out of Bounds don't Crash the Game](https://github.com/pret/pokered/wiki/Out-of-Bounds-don't-Crash-the-Game)
    - [Fix No Mon Scenarios Softlock](https://github.com/pret/pokered/wiki/Fix-No-Mon-Scenarios-Softlock)
    - [Collision check when Jumping a Ledge](https://github.com/pret/pokered/wiki/Collision-check-when-Jumping-a-Ledge)
- Vortyne:
    - [Multiple-level-up learnset skipping bug fix](https://github.com/Vortyne/pureRGB/commit/9c38ff4a1afb8c0773202b37c8b9068b4b9f4354)
    - [Move overworld tile anim code out of home bank](https://github.com/Vortyne/pureRGB/commit/09c037f5df39cd99fe4e13b4d5fee8ed86206e7b)
- Pgattic:
    - [Running Shoes (This required some extra work for yellow if you want to implement)](https://github.com/pret/pokered/wiki/Running-Shoes)
    - [Remove Artificial Save Delay](https://github.com/pret/pokered/wiki/Remove-Artificial-Save-Delay)
- Xillicis:
    - [Remove 25% chance for enemy stat down moves to miss](https://github.com/pret/pokered/wiki/Remove-25%25-chance-for-enemy-stat-down-moves-to-miss)
    - [Implement move priority system](https://github.com/pret/pokered/wiki/Implement-move-priority-system)
- TwitchPlaysPokemon - [Trainer pokemon nickname](https://github.com/twitchplayspokemon/tppcrystal251pub/blob/public/main.asm)
- Dannye - [Add All Unique Party Menu Sprite Icons](https://github.com/pret/pokered/wiki/Add-All-Unique-Party-Menu-Sprite-Icons)
- SoupPotato/Dannye - [Functioning EXP bar in battle](https://github.com/AhabsStudios/pokekaizen/commit/0332a4d1ca74b4993b2f4bc8d926bac971a0751d)
- Voloved - [Add Item Sorting In Bag](https://github.com/pret/pokered/wiki/Add-Item-Sorting-In-Bag)
- Veganlies2me - [Adding Gender Selection (original tutorial done by Mateo)](https://github.com/pret/pokered/wiki/Adding-Gender-Selection-(original-tutorial-done-by-Mateo))
- etdv-thevoid - [(Removed) Fourth palette for party icons](https://github.com/etdv-thevoid/Pokemon_Yellow_Legacy/tree/mon-icon-pal-fix)
- SatoMew (presumably more people worked on these but satomew is the only page author) - [Bugs and Glitches](https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches)
- rjd1922 - [Suggested corrections](https://github.com/cRz-Shadows/Pokemon_Yellow_Legacy/commit/8c927a551da31c750b81fa1baad1c5b376128331)


### Other Credits:
- People that generally helped out with advice or otherwise
    - Idain
    - Nayru62
    - JaaShooUhh
    - Fortello - [The Potential Yellow Legacy - Google Docs](https://docs.google.com/document/d/179pOjVbPf6k09ON6g0s75xE_qRNET9CIuHWa-aSwQlA/edit#heading=h.fd77qy88i9zy)


### Massive thank you to these hacks in particular:
- [Kanto Expansion Pak](https://github.com/PlagueVonKarma/kep-hack)
- [Shinred](https://github.com/jojobear13/shinpokered)
- [RedStar BlueStar](https://github.com/Rangi42/redstarbluestar)
- [PureRGB](https://github.com/Vortyne/pureRGB)


[wiki]: https://github.com/pret/pokeyellow/wiki
[tutorials]: https://github.com/pret/pokeyellow/wiki/Tutorials
[discord]: https://discord.gg/d5dubZ3
[irc]: https://web.libera.chat/?#pret
[ci]: https://github.com/pret/pokeyellow/actions
[ci-badge]: https://github.com/pret/pokecrystal/actions/workflows/main.yml/badge.svg
