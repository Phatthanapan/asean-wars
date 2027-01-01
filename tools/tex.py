import numpy as np, math, os
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
R=np.random.default_rng(7); O=os.path.join(os.path.dirname(__file__),'../site/assets/')
def noise(n,beta=2.0,lo=1,hi=1e9,seed=0,ax=1,ay=1):
    r=np.random.default_rng(seed); f=np.fft.fft2(r.normal(size=(n,n)))
    k=np.fft.fftfreq(n)*n; q=np.sqrt((k[None]*ax)**2+(k[:,None]*ay)**2); q[0,0]=1
    m=q**(-beta/2)*(q>=lo)*(q<=hi); m[0,0]=0
    x=np.fft.ifft2(f*m).real; x-=x.mean(); return x/x.std()
def n01(x): return np.clip(x*.18+.5,0,1)
def lerp(a,b,t): return np.asarray(a)*(1-t[...,None])+np.asarray(b)*t[...,None]
def save(name,a,q=86): Image.fromarray(np.clip(a,0,255).astype('uint8')).save(O+name+'.jpg',quality=q)
def normal(name,h,s=2.0):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*s; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*s
    v=np.dstack([-gx,gy,np.ones_like(h)]); v/=np.linalg.norm(v,axis=2,keepdims=True)
    save(name+'_n',v*127.5+127.5,88)
def blur(a,s): return nd.gaussian_filter(a,s,mode='wrap')
def blades(n,count,cols,L,W,base,seed,curl=.6,shadow=True):
    r=np.random.default_rng(seed); im=Image.new('RGB',(n,n),base); d=ImageDraw.Draw(im); hi=Image.new('L',(n,n),0); hd=ImageDraw.Draw(hi)
    pat=noise(n,2.6,1,9,seed+1)
    for i in range(count):
        t=i/count; x,y=r.uniform(0,n,2); a=r.uniform(0,6.283); l=r.uniform(*L); w=r.uniform(*W); c=np.array(cols[r.integers(len(cols))],float)
        p=pat[int(y)%n,int(x)%n]; c=c*(.38+.72*t)*(1+.10*p)*r.uniform(.82,1.18)
        pts=[];b=a
        for s in range(5): pts.append((x,y)); x+=math.cos(b)*l/4; y+=math.sin(b)*l/4; b+=r.uniform(-curl,curl)*.5
        for ox in(-n,0,n):
            for oy in(-n,0,n):
                if all(q[0]+ox<-9 or q[0]+ox>n+9 for q in pts) or all(q[1]+oy<-9 or q[1]+oy>n+9 for q in pts): continue
                Q=[(q[0]+ox,q[1]+oy) for q in pts]
                for s in range(4):
                    f=.75+.13*s; d.line(Q[s:s+2],fill=tuple(int(min(255,v*f)) for v in c),width=max(1,round(w*(1-.2*s)))); hd.line(Q[s:s+2],fill=int(255*(.25+.75*t)*f*.85),width=max(1,round(w*(1-.2*s))))
    return np.array(im,float),np.array(hi,float)/255
def stones(n,count,rad,seed,h=None):
    r=np.random.default_rng(seed); H=np.zeros((n,n)); T=np.zeros((n,n)); yy,xx=np.mgrid[0:n,0:n]
    for i in range(count):
        cx,cy=r.integers(0,n,2); R0=rad[0]+(rad[1]-rad[0])*r.random()**3; e=r.uniform(.6,1); a=r.uniform(0,3.14); m=int(R0*1.4)+2
        g=np.arange(-m,m+1); X,Y=np.meshgrid(g,g); u=(X*math.cos(a)+Y*math.sin(a))/R0; v=(-X*math.sin(a)+Y*math.cos(a))/(R0*e)
        q=np.abs(u)**2.5+np.abs(v)**2.5; k=np.sqrt(np.clip(1-q,0,1))*R0
        iy=(cy+g)%n; ix=(cx+g)%n; s=H[np.ix_(iy,ix)]; b=k>s; H[np.ix_(iy,ix)]=np.where(b,k,s); tt=T[np.ix_(iy,ix)]; T[np.ix_(iy,ix)]=np.where(b,r.uniform(.5,1.2),tt)
    return H,T
def ground():
    n=1024
    a,h=blades(n,52000,[(104,124,46),(88,112,40),(124,136,58),(140,142,72),(76,100,36),(150,146,88)],(14,44),(1,3.4),(44,46,22),1)
    save('grass',a); normal('grass',blur(h,.8),1.6)
    f=noise(n,1.9,2,300,5); c=lerp((112,82,52),(166,132,92),n01(f)); g=noise(n,.8,40,400,6); c*=(1+.07*g)[...,None]
    H,T=stones(n,900,(2,11),4); m=(H>.5); c=np.where(m[...,None],np.array([150,132,110])*T[...,None]*(.75+.3*np.clip(H/6,0,1))[...,None],c)
    sh=blur(np.roll(m.astype(float),(2,2),(0,1)),1.5)*(~m); c*=(1-.35*sh)[...,None]; save('dirt',c); normal('dirt',blur(f*.5+g*.10+H*.4,.8),1.0)
    a2,h2=blades(n,30000,[(158,134,84),(134,108,64),(116,92,54),(172,152,102),(104,108,52),(92,72,44)],(10,34),(1,4),(74,58,36),9,1.0)
    a2=a2*.86+c*.14; save('dry',a2); normal('dry',blur(h2,.8),1.5)
    f=noise(n,2.2,2,300,15); c=lerp((78,62,42),(118,98,70),n01(f)); H,T=stones(n,260,(2,7),14); m=H>.5
    c=np.where(m[...,None],np.array([112,100,84])*T[...,None],c); c*=(1+.05*noise(n,.6,60,500,16))[...,None]; save('mud',c); normal('mud',blur(f*.7+H*.4,1),1.0)
def build():
    n=512; yy,xx=np.mgrid[0:n,0:n]
    # planks (horizontal rows)
    rows=6; h=n/rows; r=(yy//h).astype(int); fy=(yy%h)/h; g=noise(n,1.6,1,250,20,.12,1); g2=noise(n,1.2,20,250,21,.06,1)
    off=np.array([.1,.6,.35,.85,.2,.7])[r]; jx=np.abs(((xx/n+off)%1)-.5)*n; tone=np.array([.86,1.05,.94,1.12,.8,1.0])[r]
    gap=np.minimum(np.clip(np.minimum(fy,1-fy)*h/2.2,0,1),np.clip(jx/1.6,0,1))
    c=lerp((74,48,30),(140,98,62),n01(g+g2*.6)); c=c*tone[...,None]*(.25+.75*gap)[...,None]; save('wood',c); normal('wood',blur(gap*2+g2*.18+g*.1,.7),1.4)
    # tiles: overlapping scalloped
    rows,cols=16,16; ch=n/rows; cw=n/cols; H=np.zeros((n,n)); C=np.zeros((n,n)); rr=np.random.default_rng(3).uniform(.72,1.15,(rows+1,cols+1))
    for k in(1,0):
        R_=np.floor(yy/ch-k).astype(int); fy=yy/ch-R_-0; sh=(R_%2)*.5; cx=xx/cw+sh; ci=np.floor(cx).astype(int); fx=cx-ci
        edge=1.32-.32*(np.abs(fx-.5)*2)**2.4; inside=(fy<edge)
        v=.35+.5*np.clip(fy/1.3,0,1)-(np.abs(fx-.5)*2)**6*.18; t=rr[R_%rows,ci%cols]
        H=np.where(inside,v,H) if k==0 else v; C=np.where(inside,t,C) if k==0 else t
        # previous row overlaps on top
    R_=np.floor(yy/ch).astype(int); pr=R_-1; fy=yy/ch-pr; sh=(pr%2)*.5; cx=xx/cw+sh; ci=np.floor(cx).astype(int); fx=cx-ci; ins=fy<1.34-.34*(np.abs(fx-.5)*2)**2.2
    v=.35+.5*fy/1.34-(np.abs(fx-.5)*2)**6*.18; H=np.where(ins,v+.2,H); C=np.where(ins,rr[pr%rows,ci%cols],C)
    ao=np.clip(1-(blur(H,3)-H)*2.6,.35,1.1); w=n01(noise(n,2,1,120,31)); c=np.array([205,196,186])*(C*ao*(.72+.4*w))[...,None]; save('tile',c); normal('tile',blur(H*3,.8),1.3)
    # thatch
    a,h=blades(n,1,[(0,0,0)],(1,2),(1,1.1),(0,0,0),3)
    g=noise(n,1.0,4,260,41,1,.09); g2=noise(n,1.6,2,100,42,1,.2); row=(yy%64)/64; lay=.5+.5*row; jag=noise(n,1,10,200,43,1,.02)*.05; row=((yy/64+jag)%1)
    c=lerp((96,74,46),(196,164,112),n01(g*1.1+g2*.5))*(.45+.62*row**.6)[...,None]; save('thatch',c); normal('thatch',blur(g*.4+row*2.4,.6),1.0)
    # brick
    rows,cols=16,8; bh=n/rows; bw=n/cols; R_=(yy//bh).astype(int); X=xx/bw+(R_%2)*.5; ci=np.floor(X).astype(int); wob=noise(n,1.6,6,120,51)*.8
    dx=np.minimum(X%1,1-X%1)*bw+wob; dy=np.minimum(yy%bh,bh-yy%bh)+wob*.8; e=np.clip((np.minimum(dx,dy)-1.6)/3,0,1); t=np.random.default_rng(5).uniform(.7,1.15,(rows,cols))[R_%rows,ci%cols]
    f=noise(n,1.4,3,250,52); c=lerp((132,70,46),(186,112,78),n01(f))*t[...,None]; c=lerp((138,124,104),(0,0,0),e*0)*(1-e[...,None])*(.75+.1*f)[...,None]+c*e[...,None]; m=np.clip(noise(n,2.4,1,60,53)-.7,0,1); c=c*(1-m[...,None]*.6)+np.array([62,66,44])*m[...,None]*.6
    save('brick',c); normal('brick',blur(e*2.2+f*.16,.8),1.3)
    # plaster
    f=noise(n,2.2,1,250,61); g=noise(n,1.5,3,200,62,1,.12); c=lerp((222,212,192),(244,238,224),n01(f)); st=np.clip(g*.5+f*.4-.35,0,1); c=c*(1-st[...,None]*.42)+np.array([112,104,84])*st[...,None]*.42
    ck=np.clip(1-np.abs(noise(n,2.4,2,60,63))*26,0,1)*(noise(n,2,1,8,64)>.4); c*=(1-.35*ck)[...,None]; save('plaster',c); normal('plaster',blur(f*.2-ck*.7+noise(n,1,20,250,65)*.1,.8),1.0)
    # bark / hide detail (neutral grey)
    g=noise(n,1.5,3,200,71,1,.2); b=np.abs(g)**.6; c=lerp((62,52,42),(140,122,102),np.clip(b*.6,0,1)); save('bark',c); normal('bark',blur(b*1.6,.8),1.5)
    # hide wrinkles: worley edges
    P=np.random.default_rng(8).uniform(0,n,(1500,2)); P9=np.concatenate([P+[i*n,j*n] for i in(-1,0,1) for j in(-1,0,1)]); from scipy.spatial import cKDTree
    q=np.dstack([xx+noise(n,2,2,40,72)*5,yy+noise(n,2,2,40,73)*5]).reshape(-1,2); D,_=cKDTree(P9).query(q,k=2); w=np.clip((D[:,1]-D[:,0])/5,0,1).reshape(n,n); f=noise(n,1.6,3,200,74)
    v=np.clip(150+60*(w-.5)+f*16,0,255); save('hide',np.dstack([v]*3)); normal('hide',blur(w*1.5+f*.25,.8),1.2)
    # water normals: sum of band-limited
    a=noise(n,2.6,3,60,81); b=noise(n,2.2,8,120,82); normal('water',a*1.2+b*.5,1.4)
def rgba(im,name):
    a=np.array(im.convert('RGBA'),float); al=a[...,3:]/255; c=a[...,:3]*al; s=al.copy(); 
    for k in(2,6,18,60): # bleed colour outward
        cb=np.dstack([nd.gaussian_filter(c[...,i],k) for i in range(3)]); sb=nd.gaussian_filter(al[...,0],k)[...,None]; m=s<.02; fill=cb/np.maximum(sb,1e-4); a[...,:3]=np.where(m&(sb>.004),fill,a[...,:3]); s=np.where(m&(sb>.004),1,s)
    Image.fromarray(np.clip(a,0,255).astype('uint8')).save(O+name+'.webp',quality=88,exact=True,alpha_quality=90)
def leaf(d,x,y,a,l,w,c):
    ca,sa=math.cos(a),math.sin(a); up=[];dn=[]
    for i in range(9):
        t=i/8; r=w*math.sin(math.pi*t**.8)*(1-.15*t); px,py=x+ca*l*t,y+sa*l*t; up.append((px-sa*r,py+ca*r)); dn.append((px+sa*r,py-ca*r))
    mid=[(x+ca*l*i/8,y+sa*l*i/8) for i in range(9)]
    k=lambda f:tuple(int(np.clip(v*f,0,255)) for v in c)+(255,)
    d.polygon(up+mid[::-1],fill=k(1.1)); d.polygon(dn+mid[::-1],fill=k(.86)); d.line(mid,fill=k(1.3),width=2)
def foliage():
    S=1024; r=np.random.default_rng(11)
    def cluster(name,cols,num,L,Wd):
        im=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(im)
        for i in range(9):
            a=r.uniform(0,6.28); l=S*r.uniform(.25,.4); d.line([(S/2,S/2),(S/2+math.cos(a)*l,S/2+math.sin(a)*l)],fill=(72,56,38,255),width=7)
        for i in range(num):
            t=i/num; q=S*.42*math.sqrt(r.random())*(1-.25*t); a=r.uniform(0,6.28); x=S/2+math.cos(a)*q; y=S/2+math.sin(a)*q; c=np.array(cols[r.integers(len(cols))],float)*(.42+.62*t)*r.uniform(.85,1.15)
            leaf(d,x,y,a+r.uniform(-1,1),r.uniform(*L),r.uniform(*Wd),c)
        rgba(im.resize((512,512),Image.LANCZOS),name)
    cluster('leaf',[(92,118,44),(76,104,38),(110,132,54),(66,92,36),(128,140,66)],620,(56,104),(13,24))
    cluster('bamboo',[(130,148,62),(108,132,50),(150,158,82),(92,116,46)],420,(90,170),(7,13))
    im=Image.new('RGBA',(512,2048),(0,0,0,0)); d=ImageDraw.Draw(im)   # coconut frond, base at bottom
    for i in range(150):
        t=i/150; y=2010-t*1900; l=230*(math.sin(math.pi*(.12+.86*t)))**.7
        for s in(-1,1):
            c=np.array([(104,126,50),(86,112,42),(126,138,62)][r.integers(3)],float)*r.uniform(.75,1.15); a=-math.pi/2+s*(1.05-.45*t)+r.uniform(-.09,.09); leaf(d,256,y,a,l*r.uniform(.9,1.1),r.uniform(6,9),c)
    d.line([(256,2040),(256,120)],fill=(158,146,84,255),width=9); rgba(im.resize((256,1024),Image.LANCZOS),'frond')
    im=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(im) # sugar-palm fan leaf
    for i in range(46):
        a=-math.pi/2+(i-22.5)/22.5*2.3; c=np.array([(98,120,58),(84,108,50),(120,134,74)][r.integers(3)],float)*r.uniform(.85,1.1); leaf(d,S/2,S*.62,a,S*.46*r.uniform(.92,1.05),21,c)
    d.line([(S/2,S),(S/2,S*.6)],fill=(130,120,70,255),width=16); rgba(im.resize((512,512),Image.LANCZOS),'fan')
    def tuft(name,cols,num,H,w,ear=None):
        im=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(im)
        for i in range(num):
            t=i/num; x=S/2+r.normal()*S*.12; y=S-2; a=-math.pi/2+r.normal()*.28+(x-S/2)/S*.9; l=S*r.uniform(*H); c=np.array(cols[r.integers(len(cols))],float)*(.55+.5*t); b=(1 if a>-math.pi/2 else -1)*r.uniform(.03,.16); N=12
            for s in range(N):
                x2=x+math.cos(a)*l/N; y2=y+math.sin(a)*l/N; f=.45+.65*s/N; d.line([(x,y),(x2,y2)],fill=tuple(int(min(255,v*f)) for v in c)+(255,),width=max(2,int(w*(1-s/N*.8)))); x,y=x2,y2; a+=b*(.4+s/N)
                if ear and s>N*.6 and i%2: 
                    for _ in range(4): ex,ey=x+r.normal()*9,y+r.normal()*9; e=np.array(ear)*r.uniform(.75,1.15); d.ellipse([ex-6,ey-9,ex+6,ey+9],fill=tuple(int(min(255,v)) for v in e)+(255,))
        rgba(im.resize((256,256),Image.LANCZOS),name)
    tuft('tuft',[(112,128,52),(92,114,44),(140,142,76),(158,148,92)],90,(.4,.85),13)
    tuft('rice',[(150,150,62),(172,158,72),(122,138,52)],80,(.6,.92),11,(214,176,88))
    n=256; yy,xx=np.mgrid[0:n,0:n]/n-.5+0; rr=np.hypot(xx,yy)*2; f=n01(noise(n,2.6,2,60,91)); a=np.clip((1-rr)*1.5,0,1)**1.3*np.clip(f*1.7-.2,0,1); v=200+50*f
    Image.fromarray(np.dstack([v,v,v,a*255]).astype('uint8')).save(O+'smoke.webp',quality=85)
ground();build();foliage()
fs=['grass','dirt','dry','mud','wood','tile','thatch','brick','plaster','bark','hide','water_n']; W=Image.new('RGB',(4*300,5*300))
for i,f in enumerate(fs): W.paste(Image.open(O+f+'.jpg').resize((300,300)),(i%4*300,i//4*300))
for i,f in enumerate(['leaf','bamboo','frond','fan','tuft','rice','smoke']):
    im=Image.open(O+f+'.webp').resize((300,300)); W.paste(im,((i%4)*300,(3+i//4)*300),im)
W.save('/tmp/tex.jpg')
