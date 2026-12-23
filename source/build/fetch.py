"""Download the chosen Poly Haven scans (all CC0) into scans/. Safe to rerun: skips finished files, checks md5."""
import json,os,hashlib,urllib.request
from concurrent.futures import ThreadPoolExecutor
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S=os.path.join(R,'scans'); I=os.path.join(R,'build','ph_index')
MODELS='namaqualand_cliff_01 namaqualand_cliff_02 mountainside namaqualand_boulder_02 namaqualand_boulder_03 namaqualand_boulder_05 namaqualand_boulders_01 namaqualand_rocks_01 modular_industrial_pipes_01 modular_pipes modular_airduct_circular_01 industrial_wall_lamp'.split()
TEX='aerial_rocks_02 cliff_side dry_riverbed_rock concrete_wall_008 blue_metal_plate green_metal_rust'.split()
SKY='belfast_sunset_puresky qwantani_sunset_puresky industrial_sunset_02_puresky rosendal_park_sunset_puresky'.split()
jobs=[]
for n in MODELS+TEX:
    g=json.load(open(f'{I}/{n}.json'))['gltf']['2k']['gltf']
    jobs.append((g,f'{S}/{n}/{n}.gltf')); jobs+=[(v,f'{S}/{n}/{k}') for k,v in g['include'].items()]
for n in SKY: jobs.append((json.load(open(f'{I}/{n}.json'))['hdri']['4k']['hdr'],f'{S}/sky/{n}.hdr'))
def get(j):
    f,p=j; ok=lambda:os.path.exists(p) and hashlib.md5(open(p,'rb').read()).hexdigest()==f['md5']
    if ok(): return 0
    os.makedirs(os.path.dirname(p),exist_ok=True)
    for _ in range(3):
        try:
            b=urllib.request.urlopen(urllib.request.Request(f['url'],headers={'User-Agent':'asset-browser/1.0'}),timeout=90).read(); open(p,'wb').write(b)
            if ok(): return len(b)
        except Exception as e: err=e
    print('FAILED',p); return 0
with ThreadPoolExecutor(8) as x: n=sum(x.map(get,jobs))
print(len(jobs),'files,',round(n/1e6),'MB new')
