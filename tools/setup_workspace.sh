#!/usr/bin/env bash
# Rebuilds the working folders for the newest saved scene, so it can be checked, changed or drawn. Free tools only; about 2 minutes.
# usage: tools/setup_workspace.sh [shared folder] [film folder, default /root/d7]
# Needs the project's shared folder (characters, movement data, set). Voices and the sound engine are private: copied to the machine, never into the repository.
set -euo pipefail
R=$(cd "$(dirname "$0")/.." && pwd); W=${1:-/mnt/project-files}; B=$W/blender-film; A=$B/asset-first; G=${2:-/root/d7}; H=$(dirname "$G")
test -d "$A/data/film-v8-wip" || { echo "shared folder not found: $W"; exit 1; }
[ "$G" = /root/d7 ] || echo "NOTE: the scripts name /root/d7; another folder is for trying this script only"
if [ -e "$G/film.py" ] && [ -z "${FORCE:-}" ]; then echo "$G already holds a film. Set FORCE=1 to overwrite it."; exit 1; fi
if ! python3 -c "import bpy" 2>/dev/null; then V=${VENV:-$HOME/film-venv}; [ -d "$V" ] || python3 -m venv "$V"; "$V/bin/pip" -q install bpy==5.3.1 numpy scipy pillow pyloudnorm soundfile opencv-python-headless; echo "first run: source $V/bin/activate"; fi
mkdir -p "$G" "$H"/{of,v7,bl/bvh,s/lib,s/takes}
cp "$R"/pipeline/film/*.{py,sh} "$G/"; cp "$R"/pipeline/film/original-faces/*.py "$H/of/"; cp "$R"/pipeline/characters/*.py "$H/v7/"
D=$A/data; cp "$D"/film-v8-wip/* "$G/"; cp "$D"/film-v7/{lips.json,mouth.npz} "$G/"
cp "$D/final-characters/will_final.blend" "$G/w2h_actor.blend" & cp "$D/final-characters/ina_final.blend" "$G/i3f_actor.blend" & wait
cp "$G/w2h_rig.npz" "$G/w2_rig.npz"; cp "$G/i3f_rig.npz" "$G/i3_rig.npz"   # same joints, only the resting pose differs
cp "$B/set/set.blend" "$H/bl/"; cp "$B"/round2/motion/*.bvh "$H/bl/bvh/"; for f in "$B"/motion/source-clips/*.bvh; do cp -n "$f" "$H/bl/bvh/" || true; done
L=$W/low-water-film/production-system/sound; cp "$R/pipeline/sound/place.py" "$H/s/"; cp "$L"/library/* "$H/s/lib/"; cp "$L"/takes/* "$H/s/takes/"
M=${MIX_HOME:-/home/claude/lw}; X=$W/low-water-film/source-audio; mkdir -p "$M"/film_audio/stems "$M/audio"   # sound engine and private voices for mix.py: from the shared folder only
cp "$X"/* "$M/film_audio/"; cp "$X"/{lib,mix_lw}.py "$M/audio/"
ls "$G" | wc -l | xargs echo "files in $G:"
echo "next: cd $G && python film.py      (6 s, writes film.blend). Then: python render.py out 512 288 6 0 1 4 \"110 430\"  for two rough test frames."
echo "skirt.npy is not saved: without it the skirt keeps its resting shape. python skirt.py makes it (about 20 minutes)."
