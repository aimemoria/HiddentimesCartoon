# HiddenTimes — Plan A: asset-first integration
**Approved by AimeSerge:** the new Grab3D male and female faces and body proportions. **Not approved:** draft wardrobe as final, untested facial rig, hand movement, or full production render.

Target remote: https://github.com/aimemoria/HiddentimesCartoon
Suggested safe destination: `plan-a-assets/` on a new branch, preserving every existing file.

## Start here
1. Read [CLAUDE_START_HERE.md](docs/CLAUDE_START_HERE.md) before editing the existing production.
2. Read [ASSET_REGISTRY.md](docs/ASSET_REGISTRY.md) for researched sources, license notes and priorities.
3. Read [RIG_TRANSFER.md](docs/RIG_TRANSFER.md) for technical limitations and transfer tests.
4. Compare the approved [base casting](previews/Approved_Base_Casting.png) and [wardrobe draft](previews/1851_Dressed_Characters.png).
5. Use the original source GLBs in `characters/source/` as immutable geometry. The editable .blend dress drafts are optional starting points, not final costume designs.

## What is present and verified
- Real 3D male/female GLB files, original textured body geometry, stock 24-joint skeleton, walk/run actions. No individual finger bones or facial morphs.
- Two independently reopen-tested Blender 4.3.2 files with packed textures, removable prototype clothing and original body preserved hidden.
- A procedural wardrobe script for reproducibility, not a high-quality fabric pipeline.
- Research and acceptance tests, not verified external clothing or motion files. None of the recommended third-party motion or wardrobe files has been imported or approved yet.

## Important
This is an upgrade to the existing Plan A, not Plan B, not a restart and not permission to spend. No new subscriptions, GPU rental, plugin purchases, paid credits, or commitments without explicit user approval. Preserve the working Low Water project, assets, motion controls, camera schedules, audio and other verified work. Existing Plan A budget/cadence stays in effect. No publishing until approval.

Third-party licensing: source Grab3D assets are advertised as CC0; other assets have their own licenses. Never commit unclear licenses, noncommercial assets, credentials, API tokens, or redistribution-restricted files. Read [LICENSE_NOTES.md](docs/LICENSE_NOTES.md).

## Git transport: restore large binary assets
GitHub connector rejects individual requests for three large files. Their original bytes are stored in `asset-parts/` without any loss of quality. After cloning this branch, run `python3 restore_assets.py` from `plan-a-assets/` (or invoke the script by its full path). It restores Ina's GLB and both Blender drafts at their documented paths, verifies exact SHA-256 and refuses to overwrite modified files. Will's GLB is stored directly. The standalone ZIP in ChatGPT Library already contains the unsplit original files.

Repository visibility was explicitly approved as public for this handoff. Do not add credentials, private project internals or restricted assets to this branch.
