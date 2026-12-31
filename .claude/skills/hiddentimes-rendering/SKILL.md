---
name: hiddentimes-rendering
description: Rendering, machine time, file handling and cost control for HiddenTimes films. Use before any render or preview, when estimating time or money, choosing resolution, samples or a GPU, resuming frames, restoring the scene on a new machine, or considering a paid tool.
---
# Rendering and cost

## Money rules
1. No purchase, subscription, paid credit or rental without the owner's explicit approval of that exact item. Free credit also needs approval.
2. For a paid option give: price today, what it buys, renewal, cost per finished minute, a free alternative.
3. First remove the cause of re-rendering. A rejected 7-hour render costs more than any setting saves.

## The cheapest order
1. Checks on numbers (seconds, no pictures).
2. **Grey draft, always before colour, hair and cloth**: `grey.py`, one frame per shot, then every second frame. Movement, framing and timing are settled here.
3. One colour frame per shot at 512x288, 6 samples.
4. Every 12th frame, then rough video at 512x288. **Owner sees this.**
5. Two or three full-quality test frames, timed.
6. Full render only after a yes. Coarse frames first, so a problem shows early.

## Restore the scene on a new machine
```
tools/setup_workspace.sh          # under a minute
cd /root/d7 && python film.py     # 6 s, writes film.blend
python render.py out 512 288 6 0 2 2 & python render.py out 512 288 6 1 2 2 &
# then, from this repository:
python .claude/skills/hiddentimes-rendering/scripts/render_plan.py /root/d7/out --frames 708 --film-seconds 600
```
`render.py OUT W H SAMPLES PART PARTS THREADS ["frames"]` skips finished frames, writes through a temporary name and logs seconds per frame in `times.txt`. `go.sh` does coarse frames first.

Grey draft, in the film folder (4 cores, two runs side by side; about 24 minutes for the whole 29.5 s scene, 12 with every second frame):
```
python grey.py grey 0 2 2 "" 2 & python grey.py grey 1 2 2 "" 2 &
```
It cannot judge skin, hair, light, fabric or gaze (the eyes are painted).

## Measured on the free 4-core machine
| Setting | Seconds a frame |
|---|---|
| 512x288, 6 samples | 13 to 16 |
| 960x400, 16 samples | about 21 |
| 512x288, 4 samples, no hair strands or blur | 2.6 in colour, 2.0 in grey |
| 1280x720, 5 samples | 22 to 25; flicker and skin not checked yet |
| 1280x720, 10 samples | 35 to 41 |

At 35 s a frame, a 10-minute film is 14,400 frames and about 140 hours of drawing. The free machine suits scenes and tests, not weekly films.

## Rules of the machine
- At most two renderers with two threads each: 15 GB of memory.
- Background jobs stop after about 2 hours. Renders must resume, and they do.
- Copy frames and scripts to the shared folder at each milestone; the machine's own disk is temporary.
- Encode with H.264, yuv420p, 24 fps, `+faststart`, AAC sound, so it plays on an iPhone.
- Rebuild only what changed. The skirt simulation takes about 20 minutes: only when Ina's body or path changes. Will and Ina's character build takes about 3 minutes.

## Status of each technique
| Technique | Status | Evidence |
|---|---|---|
| Free CPU rendering in Cycles, resumable | **Measured** | v5 to v8 |
| Restore from saved files | **Measured**: scene rebuilt, movement data identical, two frames drawn | Dec 31 2026 |
| Grey draft before colour (`grey.py`) | **Approved** as a rule (owner, Dec 31 2026); tool **Measured**: about 2 s a frame on 4 cores, against 39 s at full quality; all 12 shots of the tea scene readable | Dec 31 |
| Rough preview before the long render | **Approved** as a permanent rule | owner, Dec 30 |
| Low samples with the denoiser | **Measured**, picture quality still to be judged at full size | |
| Rented GPU for Blender | **Untested**: the draft script never ran, does not fit the newest scene and could overshoot its spending limit, so it is left out. A new one must check the budget before each batch. $17 to $38 a film was an estimate from guessed speeds | Dec 29 |
| EEVEE on a GPU | **Untested**; without a GPU it was about 10 times slower | |
| AI repaint over Blender pictures | **Untested** | |
| AI video per shot (LTX-2.5) | **Partly proven**: about $0.10 to $0.15 a shot in free credit; unreliable acting and objects | Dec 28 |
| $10 to $25 a month for weekly films | **Untested** target | |
| Subscriptions to AI video services | **Not approved** | owner, Dec 28 and 29 |
| Many samples for the owner to choose from | **Rejected**: research, then one pick | owner, Dec 27 |

## Lessons
- A GPU gives speed, not quality.
- Time one real frame per shot before promising a finish time: close-ups and wide shots differ.
- `skirt.npy` is not saved. Without it the skirt keeps its resting shape; run `skirt.py` before a final render.
- The setup script refuses to overwrite a film folder. Leave that protection on while production is running.
- Files over 100 MB are refused by GitHub; big characters are split on branch `claude/project-thread-dn5cjx`. No paid large-file storage.
