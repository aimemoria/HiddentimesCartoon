# Will and Ina: characters and tea scene
Updated December 30, 2026. **Work in progress, not approved as final.** Rules: [PRODUCTION_STANDARDS.md](../PRODUCTION_STANDARDS.md). Licences: [CREDITS.md](CREDITS.md).

## Open the characters
1. Download this branch and run `python3 restore_files.py` in this folder.
2. Open `data/final-characters/will_final.blend` or `ina_final.blend` in Blender 5.3. All textures and the movable heads are inside.

GitHub refuses files over 100 MB, so these files are stored in `file-parts/`. The script joins them and checks that they are identical to the originals. These are the newest versions, but they are not approved yet: Will is taller with new hair and fitted cuffs, and Ina has her new figure.

## Characters
- `previews/`: 28 shows Ina's newest figure and hands, 22 to 25 the newest faces and Will. 11 to 21, 26 and 27 show earlier steps.
- `scripts/film-v8-wip/original-faces/`: the newest `tall.py` (now with Ina's figure), `ohead.py`, `newhair.py` and `muscle.py`. Use these instead of the same files in the next folder.
- `scripts/original-faces-v3/`: `build.py` (cuts the lash and lip lines), `muscle.py` (facial muscles), `ohead.py` (attaches the head, skin layer and tone), `newhair.py` (Will's hair), `tall.py` (height, neck, face width), `exprs.py` (expressions).
- `scripts/character-v8/`: `dress.py w5|i5` (w5 is Will, i5 is Ina), `clothes.py`, `weave.py`, `shoes.py`, `wardrobe.py`, `drape.py`, `cover.py` (coverage check).
- `data/original-faces/`: the original head surfaces with 51 face movements.
- `data/outfits-v7/`: `w5_dressed.blend` and `i5_dressed.blend`, the build step before the new head. They look for textures outside this repository.
- `scripts/fit/`, `data/*_fit*.npz`, `data/*_Face.png`: measurements from the earlier, rejected faces. The current scripts still read them.

## Tea scene (work in progress)
A 29.5-second scene: 708 frames in 12 shots.
- `scripts/film-v8-wip/` and `data/film-v8-wip/`: the new movement, unfinished. It adds animator-made movements (`ual.py`), a real grip (`wrap.py`), faces that stay alive (`life.py`, `facelife.py`), fitted cuffs (`cuffit.py`) and a check for unnatural wrists and locked heads (`wristcheck.py`).
- The first draft was rejected for stiff movement. Its files are in the history, commit `e61bea6`.
- Order: `prep.py`, `perf2.py`, `skirt.py` (cloth, about 23 minutes), `film.py`, checks `qc.py`, `qcs.py` and `wristcheck.py`, `go.sh` (drawing, can be resumed), `mix.py` (sound).

## Known gaps
- The new movement still has to be seen in a video and approved.
- Preview 28: skin shows between the collar and the dress at the back of Ina's neck, and her hands touch but are not clearly folded.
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
Reference pictures, voices, sounds, the draft video (it contains the voices) and the rejected face versions.
