# commonplate brand kit

<img src="logo/stacked.svg" alt="commonplate" width="320">

## The idea

One plate, shared in three equal parts: **kitchens**, **riders**, **workers**. Each holds a third.
Nobody sits in the middle. Keep the three parts equal; that is the whole point of the mark.

## Name

- Write **commonplate**: one word, all lowercase, including at the start of a sentence.
- The wordmark is drawn in capitals. That is the logo, not how the name is typed.
- Tagline: **Cook it. Ride it. Own it.**
- One-liner: *Open-source direct ordering for small kitchens. No commission, no middleman.*

## Logo files

| Use | File |
|---|---|
| Default, on paper or white | `logo/lockup.svg` |
| On dark | `logo/lockup-on-dark.svg` |
| Tall spaces | `logo/stacked.svg`, `logo/stacked-on-dark.svg` |
| Mark alone | `logo/mark.svg`, `logo/mark-on-dark.svg` |
| One colour (print, stamps) | `logo/mark-mono-ink.svg`, `logo/mark-mono-paper.svg` |
| 32px and under | `logo/favicon.svg` (no rim) |
| Profile pictures | `png/avatar-1024.png`, `png/avatar-dark-1024.png` |

Every SVG has a PNG with the same name in `png/`.

Leave clear space around the logo of at least a quarter of the mark's width. Smallest sizes:
lockup 120px wide, mark 24px. Do not recolour, reorder, stretch, outline or add shadows to it.

## Colour

| Name | Hex | Role |
|---|---|---|
| Paper | `#EFE6D2` | Background |
| Ink | `#17120D` | Text, plate rim |
| Chilli | `#C8321E` | Kitchens, primary action |
| Road blue | `#1F3FA8` | Riders, links on hover |
| Haldi | `#F0B21B` | Workers, highlights |

Contrast on Paper: Ink 15.0:1, Road blue 7.2:1, Chilli 4.3:1, Haldi 1.5:1.
Use Chilli for text only at 18.7px bold or larger. Never set Haldi text on Paper; set Ink on Haldi.

## Type

All three are free under the SIL Open Font Licence, from Google Fonts.

| Font | Use | Settings |
|---|---|---|
| Anybody | Headlines | Weight 900, width 62, uppercase, line height 0.85 |
| Archivo | Body and UI | 400 to 800 |
| Caveat | Handwritten asides, sparingly | 700 |

## Voice

Plain, short and concrete. Say what the kitchen keeps and what the rider is paid. Use numbers,
and label sample numbers as sample. Never present a planned feature as working.

## Social images

| Place | File |
|---|---|
| Link previews | `social/og-1200x630.png` |
| GitHub social preview | `social/github-social-1280x640.png` |
| X header | `social/x-header-1500x500.png` |
| LinkedIn banner | `social/linkedin-1584x396.png` |
| Square post | `social/square-1080x1080.png` |
| Product Hunt gallery | `social/producthunt-1270x760.png` |

## Rebuilding

```
python brand/build.py     # logos and app icons (needs Pillow)
python brand/social.py    # social images (needs Firefox and a network)
```

`build.py` also writes `logo.png` and the icons in `app/static/`, the default logo a new kitchen
sees until it adds its own.
