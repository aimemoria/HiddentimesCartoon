---
name: hiddentimes-hands
description: Hand and finger animation, grips and hand detail for HiddenTimes films. Use whenever hands are visible, a character holds, takes, pours, writes, opens, folds or touches something, a body is resized, or fingers, thumbs, wrists, nails or grips look wrong.
---
# Hands and fingers

Hands have been corrected more often than anything else. Never show a picture or thumbnail without looking at each hand at full size.

## Rules
1. At rest the four fingers are nearly straight with one soft curve, a little more bent from index to little finger. Not a claw, not ruler-straight. Fingers lie together, never in an evenly spread fan, and a resting hand really rests on something (owner, Dec 31 2026).
2. The thumb is visible and separate. In folded hands, thumbs are on top.
3. Wrists and forearms are never flipped. Roll stays under 95 degrees and bend under 72.
4. A grip closes finger by finger on the surface. Nothing passes through a handle.
5. Hands look like hands: full-length fingers, nails, knuckles and skin lines, the same skin tone as the face.
6. Recheck after any change to a body or an object.

## How to
1. Choose where the palm point goes on the object: `grip()` in `pipeline/film/act.py`. Keep that point fixed in the object's own frame.
2. Solve the arm (`arm()`), after the torso has turned. Give the elbow a natural direction, down and slightly back.
3. Close fingers with `wrap.py`: each joint closes until its pad rests on the round wall (pad 9.5 mm). Then `thumb.py` for the thumb.
4. Release in reverse: fingers open, then the hand leaves. Blend over 8 to 12 frames.
5. Relaxed pose: `REL` and `LIMP` in `act.py`. Add small independent finger movement; hands resting for over 1.5 s look frozen.
6. Check:
```
python .claude/skills/hiddentimes-hands/scripts/check_fingers.py i3f_rig.npz i3_perf.npz --rest 200-340,500-700
python pipeline/film/gripm.py      # fingertip positions in the cup's own frame, mm
python pipeline/film/qc.py 0 14    # overlap of hand and object
python pipeline/film/close.py ...  # close-up picture of the grip
```
7. Look at close-ups from two sides, in film light. Ask: how many fingers, where is the thumb, which way does the palm face?

## The grip library
One saved, tested grip for each handled object, in `grips.json`. Use it before posing a new one. A new hold is measured and stored; one that cuts into the object is refused.
```
G=.claude/skills/hiddentimes-hands/scripts/grip.py
python $G list
python $G check mug will-round-body w2h_rig.npz w2_perf.npz props.npz --scale 0.93197 --frames 382-465
python $G fit   mug will-round-body i3f_rig.npz --scale 0.88496      # does it fit another hand?
python $G save  OBJECT NAME RIG PERF PROPS --scale K --frames A-B --radius R --height H [--handle x,bottom,top,thickness]
```
In a scene script `grip.place()` gives hand rotation, wrist place and fingers. Still look at a close-up from two sides.

## Status of each technique
| Technique | Status | Evidence |
|---|---|---|
| One saved grip per object (`grip.py`) | **Approved** as a rule (owner, Dec 31 2026); tool **Measured**: Will's hold round the mug slips 0.3 mm; the same grip fits Ina's hand with pads 3 to 5 mm deeper, so close her fingers again with `wrap.py` | Dec 31 |
| Ina's hold on the mug handle | **Not working yet** in the data saved Dec 30: a finger runs 6 mm into the handle; the library refuses it | `grip.py`, Dec 31 |
| Finger closure on the surface (`wrap.py`) | **Measured**: gap 0.1 mm | v8, Dec 30 |
| Wrist limits (`check_body.py`) | **Measured**: 0 bad frames in v8; finds 76 and 143 in the rejected v7 | Dec 31 |
| Straight, evenly spread fingers at rest | **Rejected**: looks disabled | owner, Dec 31 2026 |
| Flipped-hand check | **Measured**: finds hands turned on purpose, clears v8 | Dec 31 |
| Current relaxed pose | **Partly proven**: numbers pass, yet some fingers still look stiffly spread in the rough video | Dec 31 |
| Current hand model and texture | **Not approved**: fingers look short, thumb not visible, no skin lines, nails unclear | owner, preview 28, Dec 30 |
| Two people holding hands or one object | **Untested** | |
| Writing, pouring, knots, eating with cutlery | **Untested** in the new system; an earlier pen grip held within 5 mm | round 2 |
| Mirrored hand from the first renderer | **Rejected**: wrong anatomy in a thumbnail | owner, Dec 27 |
| Fingers posed only by curl amounts around a handle | **Rejected**: they went through it | owner, Dec 30 |

## Lessons
- Flipped hands came from one wrong palm sign in `pose.py`. Check the sign, not each pose.
- Fingers hidden behind each other read as missing. Turn the hand or move the camera so the thumb and at least three fingers show.
- A drinking hand hides the face. Hold the cup by the handle and keep the back of the hand below the eyes.
- Numbers do not judge beauty: finger length and skin detail need eyes on a close-up.
