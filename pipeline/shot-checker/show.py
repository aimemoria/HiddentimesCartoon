import json,sys
for n in sys.argv[1:]:
    r=json.load(open(n+'.rep'));print(n,r['verdict'],*[(f['level'],f['check'],f['frames'],f['finding']) for f in r['findings']],sep='\n ');print('  ',json.dumps({k:v for k,v in r['measured'].items() if k!='floor_path'}))
