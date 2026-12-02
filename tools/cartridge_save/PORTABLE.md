# Classic Color Followers with portable saves

Use the **2 MiB game ending in `_PortableSave.gbc`** and the normal in-game **SAVE**. The distributed ROM has SHA-256 `c55c56c10274eff390c451882d7a54c15434b311dd6022ac1cdcf8ba69a3d839`. On compatible Game Boy and Game Boy Color carts, EverDrive and emulators, it uses ordinary 32 KiB save RAM. Flashcarts that manage saves on an SD card follow their usual backup procedure.

### On the red reproduction cartridge

Use the same ROM with the updated [Chromatic installer](install-gbc.py) on macOS. The installer needs the pinned FlashGBX build described in the script. Its `--check` option validates the supplied file offline. When you intend to program the cart, run

```sh
python3 install-gbc.py ~/Downloads/Pokemon_Yellow_Legacy_Classic_Color_Followers_PortableSave.gbc
```

The installation confirmation authorizes replacing the game. The installer reads SRAM and flash twice, saves verified backups, and checks the live chip ID and bottom-boot profile. A reader restart can lose volatile SRAM before the first capture. Preserve any recoverable save before entering reader mode.

On the identified 4 MiB red board, the installer places a 16-byte marker at 0x200000 in a verified spare 64 KiB sector. This marker lives outside the distributed game. The first installation ends at 0x20FFFF. Reinstalls on a marked board end at 0x1FFFFF. The installer compares the entire chip after writing, including the two untouched journal sectors at 0x3E0000 and 0x3F0000. It stops if it finds unrelated data in a required sector.

On Game Boy Color or Chromatic, the first completed **SAVE** on this board already has a verified flash backup. At startup the game validates the newest record, keeps matching SRAM bytes and restores differences. An empty journal preserves existing SRAM. Saving uses no storage-selection menu or battery test. A plain ROM copy through a different programmer uses ordinary SRAM on a board without a marker. Missing or dead batteries on other cartridge designs cannot be detected by immediate readback.

## Saving options

On the red cartridge, the dots in **Saving...** animate while the game verifies the flash backup. The music advances between flash operations. A long sector erase temporarily silences the music until the chip can read the music data again. Wait for the save confirmation before powering off.

Press Left or Right on **INTRO** to cycle through Yellow, Red and Blue. Use the bottom row to choose **SAVE** or **CANCEL** and press **A**. Pressing **B** or **Start** also discards the edits. Choosing **SAVE** at the title menu stores preferences even before starting a game. During regular play it also saves your adventure and uses the game's usual overwrite prompt. Where the Cable Club restricts saving, it stores preferences only.

## Optional battery-retention diagnostic

Back up any existing 32 KiB SRAM to a separate file **before powering the cart off**. On the red reproduction, also preserve a verified full 4 MiB flash dump. If an older red-cart edition has saved to flash, `recover.py` can extract that progress to a new file. When switching from that edition to ordinary SRAM, import the recovered save if it contains the adventure you want. The portable game leaves older, unenrolled journals alone.

1. Load the portable game and hold **Select + B** during startup. Release both buttons when **SRAM POWER TEST** appears. Opening this screen reads the current test mark before the game can restore a journal or use SRAM for graphics.
2. Press **A** once. Note the letter **A** or **B** and the message **MARK VERIFIED**. The game writes and reads back just the last 16 unused bytes of SRAM bank 1, addresses 0xBFF0–0xBFFF (save-file offsets 0x3FF0–0x3FFF). A failed write makes the test inconclusive.
3. Disconnect USB and genuinely turn off the handheld. Power it back on with the same cartridge, holding **Select + B** again. Read **CURRENT MARK** before pressing A. A soft reset, reader reboot, or emulator save state cannot establish battery retention.
4. The same letter shows that the probe survived this power-off. Keep using normal saves. A different letter or **NONE** means that the verified probe did not survive. A single interval measures retention for that interval. Restore the pre-test SRAM backup to put the spare bytes back. No gameplay occurs while this screen is open.

A normal boot never starts this test, and losing a marker never enables flash. Game Boy Color hardware is required for the enrolled red-cart flash writer. Original Game Boy hardware uses native SRAM. The physical cart's retention and real flash writes still require a separately authorized test.

## Manual enrollment for earlier installations

This step is only for the documented MBC5 reproduction with the 4 MiB bottom-boot S29GL032 (ID **01 7E 1A 00**). Use the same two reserved sectors as the dedicated edition, at 0x3E0000 and 0x3F0000. Its A/B journal verifies all four SRAM banks and publishes the completion byte last. The portable ROM looks for a 16-byte enrollment tag at sector offset 0x8020. When enrolled it checks the address mapping and chip ID before restoring or committing a record. A completed save copies the tag to the next sector. A failed check on an enrolled Color cart displays FLASH ERROR.

`retention.py` works only with files. It takes the two marks you observed, the pre-test SRAM backup, and your confirmation of an actual USB-disconnected power-off. For example, if the screen verified **A**, then displayed **NONE** after power-off:

```sh
python3 retention.py --before pre-test.sav --written A --cold NONE --usb-off
```

To prepare an optional one-time activation snapshot, also supply a **current, verified** 4 MiB dump from that same red board after the portable game has been installed and the identification report for that board. The commands below are examples for a lost **A** mark. Use your actual observations.

```sh
python3 retention.py --before pre-test.sav --written A --cold NONE --usb-off \
  --flash-backup portable-cart-4MiB.gbc --chip-report cartridge-identification.json \
  --enroll-output MyRedCart-OneTime-4MiB.gbc
```

A retained or inconclusive result cannot produce an enrollment file. The tool checks that the backed-up game matches the portable build. It accepts erased sectors or valid records from the previous journal format and rejects unknown contents. It preserves every byte outside the two reserved sectors and places the chosen **pre-test** save into both copies. If an existing journal and the raw SRAM differ, choose `--save-source sram` or `--save-source journal` after checking both backups.

The 4 MiB snapshot contains that board's data and the save at test time. Use it **once, only on that board**, after comparing a fresh identical full-chip backup and checking the hardware ID. The existing installer's full-size write plan reaches the save sectors when installing this snapshot. For ordinary reinstalls use the **2 MiB** portable game; the pinned installer's erase range then ends at 0x1FFFFF and preserves later saves. The same 2 MiB game on an unenrolled cartridge continues to use ordinary SRAM.

## Build and test

From the game source checkout with RGBDS 0.6.1 on your PATH, run

```sh
make yellow_portable
```

This produces `pokeyellow_portable.gbc` from the Classic Color Followers source. From the directory containing this guide, `python3 build.py --mode portable` also accepts the previous SHA-checked Followers ROM in Downloads and uses the rebuilt Options Save release for that input. Supply `--output PATH` for a new filename when an older output already exists.

The SameBoy test suite uses real game code on emulated Game Boy and Game Boy Color hardware, plus an emulated NOR bus for the red board. It tests native save/reload with zero flash unlocks, the startup diagnostic, post-power-off marker retention and loss, conversion from a backed-up save, and the enrolled journal's power-cut, corruption, deletion and gameplay cases. To repeat it:

```sh
sh tests/run.sh /path/to/SameBoy-v1.0.3 ~/Downloads/Pokemon_Yellow_Legacy_Classic_Color_Followers_PortableSave.gbc
```
