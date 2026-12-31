import sys;from PIL import Image,ImageDraw,ImageFont
def sheet(rows,out,lab=None,h=420):
    R=[]
    for r in rows:
        L=[Image.open(p).convert('RGB') for p in r];L=[x.resize((int(x.width*h/x.height),h),Image.LANCZOS) for x in L];s=Image.new('RGB',(sum(x.width for x in L),h));x=0
        for i in L:s.paste(i,(x,0));x+=i.width
        R.append(s)
    S=Image.new('RGB',(max(r.width for r in R),h*len(R)));[S.paste(r,(0,i*h)) for i,r in enumerate(R)];S.save(out);print(S.size)
