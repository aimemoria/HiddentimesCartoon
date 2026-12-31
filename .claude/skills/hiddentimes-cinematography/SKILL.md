---
name: hiddentimes-cinematography
description: Camera, lighting, staging, sets and environmental consistency for HiddenTimes films. Use whenever planning shots, cameras, cuts, lighting, rain, fire, props or a room, when building a set, or when objects move, vanish or change between angles.
---
# Cinematography and environment

The look is **cinematic 3D cartoon**: rounded expressive people, rich cloth, warm light inside against cold blue outside. Wide shots are as finished as close-ups.

## Rules
1. **Perform once, film from many cameras.** The scene plays in one permanent 3D room. A new shot is a new camera on the same time, never a rebuilt scene.
2. Objects have a record. They move only while a hand, foot or the ground moves them.
3. Doors turn on their hinges with the hand on the handle. Feet stay off furniture.
4. Each shot has a job: who wants what, and what is new. No job, no shot.
5. Camera moves are slow and motivated. Keep to one side of the line between two talking people unless the crossing means something.
6. Light has a source in the room: window, hearth, candle. Its colour and direction match in every angle.

## How to
1. **Fill in the shot plan before animating.** Every shot has size, angle, lens, camera, seconds, who, action, spoken line, what the person feels, what they hide, and what is new. No animation while `shot_plan.py check` says FAULT. For 10 minutes plan 60 to 90 shots; the tea scene has 12 in 29.5 s.
2. Put it in `SHOTS` in `pipeline/film/film.py`: name, first and last frame, camera start and end, target start and end, vertical angle, f-stop, focus.
3. Check the plan, with the floor positions of the two people:
```
python .claude/skills/hiddentimes-cinematography/scripts/check_cuts.py film.py --frames 708 --line=-.86,-.1,-.70,-1.0
```
   Then the form and the map from above:
```
C=.claude/skills/hiddentimes-cinematography/scripts
python $C/shot_plan.py new plan.json --film film.py --frames 708      # fills in what the film already knows
python $C/shot_plan.py check plan.json --film film.py --frames 708
python $C/scene_map.py film.py map.png --frames 708 --person Will=w2h_rig.npz,w2_perf.npz,0.93197 --person Ina=i3f_rig.npz,i3_perf.npz,0.88496 --object mug=props.npz --room film.blend
```
   Read the map: who faces what, is there room to walk, does a camera stand in the furniture? Keep filled plans in the shared folder; scripts are not public.
4. Draw one frame per shot, small, side by side (`pipeline/film/sheet.py`). Fix framing now. Check that eyes, hands and the story object are visible.
5. Follow faces softly (`track()` in `film.py`): 75% smoothed face, 25% shot average.
6. Check objects:
```
python .claude/skills/hiddentimes-quality-control/scripts/check_objects.py props.npz --allow mug=0-172,376-472
```
7. New set: build in metres, name every object, add contact shadows, wear, small clutter with a reason, and something moving outside the action (fire, rain, a candle).

8. **A room is approved empty, from several angles, before anyone acts in it**: corner, reverse, close on the object that names the room, and five steps through it.
```
python room_stills.py room --anchor=-1.9,0,.7 --samples 8      # in the film folder, about 1 minute
```
   Ask: where does the light come from, is every wall finished, does anything float, what would tell you whose room this is?

## Light recipe that works
Warm hearth as the main light with slow flicker (about 9%), a candle for the table, cool dim fill from the window, one soft key per shot size (`KW`, `KI` energies per shot in `film.py`), softer separate firelight for hair, 8 to 10 f-stop on close-ups, a real focus distance on the eyes.

## Assets
Kitchen set `set/set.blend` in `/mnt/project-files/blender-film/`; dresser, rain, fire and candle are built in `film.py`. Style references are private and stay out of this repository.

## Status of each technique
| Technique | Status | Evidence |
|---|---|---|
| Cinematic 3D cartoon direction | **Approved** | owner, Dec 27 and 28 |
| Blender as the production method | **Approved** as strategy, "promising" for consistency | owner, Dec 29 |
| Required shot plan (`shot_plan.py`) | **Approved** as a rule (owner, Dec 31 2026); tool **Measured**: refuses the empty form of the tea scene, needs a first real scene | Dec 31 |
| Map from above (`scene_map.py`) | **Approved** as a rule (owner, Dec 31 2026); tool **Measured**: draws all 12 tea scene shots, finds who is in the picture | Dec 31 |
| Empty-room pictures first (`room_stills.py`) | **Approved** as a rule (owner, Dec 31 2026); tool **Measured** on the kitchen; the kitchen itself has no verdict from these angles | Dec 31 |
| One room, many cameras | **Measured**: 12 cameras, no object differences | v8 |
| Objects move only from contact data | **Measured**: no movement outside allowed frames | `check_objects.py`, Dec 31 |
| Soft hair firelight, per-shot key lights | **Measured** in stills; no separate verdict | v7, v8 |
| Final lighting of the tea scene at full quality | **Untested** with the newest characters | |
| Water, sea, crowds, carriages, day exteriors in this pipeline | **Untested** | |
| A second scene re-using the set and tools | **Untested** | |
| AI video between two painted pictures (LTX-2.5) | **Partly proven**: owner liked one door shot; objects still changed, acting invented | Dec 28 |
| AI video from text or a coded guide | **Rejected**: robotic movement; a chair moved and pen and paper vanished even in the best one | openings v1 to v4 |

## Lessons
- Placing a table too far from a chair ruins the acting. Set furniture by the performance.
- A light flicker over an object can look like a moving object to a checker. Look before you believe the alarm.
- Motion blur must start at the cut on the first frame of a shot, not centre on it (`render.py` does this).
- Judge at phone size as well as full size.
- An old film's look can guide light and finish. Never copy its characters or frames.
