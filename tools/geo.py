# สร้างข้อมูลโลกจริง: ชายฝั่ง+ทะเลสาบ+แม่น้ำ (Natural Earth 10m), ความสูง (AWS Terrain Tiles), ภาพโลก (NASA Blue Marble)
import json,os,sys,math,numpy as np; from PIL import Image; from shapely.geometry import shape,LineString
G=sys.argv[1] if len(sys.argv)>1 else '/tmp/geo'; O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../site/assets/'); J=lambda n:json.load(open(f'{G}/{n}'))['features']
def enc(c): # พิกัด 1/100 องศา เก็บเป็นผลต่าง
    q=[(round(x*100),round(y*100)) for x,y in c]; o=[q[0][0],q[0][1]]
    for a,b in zip(q,q[1:]):
        if a!=b: o+=[b[0]-a[0],b[1]-a[1]]
    return o
def polys(fs,tol,amin):
    o=[]
    for f in fs:
        g=shape(f['geometry']); 
        for p in (g.geoms if hasattr(g,'geoms') else [g]):
            if p.area<amin: continue
            s=p.simplify(tol)
            for q in (s.geoms if hasattr(s,'geoms') else [s]):
                if q.is_empty: continue
                for r in [q.exterior,*q.interiors]:
                    e=enc(r.coords)
                    if len(e)>=8: o.append(e)
    return o
land=polys(J('ne_10m_land.geojson'),.02,.004); lake=polys(J('ne_10m_lakes.geojson'),.02,.03); riv=[]
for f in J('ne_10m_rivers_lake_centerlines.geojson'):
    sr=f['properties']['scalerank']
    if sr>7 or not f['geometry']: continue
    g=shape(f['geometry'])
    for l in (g.geoms if hasattr(g,'geoms') else [g]): riv.append([sr,*enc(l.simplify(.02).coords)])
ne={}; 
for f in J('ne_10m_populated_places_simple.geojson'): p=f['properties']; ne.setdefault(p['iso_a2'],[]).append((p['name'],p['nameascii'],p['longitude'],p['latitude']))
gn={}
for c in json.load(open(f'{G}/np/package/cities.json')): gn.setdefault(c['country'],[]).append((c['name'],c['name'],float(c['lng']),float(c['lat'])))
import unicodedata; nz=lambda s:''.join(ch for ch in unicodedata.normalize('NFD',s.lower()) if ch.isalnum())
C=[];bad=0
for L in open(os.path.dirname(os.path.abspath(__file__))+'/cities.txt'):
    if L[0]=='#' or not L.strip(): continue
    th,en,cc,x,y,r,n=L.rstrip('\n').split('|'); x=float(x);y=float(y); near=[(math.hypot((q[2]-x)*math.cos(math.radians(y)),q[3]-y),q) for src in(gn,ne) for q in src.get(cc,[])]; m=[t for t in near if nz(en) in(nz(t[1][0]),nz(t[1][1])) or nz(t[1][0]).startswith(nz(en))]; b=min(m,default=(99,0),key=lambda t:t[0]); 
    if b[0]>.12: bad+=1; print('ตรวจ',th,en,round(b[0],2),'ใกล้สุด',[ (round(t[0],2),t[1][0]) for t in sorted(near,key=lambda t:t[0])[:2]])
    C.append([th,round(x,2),round(y,2),int(r),1 if n=='n' else 0])
print(len(C),'เมือง ไม่ตรงชื่อ',bad,'| land',len(land),sum(map(len,land))//2,'lake',len(lake),'riv',len(riv),sum(map(len,riv))//2)
json.dump(dict(land=land,lake=lake,riv=riv,city=C),open(O+'world.json','w'),separators=(',',':'),ensure_ascii=False)
# ความสูง mercator -> equirect 2048x1024
E_=np.zeros((4096,4096),np.float32)
for i in range(16):
    for j in range(16): a=np.asarray(Image.open(f'{G}/t/{i}_{j}.png').convert('RGB')).astype(np.float32); E_[j*256:j*256+256,i*256:i*256+256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
from scipy.ndimage import map_coordinates,gaussian_filter
W,Hh=2048,1024; lat=np.radians(90-(np.arange(Hh)+.5)*180/Hh); my=(1-np.log(np.tan(np.pi/4+np.clip(lat,-1.48,1.48)/2))/np.pi)/2*4096-.5; X,Y=np.meshgrid((np.arange(W)+.5)*2-.5,my); e=map_coordinates(gaussian_filter(E_,1),[Y,X],order=1,mode='nearest'); v=np.clip(np.sqrt(np.clip(e,0,6400)/6400)*255,0,255).astype('uint8'); Image.fromarray(v).convert('RGB').save(O+'elev.webp',lossless=True,quality=100,method=6); v.tofile('/tmp/geo/elev.bin')
m=Image.open(f'{G}/earth-blue-marble.jpg').convert('RGB'); m.save(O+'earth.webp',quality=72); s=np.minimum(np.asarray(m.resize((1024,512),Image.LANCZOS))//8*8+4,255).astype('uint8'); Image.fromarray(s).save(O+'biome.webp',lossless=True,quality=100,method=6); s.tofile('/tmp/geo/bio.bin')
for f in('world.json','elev.webp','biome.webp','earth.webp'): print(f,os.path.getsize(O+f))
m.crop((0,200,4096,1750)).resize((480,182),Image.LANCZOS).save(O+'earthmini.webp',quality=70)
