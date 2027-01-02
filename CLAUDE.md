# HiddenTimes: start here
HiddenTimes makes cinematic 3D cartoon mystery films. This file loads by itself; the skills below load when they fit.

## Always
1. Follow [PRODUCTION_STANDARDS.md](PRODUCTION_STANDARDS.md). Run its checklist before showing anything.
2. **Before starting a task, read the matching skill, without being asked.** Several can apply at once.

| Task | Skill |
|---|---|
| Face, hair, skin, body, clothes, new character | `hiddentimes-characters` |
| Walking, sitting, turning, breathing, expressions, acting | `hiddentimes-movement` |
| Hands, fingers, grips, touching objects | `hiddentimes-hands` |
| Cameras, light, sets, props, continuity | `hiddentimes-cinematography` |
| Ideas, scripts, openings, titles, thumbnails, retention | `hiddentimes-scriptwriting` |
| Sound, voices, music, lip timing, sync | `hiddentimes-sound` |
| Anything about to be shown to the owner | `hiddentimes-quality-control` |
| Previews, renders, machine time, money, restoring files | `hiddentimes-rendering` |

3. Use what is marked Approved or Measured first. Try something Untested only as a small test, and say so. Never bring back something Rejected.
4. **When the owner approves, rejects or corrects something, update the skill the same day**, following [UPDATING_SKILLS.md](UPDATING_SKILLS.md).
5. No purchase, paid credit, publishing or long render without the owner's approval.
6. This repository is public: no reference pictures, voices, sounds, unpublished scripts, keys or personal details.

## Where things are
- `.claude/skills/`: the eight skills, with their checking scripts.
- `pipeline/`: snapshot of the working production scripts. See [pipeline/README.md](pipeline/README.md).
- `tools/`: `setup_workspace.sh` (restore the scene), `refresh_pipeline.sh` (copy newer scripts in), `check_skills.py` and `test_checkers.py` (run after every edit), `check_dialogue_leak.py` (run before every commit that touches scripts).
- Branch `claude/project-thread-dn5cjx`: characters, previews and movement data. Branch `asset-first-handoff`: approved source models. Both are large; fetch them only when needed.
