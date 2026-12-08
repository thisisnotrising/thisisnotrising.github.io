# Nebula 9 at blue hour (Dec 8, 2026)

How the hall's two pictures (`assets/img/nebula9/room-wide.webp` for laptops and sideways phones, `room-tall.webp` for upright phones) and the link preview (`share.jpg`) were made.

## What Kathi asked for

The set designer's blue-hour renders, with the details the designer couldn't get right fixed, a coherence check, and the NEBULA THEATER signs turned into blue neon that matches the hall's "Get Ready (To soar) With Me" sign.

## What the coherence check found, and what was done

| Found | Done |
|---|---|
| The blue **tall** render lines up to the pixel with the photographic champagne tall. | Used as it is (apart from the signs). |
| The blue **wide** render is a different, more illustrated render: pinker walls, a tiled floor, butterflies on the curtains, and everything shifted, so none of the wide map's clickable spots would line up. It is also much cooler than the tall (warmth -1.5 against 4.7). | The wide is made from the photographic champagne wide instead, given the tall's exact blue-hour light (see the recipe below). Phones and laptops now show one room in one light (warmth 3.2 and 3.3, brightness 60.5 and 60.2), and every spot stays put. |
| The theater signs: the tall still had the old bulb marquees; the wide had blue neon in a blocky font. | Both pictures: the old sign painted out, and a neon in the Get Ready sign's own styles laid on the wall in its place. |
| The navigation glass was a warm brown smoke, chosen for the champagne room. Kathi's rule (Dec 7) is glass tinted like the Get Ready sign, whose acrylic is night-blue. | `index.html`: the glass is now the Get Ready sign's night-blue smoke. |
| The falling snow was a warm white. | `index.html`: moonlit cool white. |
| Warmth ceiling (5-10). | About 3 on both pictures, under the ceiling. |

## The recipe, in plain words (`make_bluehour.py`)

1. **The colour table.** For every colour in the champagne tall, it looks up what colour the same pixels became in the designer's blue tall, and writes that down (33 x 33 x 33 boxes of colour). The night sky gets its own small table, because there black became deep blue, while the camera and the lettering stayed black.
2. **The light map.** A table only knows colours, not *where* the light falls (the soft pink-lavender glow up on the walls). So it takes the blue tall, subtracts what the table alone makes of the champagne tall, and blurs the difference until only the broad glow is left. That glow is carried over to the wide picture through 26 matching points picked by hand (the moon, the booth's corners, the camera, the mirrors, the rug and so on).
3. **The wide** = the champagne wide, put through the table, plus the light map.
4. **The theater signs.** Each old marquee is marked by its four corners (`QUADS`). The wall around it is flattened so its mouldings run straight across. The wall is then carried across the hole row by row from both sides, and the patch is bent back onto the picture. Then Chrome draws the new sign (`neon_sign.html`, with the same styles as the Get Ready sign: the Sacramento script, a white-hot tube, an ice-blue glow and smoky night-blue acrylic with an arched top). The sign is bent onto the wall through the old sign's corners, a little bigger than the old board so its arch covers it. Everything is drawn at 3x and shrunk, so the thin script stays smooth.
5. **The files.** WebP at quality 86 (about 400 KB each), and the 1200 x 630 link preview cut from the wide.

To change the signs' lettering, glow or glass, edit `neon_sign.html` and run the recipe again. To move a sign, change its four corners in `QUADS`.

## Finishing touches (`make_finish.py`, same day)

Kathi: a fuller ceiling, a rack that matches the gowns and suit, the camera aimed at the photobooth, an opening where the spiral stairs reach the balcony, and everything else preserved exactly. Each fix writes only its own pixels; a check confirmed nothing outside those four places changed.

- **Ceiling.** New blossom clusters grow *behind* everything, copied from clean, sharp parts of the canopy, and show only where sky or dark gaps showed. The drapes, strings of lights and signs stay in front, untouched, and a ring of clear sky stays around the moon. Canopy sky went from 12% to 3%, plus about 130 tiny warm fairy bulbs woven through.
- **Rack.** Every piece is now one of the looks. The coats became the Wise Ice King's ivory brocade with white fur. The sage gown got the Boho Wanderer's gold cords, tassels and wildflowers, and the tall rack's lavender gown became her sage. Blush, ice blue and cream with gold stars were already right.
- **Camera.** The lens had been drawn on the camera's side. Now it faces the booth from the far side: the box recedes, and only the brass rim peeks out. The flash in `index.html` moved with it.
- **Stairs** (wide picture; the tall already had one). The balcony railing above the top step is gone, and a new gold post ends the railing.

## The moonlit link preview (`make_share_moonlit.py`, same day)

Kathi wanted the bar under the link preview (the strip with the title, in Messages) to match the blue-hour hall. Since iOS 18 and macOS 15, Messages picks that bar's colour from the picture itself; no setting on the page controls it. The hall's golds are its most colourful parts, so the bar came out taupe-brown. Of three trials she chose **Moonlit**: the same picture with every red, orange and gold pixel losing 45% of its colour strength (brightness and hue kept), so the golds read as silvery champagne and the moonlit blues lead. It is saved as `share-moonlit.jpg`, and the page's `og:image` points to it. The hall pictures themselves are not changed.

## Running it

```
python3 make_bluehour.py champagne-wide.png champagne-tall.png bluehour-tall.png out/
python3 make_finish.py out/
python3 make_share_moonlit.py out/
```

The inputs are Kathi's renders of Dec 8 (the champagne pair went live that morning, in commit a599f47). The recipe needs Python with opencv-contrib-python, numpy, scipy, pillow and playwright, plus Google Chrome (set `CHROME=` if Chrome lives somewhere else). Rebuilt from scratch, it matches the published pictures pixel for pixel.

The font is Sacramento (SIL Open Font License, see `fonts/`).
