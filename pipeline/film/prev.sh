# quick look: prev.sh film outdir "frames"
cd /root/d7; FILM=$1 NOBLUR=1 python3 render.py $2 480 270 4 0 1 3 "$3" > /tmp/prev.log 2>&1
