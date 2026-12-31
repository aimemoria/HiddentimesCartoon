import sys,os
from PIL import Image
d,o,*F=sys.argv[1:];F=[f for f in F if os.path.exists(f'{d}/{int(f):04d}.png')];n=3
S=Image.new('RGB',(1920,360*((len(F)+2)//3)))
for i,f in enumerate(F):S.paste(Image.open(f'{d}/{int(f):04d}.png').convert('RGB').resize((640,360),3),(i%3*640,i//3*360))
S.save(o);print(F)
