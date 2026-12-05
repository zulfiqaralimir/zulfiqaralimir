# Typography (matches black-iron-quantum-ai.vercel.app)
- Headlines, section titles, card titles: Playfair Display 700
- Big caps, numerals, banner title, eyebrows: Bebas Neue
- Body text: Manrope 400
- Labels, tags, formulas: IBM Plex Mono (Greek and symbols fall back to Manrope/Playfair)
- All SVG text is outlined at build time by `scripts/textpath.py`, so it looks the same on every device. Fonts are SIL OFL, bundled in `scripts/fonts/`.
