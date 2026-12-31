# go.sh part outdir W H SPP : resumable, whole scene first in coarse steps, then the frames between
cd /root/d7; O=$(python3 -c "
F=range(708);print(*[f for k in (0,6,3,9,1,4,7,10,2,5,8,11) for f in F if f%12==k])")
for t in 1 2 3 4 5 6 7 8; do python3 render.py $2 $3 $4 $5 $1 2 2 "$O" >> /tmp/$2$1.log 2>&1 && break; done; echo DONE$1 >> /tmp/$2$1.log
