# Breath of Fire - Arabic Font and Tooling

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
