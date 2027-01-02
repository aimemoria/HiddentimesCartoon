# long.sh film blend threads "cuts" : full-quality drawing, restarts itself if it dies, skips finished pictures
cd /root/short; A=$(python3 -c "
import sys
from cuts import CUTS
d={c[0]:c[3] for c in CUTS};print(' '.join(f'{n}:{k}' for n in sys.argv[1].split() for k in range(d[n])))" "$4")
for t in 1 2 3 4 5; do HRES=2 FILM=$2 python3 vrender.py $1 final 864 1536 5 $3 0 1 "$A" > /tmp/long_$1.log 2>&1 && break; sleep 3; done
