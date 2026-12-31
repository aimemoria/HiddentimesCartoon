---
name: hiddentimes-quality-control
description: Quality control and automatic error detection for HiddenTimes films. Use before showing any picture, clip, performance or film to the owner, after changing a character, movement, set or sound, and whenever checking for overlap, sliding, frozen faces, vanishing objects, flicker or sync faults.
---
# Quality control

**Order: numbers, then rough pictures, then rough video, then the owner, then the long render.** Fix a fault in the shared code, not in one shot.

## Automatic checks
Install once: `pip install numpy scipy opencv-python-headless pyloudnorm soundfile` (ffmpeg is needed for video; bpy for the film checks). Every check prints PASS, LOOK (a person must look) or FAULT, and returns exit code 1 on FAULT.

| When | Command (scripts in this skill unless a path is given) | Finds |
|---|---|---|
| After the performance | `check_body.py RIG PERF --score score.json --who will --scale K` | flipped wrists, snaps, frozen body, sideways lean, locked or tilted head, elbows held out, sliding feet |
| | `check_fingers.py` (skill hiddentimes-hands) | claws, spread, thumbs underneath |
| | `check_face.py FACE.npz` | frozen face, missing or clockwork blinks, jumps |
| | `check_dialogue.py score.json lips.json --face will=w2_face.npz --face ina=i3_face.npz --who w=will,i=ina` | wrong mouth talking, shut mouth, frozen listener |
| | `grip.py check` (skill hiddentimes-hands) | a hand that slips, fingers inside the object |
| | `check_objects.py props.npz --allow mug=0-172,376-472` | objects that move, jump or vanish |
| After assembly | `pipeline/film/qc.py start step`, then `qcs.py` | people and clothes passing through solid objects, boots, cup in hand |
| Shot plan | `shot_plan.py`, `scene_map.py`, `check_cuts.py` (skill hiddentimes-cinematography) | empty fields, lines too long, cameras in furniture, gaps, jump cuts, crossed line |
| Body, hand or outfit changed | `pipeline/film/movement_test.py` (skill hiddentimes-movement) | the same 10 seconds for everybody |
| Before using or after moving originals | `approved.py check` (skill hiddentimes-characters) | an original that changed or vanished |
| After dressing | `pipeline/characters/cover.py` | uncovered skin, by numbers |
| Character file | `inspect_character.py` (skill hiddentimes-characters) | missing fingers, shapes, pictures |
| Sound | `check_sound.py` (skill hiddentimes-sound), `pipeline/sound/sync.py` | late hits, loudness, clipping |
| Finished clip | `check_video.py clip.mp4 --size 1920x1080 --lufs -15.5 --cuts ...` | black, frozen, flashes, unplanned jumps, size, sound length |
| AI-made shots only | `pipeline/shot-checker/qc.py shot.json` (needs mediapipe and its models) | objects gone or moved, light jumps, smiles in grave scenes, lips |

`--scale` is the actor size the film uses: Will 0.93197, Ina 0.88496 (`SC` in `pipeline/film/base.py`).

## What was tested, Dec 31 2026
| Check | Rejected draft (v7) | Newest scene (v8) | Fault made on purpose |
|---|---|---|---|
| Body | FAULT: wrists bent 103 degrees, chest 39 degrees sideways, snapping heads | Will LOOK; Ina **FAULT**: head snaps at frames 27 to 34, elbow out | frozen second and 40 cm teleport found |
| Fingers | passes, the wrists were the problem | PASS | flipped hands found |
| Face | older data had 94 and 144 still frames | PASS, 6 and 30 | |
| Talking and listening | | PASS; line w7 has no lip timing, so it is not checked | speakers swapped: found |
| Objects | PASS | PASS | moved and missing cup found |
| Video | an unplanned change at frame 469, three frames before a cut: look at it | rough part 1 PASS | black, frozen and flash found |
| Overlap | | Will's coat tails and trousers up to 21 mm into the table edge, jacket 19 mm into the chair post | |

## What needs a person
Whether movement feels human, hands look beautiful, a likeness holds, a sound feels right, a joke or fear lands. **The owner's eye wins over a PASS.** When the owner sees something a check missed, add or tighten a check and write it here.

## Before showing anything
1. Run the checks for what changed. Rerun only what failed.
2. Look at one frame per shot, then every hand and face at full size, with [FAULT_LIST.md](FAULT_LIST.md) beside you. Fix physics, then acting, then picture, one change per run.
3. Go through the checklist at the end of `PRODUCTION_STANDARDS.md`.
4. Tell the owner what is finished, what is known to be wrong and what a machine could not judge.

## Status of each technique
| Technique | Status |
|---|---|
| 18-point fault list and its order of fixing | **Approved** as a rule (owner, Dec 31 2026); most points still need eyes | Dec 31 |
| Clockwork blinks, frozen listener, wrong mouth | **Approved** as a rule (owner, Dec 31 2026); checks **Measured** on made-up faults and the tea scene |
| Checks on animation data (body, fingers, face, objects) | **Measured**: tested as above |
| Overlap check on the finished scene | **Measured**; sampled frames only, thin clothes can hide small overlaps |
| Picture-based shot checker | **Partly proven**: found the moving chair and vanished paper of opening v4; false alarms from firelight |
| Automatic judgement of beauty or acting | **Untested**, do not claim it |
| Showing work after numbers alone | **Rejected**: v7 passed its old checks and looked injured |

## Lessons
- Forgetting `--scale` makes good feet look like sliding feet. The script refuses to judge feet without it.
- A new check must fail on a known bad example before anyone trusts it.
- In `qc.py`, ignore `w2_laybody` (a hidden resting body) and, when `skirt.npy` has not been made, `i3_skirt`: both sit at the room's origin and give false hits.
- False alarm? Look, write the reason, keep it in the report. Do not loosen a limit to get a PASS.
