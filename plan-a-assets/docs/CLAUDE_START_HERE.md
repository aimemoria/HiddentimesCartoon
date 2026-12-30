# Claude — Plan A asset-first integration instruction

Pause your current manual character/clothing/animation construction at the next safe checkpoint. Save the entire current project in a resumable state, record the last completed task, and keep the current pipeline intact. This is **not** a request to abandon or redo our previous work. Continue independent Plan A work only where it cannot conflict with the new character integration.

## Mission
Deliver a consistent, emotionally engaging cinematic animated film with beautiful, natural adult cartoon characters, by combining the existing Plan A Blender/EEVEE pipeline, game animation technology, professional rigging, traditional animation principles, animatics, and Claude Code automation. Retain selective 2D/3D only where it maintains camera freedom and quality. Reuse everything already working. We are changing the source of assets, not the production strategy. Prioritize free and commercially usable prebuilt resources over manual recreation.

The owner has approved the faces and body shapes in the Grab3D base models. Preserve their identity and proportions (do not replace them with another generic face or plastic model). Use the editable source files in the repository. The prototype clothing is not the final styling. Use professionally made period/classy garments with rich colors, natural folds, textured fabric, well-fitted shoulders and collars, period appropriate long coat, waistcoat and cravat for Will, and elegant teal/dark green long dress, warm brown shawl and cream collar for Ina. Respect the 1851 setting; no modern athletic wear. Recolor already-made meshes using actual cloth textures when practical; test movement, not just appearance.

## Asset-first procedure
1. Inventory existing work: actual rig, bone naming, face morphs, finger constraints, motion actions, meshes/materials, prop constraints, sound, camera, environment, scene continuity, render timings, and backups. Identify which are already external assets, which are custom, and what remains incomplete. Keep good assets untouched.
2. Create a migration branch/copy. Never overwrite the approved original files or previous Low Water backup.
3. For each remaining challenge, search for a reliable free existing asset first: source link, actual download, license and commercial/redistribution terms, community feedback or demos, compatibility, expected setup time, visual quality, and GPU/CPU cost. Prefer previously tested packages/open resources. Compare at least two viable candidates when available. Do not mistake popularity or a product's marketing for compatibility.
4. Test source assets in isolation. Reuse the existing full rig if possible, rebind the new geometry, preserve timing/action curves, retarget body motion, fit finger bones and skin weights, and rebuild corresponding facial shape keys only where transfer cannot work. Use Blender's asset browser to save reusable action/pose data and prop interactions. Do not attempt copying mismatched mesh vertex indices directly.
5. Specifically prioritize the free Rokoko everyday idle and walking FBX packs, then the 263-asset collection if relevant; natural relaxed fingers, thumb opposition, soft grasps and weight shifts. Compare them against our existing animation and a Rigify/CloudRig hand rig and reusable pose library. Use Innerscene as a reference for joint design and gentle bind posture, not an automatic hand replacement. Independent feedback shows Rokoko may need thumb corrections, smoothing and contact cleanup. No need to purchase tracking gloves.
6. For expressions use existing Claude controls first, then Blender Studio Rain/Snow face-rig reference and CloudRig/Rigify, and compatible open capture tools only when required. Map existing poses to the new topology; build/fit facial targets with believable eyelids, separate eyes/teeth if needed, lip closures, jaw, cheek and brow deformation. Do not promise instant facial retargeting. Use Rhubarb as offline viseme timing where compatible, not as emotion generation.
7. Source already-designed clothing (see asset registry), hair, materials, skin textures, props, furniture, buildings, landscape, lamps, weather, and non-music sound effects. Prefer existing licenses permitting monetized content plus repository storage when necessary. If a licensed asset may be used in a render but not redistributed, provide the original source link instead of committing the raw asset. Never use recognizable copyrighted characters or extract game assets without permission. Be honest when access requires an account, a payment or a CAPTCHA.
8. Integrate with Plan A: EEVEE for efficient preview/final shots where hardware supports it, Cycles selectively only if necessary, optimized rigs, low-resolution animatic, shot reuse, baked clothing simulation, stable cameras, caching, deterministic scene state. No generative video as default or per-shot guessing. Preserve motion continuity, natural micro-movements and cinematography; don't use motion assets as rigid disconnected clips.
9. Evaluate performance and costs honestly. Keep cash at $0 unless owner explicitly approves. Do not purchase, subscribe, activate trials with billing, rent hardware, or commit to credit charges. Report GPU hours and actual time separately from agent work. Use existing resources first.

## Mandatory comparison demo before full movie work
Return a 3-way comparison (existing animation, transferred rig, transferred rig + selected assets), or explain any unavailable baseline. Demonstrate at least:
- Relaxed idle, breathing, subtle head/eye motion, hand at rest, finger curl and thumb at rest.
- Walking/stopping, weight shift, sit/stand, and stairs if relevant; no skating or teleporting.
- Reaching, gripping a cup/pen, writing and setting object down; natural finger contact and object persistence.
- Opening a hinged door, with spatial accuracy (hand on handle, hinge, movement direction) and realistic Foley in time.
- Dialogue close-up: lip-sync, emotion, blinking, head rotation and subtle facial expression.
- Cloth/hair deformation through movement, no intersections or abrupt changes.
- Consistent furniture, character appearance, props, lighting and environment across shots/camera angles.

Use a fixed scene and compare the same shots. Provide a short demo (several 5–15 second excerpts), front/back/side close-ups of hands and wardrobe, rig readiness, failure list, time and cost for each method. A test must be reproducible. No full episode rendering until owner approves.

## Report next
- What was already working and retained, what changed and why.
- Selected assets per category, direct download/source URLs, creator, license, feedback and evidence, versions/checksums, and whether actually downloaded/tested.
- Remaining gaps, time and costs for integrating, plus estimated production time for the existing cadence after setup based on actual benchmark. Distinguish estimate from measurement.
- Save reusable character, pose, action, cloth, material and environment libraries and document restoration.
- Keep the entire production pipeline operable without Claude as a mandatory runtime dependency where practical.

Repository: https://github.com/aimemoria/HiddentimesCartoon
Read the new asset pack and registry after the owner confirms the upload.
