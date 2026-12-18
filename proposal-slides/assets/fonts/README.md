# Fonts
The deck must use **B Nazanin** (Persian) and **Times New Roman** (English). Both are proprietary, so they cannot ship in this skill.

- To get the exact fonts: put `BNazanin.ttf` (and `BNazaninBold.ttf`) and `TimesNewRoman*.ttf` (regular/bold/italic) in this folder or pass `--fonts-dir`. `build_deck.py` embeds any file whose name contains `nazanin` / `times` (ttf/otf/woff/woff2) before falling back.
- Fallbacks shipped here (SIL OFL): Noto Naskh Arabic (Persian, closest open naskh look) and Tinos (metric-compatible with Times New Roman).
