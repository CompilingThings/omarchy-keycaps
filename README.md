# Omarchy keycaps

A Super key with the Omarchy icon and a space bar with the Omarchy wordmark, for 3D printing in two colours.

![The Super key and the space bar, drawn from the print files](docs/keycaps.jpg)

| | Super key | Space bar |
|---|---|---|
| Size | 1.25u | 6.25u, stabilizers 50 mm each side of the middle |
| Profile | Cherry, bottom row, dished top | Cherry, bottom row, flat top |
| Fits | MX-style switches (+ stem) | MX-style switches, Cherry-style stabilizers |
| Printed | standing, open side down | top down, on the plate |

Check your own keyboard first: some use other sizes for these two keys.

## Print

**Bambu Studio:** open `bambu/super-key.3mf` or `bambu/space-bar.3mf`. They are set up for an X2D with a 0.4 nozzle; for another
printer, choose it in Bambu Studio and slice again.

**Any other slicer:** load `-body.stl` and `-legend.stl` from `stl/` together, as one object with two parts, and give each its colour.
They already lie the right way round.

- PETG, 0.12 mm layers (first layer 0.2), 5 walls, no supports. Ours: translucent grey with a black legend, on textured PEI.
- The Super key has thin ribs inside, at the plate, which hold the stem up while it prints. Snip them off afterwards.
- The Super key's icon follows the curve of the top, so it changes colour on many layers and wastes more filament than the key weighs.
  The space bar changes colour in the first few layers only.

## If the fit is too tight or too loose

Printers differ. Print `stl/fit-test.stl` (one colour, with a 5 mm brim): seven small stems, 1 the tightest, 7 the loosest. Try them on
a switch, then make your keys with the number that grips best:

| Stem | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| Fit | -0.20 | -0.15 | -0.10 | -0.05 | **0.00** | 0.05 | 0.10 |

```
pip install cadquery
python src/keycaps.py 0.05
```

This writes new files to `stl/`. Number 5 is what the files here use.

## Licence

GPL-3.0, by CompilingThings. The key sizes come from [KeyV2](https://github.com/rsheldiii/KeyV2) by rsheldiii (GPL-3.0). The icon and the
wordmark are from [Omarchy](https://github.com/omacom/omarchy) (MIT). This is a fan project, not an official Omarchy product.
