# Will and Ina: current characters
Snapshot of December 30, 2026. **Work in progress, not approved as final.** Licences: [CREDITS.md](CREDITS.md).

## Open the characters
1. Download this branch and run `python3 restore_files.py` in this folder.
2. Open `data/outfits-v7/will_complete.blend` or `ina_complete.blend` in Blender 5.3. All textures are inside.

GitHub refuses files over 100 MB, so these two are stored in `file-parts/`. The script joins them and checks that they are identical to the originals.

## What is here
- `data/outfits-v7/`: the complete characters (movable original head, clothes, shoes, lights, camera), plus `w5_dressed.blend` (Will) and `i5_dressed.blend` (Ina), the build step before the new head. Those two look for textures outside this repository.
- `data/original-faces/`: `*_head2.npz` is the original head surface with 51 muscle-based face movements, inner mouth and skin masks. `*_head.npz` is the step before the muscles.
- `scripts/original-faces/`: `build.py`, `muscle.py`, `ohead.py` (attaches the head; `skin_detail` 0 shows the pure original skin), `exprs.py`, `faces.py`.
- `scripts/character-v7-outfits/`: `dress.py w5|i5`, `clothes.py`, `weave.py`, `shoes.py`, `wardrobe.py`, `drape.py`, `cover.py`.
- `scripts/fit/` and `data/*_fit*.npz`, `data/*_Face.png`: the earlier fitted faces were rejected, but the current scripts still read these measurements.
- `previews/`: newest pictures.
- `library/quaternius-ual-cc0/`: free movement library.
- The approved source models are in `../plan-a-assets/`.

## Known gaps
- Mouth corners are too dark when open, and thin lines show around shocked eyes.
- Ina's skirt and Will's coat are being remade.
- The new head is not yet connected to the body skeleton for film use.

## Rebuilding from the scripts
The scripts expect fixed folders: `scripts/original-faces` in `/root/of`, `scripts/character-v7-outfits` in `/root/v7` (some face scripts still name the older `/root/v6`), `data/` in `/root/af`, and the Reom base from CharMorph in `/root/dl2/CharMorph-db/characters/reom`, which is not included. `/root/af` also needs `*_src.npz` and `*_basecolor.png`, extracted from the source models. You do not need any of this to open the finished characters.

## Left out on purpose
Reference pictures, recorded voices and sound, the paused film scene, and the rejected face versions.
