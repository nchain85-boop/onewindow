# One Window 一扇窗

One window seat, seen through a year. Change the season, the weather and the hour, draw on the misty glass, light the candle, pour the tea, open the window and stay a while.

A concept by Tidewright. Lullwick, its products and its prices are invented, and nothing is for sale.

Live: https://nchain85-boop.github.io/onewindow/ and the shop's side at https://nchain85-boop.github.io/onewindow/shop.html

## Look at it on your own computer

    python3 -m http.server 8000

Then open http://localhost:8000. There is nothing to build.

Handy addresses:

| Add to the address | What it does |
| --- | --- |
| `?y=3.5` | Time of year, 0 to 4, starting on the first of March (0 spring, 1 summer, 2 autumn, 3 winter) |
| `&h=18.5` | Time of day, 5 to 24 |
| `&w=snow` | Weather: clear, rain, mist, snow |
| `&lang=zh` | Chinese |
| `&still` | The still pictures shown when a device has no 3D |
| `&small` | The lighter version phones get |

## What is where

- `js/data.js` the products, prices, stock, colours and the rules for light and weather. `js/words.js` every sentence, English beside Chinese.
- `js/app.js` the page. `js/stage.js` the camera and everything that moves. `js/room.js`, `outside.js`, `glass.js`, `air.js`, `post.js` the drawing. `js/sound.js` the sounds, made in the browser. `js/card.js` the postcard.
- `shop.html`, `js/shop.js` the shop's season planner. It saves in the browser and the window follows it.
- `data/`, `light/`, `view/`, `tex/` what Blender made. `img/` the still pictures.
- `blender/` how it was made.

## Changing the room

Needs Python with `bpy`, `numpy`, `scipy`, `scikit-image`, `pillow`, `openexr` and `oidn`.

    cd blender
    python3 sims.py sim curtain              # cloth: curtain, pillow, b0 to b3 (the blankets); results are kept in sim/
    python3 settle.py                        # keep blowing curtains out of the cushions
    python3 check.py winter                  # does anything pass through anything else?
    python3 textures.py ../tex               # timber, linen, wool, plaster
    python3 outside.py winter OUT 1024       # the view, in layers
    python3 bake.py winter BAKE 1024         # the light, one map for each source
    python3 pack.py OUT BAKE ..              # into the site

Each season has a light map for the sky, morning sun, afternoon sun, the lamp, the candle and the fire. The page mixes them for the hour, so any moment has light that has really bounced round the room. `outside.py` needs a second run ending in `far-z` for the distance.

After changing Chinese wording run `python3 tools/fonts.py FONTS` so the new characters are in the font. After changing the room run `python3 tools/stills.py`.

`vendor/three.js` is three.js 0.188 cut down to what is used: `esbuild tools/three.js --bundle --minify --format=esm --outfile=vendor/three.js`.

## Tests

    npm test

`tests/rules.test.mjs` checks the rules and the wording. `tests/flow.py` uses the page in Chrome at six screen sizes in both languages.
