# Arabic Breath of Fire (BOF) Project

This project implements Arabic support for the GBA game *Breath of Fire* (En,Fr,De). It includes:

## What it does
- Generates Arabic glyph bitmap data (LARGE/BOLD/SMALL) and inserts them into a GBA ROM.
- Embeds Arabic story text (dialogue, prompts, UI strings) into the ROM.
- Provides tools for text translation and glyph rendering (see `ar_glyphs_v6.py`, `build_font_rom_v6.py`).

## Key files

### Core build scripts
- `ar_glyphs_v6.py`: Arabic font glyph generator (NotoKufiArabic-Regular.ttf). Builds glyph lookup tables and tile data for ROM VRAM.
- `build_font_rom_v6.py`: inserts Arabic glyphs into a GBA ROM (source `Breath of Fire (Europe) (En,Fr,De).gba`) and overlays story text at fixed VRAM addresses (0x188F4C, 0x211A36, etc.).
- `build_marker_rom.py`: (auxiliary – generates marker tiles for UI/key‑input visualization).

### Story and text assets
- `arabic_story.inc`: ARM assembly `*.inc` file containing Arabic strings for the game (dialogue, menus, prompts). This file is read by `build_font_rom_v6.py` to write text into the ROM.
- `constitution.json`: project configuration (name, version, max Arabic run lengths, LLM settings, rules text). This is used by the translation pipelines (`bof_translate.py`) to enforce style/encoding constraints.

### Translation / processing helpers
- `bof_lib.py`: low‑level Arabic text handling utilities (Reshaper wrappers, latin digit conversion, marker detection, etc.).
- `bof_translate.py`: high‑level text processing (checks, batch generation, LLM‑assisted translation). Supports `--en text/english --ar text/arabic` pipelines.

### Font and proof assets
- `NotoKufiArabic-Regular.ttf`: Arabic font used for glyph extraction.
- `arabic-console-16x32.psfu` / `arabic-console-8x16.psfu`: console font for text display.
- `proof/v6_from_rom_golden.png` / `proof/v6_glyph_sheet_from_rom.png`: verification images showing rendered Arabic on the GBA.

### Runtime tools
- `mgba_run2`: headless mgba emulator used to run the Arabic‑patched ROM for testing.
- `keyseq_v6b.sh`: key‑input sequence script that drives the emulator for automated testing.

## How to use

1. Ensure you have the base Breath of Fire (En,Fr,De) ROM (`Breath of Fire (Europe) (En,Fr,De).gba`) placed where `build_font_rom_v6.py` expects it (currently `C:\Users\reva4\Desktop\bof\Breath of Fire (Europe) (En,Fr,De).gba`).
2. Install Python dependencies:
   ```bash
   pip install arabic-reshaper pillow fonttools
   ```
3. Run the Arabic font build pipeline (creates `BOF_ARABIC_V6_TEST.gba`):
   ```bash
   cd new
   python build_font_rom_v6.py
   ```
   This produces:
   - `BOF_ARABIC_V6_TEST.gba` (Arabic‑enabled ROM)
   - `proof/` folder with proof images

4. Test the Arabic ROM with mgba (headless):
   ```bash
   ./mgba_run2 BOF_ARABIC_V6_TEST.gba 130000
   ```
   (adjust frames as needed – the script injects a key‑press sequence to skip the intro).

## Current status

- Arabic glyphs: 81 characters (large/bold + small sizes) – all rendered, 0 missing.
- Story text inserted into ROM at the correct VRAM offsets.
- The Arabic console (`arabic-console-*.psfu`) is ready for display.

**Remaining limitation**: Punctuation, bracket, and symbol characters (`≥0x7E`) are not correctly displayed in the GBA's story flow. This is a low‑level engine bug in the original disassembly (`asm/waku.s`) that would require patching the Thumb routine that processes these codes and rebuilding the whole project with devkitARM. This step is outside the scope of the current Python‑based fix.

## Project structure

```
Arabic_BOF_Project/
├── ar_glyphs_v6.py               # Arabic glyph generation
├── build_font_rom_v6.py          # ROM patching script
├── arabic_story.inc             # Arabic story strings
├── constitution.json            # Configuration
├── bof_lib.py, bof_translate.py  # Translation helpers
├── proof/                       # Proof images
├── mgba_run2                    # Headless emulator
├── NotoKufiArabic-Regular.ttf    # Source font
├── arabic-console-*.psfu         # Console bitmap fonts
├── README-COMPLETION.md          # Project overview
├── WAKU_DIALOG_ENGINE.md        # Engine documentation
└── ... (auxiliary assets)
```

## Notes

- All paths are Windows‑specific (`C:\...`). Adjust them on other OSes.
- The project is self‑contained; no external GBA SDK is required for the Python pipeline, only devkitARM for rebuilding the full ROM.
- The Arabic glyphs are stored in VRAM slots `0x2F76A0` (LARGE), `0x3016A0` (BOLD), `0x2F5AA0` (SMALL).

## License

This is a research/engineering effort to extend *Breath of Fire* with Arabic support. Use as you see fit.
