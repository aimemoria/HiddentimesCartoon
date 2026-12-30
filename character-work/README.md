# Will and Ina: characters and tea scene
Updated December 30, 2026. **Work in progress, not approved as final.** Rules: [PRODUCTION_STANDARDS.md](../PRODUCTION_STANDARDS.md). Licences: [CREDITS.md](CREDITS.md).

## Open the characters
1. Download this branch and run `python3 restore_files.py` in this folder.
2. Open `data/outfits-v7/will_complete.blend` or `ina_complete.blend` in Blender 5.3. All textures are inside.

GitHub refuses files over 100 MB, so these files are stored in `file-parts/`. The script joins them and checks that they are identical to the originals.

**These two Blender files are an earlier version.** They come from before Will became taller and got new hair, and before the longer necks, warmer skin and narrower faces. Those changes are in the scripts and in previews 19 to 27.

## Characters
- `previews/`: 22 to 25 show the newest look, 26 and 27 the hands. 11 to 21 show earlier steps.
- `scripts/original-faces-v3/`: `build.py` (cuts the lash and lip lines), `muscle.py` (facial muscles), `ohead.py` (attaches the head, skin layer and tone), `newhair.py` (Will's hair), `tall.py` (height, neck, face width), `exprs.py` (expressions).
- `scripts/character-v8/`: `dress.py w5|i5` (w5 is Will, i5 is Ina), `clothes.py`, `weave.py`, `shoes.py`, `wardrobe.py`, `drape.py`, `cover.py` (coverage check).
- `data/original-faces/`: the original head surfaces with 51 face movements.
- `data/outfits-v7/`: `w5_dressed.blend` and `i5_dressed.blend`, the build step before the new head. They look for textures outside this repository.
- `scripts/fit/`, `data/*_fit*.npz`, `data/*_Face.png`: measurements from the earlier, rejected faces. The current scripts still read them.

## Tea scene (work in progress)
A 29.5-second scene: 708 frames in 12 shots.
- `scripts/film-v7/` and `data/film-v7/`: the first draft. The look was liked. **The movement was rejected as stiff,** so use it for its structure, not its motion.
- `scripts/film-v8-wip/` and `data/film-v8-wip/`: the new movement, unfinished. It adds animator-made movements (`ual.py`), a real grip (`wrap.py`) and faces that stay alive (`life.py`, `facelife.py`).
- Order: `prep.py`, `perf.py`, `skirt.py` (cloth, about 23 minutes), `film.py`, checks `qc.py` and `qcs.py`, `go.sh` (drawing, can be resumed), `mix.py` (sound).

## Known gaps
- Ina's head stays fixed while she bends to serve.
- Ina's folded hands are turned the wrong way in previews 26 and 27.
- Will's elbow while drinking, and his cuffs, still need work.
- Mouth corners are too dark when open, and thin lines show around shocked eyes.

## Rebuilding from the scripts
The scripts use fixed folders on the build machine:

| Folder | Contents |
|---|---|
| `/root/of` | `scripts/original-faces-v3` |
| `/root/v7` (some scripts say `/root/v6`) | `scripts/character-v8` |
| `/root/af` | `data/`. The missing `*_src.npz` are made by `scripts/fit/wrapA.py` from the approved source models |
| `/root/d7` | the tea scene scripts and data |
| `/root/bl/set.blend` | the kitchen, not included |
| `/root/dl2/CharMorph-db/characters/reom` | the Reom base from CharMorph, not included |

`voice.py` and `mix.py` also need the voices and sounds, which are not included.

## Left out on purpose
Reference pictures, voices, sounds, the draft video (it contains the voices) and the rejected face versions.
