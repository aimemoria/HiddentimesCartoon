cd /root/short;export NOBLUR=1
(HRES=2 SKIRT=/root/d7/skirt10.npy FILM=/root/d7/film10.blend setsid nohup python3 vrender.py d7 rough 288 512 5 2 0 1 > /tmp/rd.log 2>&1 &)
(FILM=/root/s1/film1.blend HRES=4 setsid nohup python3 vrender.py s1 rough 288 512 5 2 0 1 > /tmp/rs.log 2>&1 &)
