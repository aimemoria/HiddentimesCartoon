# Will and Ina: characters, tea scene and the first Short
Updated January 2, 2027. **Work in progress, not approved as final.** Rules: [PRODUCTION_STANDARDS.md](../PRODUCTION_STANDARDS.md). Licences: [CREDITS.md](CREDITS.md).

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
- `scripts/film-v8-wip/` and `data/film-v8-wip/`: the step before, kept for `mouth.npz` and `original-faces/`.
- The first draft was rejected for stiff movement. Its files are in the history, commit `e61bea6`.
- Order: `TAG=h prep.py w2`, copy `w2h_actor.blend` to `w2h_actor_v1.blend`, `cuffit.py w2h`, `TAG=f prep.py i3`, `perf2.py`, `wristcheck.py`, `lean.py`, `splay.py`, `faces.py`, `skirt.py` (cloth, about 25 minutes), `film.py`, `cupcheck.py`, `qc.py`, `mix.py` (sound), `render.py` (can be resumed).

## The vertical Short (finished, waiting for the owner's verdict)
The code behind a 1:56 upright film, 1080x1920. Its video, dialogue, voices and sounds are not here.
- `scripts/short/`: `cuts.py` (every camera), `order.py`, `vrender.py` (upright renderer that can be resumed, with the mouth, teeth and hair-light fixes), `join_full.py` (joining and subtitles), `mix_full.py` (sound), `jumps.py` (finds sudden jumps in light or movement), `pack.py` (saves finished shots), `all.sh` (draws everything).
- `scripts/film-s1/`: the first scene, at the cottage door. `scripts/short-s2/`: the supper. `scripts/short-r/`: the shore. `scripts/short-s3/`: the ending.
- Reusable: `gait.py` (walking with planted feet), `penhold.py`, `ringhold.py` and `thumbwrap.py` (grips), `outside.py` (the cottage from outside), `pryce.py` (a third character).
- These folders hold full copies of the shared scripts. Where copies differ, use the one in the folder of the scene you are building.

## Known gaps
- The newest movement is not approved yet.
- Short: the third character's gums and smooth skin still need work.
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

Sound and lip movement also need the voices, sounds, `voice.py` and `lips.json`, which are not included. In `mix_full.py` and `mix_short.py`, `[line]` stands for a spoken line.

## Left out on purpose
Reference pictures, voices, sounds, dialogue and subtitles, all videos (they contain the voices) and the rejected face versions. The assembled scene (322 MB) and the calculated skirt movement (285 MB) are too large; `film.py` and `skirt.py` make them again.
