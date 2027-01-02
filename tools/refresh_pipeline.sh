#!/usr/bin/env bash
# Copies the newest working scripts from the project's shared folder into pipeline/. Run it when a technique or script version is approved.
# usage: tools/refresh_pipeline.sh [shared folder]      then: python tools/check_skills.py
set -euo pipefail
R=$(cd "$(dirname "$0")/.." && pwd); W=${1:-/mnt/project-files}; B=$W/blender-film; A=$B/asset-first/scripts; L=$W/low-water-film/production-system; P=$R/pipeline
# Folders are copied in order, so a newer one that holds only the changed files goes last. Change the defaults only after the owner approves.
# Newest, not approved yet:  FILM="film-v8-wip film-v9" CHARS="character-v8 character-v9" tools/refresh_pipeline.sh
FILM=${FILM:-film-v8-wip}; CHARS=${CHARS:-character-v8}
for d in $FILM $CHARS; do test -d "$A/$d" || { echo "missing folder: $A/$d"; exit 1; }; done; test -d "$L"
mkdir -p "$P"/{film/original-faces,characters,faces,shot-checker,sound,older-tools}
for d in $FILM; do
  find "$A/$d" -maxdepth 1 \( -name '*.py' -o -name '*.sh' \) -exec cp -t "$P/film/" {} +
  if [ -d "$A/$d/original-faces" ]; then cp "$A/$d"/original-faces/*.py "$P/film/original-faces/"; fi
done
for d in $CHARS; do cp "$A/$d"/*.py "$P/characters/"; done
cp "$A"/original-faces-v3/*.py "$P/faces/"
cp "$L"/check/*.py "$P/shot-checker/"; cp "$L"/sound/{place,cut,build}.py "$L"/sound/library/SOURCES.json "$P/sound/"; cp "$B"/round2/scripts/{diag2,qc3,lid,roll,zoom}.py "$P/older-tools/"
find "$P" -name '*_v[0-9].py' -delete; find "$P" -name '*_t5.py' -delete; rm -f "$P/film/facelife.py"   # old versions; facelife is replaced by check_face.py. sound/sync.py is kept here, not copied
grep -rlZ "Aime" "$P" | xargs -0 -r sed -i "s/Aime's/the owner's/g; s/Aime/the owner/g"   # public repository: no names
rm -f "$P"/film/{shots,addlips,mix_full,mix_short}.py   # these are mostly unpublished dialogue
python3 "$R/tools/check_dialogue_leak.py" "$P" --fix --shared "$W"   # stops here if the private script cannot be read: do not commit then
echo "pipeline refreshed from: $FILM; $CHARS"
