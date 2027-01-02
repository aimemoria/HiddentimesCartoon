# all.sh : every full-quality shot, film after film; finished pictures are skipped
cd /root/short
# first one picture of every shot, so faults show before the hours of drawing
K() { A=$(python3 -c "
import sys
from cuts import CUTS
d={c[0]:c[3] for c in CUTS};print(' '.join(f'{n}:{d[n]//4*2}' for n in sys.argv[1].split()))" "$3"); HRES=2 FILM=$2 python3 vrender.py $1 final 864 1536 5 4 0 1 "$A" > /tmp/key_$1.log 2>&1; }
bash long.sh r /root/r/shore.blend 4 "r_count r_eleven r_ina r_will r_walk r_turn r_home r_dawn"
bash long.sh s3 /root/s3/home.blend 4 "h_live h_turned h_tea h_knew h_gone h_smile"
bash long.sh s1 /root/s1/film1.blend 4 "stare drown fog always walks cottage"
bash long.sh d7 /root/d7/film12.blend 4 "ring sees drink good just salt smile"
bash long.sh s2 /root/s2/sup.blend 4 "s_open p_cross w_bess p_ring i_ring1 i_ring2 w_wife i_sings w_nine p_more i_watch two dripA i_not w_no i_careful w_so p_kill i_hands horn w_turn"
