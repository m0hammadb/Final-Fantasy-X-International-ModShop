# Contributing

FFX International Mod Studio is developed by **Mohammad Bashirinia**.

Thank you for proposing bug fixes, compatibility improvements, tests, and new
scenario rules. Before opening a pull request:

1. Open an issue describing the behavior and exact game version (`SLPS-25088`).
2. Branch from the current main branch and make a focused change.
3. Run `python -m unittest -v` on Python 3.10 or later.
4. Include tests for binary parsing, deterministic randomization and ISO safety when relevant.
5. Never include disc images, raw game binaries, save files, or private filesystem paths.
6. Describe what has been tested on extracted data versus what has actually been tested in PCSX2.

Binary format changes should preserve allocation boundaries, original compression
semantics and clear failure messages. Treat equipment and shop changes as
experimental until verified during gameplay.

By contributing original code, you agree to license it under the project's MIT
license. Do not submit copyrighted third-party code or game assets without the
right to redistribute them.
