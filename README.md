# FFX International Mod Studio

**Developed by Mohammad Bashirinia**  
**Release:** `v2.1.0` · **Platform:** Windows desktop (Python 3.10+) · **Status:** Experimental

An offline scenario editor, seeded randomizer, monster database editor and ISO
patcher for the **original PlayStation 2 release of Final Fantasy X International
(Japan)**. Create a different pilgrimage through Spira with configurable enemy
stats, rewards, equipment drops, shops, encounter formations, and challenge runs.

> **Compatibility:** Designed for **Final Fantasy X International (Japan), disc
> serial `SLPS-25088`, executable `SLPS_250.88`**. The builder checks the **exact
> original disc layout**, including a SHA-256 digest of its allocation-table
> region. Another region, revision, patched ISO or HD Remaster is **not supported**.
> Not affiliated with or endorsed by Square Enix or PCSX2.

## Quick start

1. Install [Python 3.10 or newer](https://www.python.org/downloads/windows/) for Windows, including **Tkinter**.
2. Clone or download this repository and keep all files together.
3. Double-click **`Launch_Studio.bat`** or use `python studio.py`.
4. Select **your own** compatible *original, unmodified* `.iso` in the top bar and click **Validate**.
5. Select a scenario or configure **Loot & Shops**; choose **Preview** before staging.
6. Review changes, then use **Build ISO** to create a **new output file** (roughly 4.53 GB). Never select the original as the output.
7. Test using a fresh PCSX2 boot and a regular memory-card save. An emulator save state may preserve old battle data.

You can browse all 361 enemy records and create a scenario JSON without an ISO.
Actual previews of game binaries and ISO builds require a validated source ISO.

### Windows EXE (optional)

Run `Build_Windows_EXE.bat` to build an executable folder locally with PyInstaller.
This may install PyInstaller and is **not** a signed or officially tested binary.
Keep the generated folder intact: `dist/FFX_Mod_Studio/FFX_Mod_Studio.exe`.

## What is included?

| Workspace | Capabilities |
|---|---|
| Monster editor | Search/edit 361 monsters, compare original and staged values (12 numeric fields) |
| Scenario library | 60 configurable presets, including difficulty, overkill, endgame and randomization |
| Bulk lab | Rules for multiplication, addition, absolute values and seeded random ranges |
| Loot & Shops | Equipment drops, battle items, steals, bribes, item/equipment shops, prices, customization amounts |
| Change review | Before-and-after differences, undo/redo and scenario exports |
| Encounter forge | Custom 1–4-enemy formations and Cheat Engine Lua export |
| Gauntlet | Seeded battle ladders, boss intervals and up to 200 rounds |
| Run & perks | Persistent manual challenge journal, tokens and 20 perk cards |
| Analytics | Compare attributes and reward distribution across groups |
| ISO workshop | Validate source, preview changes and build a separate modified disc |

### Randomized loot and economy

The **Loot & Shops** tab offers independent quality settings for each module.
The quality names run from **Very Poor**, **Poor**, **Average**, **Good**,
**Excellent**, **Very Excellent**, to **Mixed • all tiers**. Enemy stat presets
have a further *unchanged/base recipe* mode. The Mixed choice selects randomized
quality tiers; it does not reroll on every encounter.

- **Equipment drops:** Adjust drop chance, observed slot-roll parameter and
  candidate ability pools without inventing arbitrary equipment structures.
- **Item rewards:** Reassign common and rare battle items and quantities, with
  corresponding overkill rewards where supported.
- **Steal & bribe:** Modify supported reward IDs, amounts and chances.
- **Item shops:** Swap existing occupied merchandise slots among observed stock IDs.
- **Equipment shops:** Swap catalog entries while retaining character and type.
- **Prices & customization:** Modify observed prices and material quantities;
  some changes are intentionally skipped when compressed bytes are shared.

**These are static, seeded ISO edits—not per-battle live memory hooks.** Seeds
make the binary changes reproducible. The quality names are *relative heuristics*
based on item prices, values and multipliers, not a guarantee of balance or
specific loot. Set **expanded stock** only if you accept additional uncertainty.

### Example gameplay ideas

- **Ascension:** Tougher normal encounters with faster AP/gil progression.
- **Overkill Trials + Chaos Economy:** More demanding overkills with unpredictable payouts.
- **Wild Genetics:** Different seeded monster strength/defense/HP attributes.
- **Merchant Roulette:** Randomize available stock and costs.
- **Survival Economy:** Restrict progression through poorer loot and inflated costs.
- **Dark Aeon EX:** Increased late-game monster statistics.
- **Boss gauntlet:** Export a staged sequence of custom Cheat Engine formations.

`Examples/` contains ready-made configuration files, including three shop
startup diagnostics. Start with **`Diagnostic_Item_Shops_Only.json`**, then
**`Diagnostic_Equipment_Shops_Only.json`**, then **`Diagnostic_Both_Shops.json`**
if verifying shop functionality for the first time.

## Supported game and emulator

| Item | Supported / verified |
|---|---|
| Game | **Final Fantasy X International** (Japan, PS2) |
| Disc serial | **`SLPS-25088`** |
| Game executable | **`SLPS_250.88`** |
| Disc image | Exact **unmodified** original 4,527,521,792-byte ISO with known allocation-table hash |
| Emulator | Original monster HP patch tested with **PCSX2 1.6.0**; other PCSX2 versions are not certified |
| HD Remaster / other regions | **Not supported** |
| Input | User-supplied original disc image, never bundled |

Version checking is intentionally strict. The application rejects unknown
allocation-table layouts instead of guessing offsets. The source ISO is opened
read-only, and modified builds use a separate output image.

## Shop startup hotfix in v2.1.0

The previous randomizer enlarged compressed shop tables and altered file allocation
metadata. That could lead to a freeze during game startup. The v2.1 fixed-stream
patcher instead modifies only permitted bytes while preserving compression
commands, existing file sizes, source sector locations and file allocation table
entries. **The root cause has not been conclusively proven in PCSX2; this is a
binary-validated mitigation, not a guarantee against freezes.**

Always rebuild from your **original ISO**, not a modified image produced by an
older release. If the game freezes, try the three separate diagnostics and
report the point of failure without uploading proprietary game data.

## Command-line interface

```powershell
python cli.py --version
python cli.py presets
python cli.py make "Ascension" ascension.json
python cli.py make "Chaos Plus" chaos.json --quality "Very Excellent"
python cli.py randomize merchants.json --modules shops gearshops prices --quality Excellent --seed 123
python cli.py validate --iso "D:\\Games\\FFX-International.iso"
python cli.py preview merchants.json --iso "D:\\Games\\FFX-International.iso"
python cli.py build merchants.json "D:\\Games\\FFX-Merchants.iso" --iso "D:\\Games\\FFX-International.iso"
python cli.py export ascension.json monsters_modified.csv
```

Run `python cli.py --help` for the latest options. ISO-dependent operations
require `--iso`; no private machine path is hard-coded into the repository.

## Testing

```bash
python -m unittest -v
python -m compileall -q .
```

Tests which use original extracted binary records will **skip** if the optional
archive is not available. To run them locally, set `FFX_TEST_ARCHIVE` to your own
extract archive. Such an archive is not included in this repository and must not
be added to Git.

The main implementation was verified using the baseline monster catalog and
available extracted binary data. A 140→1,400 Dinonix HP change was confirmed
in-game. The other binary edits, shop modifications, arbitrary formation
combinations and Windows bundled EXE **are not all gameplay-validated**. Do not
assume that every seed or combination is safe with scripted battles.

## Project layout

```text
.
├── studio.py                 # Desktop UI
├── cli.py                    # Command-line entry point
├── engine.py                 # Scenario state, ISO copy building
├── iso_format.py             # ISO layout and monster record reader/writer
├── randomizer.py             # Loot, equipment, shop and economy patches
├── scenarios.py              # Preset library
├── monsters.csv              # Monster catalog (see NOTICE.md)
├── Examples/                 # Scenario configurations and diagnostics
├── test_*.py                 # Automated tests
├── Launch_Studio.bat          # Windows launcher
├── Build_Windows_EXE.bat      # Optional PyInstaller helper
├── .github/                  # CI, issues and pull request templates
└── LICENSE                   # Original code: MIT
```

## Safety and limitations

- Make backups of your original game image and save data. Some modifications may
  cause softlocks, unexpected drops or game instability.
- Do not use save states captured inside an old battle while testing another ISO.
- **Encounter Forge** produces manual Cheat Engine Lua scripts. Its default
  `0x212323F4` formation address was previously observed in PCSX2 1.6.0 and
  may change with version or game state; validate before patching.
- The **Run & perks** tab is a *manual run tracker*. It does not grant automatic
  in-game abilities, implement adaptive AI or change battle rewards at runtime.
- Region lists and class labels are curated estimates, not complete encounter
  tables. Some enemy records may be scripted and unsafe for extreme multipliers.
- No live CTB hooks, AI editor, Sphere Grid editor or dynamic per-battle loot
  system is included.

## Contributing and support

Developed and maintained by **Mohammad Bashirinia**. Bug reports, scenario
proposals and contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md),
[SUPPORT.md](SUPPORT.md), [SECURITY.md](SECURITY.md), and [CHANGELOG.md](CHANGELOG.md).

## License and trademarks

**Copyright © 2026 Mohammad Bashirinia.** Original project code is provided
under the [MIT License](LICENSE). `monsters.csv` contains game-derived metadata;
review [NOTICE.md](NOTICE.md) before publishing or redistributing it.

Final Fantasy X and all related names and game materials are the property of
their respective owners. FFX International Mod Studio is an independent,
unofficial fan-made tool, not affiliated with or endorsed by Square Enix,
Sony, PCSX2 or Cheat Engine. **No game ISO or executable is included.**
