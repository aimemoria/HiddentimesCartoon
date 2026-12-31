---
name: hiddentimes-sound
description: Sound design, voices, lip timing, music, mixing and audio synchronization for HiddenTimes films. Use whenever adding or checking footsteps, doors, cloth, rain, breath, dialogue, score or silence, mastering loudness, or when sound feels late, robotic, repeated or thin.
---
# Sound and synchronization

Sound is one of the owner's top concerns. It must feel recorded in that room, at that moment.

## Rules
1. Every contact sound starts from the animation's own contact frame, never from guessing by ear or by picture.
2. Direction, distance, air and echo come from the camera of that shot.
3. The same recording never plays twice in a row.
4. Voices sound human: breath, pauses, cracks. Keep approved voices for approved characters.
5. Use suspense music sparingly, and one real silence at the turn.
6. We make and master it ourselves with free tools. No paid sound without approval.

## Order of work
1. Lip timing: `pipeline/film/voice.py` (PocketSphinx) gives sounds and loudness per frame to the face.
2. Contacts come from `score.json` (feet, cup, chair) and the performance files.
3. `pipeline/film/mix.py out.wav report.json` places everything through `pipeline/sound/place.py`: `put` (one sound at a place), `pick` (next variation), `bed` (long natural rain or fire), `heart`. The report lists every sound, frame and time.
4. Layers: voices, contacts, cloth and breath, room (rain, fire, clock), score, silence.
5. Check:
```
python pipeline/sound/sync.py report.json stems.npz        # best: effects alone, 1 frame tolerance
python .claude/skills/hiddentimes-sound/scripts/check_sound.py mix.wav report.json --lufs -15.5
```
6. Listen on phone speaker, headphones and TV. A person must do this.

## Targets
Film master about -15.5 LUFS with true peak at or under -1.5 dB (the approved soundtrack: -15.5 and -1.8). Rough scenes may sit near -17. Contact within 1 frame (42 ms).

## Assets
CC0 library (steps on wood and hard shoe, knocks, creaks, cracks, breath, rain, wind, fire, clock) with its list in `pipeline/sound/SOURCES.json`. The recordings, voices and mixes stay in the private shared folder `low-water-film/production-system/sound/` and are not in this repository. `pipeline/sound/cut.py` and `build.py` cut new ones from CC0 sources.

## Status of each technique
| Technique | Status | Evidence |
|---|---|---|
| Full 13-minute film soundtrack | **Approved** | owner, Dec 27 2026 |
| Will's voice (the take where it cracks), cast and narrator | **Approved** | owner, Dec 26 and 27 |
| Contacts placed from animation frames | **Measured**: within 1 frame on effects stems in opening v5. In the tea scene 8 of 11 hits are; 3 (frames 41, 45, 60) are unclear because chair and steps overlap: listen to them | Dec 31 |
| Direction and distance from the camera | **Measured**; no separate verdict | v5, v7 |
| Recorded CC0 sounds instead of synthetic ones | **Partly proven**: better in tests, awaiting verdict on the newest scene | |
| `check_sound.py` on a full mix | **Limited**: only 1 of 15 hits stood clear enough to judge; use `sync.py` on stems | Dec 31 |
| Free local voice (Kokoro, Apache-2.0) | **Partly proven**; not chosen for the cast | Dec 26 |
| Free voice for new characters that matches the approved cast | **Untested** | |
| Synthetic knocks, robotic or looped sounds | **Rejected** | owner, Dec 28 |

## Lessons
- Known fault in the Dec 30 tea-scene mix: steps for Will at frames 12, 28, 60 and 72 come from the older movement. His feet stay planted now, so those steps must go. Take every step from `score.json`, as Ina's already are.
- Place the loud onset on the frame, not the start of the file.
- A deep, polished master cannot hide a wrong or late sound.
- Cups need three sounds: dull wood knock, short stoneware ring, tea damping it.
- Clothing and breath between lines keep silent shots alive, together with the face.
- The ESC-50 collection is non-commercial as a whole. Use only clips its licence file marks CC0, and log each one.
