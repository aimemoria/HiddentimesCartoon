# Working scripts (snapshot, December 31, 2026)
These are the scripts that made the newest scene, copied as they run. They were written for one machine and one scene, so they use fixed folders (`/root/d7` film, `/root/of` faces, `/root/v7` characters, `/root/bl` set and motion, `/root/s` sounds). `tools/setup_workspace.sh` recreates those folders in under a minute. The checkers inside `.claude/skills/*/scripts` take file names instead and work anywhere.

| Folder | What | State |
|---|---|---|
| `film/` | performance, contacts, faces, cloth, set, cameras, render, sound mix | restored and run on Dec 31: `film.py`, `perf2.py`, `render.py`, `qc.py`, `qcs.py`, `wristcheck.py`, `mix.py` (same sound report as the saved one). `voice.py` was not rerun. Both use the private voices, which `setup_workspace.sh` copies from the shared folder |
| `characters/` | bodies, clothes, shoes, cloth, outfits | made the approved looks; needs the source body and is slow to set up again |
| `faces/` | movement added to the original heads | made the 51 face shapes; needs the source heads |
| `sound/` | sound library cutter, placement, sync check, list of CC0 sources | used for the last mixes |
| `shot-checker/` | checks AI-made shots from the picture | needs mediapipe models from the shared folder |
| `older-tools/` | useful parts of the previous round | used in round 2 |

`film/perf.py`, `stole.py` and the `cmp`, `hr0`, `patch1`, `h5`, `dev` helpers are kept for reference only.

Added on Dec 31 from the approved playbook techniques, run on the tea scene: `film/grey.py` (grey draft), `film/movement_test.py` (standard 10-second test), `film/room_stills.py` (the empty room). They only read the film; they change nothing in it.

The production scripts keep changing. After an approval, run `tools/refresh_pipeline.sh`. Spoken lines appear here as `[line]`: put the real ones back in your working copy before running `voice.py`.
