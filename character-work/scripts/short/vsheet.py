import sys;from PIL import Image,ImageDraw;import glob,os
L=sys.argv[2:] or sorted(glob.glob('/tmp/v1/*.png'));L=[l for l in L if '.tmp' not in l];I=[Image.open(l).convert('RGB').resize((270,480)) for l in L];c=7;r=-(-len(I)//c);S=Image.new('RGB',(270*c,480*r))
for i,(a,l) in enumerate(zip(I,L)):ImageDraw.Draw(a).text((6,6),os.path.basename(l)[:-4],fill='yellow');S.paste(a,(i%c*270,i//c*480))
S.save(sys.argv[1])
