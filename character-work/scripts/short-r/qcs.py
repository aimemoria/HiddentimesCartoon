import json
W={}
for i in(0,14):
    d=json.load(open(f'/tmp/dq{i}.json'));print(d['floor'],d['cup'],d['cupi3'])
    for p,o,mm,f,c in d['over']:
        if mm>W.get((p,o),(0,))[0]:W[p,o]=(mm,f,c)
for k,v in sorted(W.items(),key=lambda x:-x[1][0]):
    if v[0]>4 and 'skirt' not in k[0]:print(k,v)
for k,v in sorted(W.items(),key=lambda x:-x[1][0])[:40]:
    if 'skirt' in k[0] or 'skirt' in k[1]:print('SK',k,v)
