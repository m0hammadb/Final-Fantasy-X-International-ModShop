# Changelog

Developed by **Mohammad Bashirinia**. This project follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [2.1.0] - 2026-12-16

### Fixed
- Shop randomization now preserves original compression commands, lengths, sector allocations and allocation-table bytes.
- Added separate diagnostic item-shop, equipment-shop and combined-shop scenarios to isolate startup issues.

### Added
- GitHub repository documentation, project metadata, notices, templates, CI, and contribution guidelines.
- Portable configuration: the game ISO must be selected by the user; no machine-specific path is shipped.
- Explicit developer attribution and version in desktop and CLI interfaces.

### Known limitations
- Shop-freeze fix is tested on binary data, not conclusively confirmed in the emulator.
- New randomized shop or reward combinations can still behave unexpectedly.

## [2.0.0] - 2026-12-15

### Added
- Expanded randomization with loot, equipment, shops, pricing and customization options.
- Quality/fortune tiers, reproducible seeds and additional presets.

## [1.0.0] - 2026-12-15

### Added
- Offline monster editor, scenario library, bulk rules, formation Lua export, gauntlets, journal, analytics and ISO builder.
