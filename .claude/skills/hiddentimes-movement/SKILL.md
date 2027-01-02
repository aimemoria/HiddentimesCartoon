---
name: hiddentimes-movement
description: Natural body movement, acting and facial expressions for HiddenTimes films. Use whenever a character walks, sits, turns, reaches, breathes, speaks, listens or reacts, when motion capture is chosen, or when movement looks stiff, robotic, injured, sliding, frozen or lifeless.
---
# Movement and facial expressions

The most repeated complaint in this project is stiff, injured-looking movement. Hands have their own skill: `hiddentimes-hands`.

## Rules
1. The body is one chain. Eyes lead, then head, then chest and hips; weight shifts before a step or a reach. When the back bends, neck and head go with it. Sitting down is the exception: only the eyes glance down, the head stays up and the neck does not bend forward (owner, Dec 31 2026).
2. **Turn feet and hips toward the object before reaching.** A sideways bend is nearly always a missing turn.
3. Arms hang and swing in a walk. Elbows stay near the body, also when carrying something.
4. Start from recorded or professionally animated human motion. Hand-made curves only join, bend and aim it.
5. Something is always alive: breath, small weight shifts, blinks, brows, cheeks, lips, swallowing. Also in silent listening shots.
6. A machine can find faults; only a person can say it looks human. Show a rough video before any long render.

## Order of work (file names in `pipeline/film/`)
1. `prep.py` turns the dressed character into a film actor; `cuffit.py` fits the cuffs.
2. Pick the motion: `ual.py` (Quaternius, CC0) or `bvh.py` + `mot.py` (CMU). Join, bend the path, lock feet.
3. Build one timeline for all people and objects, as `perf2.py` does, from `act.py` pieces: `breathe`, `look`, `drag`, `arm`, `grip`, `fingers`.
4. Do torso and head turns **before** the arm solve, or the hands leave the object.
5. `ground.py` runs last: soles, short steps, hands above the table.
6. `faces.py` for acted expressions, then `life.py` for constant muscle life. Lips from `voice.py` timing.
7. Check, then draw rough:
```
Q=.claude/skills/hiddentimes-quality-control/scripts
python $Q/check_body.py w2h_rig.npz w2_perf.npz --score score.json --who will --scale 0.93197
python $Q/check_body.py i3f_rig.npz i3_perf.npz --score score.json --who ina  --scale 0.88496
python $Q/check_face.py w2_face.npz
```
8. Look at every key pose from the film camera and from the side, then at the moving rough video.

## The standard movement test
After **every** change to a body, hand or outfit, and for each new character, before any scene work:
```
SKILLS=<repo>/.claude/skills python movement_test.py w2 out_will      # in the film folder; i3 = Ina; 2 s
python movement_test.py w2 out_will --draw 0 1 4                      # grey pictures, front and side, about 5 minutes
```
Ten seconds, always the same: stand and breathe, walk, stop, look both ways, reach and close the hand, sit, rest. It prints the check results and every number that changed since the last run. The skirt is not simulated here, so ignore feet poking out of it.

## Useful numbers (quiet scene, 24 fps)
Hands under 1.7 m/s, head turn under 200 degrees a second, chest lean sideways under 14 degrees, relaxed elbow under about 30 degrees out, planted foot under 8 mm of drift, face never still longer than 1.5 s.

## Status of each technique
| Technique | Status | Evidence |
|---|---|---|
| Standard 10-second test after every body change | **Approved** as a rule (owner, Dec 31 2026); tool **Measured**: Will and Ina both pass the number checks | `movement_test.py`, Dec 31; the owner has not judged the moving picture |
| Feet locked to planted contacts | **Measured**: drift under 0.5 mm | `check_body.py`, Dec 31 |
| `look()` with a limited neck range from the chest | **Measured**: head follows the back | v7 against v8 |
| `life.py` constant face life | **Measured**: longest still stretch Will 94 to 6 frames, Ina 144 to 30 | Dec 30 |
| Upright walks `Walk_Formal_Loop`, `Walk_Loop` (Quaternius, CC0) | **Measured** as clips: chest at most 2 and 5 degrees sideways, head down 13 and 17; **Untested** in a scene | Dec 31 |
| Quaternius sit for Will (CC0, hand-animated) | **Partly proven**: good in checks, awaiting verdict | v8 rough video |
| CMU walk 41_02, idle 113_21 for Ina | **Partly proven, faulty in use** | owner still called Ina's movement "cripple", Dec 31 |
| Ina carrying the cup | **Not working yet** in the data saved Dec 30 (being corrected): elbow up to 52 degrees out for 6.5 s, head snaps at frames 27 to 34 | `check_body.py`, Dec 31 |
| FreeMoCap from a phone video, Mixamo (needs an Adobe sign-in), Kimodo (extra licence) | **Untested** | |
| CMU sit 13_05 | **Rejected**: slumped, table out of reach | v7 |
| Levelling the head whatever the back does | **Rejected**: body bends, head stays fixed | owner, Dec 30 |
| Coded grey-figure guide for an AI video model | **Rejected**: robotic | openings v1 to v3 |
| Aiming the head at the chair or table while sitting down | **Rejected**: the neck bends before the sit, because the sit already leans forward | owner, Dec 31 2026 |
| v7 draft movement | **Rejected**: stiff, as if injured | owner, Dec 30 |

## Lessons
- The CMU walk 41_02 (frames 303 to 442) is a person turning 102 degrees while looking 48 degrees down and leaning 14 degrees sideways. Will and Ina both look tipped over in it, so it is the clip, not a body. The number checks pass it; the moving test showed it. Choose a walk by looking at the clip first.
- "Teleporting" is an action squeezed into too little time. Give it frames or cut away.
- Ina faced Will, 55 degrees away from the cup, so she bent sideways to it. The fix was in her feet.
- Drinking: face forward and bring the cup up; turning the head lifts the elbow too high.
- Eyelids move in a straight line but the eye is round: `pipeline/older-tools/lid.py` keeps the lid on the eyeball.
- Blinks alone do not make a living face. Brows, cheeks and lips must keep moving slightly.
- Read an emotion in the still first. If the face says nothing as a still, motion will not save it.
- Numbers passed for scenes the owner later rejected. A clean check is permission to show a rough video, not a verdict.
