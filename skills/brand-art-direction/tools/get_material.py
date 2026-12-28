"""Fetch scanned surfaces from Poly Haven (CC0, free for any use). Ask the owner of the project before downloading.
python3 get_material.py rough_linen oak_veneer_05 ...     into ART_MATERIALS (default ~/art-materials)"""
import json, os, sys, urllib.request
D=os.environ.get('ART_MATERIALS',os.path.expanduser('~/art-materials')); os.makedirs(D,exist_ok=True)
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'material-fetch/1.0'}),timeout=60).read()
for n in sys.argv[1:]:
    f=json.loads(get('https://api.polyhaven.com/files/'+n))
    for ours,theirs in(('Diffuse',('Diffuse','diffuse')),('Rough',('Rough','rough')),('Displacement',('Displacement','displacement'))):
        k=next((t for t in theirs if t in f),None)
        if not k: print(n,'has no',ours); continue
        open(os.path.join(D,f'{n}_{ours}.jpg'),'wb').write(get(f[k]['2k']['jpg']['url']))
    print(n,'ok')
