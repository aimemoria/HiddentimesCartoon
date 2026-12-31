# Will and Ina: characters and tea scene
Updated December 31, 2026. **Work in progress, not approved as final.** Rules: [PRODUCTION_STANDARDS.md](../PRODUCTION_STANDARDS.md). Licences: [CREDITS.md](CREDITS.md).

## Open the characters
1. Download this branch and run `python3 restore_files.py` in this folder.
2. Open `data/final-characters/will_final.blend` or `ina_final.blend` in Blender 5.3. All textures and the movable heads are inside.

GitHub refuses files over 100 MB, so these files are stored in `file-parts/`. The script joins them and checks that they are identical to the originals. They were saved on December 30 and are not approved. Will's newer hair, the detailed hands and the skirt over Ina's hips are in the scripts and previews 29 and 30, not in these two files yet.

## Characters
- `previews/`: 31 shows Ina's newest hands, 29 both characters' hands, 30 Will's newest hair, 28 Ina's figure and 22 to 25 the faces. No verdict yet on 29 to 31. The others show earlier steps.
- `scripts/character-v9/`: the newest `tall.py` (height, neck, Ina's figure) and `newhair.py`. Use these instead of the older copies.
- `scripts/film-v8-wip/original-faces/`: `ohead.py` and `muscle.py`, newer than the same files in the next folder.
- `scripts/original-faces-v3/`: `build.py` (cuts the lash and lip lines), `muscle.py` (facial muscles), `ohead.py` (attaches the head, skin layer and tone), `newhair.py` (Will's hair), `tall.py` (height, neck, face width), `exprs.py` (expressions).
- `scripts/character-v8/`: `dress.py w5|i5` (w5 is Will, i5 is Ina), `clothes.py`, `weave.py`, `shoes.py`, `wardrobe.py`, `drape.py`, `cover.py` (coverage check).
- `data/original-faces/`: the original head surfaces with 51 face movements.
- `data/outfits-v7/`: `w5_dressed.blend` and `i5_dressed.blend`, the build step before the new head. They look for textures outside this repository.
- `scripts/fit/`, `data/*_fit*.npz`, `data/*_Face.png`: measurements from the earlier, rejected faces. The current scripts still read them.

## Tea scene (work in progress)
A 29.5-second scene: 708 frames in 12 shots.
- `scripts/film-v9/` and `data/film-v9/`: **the newest version, not approved yet.** Upright walk, skirt over the hips, detailed hands (`hands2.py`), and checks for wrists, cup contact, leaning and spread fingers (`wristcheck.py`, `cupcheck.py`, `lean.py`, `splay.py`).
- `scripts/film-v8-wip/` and `data/film-v8-wip/`: the step before, kept for the lip files (`lips.json`, `mouth.npz`, `voice.py`) and `original-faces/`. Version 9 no longer needs its other scripts.
- The first draft was rejected for stiff movement. Its files are in the history, commit `e61bea6`.
- Order: `TAG=h prep.py w2`, copy `w2h_actor.blend` to `w2h_actor_v1.blend`, `cuffit.py w2h`, `TAG=f prep.py i3`, `perf2.py`, `wristcheck.py`, `lean.py`, `splay.py`, `faces.py`, `skirt.py` (cloth, about 25 minutes), `film.py`, `cupcheck.py`, `qc.py`, `mix.py` (sound), `render.py` (can be resumed).

## Known gaps
- The new movement still has to be seen in a video and approved.
- Ina's fingers press up to 5 mm into the cup handle.
- Mouth corners were too dark when open, and thin lines showed around shocked eyes. Not checked again in this version.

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
Reference pictures, voices, sounds, the draft videos (they contain the voices) and the rejected face versions. The assembled scene (322 MB) and the calculated skirt movement (285 MB) are too large; `film.py` and `skirt.py` make them again.
