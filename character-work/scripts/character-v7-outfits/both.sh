#!/bin/bash
# dress both, check coverage, then clothed close views (all in parallel per character)
cd /root/v7; one(){ timeout 400 python3 dress.py $1 > /tmp/d_$1.log 2>&1; grep -E "Error|line [0-9]" /tmp/d_$1.log; python3 cover.py $1 2>&1 | grep -E "Torso|Legs|arm-skin" | sed "s/^/$1 /" | cut -c1-120; python3 near.py $1 8 .8 neck back $2 2>&1 | grep -E "Error|line [0-9]"; }
one w5 sleeve & one i5 waist & wait
python3 -c "
from PIL import Image
L=[Image.open(f'/tmp/nr_{w}.png').convert('RGB') for w in('w5_neck','w5_back','w5_sleeve','i5_neck','i5_back','i5_waist')];W,H=L[0].size
s=Image.new('RGB',(W*3,H*2));[s.paste(x,(i%3*W,i//3*H)) for i,x in enumerate(L)];s.save('/tmp/nr6.png')"
