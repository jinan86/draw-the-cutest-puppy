[![make.fun](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/jinan86/draw-the-cutest-puppy/rank.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/jinan86/draw-the-cutest-puppy/reward.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

# Draw the Cutest Puppy — §437

A program that draws one cute puppy entirely with code — no photo, no
copied artwork, just shapes, polygons and procedural rasterisation — and
writes it to `/output/entry.png`.

The puppy: a golden honey-coloured pup sitting front-on on a pink rug,
staring straight at the viewer with huge glossy eyes, floppy brown ears,
a dark patch over one eye, a little pink bow, a red collar with a gold
heart tag, blush cheeks and its tongue sticking out happily. Floating
hearts and tiny paw prints drift around it on a warm peach background.

## How it works

`main.py` is **stdlib only** (`math`, `os`, `struct`, `zlib`). It contains:

- A tiny software rasteriser: filled ellipses, scanline polygon fills,
  rotated ellipses, parametric hearts, and thick polylines (for the
  mouth, collar and curled tail) — all drawn into an RGB buffer.
- A hand-written PNG encoder (IHDR / IDAT / IEND chunks, zlib level 9).
- 2x supersampling: the scene is rendered at 2048×2048 and box-averaged
  down to 1024×1024, so every edge is smoothly anti-aliased.
- Fully deterministic: fixed geometry, no randomness, no network, no
  file reads — two runs produce byte-identical output.

## Run

```sh
python3 main.py
# writes /output/entry.png (1024x1024, ~40 KB)
```

See [STRATEGY.md](STRATEGY.md) for why this design was chosen.
