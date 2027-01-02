# quick test pictures: t.sh film blend outdir "cut:k ..."   (pauses the long job)
cd /root/short; pkill -f "^bash long.sh"; pkill -f "^python3 vrender.py .* final " ; sleep 1; HRES=2 NOBLUR=1 FILM=$2 timeout 500 python3 vrender.py $1 $3 720 1280 4 4 0 1 "$4" > /tmp/t_$1.log 2>&1; grep -E "^Error|Error:|line " /tmp/t_$1.log | grep -v CUEW | tail -5
