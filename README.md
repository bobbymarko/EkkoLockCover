# Ekko Lock Cover

3D-printed covers for the exterior locks on EKKOs (up to 2025).

**Can't print them yourself?** [Buy a printed set of 18 TPU covers (every exterior lock), shipping included in the US](https://wefoundadventure.com/shop/ekko-accessories/ekko-lock-covers).

There are two versions. Their source files aren't compatible: v1 is a Fusion 360 design, and v2 is a build123d (Python) script that builds on v1's geometry. So each lives in its own folder.

## v2 — TPU flip-top (latest, recommended)

A flexible TPU cover with a flap in the lid, so you can flip it up to reach the keyhole without taking the cover off.

- Same fit over the lock as v1. The inside is unchanged.
- Solid 45° outer shoulders, so it prints cleanly **upside down (lid on the bed) with no supports**.
- 1.2 mm lid.
- Flap with 0.6 mm slits, a hinge groove and a pull tab.

Files in [`v2-tpu/`](v2-tpu):

| File | What it is |
| --- | --- |
| `EkkoLockCover_v2_TPU_print_upside_down.stl` | Ready to slice: already flipped lid-down |
| `EkkoLockCover_v2_TPU.stl` / `.step` | The model, lid up |
| `lockcover.py` | Source: [build123d](https://github.com/gumyr/build123d) script that builds v2 from `LockCover.step` |
| `LockCover.step` | The v1 cover exported from Fusion 360, the base the script starts from |

To rebuild or tweak it, run `pip install build123d` and then `python lockcover.py`. The optional arguments are listed at the top of the script.

### Printing (what we use)

- **Printer:** Flashforge Adventurer 5M with a **0.6 mm nozzle**. TPU clogged the 0.4.
- **Filament:** Overture TPU 95A.
- **Slicer:** OrcaSlicer, 0.18 mm layers.
- **Orientation and supports:** print upside down (lid on the bed) with no supports.
- **Time and material:** about 30 minutes and 6 g per cover.
- **Slit width:** 0.6 mm slits and gaps print clean in TPU on a 0.6 mm nozzle. At 0.5 mm and below they fuse shut.

## v1 — PLA snap-on (original)

A rigid cover that fits over the lock and snaps into place. It was printed in PLA on a Flashforge Adventurer 5M.

Files in [`v1-pla/`](v1-pla): `EkkoLockCover.f3d` (Fusion 360 source), `.stl` and `.3mf`.

## License

See [LICENSE](LICENSE).
