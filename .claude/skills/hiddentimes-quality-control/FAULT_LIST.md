# The 18-point fault list
Go through it for every shot, at full size, before the owner sees it. Adapted in our own words from the 104-slide film playbook the owner asked us to study (December 2026). "Us" says what answers the point here: a check, or eyes.

**Fix in this order: broken things first (physics), then story sense (acting), then beauty (picture). Change one thing per run**, or nobody knows what helped.

| | Fault | Us |
|---|---|---|
| **Physics** | 1. A body melts, stretches or changes shape | eyes; fixed skeletons make it rare, look at shoulders, hips and cloth |
| | 2. A touch or blow gets the wrong reaction | eyes |
| | 3. Something changes size | `check_objects.py` for props, `approved.py` for the files |
| | 4. Movement goes the wrong way | eyes, and the map from `scene_map.py` |
| | 5. Things pass through each other | `pipeline/film/qc.py`, `grip.py` |
| | 6. A mark, tear or stain is gone in the next shot | eyes, side by side with the shot before |
| **Acting** | 7. A feeling played as a caricature | eyes; `check_face.py` flags shapes pushed too far |
| | 8. Tears nobody earned | eyes, against the shot plan |
| | 9. Sighs and breaths nobody wrote | ears, against the script |
| | 10. Blinks that repeat like a clock | `check_face.py` |
| | 11. A listener frozen like a statue | `check_dialogue.py`, `check_body.py` |
| | 12. The wrong mouth speaks | `check_dialogue.py` |
| **Picture** | 13. Flat light with no source in the room | eyes; name the window, hearth or candle |
| | 14. Waxy skin, no glint in the eyes | eyes, at full size |
| | 15. Oversharpened edges and halos | eyes |
| | 16. Mush in fine detail: hair, lace, weave | eyes, at full quality only |
| | 17. Everything equally sharp | eyes; focus sits on the eyes in close-ups |
| | 18. Plastic, like a cheap game | eyes, next to the owner's 3D cartoon references; the cartoon style is wanted, plastic is not |

Points 13 to 18 cannot be judged on a grey draft. Points 1 to 12 can, and should be clean before colour.
