#!/bin/bash
# full-quality tea scene; resumable: finished frames are skipped
cd /root/d7; export HRES=2 SKIRT=/root/d7/skirt10.npy FILM=/root/d7/film10.blend
for k in 1 2 3 4 5 6 7 8;do python3 render.py final10 1280 720 5 0 1 ${1:-4} ${2:+"$2"}; [ $(ls final10/*.png | grep -vc tmp) -ge 708 ] && break; [ -n "$2" ] && break; sleep 3; done
