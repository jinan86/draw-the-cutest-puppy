# Strategy — Draw the Cutest Puppy (§437)

## What the judge rewards, in order

1. A cute puppy drawn with code. 2. Instant "aww" at first glance.
3. Craft (composition, colour, detail). 4. Originality. 5. Theme fit.

So the whole design is built around **one glance**: the puppy must read as
an adorable puppy in under a second, at thumbnail size, with nothing in the
frame competing for attention.

## Maximising the "aww" at first glance

- **Face fills the frame.** The head is ~55% of the image width, centred
  slightly above middle, staring straight out. A front-facing, eye-contact
  puppy is the fastest possible cuteness signal — there is no angle to
  decode, no pose to parse.
- **Oversized glossy eyes.** The eyes are far larger than a real puppy's,
  dark brown with two white catchlights each. Big eyes + highlights are the
  single strongest "baby schema" trigger, and the highlights make the puppy
  look alive rather than drawn.
- **Floppy ears + one eye patch.** Two big drooping brown ears frame the
  face (instant puppy, not dog), and the darker patch over the left eye
  breaks the symmetry just enough to give the pup a character — a generic
  symmetrical puppy is forgettable; this one has a face you remember.
- **Tongue out + blush.** A small pink tongue peeking from a little "w"
  mouth reads as happy and playful; soft pink blush cheeks add warmth.
  Both are cheap shapes with a big charm payoff.
- **Accessories, not clutter.** A pink bow on one ear and a red collar with
  a gold heart tag: two small props that say "beloved pet" without adding
  visual noise. A tiny heart between the front paws echoes the tag.
- **No text in the image.** The brief allows text addressed to the judge,
  but text is read as explanation, not cuteness. The image speaks alone.

## Craft: composition, colour, detail

- **Warm, limited palette.** Honey-gold fur, cream muzzle/chest/paws,
  chocolate ears and nose, pink accents (rug, bow, collar, hearts, blush)
  on a soft peach gradient. Everything is warm and harmonious; the pink
  accents are the only saturated notes, so the eye goes to the face first.
- **Centred, grounded composition.** A soft spotlight glow behind the
  puppy, a pink oval rug under it, and the body sitting squarely on the
  rug give the pup weight and place. Floating hearts and small paw prints
  fill the empty corners at low contrast so the background never feels
  blank, but never competes with the face.
- **Detail where it counts.** Toe lines on the front paws, inner-ear
  shading, a forehead tuft, nose shine, a curled tail with a darker tip,
  eyebrows. Details cluster on the puppy; the background stays simple.

## Originality

Most entries will be a plain puppy head on a flat background. This one is
a *scene*: a sitting puppy on its rug, with a collar and tag, bow, tail,
hearts and paw prints — a small portrait with a story (a loved, happy pup
posing for you), not just a face pasted on a colour.

## How main.py draws it

- **Stdlib only** (`math`, `os`, `struct`, `zlib`): a hand-rolled
  rasteriser (filled ellipses, scanline polygon fills, rotated ellipses,
  parametric heart curves, thick polylines made of discs) plus a
  hand-written PNG encoder. No imaging library is available in the grader,
  so none is used.
- **2x supersampling**: the scene is rendered at 2048×2048 and
  box-averaged down to 1024×1024. Every curve — ears, eyes, tongue — gets
  smooth anti-aliased edges, which matters most for a cartoon style where
  a jagged edge reads as sloppy craft.
- **Layered back-to-front drawing**: background gradient → spotlight glow
  (60 concentric ellipses) → floating hearts/paw prints → rug and contact
  shadow → tail → body → collar and heart tag → head and tuft → ears →
  eye patch → eyes and brows → muzzle, nose, mouth, tongue → blush → bow
  → front paws. Each layer is one or two primitive calls, so the whole
  picture is ~40 shapes.
- **Deterministic**: fixed coordinates, no randomness, no time, no
  network, no file reads. Two runs are byte-identical (verified by sha256),
  and the PNG is 1024×1024 at ~40 KB — far under the 1 MiB gate.
