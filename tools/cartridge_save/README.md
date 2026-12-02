# Pokémon Yellow Legacy save modes

For the Classic Color Followers edition, use the [portable ROM and automatic installer](PORTABLE.md). Players use ordinary Save on compatible carts. The installer identifies the supported red board and the game backs up each save to flash. The rest of this guide documents the earlier dedicated build.

Use the original ROM for ordinary battery-backed SRAM or an EverDrive. The red-cart edition is an explicit Game Boy Color build for the measured 4 MiB bottom-boot S29GL032 board. Its normal in-game **SAVE** command first updates SRAM and then waits for a verified flash commit before displaying the game's save confirmation. The red-cart build requires banked Color work RAM. The standard edition keeps its original hardware compatibility.

## Rebuild

Run these commands in the directory containing this README. The builder checks the input SHA-256. The cartridge overlay requires Python 3 and RGBDS. When given the older Followers input, the builder uses this fork's Options Save build, which requires RGBDS 0.6.1 to compile the game source. For the other supported editions it patches the selected input bytes directly.

```sh
python3 build.py
python3 build.py --mode red-cart
python3 build.py ~/Downloads/Pokemon_Yellow_Legacy_Classic_Color.gbc --mode red-cart
python3 build.py ~/Downloads/Pokemon_Yellow_Legacy_Classic_Color_Followers.gbc --mode red-cart
```

The first command identifies the default input for standard SRAM use. Each red-cart command creates a sibling file ending in `_RedCart_FlashSave.gbc`. All three output images are 2,097,152 bytes. Use `--output PATH` for a different destination. The builder checks the bytes at each hook and the free space for the injected code. It refuses an unknown input, an in-place edit, or an existing output with different contents.

| Edition | Input SHA-256 | Red-cart SHA-256 |
|---|---|---|
| Yellow Legacy v1.0.10 (default) | `ef8908fe2650f671160c89cebf4e361aa79a81ddca63e23eb9cd3132adb5c893` | `afb16daef69a0efa3be45c0dd72b6c6d68a47ff1020a988412121b29f3e48112` |
| Classic Color | `7c96e29e02ab49258bc9c8a586f245e7efa6abc2e016e8241be5a364303129fb` | `30433f998abaf3b7639de0d8c99e7552a1646a73138e91c243d89905b0de2223` |
| Classic Color Followers, updated with Options Save | `332dcc1931510bc1179899be98f5841250b5ae27f506b92150b2d464303d9d68` | `f1b078baf6b604b4b047d3e880296e2a3353af5716ea9a20043591c84287e418` |

## How a save survives power loss

The board has eight 8 KiB sectors followed by 63 sectors of 64 KiB. The two reserved sectors begin at **0x3E0000** and **0x3F0000**. Both were entirely erased in each of the two archived full-chip reads. The default game's ROM ends at 0x1FFFFF. The first archive contains the previous Red game, whose flash save windows were also entirely erased. The second archive's first 2 MiB match the default Yellow Legacy input exactly.

| Full-chip archive | SHA-256 |
|---|---|
| Original Red | `0f5186808770a442cbca22e122f33533903b5af1d41cec6a15208fa09c8a7c7c` |
| Installed Yellow Legacy | `fa8c137c6f85b71128f46ccc34218a1b8ed9414d3365487ed5f9d5f98ee0777e` |

Each sector holds the four SRAM banks in order at offsets 0x0000–0x7FFF. At 0x8000 the record contains `YLS1`, a little-endian 16-bit generation, a little-endian CRC-16/CCITT-FALSE over the generation bytes and payload, and a completion byte of 0xA5. The program validates both records, erases the alternate sector, checks all 64 KiB for erased bytes, writes the full snapshot, verifies each program operation and recomputes the CRC from flash. It writes and verifies the completion byte last. The previous sector stays readable through the transaction. A cut exactly as the completion byte finishes may leave the entire new save committed.

At startup the game restores the newest valid generation, including across counter rollover, before it reads the intro setting or looks for Continue. If neither record is valid, it leaves existing SRAM in place. The first successful save creates the first protected copy. A completed deletion writes the game's cleared SRAM to both sectors, so falling back from a subsequently damaged record still yields an empty game. All three editions use the same save-sector locations. A reinstall preserves the on-cartridge journal across these editions; each edition can therefore see the previous edition's save.

The CPU issues the verified WR/AAA/AA command sequence. The flash writer, its data and stack run from internal WRAM bank 7 with interrupts masked. Before erasing, it checks the high address bit for mirroring and requires the measured chip ID `01 7E 1A 00`. A mismatch or unsuccessful verification stops on **FLASH ERROR**. A successful save returns to the game.

## Game paths

| Operation | Commit boundary |
|---|---|
| In-game SAVE and cable-club admission | After the original game's complete multi-part SRAM save and checksum update |
| Changing the PC box | After both box copies, their checksums, the new current box, and the normal game save |
| Completed link trade | After the party and Pokédex SRAM update, before the “Trade completed!” text |
| Hall of Fame | Immediately after writing the team, including a full-list shift. The original separate progress save also commits when called. Viewing records performs a read. |
| Title-screen save deletion | After the original ClearSAV fills all four banks with 0xFF. Both journal copies are replaced before returning. |
| Classic Color Followers options | Once when the player confirms SAVE. Title and restricted link sessions save preferences only. During an adventure this uses the normal progress save. |
| Earlier Classic Color intro preference | After the Options code writes its three-byte SRAM setting |
| Follower selection and ordinary party edits | Included with the game's normal save data |

## Reinstalling and recovering a save

The existing Chromatic installer takes two full-ROM reads and keeps a verified 4 MiB backup. Its matching-image path skips programming. For these 2 MiB files, the pinned FlashGBX backend uses the bottom-boot sector map and the installer's default sector-erase mode. Its erase plan covers 39 sectors ending at **0x1FFFFF**, which preserves both save sectors. A 4 MiB padded image includes those sectors. Full-chip erase also clears them. The installer's post-write comparison covers the supplied ROM length. It does not compare the journal or back up the separate live SRAM. [Pinned FlashGBX erase logic](https://github.com/fredemmott/FlashGBX/blob/69301f165da8ae86b2d3184e3e14761b71c2f364/FlashGBX/LK_Device.py#L4714-L4745) · [Cartridge profile](https://github.com/fredemmott/FlashGBX/blob/69301f165da8ae86b2d3184e3e14761b71c2f364/FlashGBX/config/fc_DMG_S29GL032_B.txt)

These commands operate **only on files**. The first checks a pre-installation baseline for two erased sectors. The second inspects an existing flash backup. The third recovers its newest valid 32 KiB save to a new file.

```sh
python3 build.py --inspect-dump original-4MiB.gbc
python3 recover.py cartridge-backup.gbc
python3 recover.py cartridge-backup.gbc --output recovered.sav
```

**Physical testing is pending explicit approval.** Before testing, preserve the 32 KiB live SRAM separately, while power is still available, and the entire 4 MiB flash. Verify independent reads and export any valid journal record. A reader transition that resets or drops cart power could lose volatile SRAM; a ROM backup alone cannot recover that data. For a retention test use SRAM bank 1, CPU address 0xBFF0 (raw save offset 0x3FF0), unused by these three inputs. Back up its original value, write a distinct test value, disconnect USB and genuinely power off. Read the raw byte before launching a game that could restore SRAM from flash, then restore the saved byte. Powered readback is insufficient. For a red-cart install, compare the two reserved sectors before and after installation, then test the in-game SAVE and a full cold boot.

## Reproducing the emulator tests

The suite runs the built ROM in SameBoy's CGB CPU with a simulated 4 MiB command-driven NOR device. It uses a disposable emulator-produced overworld save included with the tests. With a C compiler, make, RGBDS, and SameBoy's build dependencies installed, run the following from this directory.

```sh
git clone --branch v1.0.3 --depth 1 https://github.com/LIJI32/SameBoy.git /tmp/yellow-save-sameboy
sh tests/run.sh /tmp/yellow-save-sameboy ~/Downloads/*Legacy*RedCart_FlashSave.gbc
```

The tested SameBoy revision is `208ba4afabffab9edde416f2dbb8ae459e34adb8`. The suite drives the actual START menu for the ordinary save. It injects interruptions into the emulated bus and starts a fresh console with overwritten SRAM to test recovery. It calls the game's persistence routines directly for box switching, trades, Hall of Fame and deletion. The hardware timings, electrical behavior, real link exchange and retention of this individual cartridge require physical testing.
