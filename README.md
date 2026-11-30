![Banner](screenshots/repo_banner.png)

# Breath of Fire - Arabic Font and Tooling

[![Status](https://img.shields.io/badge/Status-Complete-brightgreen.svg)]()
[![Platform](https://img.shields.io/badge/Platform-GBA-informational.svg)]()
[![Language: Arabic](https://img.shields.io/badge/Language-Arabic%20%D8%A7%D9%84%D8%B9%D8%B1%D8%A8%D9%8A%D8%A9-gold.svg)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Font pipeline and tooling for the Arabic fan translation of *Breath of Fire* (GBA).

## Layout

| Path | Contents |
| --- | --- |
| `font/` | Current font build: pixel font builder, glyph generators, PSF font assets, character sheets, validation scripts |
| `build/` | Previous build outputs and relocation map |
| `ar_pipeline/` | Extraction and pipeline scratch |

## Key scripts

- `font/bof_pixel_font.py` - core pixel font builder
- `font/build_font.py` - builds the font sheet and character table
- `font/arabic_encode.py` - Arabic text to game codepoints
- `font/arabic_art.py` - glyph artwork generation
- `font/check_*.py`, `font/test_*.py` - glyph coverage and shaping checks
- `font/WAKU_DIALOG_ENGINE.md` - dialog engine notes

## Licence

Scripts and generated glyph assets are MIT licensed (see `LICENSE`). Third-party fonts
(Noto, Arabixel) are not redistributed here.

*Breath of Fire* is a trademark of Capcom. Non-commercial fan project.
