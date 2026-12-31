#!/usr/bin/env bash
# Copies the newest working scripts from the project's shared folder into pipeline/. Run it when a technique or script version is approved.
# usage: tools/refresh_pipeline.sh [shared folder]      then: python tools/check_skills.py
set -euo pipefail
R=$(cd "$(dirname "$0")/.." && pwd); W=${1:-/mnt/project-files}; B=$W/blender-film; A=$B/asset-first/scripts; L=$W/low-water-film/production-system; P=$R/pipeline
F=$A/film-v8-wip   # change this line when a newer film folder replaces it
test -d "$F" && test -d "$L"
mkdir -p "$P"/{film/original-faces,characters,faces,shot-checker,sound,older-tools}
cp "$F"/*.py "$F"/*.sh "$P/film/"; cp "$F"/original-faces/*.py "$P/film/original-faces/"; cp "$A"/character-v8/*.py "$P/characters/"; cp "$A"/original-faces-v3/*.py "$P/faces/"
cp "$L"/check/*.py "$P/shot-checker/"; cp "$L"/sound/{place,cut,build}.py "$L"/sound/library/SOURCES.json "$P/sound/"; cp "$B"/round2/scripts/{diag2,qc3,lid,roll,zoom}.py "$P/older-tools/"
find "$P" -name '*_v[0-9].py' -delete; find "$P" -name '*_t5.py' -delete; rm -f "$P/film/facelife.py"   # old versions; facelife is replaced by check_face.py. sound/sync.py is kept here, not copied
grep -rlZ "Aime" "$P" | xargs -0 -r sed -i "s/Aime's/the owner's/g; s/Aime/the owner/g"   # public repository: no names
echo "pipeline refreshed from $F"
