---
name: hiddentimes-characters
description: Character design and consistency for HiddenTimes films (Will, Ina and any new cast). Use whenever creating, changing, dressing, posing or rendering a character, or when a face, hair, skin, body shape, clothes, shoes or fabric is mentioned, compared or corrected.
---
# Characters: design and consistency

Read `PRODUCTION_STANDARDS.md` sections 3 and 4 first. How the status words work: `UPDATING_SKILLS.md`.

## Rules that never bend
1. **The approved faces stay.** Original mesh, proportions, textures, brows, lashes and eyes. Never sculpt, remesh, smooth or beautify. Owner-approved exceptions only: both faces slightly narrower, Will's hair, a separate removable skin-detail layer, warmer skin tone.
2. Every movement shape must return to the original at rest. Prove it with a picture difference at rest, not by eye.
3. Always dressed. Run `pipeline/characters/cover.py` after dressing and **before** drawing any body; it uses numbers only.
4. After any change of height, build or figure: rerun hands, movement, skirt and overlap checks. Making Will taller once skewed his fingers.
5. One pick, researched first. Do not hand the owner a sheet of variants.

## The cast on file
| | Will | Ina |
|---|---|---|
| Body | tall, lean, long neck | curvy adult: flat stomach, defined waist, visible hips and bust, long neck |
| Skin | warm light brown, pores, fine lines, shaved-beard stubble | warm light brown, pores, light freckles |
| Clothes | navy wool frock coat with brass buttons, tweed waistcoat, watch chain, burgundy cravat, dark trousers | dark green or teal wool dress, pointed waist, lace collar, embroidered cuffs, relaxed folds, ankle hem |
| Shoes | brown leather, slightly pointed men's toe | slim 1850s women's boots |
| Hair | dark brown waves swept back, lying on the skull, tapered at ears and neck, soft hairline | original sculpted hair with strands |

Files: `data/final-characters/{will,ina}_final.blend` in the shared folder `/mnt/project-files/blender-film/asset-first/`, also on branch `claude/project-thread-dn5cjx` (split; rebuild with `character-work/restore_files.py`). Source heads: branch `asset-first-handoff`, `plan-a-assets/`.

## Originals
`approved.json` lists one numbered original for each asset and state. **Every edit starts from the original, never from an edited copy.** A new approved version gets the next number; the old one stays.
```
python .claude/skills/hiddentimes-characters/scripts/approved.py check
python .claude/skills/hiddentimes-characters/scripts/approved.py add will-dressed PATH --status approved --date 2027-01-01 --note "how the owner said yes"
```
`current` means newest but still waiting for a yes. Paths are inside the shared folder `/mnt/project-files/blender-film/`. After a body change also run the movement test (skill `hiddentimes-movement`).

## How to
- **Check a finished character**: `python scripts/inspect_character.py will_final.blend ina_final.blend` (skeleton, 30 finger bones, 51 face shapes, packed pictures).
- **Give an original head movement**: `pipeline/faces/build.py` cuts the untouched mesh along lash and lip lines and adds 51 shapes; `muscle.py` moves skin the way each muscle pulls it; `ohead.py` puts the head on a dressed body. Gaze slides the painted iris by shader (`gazeL`, `gazeR`).
- **Change height or figure**: `tall.py` maps old points to new points once, for body, clothes and joints together. Reshape the finished clothes with the body so they keep resting on it.
- **Clothes**: `clothes.py` builds from the body surface, `drape.py` hangs the skirt by physics, `weave.py` makes visible thread, `wardrobe.py` holds colours and tailoring. **Shoes**: `shoes.py`.
- **New character**: one entry in `designs.py` and one in `wardrobe.py`. A first draft takes about 2 minutes; a good one takes owner feedback.
- **Hair**: `faces/newhair.py` (strands in locks over a pressed-down scalp).
- **Show** front, side and back in neutral light, plus one in film light, next to the approved picture.

## Status of each technique
| Technique | Status | Evidence |
|---|---|---|
| One numbered original per asset (`approved.py`) | **Approved** as a rule (owner, Dec 31 2026); tool **Measured**: 7 files match | Dec 31 |
| Grab3D original faces and proportions | **Approved** | owner, Dec 29 2026 |
| Whole-body looks, previews 17 to 25 | **Approved** ("excellent job", liked) apart from hands and hair | owner, Dec 30 |
| Relaxed dress with visible weave | **Approved** (liked) | owner, Dec 30 |
| 51 shapes on the original mesh | **Measured**: rest equals the original picture | pixel comparison, Dec 29 |
| Muscle-based whole-face expressions, skin-detail layer | **Measured**, no separate verdict | previews 14 to 16 |
| Ina's new figure (`tall.figure()`) | **Partly proven**: hips do not read in the moving dress | owner's question about the rough video, Dec 31 |
| Will's strand hair | **Partly proven**: too much volume at sides and back; must lie on the skull, no wig or helmet | owner, Dec 30 |
| Two characters of the cast re-used in a second scene | **Untested** | |
| Refitting another face mesh onto the approved surface | **Rejected**: jaw, cheeks, eyes and skin drifted | owner, Dec 29 |
| Shawl low on the arms | **Rejected**: wrap it normally or leave it out | owner, Dec 29 |
| Plastic-smooth skin, box-shaped clothes | **Rejected** | owner, Dec 29 and 30 |

## Lessons
- A drifting likeness came from remeshing and replaced eyes and hair, not from lens, light or rig. Look there first.
- Sculpted hair beside a fire burns out to blond: give it its own softer firelight (`softfire` in `pipeline/film/film.py`).
- Pale skin fuzz looks like white specks on dark brows. It is off.
- Bind sleeves with the weights the cloth had before draping; nearest-body weights glue sleeves to the chest.
- `cuffit.py` closes coat and shirt cuffs round the wrist.
- A figure change that shows in a still can vanish in a moving dress. Check it in the moving shot, from the film camera.
- No free 1851 clothing was found; the clothes are our own patterns.
- Credit in every film: Reom body by ComplexAce, morphs and textures by Hope (CC BY).
