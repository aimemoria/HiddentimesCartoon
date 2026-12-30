# 1851 costume prototype — handoff

These are real editable 3D models, not generated image proxies. The source Grab3D models are retained as GLB files, advertised CC0. The Blender files pack their texture images. The costumes are custom procedural prototype geometry; original source body is preserved in each .blend as a hidden object. No costs incurred.

Sources:
- https://grab3d.com/models/characters/man-base-character/
- https://grab3d.com/models/characters/woman-base-character/
- original rigged GLBs included, with walk/run clips. The dressed .blend files intentionally use neutral rest pose (the source rig still exists, but the source animation is not active).

## Integration strategy (not yet executed against Claude's original files)

1. Make a non-destructive copy of Claude's production rigs, facial controls, animation clips, physics/collision settings and scene. Do not discard the original cast or modify the saved Low Water project until tests pass.
2. Import the dressed models and inspect the actual meshes, textures and scales. The stock body meshes are dense, with baked texture for eyes/skin/hair and old clothing; the original body and new garments are separate, enabling revision. Stock rigs have 24 joints and no independent finger joints or actual face morph targets, so they are NOT production-ready speaking characters.
3. Choose Claude's original full-quality rig as the source of truth. Map hips/spine/neck/head/shoulders/arms/forearms/wrists/thighs/shins/feet/toes, align rest poses and scale, transfer/retarget actions and preserve existing IK constraints. Correct the imported stock bone display lengths if using its armature as a reference. For garments transfer weights or bind them to the selected rig as separate meshes; recheck normalisation.
4. Transfer original finger bones, limits, and existing gesture/FK/IK controls to each hand. Refit joints and transfer or paint skin weights; verify each individual digit and thumb opposition. The old keyframes can drive the new controls after retargeting. Do not claim that copying bones automatically creates realistic skin deformation.
5. Preserve the expressions/viseme names, timing, and animation curves. The stock faces have different topology and no shape keys. Create/fit corresponding facial deformation controls and expressions using the old character as a deformation reference if practical; transfer via a correspondence/cage approach where topology permits, otherwise build equivalent shape keys. Test eye aim, eyelids, mouth interior/teeth, closed lips, expressive smile, grief, speech. Consider a clean retopology and separately modeled eyes and teeth if necessary. Do not copy vertex-index-based shape keys directly across different meshes.
6. Reuse collision logic, prop constraints, camera timelines, door hinge, foot locking, object persistence and secondary movement scripts. Refit colliders to new geometry and clothing. Skirt/shawl/coat weights are approximate; garment collision, cloth, hair physics and all full-motion deformation remain untested.
7. Acceptance before committing to a full video: 10–15s each walking/sitting, dialogue with lip sync and expressions, fingers picking up a cup/pen and opening a door. Verify front/side and close-up, no collisions or disappearing props, smooth transitions, no visible cloth intersections. Compare against old video and approve before changing pipeline.

Current limitations: costume still a draft, not historically verified or validated in motion; hair design and facial surface remain the original stock models. A polished result needs better tailoring and rig fitting. Blender files are packed and editable; source GLBs carry original walk/run actions.
