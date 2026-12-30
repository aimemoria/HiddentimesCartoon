# Candidate asset registry — researched December 29, 2026 (Phoenix)
Only Grab3D source geometry and the wardrobe drafts in this package have been imported/rendered/verified. Other candidates are researched listings, not validated integration. Verify current terms and actual file contents before use. Default acquisition budget $0.

## 1. Approved character base
| Asset | Source | License / evidence | Status |
|---|---|---|---|
| Will | [Grab3D male](https://grab3d.com/models/characters/man-base-character/) | Advertised CC0 | Included; visually approved, 24 bones, no finger/face controls |
| Ina | [Grab3D female](https://grab3d.com/models/characters/woman-base-character/) | Advertised CC0 | Included; visually approved, same rig limitation |

## 2. Fingers, hands, body motion (ordered recommendations)
| Resource | What to use | Evidence / status |
|---|---|---|
| [Rokoko 10 everyday idle animations](https://www.rokoko.com/resources/rokoko-mocap-10-free-everyday-idle-animations) | First motion candidate for relaxed hands, subtle body movement | Creator states commercial-use FBX, Mixamo skeleton, captured finger motion; not tested |
| [Rokoko 16 walking/running cycles](https://www.rokoko.com/resources/rokoko-mocap-16-free-walk-and-run-cycle-animations) | Walking/stop transition sources, natural swinging arms | Creator states full body including fingers; not tested |
| [Rokoko 263 motion capture assets](https://www.rokoko.com/resources/download-263-rokoko-motion-capture-assets) | Broader gesture/action library; verify specific clips contain finger data | Commercial projects permitted per vendor; raw asset redistribution not established, link only |
| [Innerscene posable hand](https://www.innerscene.com/tools/library/3d-parts/posable-anatomical-right-hand-f6098b4f) | Anatomical relaxed bind template, 16 bones, skin weights | CC0, no included animation; joint constraints in GLB may require rebuilding |
| [Rigify finger controls](https://docs.blender.org/manual/en/3.5/addons/rigging/rigify/rig_types/limbs.html) | Individual digit controls and master curl; reusable pose actions | Existing Blender animation tool; verify current Blender extension version |
| [CloudRig](https://extensions.blender.org/add-ons/cloudrig/) | Professional control rig generation, constraints and drivers | Blender Studio official extension; choose it or Rigify, not both on the same character unless justified |
| [Blender pose assets](https://docs.blender.org/manual/en/3.0/animation/armatures/posing/editing/pose_library.html) | Store relaxed, soft grasp, pinch, pointing, pen-grip and custom poses | Built-in; create only missing poses |
| [Mixamo](https://www.mixamo.com/) / [Adobe FAQ](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html) | Backup body motion library and auto-rig trials on separate copies | Free Adobe ID, royalty-free commercial projects; no assumption every clip captures fingers or raw redistribution |
| [Handz Free](https://www.handz.design/free/) | Alternative stylized gesture pose reference | Free 2 rigged hands, 25 poses; confirm license, anatomy and compatibility |
| [MediaPipe](https://github.com/google-ai-edge/mediapipe) | Backup local hand/face capture using authorized real footage | Apache-2.0 code; confirm model/data licenses. Requires mapping, smoothing and capture; occlusion/contact can fail |

### Independent feedback (not a scientific benchmark)
- [Reddit r/mocap discussion, Oct 2024](https://www.reddit.com/r/mocap/comments/1g1jsar): one user who used Rokoko and Xsens praised Rokoko's finger data in their personal experience while criticizing hip/foot tracking and cleanup.
- [Reddit Blender hand-capture workflow, Sept 2021](https://www.reddit.com/r/Rokoko/comments/popjd8): creator describes retargeting in Blender and correction of overly open thumb plus curve smoothing.
- [Independent review: befores & afters, Oct 2024](https://beforesandafters.com/2024/10/23/roadtesting-rokokos-smartgloves-and-coil-pro/): reviewers observed useful finger capture but noted limitations with relative hand positions and full arm gestures.
- [Raw vendor demo](https://www.youtube.com/watch?v=A-itw3uU_5k): jacket handling, close contact, not independent.
- [Practitioner discussion](https://moonjump.com/forum/motion-capture/finger-tracking-on-budget-mocap-suits-are-rokoko-smartgloves-actually-worth-it-or-should-i-just-keyframe-a72530): reports relaxed hands and waving easier than precise grasp and thumb opposition; anecdotal.

These reports concern capture systems, not a measured comparison of the specific free FBX packs. Therefore choose Rokoko for the first practical A/B test, not on a claim that every clip is perfect. Retain deterministic prop constraints and hand pose overrides.

## 3. Face, expression and lip-sync
- [Blender Studio Rain v3](https://studio.blender.org/characters/rain/v3/) CC BY, layered facial controls/corrective shape keys; fit/preserve the approved character face. Rain is a rig reference, not a replacement character.
- [Blender Studio Snow v4](https://studio.blender.org/characters/snow/v4/) CC BY, production facial and limb control reference. [Studio demonstrations/pose library](https://studio.blender.org/blog/introducing-snow/). Existing Claude rig comes first.
- [Rhubarb lip sync](https://github.com/DanielSWolf/rhubarb-lip-sync), MIT; [Blender connector](https://github.com/scaredyfish/blender-rhubarb-lipsync) check compatibility; phoneme/viseme cues only, not full expression or shape generation.
- [MediaPipe Face Landmarker sample](https://github.com/google-ai-edge/mediapipe-samples/blob/main/examples/face_landmarker/python/face_landmarker.py), Apache-2.0 example code, local capture fallback, requires original permitted footage plus mapping/fit.
- No verified one-click compatible facial shape library was found for our exact Grab3D topology. A fitted face rig remains unavoidable; reuse existing motion and semantics.

## 4. Wardrobe: first test choices (not final approval)
| Asset | Direct source | License and caveats |
|---|---|---|
| 1830s gentleman's open frock coat by Digital Dressmaker | [Sketchfab model](https://sketchfab.com/3d-models/1830s-frock-coat-unbuttoned-bb2d52721c394447904afa41f70ca56c) | CC BY, listing reports over 10k downloads; close period, not exact 1851; check fit/texture/UV, recolor navy or charcoal |
| Victorian-inspired dress by pers | [Sketchfab model](https://sketchfab.com/3d-models/simple-off-shoulder-dress-victorian-inspired-477ebae88e644843a79db4d2a59d229f) | CC BY; off-shoulder silhouette may be too informal/unsuitable for 1851 coastal working setting; adapt or choose a higher-neck, long-sleeved alternative |
| Victorian Outfit by Vasian-Digital3D | [Sketchfab model](https://sketchfab.com/3d-models/victorian-outfit-6cbbe64f31d149cebc9d9d99658fca03) | CC BY listing; creator says rigged in Character Creator. Check garment separability and upstream terms. Do not replace approved face with its character |
| [MakeHuman formal suits](https://www.makehumancommunity.org/assets/assetpacks/suits01.html) | CC0 assets from MargaretToigo | Alternative garment meshes; modern portions may need period styling |
| [MakeHuman dress library](https://www.makehumancommunity.org/assets/assetpacks/dress01.html) | CC0 listings | Test gown fit, sleeve/neck treatment |
| [MakeHuman asset packs](https://static.makehumancommunity.org/assets/assetpacks/index.html) | Individual pack licenses | Shoes, pants, hair and additional wardrobe |
| [ambientCG](https://ambientcg.com/) / [license](https://docs.ambientcg.com/license/) | CC0 PBR fabric/leather/wood textures | Realistic weave, restrained fabric color, texture maps; no mandatory subscription |
| [Blender cloth collisions](https://docs.blender.org/manual/en/5.3/physics/cloth/settings/collisions.html) | Built-in simulation | Bake simulations after refitting pin groups/collision proxies; test closeups and walking |

Sketchfab download access may require signing in; no model was downloaded or tested in this task. Download popularity is interest evidence, not guarantee of quality.

## 5. Skin, hair, eyes, sets and props
- **Skin/eyes:** preserve approved face and body source texture. Search compatible commercial CC0 microtexture/normal maps and eye materials only if the source can be safely modified. Use calibrated PBR/SSS settings in Blender, not a full identity swap. Hair assets require fitting and texture/style matching.
- [Poly Haven](https://polyhaven.com/about-contact): CC0 asset library; realistic props, HDRIs, materials, environmental sets. Select period-compatible assets, save license and source.
- [ambientCG](https://ambientcg.com/): CC0 materials for soil, cobbles, plaster, wood, wool, leather, cloth, etc.
- [MakeHuman assets](https://static.makehumancommunity.org/assets/assetpacks/index.html): reusable hair and accessories; inspect license per asset and test fit.
- For doors, cups, pens, chairs, table, etc. use real mesh assets + named object transforms, hinge constraints and contact poses. Asset libraries don't solve scene state: persist object IDs and positions across shots.

## 6. Audio and speed
- [Freesound license FAQ](https://freesound.org/help/faq/): source original sound effects (footsteps, cloth, knock, rain, waves, room tone) with CC0 or CC BY commercial licenses and required credit; exclude NC/unclear provenance. Do not use copyrighted music from external sources. Preserve already approved user/project audio; use original soundtrack when new music is needed.
- [EEVEE documentation](https://docs.blender.org/manual/en/5.0/render/eevee/introduction.html): real-time PBR engine; check existing available GPU/backend and use benchmark, no claim of guaranteed faster final quality. Existing Plan A hardware constraints remain.
- [Blender Asset Browser pose library](https://docs.blender.org/manual/en/3.0/animation/armatures/posing/editing/pose_library.html): central reusable pose/animation library; save custom material/scene assets with clear naming and versioning.

## Asset acceptance record template
For each accepted asset record URL/creator, retrieved date, license, redistribution permission, exact file and checksum, formats/version, test scene, defects, repair time, render time, pass/fail, replacement alternatives. Preserve a copy of license text or a direct link. Exclude noncommercial, unclear, recognizable third-party game IP or restricted materials. Use no paid services until explicitly approved.
