import numpy as np, math, os, json, struct, sys
from skimage.measure import marching_cubes
import fast_simplification as fs
from scipy.spatial import cKDTree
O=os.path.join(os.path.dirname(__file__),'../site/assets/')
V=lambda *a:np.array(a,float)
SKIN=(.50,.30,.19); HAIR=(.035,.028,.024); GOLD=(.86,.58,.20); STEEL=(.60,.61,.62); WOODC=(.26,.15,.08); BRONZE=(.52,.36,.17); WHITE=(.80,.75,.66); LEATH=(.24,.13,.07)
SK=[SKIN,(.62,.42,.32),(.60,.40,.28)]
class M:
    def __init__(s,bones): s.p=[]; s.x=[]; s.paint=[]; s.b=bones; s.heads=[]
    def cone(s,a,b,r1,r2,c,bone,team=0,k=.02,met=0,ro=.75,fold=0,sq=None):
        s.p.append(dict(t='c',a=V(*a),b=V(*b),r1=r1,r2=r2,c=c,bone=bone,team=team,k=k,met=met,ro=ro,fold=fold,sq=sq))
    def ell(s,c0,r,c,bone,team=0,k=.02,met=0,ro=.75,rot=None,fold=0): s.p.append(dict(t='e',o=V(*c0),r=V(*r),c=c,bone=bone,team=team,k=k,met=met,ro=ro,rot=rot,fold=fold))
    def dot(s,c0,r,c,met=0,ro=.4,team=0): s.paint.append((V(*c0),r,c,met,ro,team))
    def d(s,q,P):
        if q['t']=='c':
            pa=P-q['a']; ba=q['b']-q['a']; h=np.clip(pa@ba/(ba@ba),0,1); v=pa-h[:,None]*ba
            if q['sq'] is not None: v=v/np.array(q['sq'])
            r=np.linalg.norm(v,axis=1)-(q['r1']+(q['r2']-q['r1'])*h)
        else:
            v=P-q['o']
            if q['rot'] is not None: v=v@q['rot']
            kk=np.linalg.norm(v/q['r'],axis=1); k2=np.linalg.norm(v/q['r']**2,axis=1)+1e-9; r=kk*(kk-1)/k2
        if q['fold']: r=r-q['fold']*np.sin(np.arctan2(P[:,0]-(q['a'][0] if q['t']=='c' else q['o'][0]),P[:,2]-(q['a'][2] if q['t']=='c' else q['o'][2]))*9+P[:,1]*14)
        return r
    def f(s,P):
        o=None
        for q in s.p:
            e=s.d(q,P)
            if o is None: o=e
            else:
                k=q['k']; h=np.clip(k-np.abs(o-e),0,None)/k; o=np.minimum(o,e)-h*h*k*.25
        return o
    def add(s,v,f,c,bone,team=0,met=0,ro=.6,smooth=True,n=None):
        v=np.asarray(v,float); f=np.asarray(f,int)
        if not smooth: v=v[f].reshape(-1,3); f=np.arange(len(v)).reshape(-1,3)
        n=nrm(v,f); s.x.append((v,f,n,c,bone,team,met,ro))
    def box(s,o,h,c,bone,R=None,**k):
        v=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)],float)*h
        if R is not None: v=v@R.T
        F=[(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)]; s.add(v+V(*o),F,c,bone,smooth=False,**k)
    def tube(s,pts,rad,c,bone,n=7,flat=1,up=(0,1,0),**k):
        pts=np.array(pts,float); L=len(pts); v=[];F=[]
        for i in range(L):
            t=pts[min(i+1,L-1)]-pts[max(i-1,0)]; t/=np.linalg.norm(t)+1e-9; u=np.cross(up,t); 
            if np.linalg.norm(u)<1e-3: u=np.cross((1,0,0),t)
            u/=np.linalg.norm(u); w=np.cross(t,u)
            for j in range(n): a=2*math.pi*j/n; v.append(pts[i]+rad[i]*(math.cos(a)*u*flat+math.sin(a)*w))
        for i in range(L-1):
            for j in range(n): a=i*n+j; b=i*n+(j+1)%n; F+=[(a,b,b+n),(a,b+n,a+n)]
        v+= [pts[0],pts[-1]]; e=len(v)
        for j in range(n): F+=[(e-2,(j+1)%n,j),(e-1,(L-1)*n+j,(L-1)*n+(j+1)%n)]
        s.add(v,F,c,bone,**k)
    def lathe(s,o,prof,c,bone,n=14,R=None,**k):
        v=[];F=[]
        for r,y in prof:
            for j in range(n): a=2*math.pi*j/n; v.append((r*math.sin(a),y,r*math.cos(a)))
        for i in range(len(prof)-1):
            for j in range(n): a=i*n+j; b=i*n+(j+1)%n; F+=[(a,b,b+n),(a,b+n,a+n)]
        v=np.array(v,float)
        if R is not None: v=v@R.T
        s.add(v+V(*o),F,c,bone,**k)
    def bake(s,name,res,tris,aoS):
        parts=[]
        if s.p:
            lo=np.min([np.minimum(q['a']-q['r1'],q['b']-q['r2']) if q['t']=='c' else q['o']-q['r'].max() for q in s.p],0)-res*3
            hi=np.max([np.maximum(q['a']+q['r1'],q['b']+q['r2']) if q['t']=='c' else q['o']+q['r'].max() for q in s.p],0)+res*3
            ax=[np.arange(lo[i],hi[i],res) for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); vol=s.f(G.reshape(-1,3)).reshape(G.shape[:3])
            v,f,_,_=marching_cubes(vol,0,spacing=(res,)*3); v=v+lo; f=f[:,::-1]
            if np.einsum('ij,ij->i',np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),v[f[:,0]]).sum()<0: f=f[:,::-1]
            if len(f)>tris: v,f=fs.simplify(v.astype('float32'),f.astype('int32'),target_count=tris,agg=3); v=v.astype(float)
            e=res*.7; n=np.stack([s.f(v+np.eye(3)[i]*e)-s.f(v-np.eye(3)[i]*e) for i in range(3)],-1); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
            D=np.stack([s.d(q,v) for q in s.p],1); c=np.array([q['c'] for q in s.p]); 
            W=np.exp(-(D-D.min(1,keepdims=True))/(res*.45)); W/=W.sum(1,keepdims=True); hard=D.argmin(1)
            sf=np.stack([W@np.array([float(q['c'] in SK) for q in s.p]),W@np.array([float(q.get('hide',0)) for q in s.p])],1); tq=np.array([q['team'] for q in s.p],float); Wn=W*(tq<.9)+1e-7*(tq<.9); col=(Wn/Wn.sum(1,keepdims=True))@c; team=np.where(tq[hard]==.25,.25,np.clip(W@(tq>.9),0,1)); team=np.where((tq[hard]!=.25)&(team<.02),0,team); met=np.array([q['met'] for q in s.p])[hard]; ro=W@np.array([q['ro'] for q in s.p])
            for (o,r,cc,m,rr,tm) in s.paint:
                k=np.linalg.norm(v-o,axis=1)<r; col[k]=cc; met[k]=m; ro[k]=rr; team[k]=tm
            nb=len(s.b); BW=np.zeros((len(v),nb)); W2=np.exp(-(D-D.min(1,keepdims=True))/(res*1.6))
            for i,q in enumerate(s.p): BW[:,q['bone']]+=W2[:,i]
            parts.append((v,f,n,col,team,met,ro,BW,sf))
        for (v,f,n,c,b,t,m,r) in s.x:
            BW=np.zeros((len(v),len(s.b))); BW[:,b]=1; L=len(v); parts.append((v,f,n,np.tile(c,(L,1)).astype(float),np.full(L,t,float),np.full(L,m,float),np.full(L,r,float),BW,np.zeros((L,2))))
        off=0; F=[]
        for p in parts: F.append(p[1]+off); off+=len(p[0])
        v,n,col,team,met,ro,BW,sf=[np.concatenate([p[i] for p in parts]) for i in(0,2,3,4,5,6,7,8)]; F=np.concatenate(F)
        ao=np.ones(len(v))
        if s.p:
            for d,w in((.12,.5),(.3,.35),(.7,.25)): dd=d*aoS; ao-=w*np.clip(1-np.clip(s.f(v+n*dd),0,None)/dd,0,1)
        ao*=.72+.28*np.clip((v[:,1]-v[:,1].min())/(.5*aoS),0,1); ao=np.clip(ao,.18,1)
        ix=np.argsort(-BW,1)[:,:2]; bw=np.take_along_axis(BW,ix,1); bw/=bw.sum(1,keepdims=True)
        OUT[name]=dict(v=v,f=F,n=n,col=col,team=team,ao=ao,met=met,ro=ro,ix=ix,bw=bw,sf=sf,heads=s.heads,bones=s.b); print(name,len(v),len(F))
def nrm(v,f):
    n=np.zeros_like(v); q=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for i in range(3): np.add.at(n,f[:,i],q)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def rx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
OUT={}
HB=[('hips',-1,(0,.95,0)),('head',0,(0,1.46,0)),('uaR',0,(-.2,1.40,0)),('faR',2,(-.27,1.13,0)),('uaL',0,(.2,1.40,0)),('faL',4,(.27,1.13,0)),('thR',0,(-.095,.92,0)),('shR',6,(-.11,.50,0)),('thL',0,(.095,.92,0)),('shL',8,(.11,.50,0)),('wpn',3,(-.31,.87,.03))]
LS=('doub','plate','brig','robe','turk')
def human(m,T=None,bm=None,top='bare',legs='jong',seat=False,armR=None,armL=None,skin=SKIN,heads=None,topc=(.5,.1,.08),legc=(.3,.1,.08),nohead=False):
    """T: transform point, bm: bone map list"""
    T=T or (lambda p:V(*p)); bm=bm or list(range(11)); C=lambda a,b,*r,**k:m.cone(T(a),T(b),*r,**k)
    tb=dict(bare=(skin,0),tunic=((.62,.62,.62),1),vest=((.55,.55,.55),1),plate=((.35,.35,.36),0),lam=((.10,.09,.09),0),doub=((.22,.17,.13),0),brig=((.60,.60,.60),1),oke=((.060,.056,.062),0),robe=((.60,.60,.60),1),turk=((.46,.07,.05),0),mail=((.33,.33,.34),0))[top]; tc,tt=tb; met=.9 if top=='plate' else 0; tro=.38 if top=='plate' else .8
    fd=.004 if top in('tunic','vest','doub','robe','turk') else 0; ft=dict(met=met,ro=tro,fold=fd)
    C((0,1.0,0),(0,1.14,.01),.125,.118,c=tc,bone=bm[0],team=tt,k=.06,sq=(1.12,1,.85),**ft)
    C((-.075,1.30,.01),(.075,1.30,.01),.128,.128,c=tc,bone=bm[0],team=tt,k=.08,**ft); C((0,1.12,.01),(0,1.28,.015),.115,.13,c=tc,bone=bm[0],team=tt,k=.06,sq=(1.15,1,.88),**ft)
    C((-.17,1.395,0),(.17,1.395,0),.066,.066,c=tc,bone=bm[0],team=tt,k=.06,**ft)
    if top in('bare','vest'):
        for x in(-1,1): m.ell(T((x*.060,1.318,.088)),(.064,.046,.034),tc,bm[0],team=tt,k=.035,ro=tro); m.ell(T((x*.205,1.388,.0)),(.060,.062,.060),skin,bm[2] if x<0 else bm[4],k=.04,ro=.6); m.ell(T((x*.07,1.335,-.09)),(.06,.08,.035),tc,bm[0],team=tt,k=.04,ro=tro)
        for y in(1.215,1.16): C((-.022,y,.108),(.022,y,.108),.020,.020,c=tc,bone=bm[0],team=tt,k=.03,ro=tro)
    C((0,1.42,-.005),(0,1.52,.012),.055,.05,c=skin,bone=bm[1],k=.03,ro=.6)
    # head
    hc=T((0,1.64,0)); m.heads.append([float(x) for x in hc]+[float(np.linalg.norm(T((0,1.74,0))-hc)/.1)])
    hd=bm[1]; m.ell(T((0,1.64,.012)),(.078,.105,.095),skin,hd,k=.03,ro=.55); C((0,1.575,.045),(0,1.60,.03),.045,.06,c=skin,bone=hd,k=.03,ro=.55); m.ell(T((0,1.63,.108)),(.014,.024,.018),skin,hd,k=.02,ro=.55)
    for x in(-.08,.08): m.ell(T((x,1.63,.0)),(.012,.028,.018),skin,hd,k=.01,ro=.6)
    for x in(-.03,.03): m.dot(T((x,1.65,.10)),.0135,(.03,.02,.02),ro=.2)
    m.ell(T((0,1.675,-.018)),(.087,.092,.095),HAIR,hd,k=.01,ro=.5)
    # arms
    for sd,ub,fb,ov in((-1,bm[2],bm[3],armR),(1,bm[4],bm[5],armL)):
        s0,e,h=((sd*.2,1.40,0),(sd*.27,1.13,0),(sd*.31,.87,.03)) if ov is None else ov
        sl=top in('tunic','doub','lam','brig','oke','robe','turk','mail'); cc,tm=(tc,tt) if sl or top=='plate' else (skin,0)
        if top=='plate': cc,tm=(.45,.12,.08),0
        mid=tuple(np.array(s0)*.4+np.array(e)*.6); C(s0,mid,.062 if sl else .055,.052 if sl else .044,c=cc,bone=ub,team=tm,k=.04,fold=fd); C(mid,e,.046,.04,c=cc if top in LS else skin,bone=ub,team=tm if top in LS else 0,k=.03,ro=.6)
        C(e,h,.042,.029,c=cc if top in LS else skin,bone=fb,team=tm if top in LS else 0,k=.03,ro=.6); d=np.array(h)-np.array(e); d/=np.linalg.norm(d); m.ell(T(tuple(np.array(h)+d*.045)),(.034,.045,.034),skin,fb,k=.02,ro=.6)
        if top in('bare','vest'): C(tuple(np.array(e)*.75+np.array(h)*.25-d*.02),tuple(np.array(e)*.75+np.array(h)*.25+d*.02),.045,.045,c=GOLD,bone=fb,met=.9,ro=.35,k=.004)
    # legs
    lc=legc; lt=0
    for sd,tb_,sb in((-1,bm[6],bm[7]),(1,bm[8],bm[9])):
        if seat: hp,kn,an=(sd*.10,.95,.0),(sd*.36,.80,.26),(sd*.42,.42,.12)
        else: hp,kn,an=(sd*.095,.92,0),(sd*.11,.50,.012),(sd*.115,.09,-.02)
        hp,kn,an=[np.array(q) for q in(hp,kn,an)]; w=.112 if legs in('jong','puff') else .095; kr=dict(jong=.088,puff=.105,pants=.075,long=.082)[legs]
        C(hp,hp*.12+kn*.88,w,kr,c=lc,bone=tb_,team=lt,k=.05,fold=.006,ro=.85); C(kn,an,.052,.034,c=skin if legs in('jong',) else ((.12,.09,.07) if legs=='puff' else lc),bone=sb,k=.03,ro=.65)
        if legs in('jong','puff'): m.ell(T(tuple(kn*.8+an*.2+V(0,0,-.018))),(.046,.09,.05),skin if legs=='jong' else (.12,.09,.07),sb,k=.03,ro=.65)
        if legs in('pants','long'): C(kn,kn*.15+an*.85,.07,.05,c=lc,bone=sb,k=.03,fold=.004,ro=.85)
        C(an+V(0,-.035,-.02),an+V(0,-.055,.14),.036,.03,c=skin if legs!='puff' else (.09,.06,.045),bone=sb,k=.03,ro=.7)
    # sash (team)
    C((-.03,1.02,0),(.03,1.02,0),.142,.142,c=(.7,.7,.7),bone=bm[0],team=1,k=.01,sq=(1.05,.42,.92),fold=.004,ro=.85)
    if not seat: C((.02,1.0,.125),(.03,.70,.135),.05,.04,c=(.7,.7,.7),bone=bm[0],team=1,k=.01,sq=(1,1,.4),fold=.004,ro=.85)
    if top=='bare' and not seat and armR is None:
        for x,ub in((-1,bm[2]),(1,bm[4])): C((x*.222,1.33,0),(x*.232,1.285,0),.064,.060,c=(.7,.7,.7),bone=ub,team=1,k=.008,fold=.003,ro=.85)
    if top=='lam':
        for y in(1.34,1.27,1.20,1.13): C((-.05,y,0),(.05,y,.01),.150,.150,c=(.30,.04,.035),bone=bm[0],k=.004,sq=(1.03,.16,.92),ro=.35,met=.15)
        for a in range(7): t=a/7*6.283; m.box(T((math.sin(t)*.165,.89,math.cos(t)*.14)),(.055,.11,.012),(.09,.08,.08),bm[0],R=ry(t),ro=.4,met=.2)
def sword(m,b,o,L=.72,w=.022,curve=.06,c=STEEL,hl=.16,R=None):
    R=np.eye(3) if R is None else R; o=V(*o); N=7; v=[];F=[]
    for i in range(N):
        t=i/(N-1); z=hl*.5+t*L; y=curve*t*t; ww=w*(1+.45*math.sin(t*2.6))*(1 if t<.86 else (1-t)/.14+.05); th=.005*(1-t*.5)
        v+=[(0,y+ww,z),(th,y,z),(0,y-ww,z),(-th,y,z)]
    for i in range(N-1):
        for j in range(4): a=i*4+j; q=i*4+(j+1)%4; F+=[(a,q,q+4),(a,q+4,a+4)]
    m.add(np.array(v)@R.T+o,F,c,b,met=.95,ro=.28,smooth=False)
    m.tube([o+R@V(0,0,-hl*.5),o+R@V(0,0,hl*.5)],[.016,.016],(.08,.03,.02),b,n=6); m.tube([o+R@V(0,0,hl*.48),o+R@V(0,0,hl*.56)],[.034,.034],GOLD,b,n=8,met=.9,ro=.35)
def pole(m,b,o,L,back=.7,tip='spear',R=None):
    R=np.eye(3) if R is None else R; o=V(*o); P=lambda z,x=0,y=0:o+R@V(x,y,z); m.tube([P(-back),P(L-back)],[.015,.013],(.20,.10,.05),b,n=6,ro=.5)
    e=L-back; m.tube([P(e-.05),P(e+.02)],[.022,.018],GOLD,b,n=7,met=.9,ro=.35)
    if tip=='spear': m.tube([P(e+.02),P(e+.10),P(e+.34)],[.012,.034,.002],STEEL,b,n=4,flat=.28,met=.95,ro=.25,smooth=False); m.tube([P(e-.03),P(e-.10,0,-.03),P(e-.24,0,-.05)],[.02,.045,.01],(.7,.7,.7),b,n=6,team=1)
    else: sword(m,b,P(e),L=.62,w=.035,curve=.16,hl=.06,R=R)
def musket(m,b,o,R=None):
    R=np.eye(3) if R is None else R; o=V(*o); P=lambda z,y=0,x=0:o+R@V(x,y,z)
    m.tube([P(-.02,.02),P(1.05,.02)],[.017,.012],(.22,.22,.23),b,n=7,met=.9,ro=.4); m.tube([P(-.34,-.10),P(-.18,-.05),P(0,0),P(.85,.0)],[.045,.032,.026,.016],(.24,.12,.06),b,n=6,ro=.45)
    m.box(P(.02,.03,-.03),(.01,.02,.05),BRONZE,b,R=R,met=.9,ro=.4); m.tube([P(.0,.05,-.03),P(-.05,.09,-.03)],[.006,.008],BRONZE,b,n=5,met=.8)
def bow(m,b,o,h=.62):
    o=V(*o); pts=[o+V(0,-.24*(math.cos(a)-1)*-1+0,h*math.sin(a)) for a in np.linspace(-1.45,1.45,9)]; pts=[V(p[0],o[1]+(o[1]-p[1]),p[2]) for p in pts]; m.tube(pts,[.006,.012,.016,.018,.02,.018,.016,.012,.006],(.30,.15,.07),b,n=6,ro=.4)
    m.tube([pts[0],pts[-1]],[.0035,.0035],(.8,.75,.6),b,n=3)
def shield(m,b,o,kind):
    if kind=='round':
        r=.30; m.lathe(o,[(.0,.09),(.07,.085),(.09,.055),(r*.7,.04),(r,.0),(r+.012,-.012),(r,-.02),(0,-.01)],(.7,.7,.7),b,n=18,R=rz(-math.pi/2),team=1,ro=.45)
        m.lathe(V(*o)+V(.004,0,0),[(.0,.105),(.06,.098),(.078,.07),(.08,.05)],GOLD,b,n=14,R=rz(-math.pi/2),met=.9,ro=.3); m.lathe(V(*o),[(r-.02,.018),(r+.016,.002),(r+.016,-.022),(r-.02,-.025)],GOLD,b,n=18,R=rz(-math.pi/2),met=.9,ro=.35)
    else:
        N=6; v=[];F=[]
        for i in range(N):
            for j in range(5): a=(j/4-.5)*1.3; y=(i/(N-1)-.5)*1.0; v.append((.26*math.cos(a)-.2,y,.26*math.sin(a)*(1 if i<N-1 else .75)))
        for i in range(N-1):
            for j in range(4): a=i*5+j; F+=[(a,a+5,a+6),(a,a+6,a+1),(a,a+6,a+5),(a,a+1,a+6)]
        m.add(np.array(v)+V(*o),F,(.55,.55,.55),b,team=1,ro=.5)
        for y in(-.42,0,.42): m.box(V(*o)+V(.062,y,0),(.006,.025,.13),GOLD,b,met=.9,ro=.35)
W=(-.31,.83,.03) # hand point (weapon along +z)
def head(kind,m,T=None,b=1):
    T=T or (lambda p:V(*p))
    def H(prof,c,o=(0,0,0),**k): m.lathe(T(o),prof,c,b,n=16,**k)
    if kind=='ayut': H([(.092,1.70),(.098,1.715),(.096,1.735),(.085,1.745)],(.7,.7,.7),team=1,ro=.8); m.tube([T((.0,1.72,-.09)),T((.04,1.66,-.13)),T((.05,1.55,-.13))],[.02,.025,.012],(.7,.7,.7),b,n=5,team=1)
    if kind=='kub': H([(.21,1.695),(.17,1.735),(.10,1.80),(.03,1.86),(.0,1.875)],(.52,.38,.20),ro=.7); H([(.0,1.74),(.10,1.73),(.21,1.694)],(.25,.17,.09),ro=.9); H([(.105,1.797),(.112,1.80),(.09,1.822)],(.7,.7,.7),team=1)
    if kind=='burma': H([(.095,1.69),(.112,1.71),(.112,1.74),(.09,1.765),(.05,1.77)],(.78,.72,.62),ro=.85); H([(.0,1.86),(.032,1.85),(.04,1.82),(.03,1.79),(.04,1.76)],HAIR,o=(.03,0,-.01)); m.tube([T((.09,1.73,.03)),T((.14,1.78,.0)),T((.13,1.84,-.03))],[.02,.028,.008],(.7,.7,.7),b,n=5,team=1)
    if kind=='khmer': H([(.09,1.69),(.097,1.70),(.097,1.725),(.088,1.735)],GOLD,met=.85,ro=.35); H([(.055,1.75),(.05,1.79),(.03,1.82),(.0,1.83)],HAIR,o=(0,0,-.03)); H([(.045,1.765),(.05,1.77),(.045,1.78)],(.7,.7,.7),o=(0,0,-.03),team=1)
    if kind=='lao': H([(.093,1.68),(.115,1.70),(.118,1.735),(.10,1.765),(.06,1.775),(0,1.77)],(.7,.7,.7),team=1,ro=.9); H([(.114,1.712),(.121,1.718),(.119,1.727)],(.8,.74,.6))
    if kind=='morion':
        H([(.10,1.68),(.105,1.72),(.095,1.77),(.06,1.82),(0,1.835)],(.46,.46,.47),met=.95,ro=.32); N=14; v=[];F=[]
        for i in range(N): a=i/(N-1)*math.pi*2; c,s_=math.cos(a),math.sin(a); y=1.69+.05*c*c*(1 if c>0 else .8); v+=[(s_*.10,1.695,c*.10),(s_*.15,y,c*.20)]
        for i in range(N-1): a=2*i; F+=[(a,a+1,a+3),(a,a+3,a+2),(a,a+3,a+1),(a,a+2,a+3)]
        m.add(np.array([T(p) for p in v]),F,(.46,.46,.47),b,met=.95,ro=.35); m.tube([T((0,1.79,.10)),T((0,1.87,.04)),T((0,1.88,-.03)),T((0,1.79,-.10))],[.012,.03,.03,.012],(.46,.46,.47),b,n=6,flat=.3,met=.95,ro=.35); m.tube([T((.04,1.80,-.08)),T((.06,1.9,-.14)),T((.06,1.86,-.24))],[.012,.03,.008],(.7,.7,.7),b,n=6,team=1)
    if kind=='jingasa': H([(.20,1.685),(.15,1.735),(.06,1.80),(0,1.82)],(.05,.045,.045),ro=.25,met=.3); H([(0,1.74),(.20,1.684)],(.2,.03,.03)); H([(.075,1.79),(.08,1.795),(.05,1.812)],GOLD,met=.9,ro=.3)
    if kind=='chief': H([(.095,1.69),(.10,1.71),(.09,1.75),(.055,1.78),(.05,1.80),(.03,1.86),(.012,1.95),(0,2.0)],GOLD,met=.95,ro=.28); H([(.097,1.70),(.106,1.71),(.10,1.72)],(.45,.02,.03),ro=.2)
def kitbits(m,name):
    """เข็มขัด สร้อย ฝักดาบ ถุงกระสุน"""
    a=np.linspace(0,2*math.pi,15); m.tube([(math.sin(t)*.158,1.035,math.cos(t)*.128) for t in a],[.016]*15,LEATH,0,n=4,ro=.45); m.box((0,1.035,.135),(.026,.022,.008),GOLD,0,met=.9,ro=.3)
    if name in('sword','sword2','bow'): a=np.linspace(-2.1,2.1,11); m.tube([(math.sin(t)*.088,1.435-.055*max(0,math.cos(t)),.012+.098*math.cos(t)) for t in a],[.010]*11,GOLD,0,n=4,met=.9,ro=.3)
    if name in('sword','jap','sword2'): m.tube([(.155,1.06,.10),(.185,.90,-.16),(.195,.72,-.42)],[.024,.022,.010],(.10,.03,.02),0,n=6,ro=.3); m.tube([(.155,1.06,.10),(.158,1.045,.075)],[.028,.028],GOLD,0,n=6,met=.9,ro=.3)
    if name in('gun','port'): m.box((.15,.985,.02),(.035,.045,.05),LEATH,0,ro=.5); m.tube([(-.17,1.0,.0),(-.20,.90,.05)],[.03,.008],(.45,.38,.26),0,n=6,ro=.4)
def units():
  for R,q,sx in((2700,.0115,''),(1150,.0135,'_l')):
    def mk(name,fn,**k):
        m=M(HB); human(m,**k); fn(m); kitbits(m,name); m.bake(name+sx,q,R,1)
    mk('sword',lambda m:(sword(m,10,W),shield(m,5,(.37,.93,.05),'round')),top='bare')
    mk('sword2',lambda m:(sword(m,10,W),sword(m,5,(.31,.83,.03))),top='bare')
    mk('spear',lambda m:pole(m,10,W,2.5,back=.95),top='tunic')
    def bw(m): bow(m,5,(.315,.82,.06)); m.tube([(-.05,1.06,-.16),(.10,1.46,-.17)],[.045,.055],(.28,.14,.07),0,n=8); [m.tube([(.08+i*.012,1.40,-.17+.01*(i%2)),(.12+i*.012,1.58,-.18)],[.004,.014],(.85,.8,.7),0,n=4) for i in range(4)]
    mk('bow',bw,top='vest')
    mk('gun',lambda m:(musket(m,10,W),m.tube([(-.12,1.38,.10),(.02,1.2,.14),(.13,1.05,.12)],[.018,.018,.018],LEATH,0,n=5),[m.tube([(-.08+i*.05,1.30-i*.055,.142),(-.08+i*.05,1.23-i*.055,.15)],[.014,.014],(.3,.18,.09),0,n=5) for i in range(4)]),top='tunic')
    def xb(m): m.tube([V(*W)+V(0,.02,-.3),V(*W)+V(0,.02,.45)],[.03,.02],(.26,.14,.07),10,n=6); m.tube([V(*W)+V(-.36,.03,.26),V(*W)+V(-.2,.03,.38),V(*W)+V(0,.03,.42),V(*W)+V(.2,.03,.38),V(*W)+V(.36,.03,.26)],[.008,.014,.018,.014,.008],(.18,.09,.04),10,n=6); m.tube([V(*W)+V(-.36,.03,.26),V(*W)+V(0,.035,.06),V(*W)+V(.36,.03,.26)],[.003]*3,(.8,.75,.6),10,n=3); m.tube([(-.05,1.06,-.16),(.10,1.42,-.17)],[.045,.05],(.30,.2,.1),0,n=8)
    mk('xbow',xb,top='tunic',legs='long',legc=(.10,.10,.16))
    mk('port',lambda m:musket(m,10,W),top='plate',legs='puff',legc=(.42,.10,.07),skin=(.62,.42,.32))
    mk('jap',lambda m:sword(m,10,W,L=.80,w=.013,curve=.09,hl=.26),top='lam',legs='pants',legc=(.10,.11,.17),skin=(.60,.40,.28))
    for h in('ayut','kub','burma','khmer','lao','morion','jingasa','chief'):
        m=M(HB); head(h,m); m.bake('h_'+h,1,1,1)
def quad_bones(hip,sh,kn,hk,neck,tail,head='neck'):
    (hx,hy,hz),(sx,sy,sz)=hip,sh; return [('body',-1,(0,hy,0)),(head,0,neck),('fRu',0,(-sx,sy,sz)),('fRl',2,(-sx,kn,sz)),('fLu',0,(sx,sy,sz)),('fLl',4,(sx,kn,sz)),('bRu',0,(-hx,hy,hz)),('bRl',6,(-hx,hk,hz)),('bLu',0,(hx,hy,hz)),('bLl',8,(hx,hk,hz)),('tail',0,tail)]
def rider(m,at,body,arm,weapon,hd,top='bare',s=1.0,ov=None,**hk):
    T=lambda p:V(*at)+(V(*p)-V(0,.86,0))*s; bm=[body,body,arm,arm,body,body,body,body,body,body,arm]
    aR=((-.2,1.40,0),(-.30,1.18,.08),(-.27,1.12,.32)) if ov is None else ov
    human(m,T,bm,top=top,seat=True,armR=aR,armL=((.2,1.40,0),(.27,1.16,.06),(.13,1.05,.26)),**{**dict(legc=(.32,.05,.05)),**hk}); head(hd,m,T,body)
    h=T(tuple(np.array(aR[2])+V(0,0,.04)))
    if weapon=='ngao': pole(m,arm,h,2.9,back=1.1,tip='ngao',R=rx(-.55))
    if weapon=='spear': pole(m,arm,h,2.6,back=1.0,R=rx(-.5))
    if weapon=='hook': m.tube([h+V(0,-.1,-.1),h+V(0,.25,.4)],[.014,.012],WOODC,arm,n=5); m.tube([h+V(0,.25,.4),h+V(0,.33,.46),h+V(0,.27,.52)],[.012,.012,.004],BRONZE,arm,n=5,met=.9)
    if weapon=='feather':
        for i in range(9): a=(i-4)*.2; m.tube([h,h+V(math.sin(a)*.5,.55*math.cos(a)+.1,.0),h+V(math.sin(a)*.72,.8*math.cos(a)+.1,.0)],[.01,.07,.02],[(.05,.22,.14),(.08,.16,.28)][i%2],arm,n=5,flat=.2)
def regalia(m): # กลดสามชั้นกับธงหาง
    IV=(.86,.78,.60); RD=(.55,.07,.05); m.tube([(0,2.86,-.10),(0,5.9,-.10)],[.035,.028],GOLD,0,n=7,met=.9,ro=.3)
    for y,R in((4.55,1.02),(5.10,.74),(5.55,.48)):
        m.lathe((0,y,-.10),[(R,-.17),(R*1.03,-.15),(R*1.02,.0),(R*.62,.15),(R*.2,.25),(.03,.28)],IV,0,n=20,ro=.7); m.lathe((0,y,-.10),[(R*1.045,-.20),(R*1.06,-.10),(R*1.045,-.06)],GOLD,0,n=20,met=.9,ro=.3); m.lathe((0,y,-.10),[(R*1.03,-.30),(R*1.035,-.2)],RD,0,n=20,team=1); m.lathe((0,y,-.10),[(.03,.20),(R*.98,-.16)],RD,0,n=20)
    m.lathe((0,5.85,-.10),[(.0,-.05),(.07,0),(.04,.1),(.06,.16),(.015,.34),(0,.5)],GOLD,0,n=10,met=.95,ro=.28)
    for x in(-.5,.5):
        m.tube([(x,2.85,-.9),(x*1.25,4.5,-1.05)],[.022,.016],WOODC,0,n=5); m.lathe((x*1.25,4.5,-1.05),[(.03,0),(0,.16)],GOLD,0,n=6,met=.9,ro=.3)
        m.box((x*1.22,4.08,-1.34),(.012,.34,.27),(.6,.6,.6),0,team=1)
def elephant(gun=False,gen=False):
    B=quad_bones((.42,1.75,-1.05),(.42,1.72,.75),.85,.80,(0,2.35,1.15),(0,2.1,-1.6),'head')+[('t1',1,(0,1.95,1.95)),('t2',11,(0,1.35,2.12)),('t3',12,(0,.85,2.1)),('earR',1,(-.42,2.45,1.32)),('earL',1,(.42,2.45,1.32)),('rider',0,(0,2.75,.85)),('riderArm',16,(-.2,3.28,.85))]+([('gun',0,(.24,3.45,-.5)),('gnr',0,(-.1,2.95,-.5))] if gun else [])
    m=M(B); G=(.235,.205,.185); P=(.46,.31,.26); D=(.17,.15,.135); c=m.cone; e=m.ell; k=dict(ro=.82)
    e((0,1.85,-.15),(.80,.86,1.35),G,0,k=.3,**k); e((0,2.05,.65),(.66,.76,.72),G,0,k=.4,**k); e((0,1.98,-1.0),(.70,.76,.72),G,0,k=.4,**k); c((0,2.58,.4),(0,2.45,-1.0),.24,.22,G,0,k=.4,**k); e((0,1.45,-.1),(.66,.55,1.0),G,0,k=.3,**k)
    c((0,2.2,.95),(0,2.38,1.4),.52,.44,G,1,k=.3,**k)
    for s in(-1,1): e((s*.17,2.78,1.52),(.25,.29,.32),G,1,k=.16,**k); c((s*.30,2.32,1.72),(s*.20,2.0,1.95),.21,.15,G,1,k=.15,**k); e((s*.36,2.42,1.55),(.13,.17,.2),D,1,k=.12,**k); m.dot((s*.41,2.36,1.80),.036,(.01,.008,.006),ro=.1); c((s*.19,2.02,1.92),(s*.21,1.86,2.08),.10,.085,G,1,k=.08,**k)
    e((0,2.42,1.6),(.36,.42,.40),G,1,k=.2,**k); c((0,2.10,1.55),(0,1.88,1.85),.16,.10,P,1,k=.12,**k)
    pts=[(0,2.35,1.88),(0,1.95,2.08),(0,1.6,2.17),(0,1.25,2.17),(0,.95,2.14),(0,.68,2.10),(0,.46,2.16),(0,.34,2.32)]; rr=[.24,.205,.175,.15,.13,.11,.092,.075]; bb=[1,11,11,12,12,13,13]
    for i in range(7): t=i/7; c(pts[i],pts[i+1],rr[i],rr[i+1],tuple(np.array(G)*(1-t*.4)+np.array(P)*t*.4),bb[i],k=.05,**k)
    for i in range(1,16): t=i/16*6.9; j=min(6,int(t)); u=t-j; q=np.array(pts[j])*(1-u)+np.array(pts[j+1])*u; r=rr[j]*(1-u)+rr[j+1]*u; c(q+V(-.01,0,0),q+V(.01,0,0),r*1.045,r*1.045,D,bb[j],k=.03,sq=(1,.12,1),**k)
    for s,b in((-1,14),(1,15)): e((s*.60,2.30,1.22),(.05,.44,.36),G,b,k=.08,rot=ry(s*.55)@rz(s*.12),**k); e((s*.70,2.05,1.10),(.035,.26,.22),P,b,k=.1,rot=ry(s*.6)@rz(s*.12),**k)
    for (x,z,u,l,kn) in((-.42,.75,2,3,.85),(.42,.75,4,5,.85),(-.42,-1.05,6,7,.8),(.42,-1.05,8,9,.8)):
        fz=z+(.0 if z>0 else -.05); c((x,1.72,z),(x,kn+.05,z+(.03 if z>0 else .08)),.36 if z>0 else .42,.235,G,u,k=.22,**k); c((x,kn,z+(.03 if z>0 else .06)),(x,.16,fz),.215,.20,G,l,k=.1,**k); c((x,.10,fz+.02),(x,.06,fz+.03),.235,.245,D,l,k=.06,**k)
        for a in(-.7,-.25,.25,.7): e((x+math.sin(a)*.235,.07,fz+.03+math.cos(a)*.235),(.045,.05,.03),(.55,.47,.38),l,k=.01,ro=.5)
    c((0,2.2,-1.62),(0,1.35,-1.82),.075,.035,G,10,k=.08,**k); c((0,1.35,-1.82),(0,1.05,-1.82),.03,.055,HAIR,10,k=.02)
    # caparison: cloth over back (team) with gold hem
    for q in m.p:
        q['hide']=1
        if q['bone'] in(0,1): q['team']=.25
    m.tube([(math.sin(a)*.80,1.75-.62*math.cos(a),1.02+.26*math.cos(a)) for a in np.linspace(-1.9,1.9,13)],[.05]*13,(.40,.08,.05),0,n=6)
    for i in range(7): a=(i-3)*.42; m.lathe((math.sin(a)*.82,1.67-.62*math.cos(a),1.06+.26*math.cos(a)),[(0,.06),(.05,.04),(.065,-.04),(.075,-.06)],GOLD,0,n=8,met=.9,ro=.3)
    for s in(-1,1):
        pt=[(s*.21,1.98,1.98),(s*.25,1.74,2.24),(s*.29,1.60,2.55),(s*.29,1.60,2.88),(s*.25,1.72,3.14)]; m.tube(pt,[.075,.07,.06,.042,.008],(.85,.80,.66),1,n=9,ro=.3); m.tube([np.array(pt[1])*.8+np.array(pt[2])*.2,np.array(pt[1])*.5+np.array(pt[2])*.5],[.078,.074],GOLD,1,n=9,met=.95,ro=.28)
    # howdah
    for x in(-.42,.42):
        m.box((x,2.86,-.35),(.035,.05,.52),(.33,.06,.04),0,ro=.5); m.box((x*1.06,3.10,-.35),(.025,.03,.54),GOLD,0,met=.85,ro=.35)
        for z in(-.85,-.6,-.35,-.1,.15): m.tube([(x,2.85,z),(x*1.06,3.1,z)],[.022,.022],GOLD,0,n=6,met=.85,ro=.35)
        for z in(-.7,.0): m.tube([(x,2.85,z),(x*1.95,2.2,z),(x*1.9,1.6,z)],[.02,.02,.02],LEATH,0,n=5)
    m.box((0,2.84,-.35),(.42,.03,.52),(.22,.10,.05),0); m.box((0,3.02,-.88),(.42,.17,.02),(.6,.6,.6),0,team=1)
    if gun:
        rider(m,(-.04,2.80,.80),16,17,'hook','kub',top='bare'); rider(m,(-.16,2.90,-.62),19,19,'hook','kub',top='tunic',ov=((-.2,1.40,0),(-.30,1.25,.20),(-.12,1.28,.42)))
        m.lathe((.24,3.50,-.72),[(0,-.13),(.05,-.11),(.045,-.04),(.13,0),(.15,.07),(.135,.11),(.13,.5),(.145,.52),(.145,.57),(.115,.60),(.095,1.5),(.12,1.55),(.13,1.61),(.10,1.65),(.062,1.65),(.058,1.4)],BRONZE,18,n=16,R=rx(math.pi/2-.16),met=.95,ro=.34)
        for z in(-.55,.0): m.tube([(.10,2.86,z),(.24,3.42,z*.8-.06),(.40,2.86,z)],[.035,.045,.035],WOODC,0,n=6)
        m.box((.24,3.36,-.25),(.06,.05,.42),(.33,.06,.04),0)
    elif gen: # แม่ทัพ: กลดสามชั้นกับธงหาง
        rider(m,(0,2.84,.72),16,17,'ngao','chief',top='vest',s=1.1); rider(m,(0,2.84,-.42),0,0,'none','ayut',top='tunic'); rider(m,(0,2.62,-1.22),0,0,'hook','ayut',top='bare')
        regalia(m)
    else:
        rider(m,(0,2.80,.78),16,17,'ngao','chief',top='vest'); rider(m,(0,2.92,-.28),0,0,'feather','ayut',top='tunic',ov=((-.2,1.40,0),(-.36,1.42,.10),(-.34,1.68,.12))); rider(m,(0,2.62,-1.22),0,0,'hook','ayut',top='bare')
    m.bake('elegun' if gun else 'general' if gen else 'elephant',.027,9000,2.2)
def horse():
    B=quad_bones((.17,1.05,-.55),(.16,1.02,.48),.56,.60,(0,1.25,.62),(0,1.28,-.80),'neck')+[('rider',0,(0,1.45,.0)),('riderArm',11,(-.2,2.0,.0))]
    m=M(B); C=(.20,.095,.045); D=(.035,.025,.02); k=dict(ro=.5); c=m.cone; e=m.ell
    e((0,1.15,-.05),(.27,.31,.68),C,0,k=.12,**k); e((0,1.20,-.52),(.27,.30,.32),C,0,k=.12,**k); e((0,1.16,.42),(.24,.32,.30),C,0,k=.12,**k)
    c((0,1.25,.55),(0,1.72,.88),.21,.12,C,1,k=.12,sq=(.72,1,1),**k); c((0,1.78,.92),(0,1.52,1.24),.115,.065,C,1,k=.05,sq=(.8,1,1),**k); c((0,1.54,1.20),(0,1.50,1.27),.066,.06,D,1,k=.03,**k)
    for s in(-1,1): c((s*.05,1.86,.86),(s*.065,1.98,.87),.032,.01,C,1,k=.02,**k); m.dot((s*.085,1.72,1.02),.022,(.01,.01,.01),ro=.1)
    c((0,1.45,.52),(0,1.88,.82),.075,.05,D,1,k=.02,sq=(.5,1,1.5),ro=.7); c((0,1.86,.90),(0,1.72,1.02),.04,.02,D,1,k=.02)
    for (x,z,u,l,kn,bk) in((-.16,.48,2,3,.56,0),(.16,.48,4,5,.56,0),(-.17,-.55,6,7,.60,1),(.17,-.55,8,9,.60,1)):
        c((x,1.02,z),(x*.8,kn,z-(.08*bk)),.15 if bk else .115,.062,C,u,k=.08,**k); c((x*.8,kn,z-.08*bk),(x*.8,.16,z-.02*bk),.055,.036,D,l,k=.04,**k); c((x*.8,.14,z-.02*bk),(x*.8,.035,z+.04),.04,.06,(.09,.07,.055),l,k=.02,ro=.6)
    c((0,1.32,-.80),(0,1.05,-1.0),.05,.075,D,10,k=.05); c((0,1.05,-1.0),(0,.58,-1.02),.075,.025,D,10,k=.05)
    for q in m.p:
        if q['bone']==0: q['team']=.25
    c((0,1.45,.02),(0,1.45,-.12),.13,.13,LEATH,0,k=.03,ro=.5); m.tube([(.09,1.58,1.18),(.12,1.62,.7),(.06,1.62,.25)],[.012]*3,(.5,.05,.04),0,n=4); m.tube([(-.09,1.58,1.18),(-.12,1.62,.7),(-.06,1.62,.25)],[.012]*3,(.5,.05,.04),0,n=4)
    rider(m,(0,1.44,-.04),11,12,'spear','ayut',top='tunic',s=.98); m.bake('horse',.0175,4200,1.5)
def oxcart():
    B=[('cart',-1,(0,.8,-1.3)),('wheel',0,(0,.62,-1.5)),('load',0,(0,.95,-1.4))]
    for s in(-1,1): B+=[('hd%d'%s,0,(s*.55,1.25,1.25)),('fR%d'%s,0,(s*.55-.13,.8,1.0)),('fL%d'%s,0,(s*.55+.13,.8,1.0)),('bR%d'%s,0,(s*.55-.13,.85,.05)),('bL%d'%s,0,(s*.55+.13,.85,.05))]
    m=M(B); c=m.cone; e=m.ell
    for i,s in enumerate((-1,1)):
        x=s*.55; b=3+i*5; C=(.52,.44,.35) if s<0 else (.33,.21,.13); k=dict(ro=.7); G=(.10,.08,.07)
        e((x,1.0,.5),(.27,.33,.72),C,0,k=.12,**k); e((x,1.36,.92),(.12,.2,.2),C,0,k=.12,**k); c((x,1.10,1.05),(x,1.24,1.42),.2,.14,C,b,k=.12,**k); c((x,1.28,1.45),(x,1.05,1.74),.125,.075,C,b,k=.05,**k); c((x,1.04,1.72),(x,1.02,1.76),.07,.066,G,b,k=.03); c((x,.85,1.05),(x,.8,1.35),.05,.04,C,b,k=.1,sq=(.4,1.6,1),**k)
        for q in(-1,1):
            c((x+q*.12,1.30,1.42),(x+q*.25,1.26,1.40),.04,.02,C,b,k=.03,**k); m.tube([(x+q*.08,1.38,1.45),(x+q*.2,1.52,1.44),(x+q*.22,1.75,1.36)],[.034,.028,.005],(.16,.13,.10),b,n=6,ro=.4); m.dot((x+q*.105,1.24,1.55),.022,(.01,.01,.01),ro=.1)
            for z,o in((1.0,1),(.05,3)): bb=b+o+(0 if q<0 else 1); c((x+q*.13,.85,z),(x+q*.12,.45,z),.13,.065,C,bb,k=.08,**k); c((x+q*.12,.45,z),(x+q*.12,.08,z+.02),.055,.045,C,bb,k=.04,**k); c((x+q*.12,.06,z+.03),(x+q*.12,.035,z+.05),.06,.06,G,bb,k=.02)
        c((x,1.15,-.2),(x,.5,-.28),.03,.03,C,0,k=.05,**k)
    m.tube([(-1.0,1.42,1.12),(0,1.46,1.12),(1.0,1.42,1.12)],[.045,.06,.045],WOODC,0,n=7); m.tube([(0,1.42,1.2),(0,.86,-.6),(0,.80,-2.5)],[.05,.06,.05],WOODC,0,n=7)
    m.box((0,.86,-1.45),(.55,.035,1.05),(.30,.18,.10),0)
    for s in(-1,1):
        m.box((s*.60,1.28,-1.45),(.025,.03,1.1),(.30,.18,.10),0)
        for z in np.linspace(-2.4,-.5,8): m.tube([(s*.53,.88,z),(s*.60,1.28,z)],[.02,.02],(.34,.21,.12),0,n=5)
        n=20; o=V(s*.82,.62,-1.5); ring=[o+V(0,.60*math.cos(a),.60*math.sin(a)) for a in np.linspace(0,2*math.pi,n+1)]; m.tube(ring,[.05]*(n+1),(.22,.13,.07),1,n=6,up=(1,0,0))
        for i in range(10): a=i/10*2*math.pi; m.tube([o,o+V(0,.58*math.cos(a),.58*math.sin(a))],[.03,.022],(.28,.17,.09),1,n=5)
        m.tube([o+V(-.12,0,0),o+V(.12,0,0)],[.10,.09],(.2,.11,.06),1,n=8)
    m.tube([(-.85,.62,-1.5),(.85,.62,-1.5)],[.04,.04],WOODC,1,n=6)
    r=np.random.default_rng(2)
    for i in range(34): x=r.uniform(-.42,.42); z=r.uniform(-2.3,-.65); y=.98+.34*(1-(x/.6)**2)*r.uniform(.3,1); a=r.uniform(-.5,.5); m.tube([(x-.32*math.sin(a),y,z-.3*math.cos(a)),(x,y+.05,z),(x+.32*math.sin(a),y,z+.3*math.cos(a))],[.09,.10,.13],[(.62,.47,.20),(.54,.41,.17),(.68,.53,.25)][i%3],2,n=6,ro=.9)
    rider(m,(0,.95,-.62),0,0,None,'kub',top='tunic'); m.bake('oxcart',.024,5200,1.5)
def cannon():
    B=[('car',-1,(0,.55,0)),('barrel',0,(0,.78,0)),('wheel',0,(0,.5,0)),('A',0,(-.85,.95,-.7)),('ARl',3,(-.95,.92,-.7)),('ALl',3,(-.75,.92,-.7)),('B',0,(.85,.95,-1.0)),('BRl',6,(.75,.92,-1.0)),('BLl',6,(.95,.92,-1.0))]
    m=M(B); m.lathe((0,.80,-.75),[(0,-.12),(.05,-.10),(.045,-.04),(.15,0),(.17,.08),(.155,.12),(.15,.6),(.165,.62),(.165,.67),(.135,.70),(.115,1.45),(.14,1.5),(.15,1.56),(.12,1.6),(.075,1.6),(.07,1.3)],BRONZE,1,n=18,R=rx(math.pi/2),met=.95,ro=.36)
    for s in(-1,1):
        m.box((s*.21,.62,-.25),(.045,.13,.62),(.26,.15,.08),0); m.tube([(s*.21,.62,-.8),(s*.17,.18,-1.7)],[.08,.06],(.26,.15,.08),0,n=6); n=18; o=V(s*.42,.5,0); m.tube([o+V(0,.46*math.cos(a),.46*math.sin(a)) for a in np.linspace(0,2*math.pi,n+1)],[.05]*(n+1),(.17,.12,.09),2,n=6,up=(1,0,0))
        for i in range(8): a=i/8*2*math.pi; m.tube([o,o+V(0,.44*math.cos(a),.44*math.sin(a))],[.032,.026],(.28,.17,.09),2,n=5)
        m.tube([o+V(-.1,0,0),o+V(.1,0,0)],[.09,.08],(.12,.10,.09),2,n=8,met=.5)
    m.tube([(-.45,.5,0),(.45,.5,0)],[.05,.05],WOODC,2,n=6); m.box((0,.3,-1.55),(.2,.05,.06),(.26,.15,.08),0)
    for at,b,l1,l2,h in(((-.85,0,-.7),3,4,5,'ayut'),((.85,0,-1.0),6,7,8,'kub')):
        T=lambda p,at=at:V(*at)+V(*p); human(m,T,[b,b,b,b,b,b,l1,l1,l2,l2,b],top='tunic'); head(h,m,T,b)
        o=T(W); m.tube([o+V(0,-.5,.1),o+V(0,1.3,.1)],[.016,.016],WOODC,b,n=5); m.tube([o+V(0,1.3,.1),o+V(0,1.5,.1)],[.06,.06],(.35,.33,.3),b,n=7)
    m.bake('cannon',.0155,3000,1)
def take(name): return OUT.pop(name)
def merge(name,bones,base,items):
    P=[base]; HD=[]
    for o,off,bn,k in items:
        q=dict(o); v=o['v']*k.get('s',1); n=o['n']; f=o['f']
        if k.get('mx'): v=v*V(-1,1,1); n=n*V(-1,1,1); f=f[:,::-1]
        if 'R' in k: v=v@k['R'].T; n=n@k['R'].T
        for h in o['heads']: HD.append([float(x) for x in (V(*h[:3])*V(-1 if k.get('mx') else 1,1,1)*k.get('s',1)+V(*off))]+[h[3]*k.get('s',1)])
        q.update(v=v+V(*off),n=n,f=f,ix=np.array(bn)[o['ix']] if isinstance(bn,list) else np.full_like(o['ix'],bn)); P.append(q)
    O_={}; off=0; F=[]
    for q in P: F.append(q['f']+off); off+=len(q['v'])
    for k in('v','n','col','team','ao','met','ro','ix','bw','sf'): O_[k]=np.concatenate([q[k] for q in P])
    OUT[name]=dict(O_,f=np.concatenate(F),bones=bones,heads=HD); print(name,off,sum(len(f) for f in F))
def hull(m,L,W,c_out,c_in,sheer=(.75,1.15),band=(.7,.7,.7)):
    N=27; Z=np.linspace(-1,1,N); w=lambda t:W*max(.015,(1-abs(t)**2.5))**.8; top=lambda t:.46+(sheer[0] if t>0 else sheer[1])*abs(t)**3.6; bot=lambda t:-.34+(top(t)+.18)*abs(t)**5
    def skin(prof,c,bone,flip,team=0,met=0,ro=.45,sm=True):
        v=[];F=[]; n=len(prof(0))
        for t in Z: v+=[(x,y,t*L/2+(.06*L*(1 if t>0 else -1)*abs(t)**6)*max(0,y)) for x,y in prof(t)]
        for i in range(N-1):
            for j in range(n-1): a=i*n+j; q=[(a,a+n,a+n+1),(a,a+n+1,a+1)]; F+=[t[::-1] for t in q] if flip else q
        m.add(v,F,c,bone,team=team,met=met,ro=ro,smooth=sm)
    sec=lambda t,k=1.,u=1.:[(w(t)*k*math.sin(a)*(1 if abs(a)<1.57 else 1),bot(t)+(top(t)*u-bot(t))*(1-math.cos(a)**1.0 if abs(a)<1.5 else 1)) for a in np.linspace(-1.55,1.55,11)]
    skin(lambda t:sec(t),c_out,0,True,ro=.35)
    skin(lambda t:[(x*.9,max(y+.05,.10)) for x,y in sec(t,1,.98)],c_in,0,False,ro=.8)
    for sd in(-1,1):
        m.tube([(sd*w(t)*1.0,top(t),t*L/2+.06*L*(1 if t>0 else -1)*abs(t)**6*top(t)) for t in Z],[.055]*N,GOLD,0,n=6,met=.85,ro=.35)
        skin(lambda t,sd=sd:[(sd*(w(t)*1.0+.035),top(t)-.05-(top(t)-bot(t))*.0),(sd*(w(t)*.975+.035),top(t)-.05-min(.20,.5*w(t)))],band,0,sd>0,team=1)
    return top
def sheet(m,v,**k):
    v=np.array(v,float); F=[]
    for i in range(len(v)//2-1): a=2*i; F+=[(a,a+1,a+3),(a,a+3,a+2)]
    F=np.array(F); n=nrm(v,F); m.add(v,F,(.7,.7,.7),0,team=1,**k); m.add(v-n*.012,F[:,::-1],(.7,.7,.7),0,team=1,**k)
def rowers():
    m=M([('b',-1,(0,0,0)),('c',0,(0,0,0))]); z=[0]*11; human(m,None,z,top='bare',seat=True,armR=((-.2,1.40,0),(-.36,1.20,.16),(-.42,1.05,.32)),armL=((.2,1.40,0),(.16,1.30,.28),(-.14,1.48,.36)),legc=(.32,.05,.05))
    m.p=[q for q in m.p if not(min(q.get('a',q.get('o'))[1],q.get('b',q.get('o'))[1])<.78)]
    d=V(-.28,-.43,-.04); d/=np.linalg.norm(d); o=V(-.14,1.48,.36); m.tube([o-d*.08,o+d*.72],[.018,.018],WOODC,0,n=3); m.tube([o+d*.70,o+d*.80,o+d*1.05,o+d*1.22],[.02,.085,.10,.03],(.45,.06,.04),0,n=4,flat=.22,up=(0,0,1)); m.bake('_row',.024,400,1)
    def man(nm,top,hd,tris,fn=None,**k): m=M([('b',-1,(0,0,0)),('c',0,(0,0,0))]); human(m,None,z,top=top,**k); head(hd,m,None,0); fn and fn(m); m.bake(nm,.019,tris,1)
    man('_mus','tunic','kub',800,lambda m:musket(m,0,(-.13,1.43,.12)),armR=((-.2,1.40,0),(-.33,1.20,.10),(-.15,1.38,.22)),armL=((.2,1.40,0),(.20,1.22,.30),(-.06,1.39,.60)))
    man('_steer','vest','kub',700,lambda m:(m.tube([(-.10,1.20,.30),(-.55,.30,-.9),(-.85,-.35,-1.7)],[.022,.028,.03],WOODC,0,n=6),m.tube([(-.80,-.2,-1.55),(-.95,-.55,-2.0),(-1.1,-.9,-2.4)],[.03,.13,.05],(.45,.06,.04),0,n=6,flat=.25)),armR=((-.2,1.40,0),(-.32,1.18,.10),(-.20,1.02,.05)),armL=((.2,1.40,0),(.14,1.22,.26),(-.08,1.20,.32)))
    man('_gnr','tunic','kub',700,lambda m:m.tube([(-.30,.9,.1),(-.24,1.0,.9)],[.014,.012],WOODC,0,n=5),armR=((-.2,1.40,0),(-.32,1.18,.08),(-.29,.96,.28)))
    m=M([('b',-1,(0,0,0)),('c',0,(0,0,0))]); human(m,None,z,top='vest',armR=((-.2,1.40,0),(-.34,1.52,.12),(-.30,1.80,.22))); head('chief',m,None,0); sword(m,0,(-.30,1.84,.24),L=.72,R=rx(-1.1)); m.bake('_cap',.019,800,1)
def beast():
    """หัวเรือรูปสัตว์ (ออกแบบขึ้นเอง)"""
    m=M([('b',-1,(0,0,0)),('c',0,(0,0,0))]); G=dict(met=.85,ro=.36); c=m.cone; e=m.ell; g=(.80,.50,.15); rd=(.45,.04,.03)
    c((0,.0,-.1),(0,.75,.12),.26,.20,g,0,k=.2,sq=(.8,1,1.2),**G); c((0,.75,.12),(0,1.25,.05),.20,.17,g,0,k=.2,sq=(.85,1,1),**G); e((0,1.45,.18),(.19,.20,.25),g,0,k=.12,**G); c((0,1.44,.34),(0,1.40,.58),.12,.085,g,0,k=.06,**G); c((0,1.27,.28),(0,1.20,.50),.075,.055,g,0,k=.03,**G); c((0,1.335,.34),(0,1.30,.56),.045,.035,rd,0,k=.01)
    for s_ in(-1,1): e((s_*.115,1.52,.34),(.05,.055,.05),(.85,.8,.7),0,k=.01,ro=.2); m.dot((s_*.145,1.53,.375),.034,(.01,.01,.01),ro=.1); c((s_*.16,1.58,.08),(s_*.26,1.72,-.10),.06,.015,g,0,k=.04,**G); c((s_*.07,1.24,.50),(s_*.07,1.33,.50),.018,.008,(.85,.8,.7),0,k=.005)
    for i in range(6): t=i/5; c((0,1.62-.95*t*1.1,.12-.28*min(1,t*2.2)+.10*t),(0,1.84-.95*t*1.1,-.10-.30*min(1,t*2.2)+.10*t),.075,.012,g if i%2 else rd,0,k=.03,**G)
    for y in(.55,.80,1.05): c((-.05,y,.13),(.05,y,.13),.215,.215,(.7,.7,.7),0,team=1,k=.01,sq=(.9,.14,1.02))
    m.bake('_beast',.024,2000,1.2)
def boats():
    rowers(); beast(); R_,MU,ST,GN_,CP,BE=[take(k) for k in('_row','_mus','_steer','_gnr','_cap','_beast')]
    def crew(rows,zs,x,y0):
        B=[];it=[]
        for i,zz in enumerate(zs):
            for sd,nm in((-1,'R'),(1,'L')): B.append((f'r{i}{nm}',0,(sd*x,y0+.95,zz))); it.append((R_,(sd*x,y0,zz),rows+len(B)-1,dict(mx=sd>0)))
        return B,it
    # เรือรบฝีพาย
    zs=[-2.35,-1.6,-.85,.55,1.3,2.05]; C,it=crew(4,zs,.34,-.50); B=[('hull',-1,(0,0,0)),('mA',0,(-.2,.2,-.15)),('mB',0,(.22,.2,-.15)),('st',0,(0,.3,-3.5))]+C
    m=M(B); hull(m,8.6,.78,(.075,.045,.035),(.26,.13,.07)); m.box((0,.13,-.15),(.50,.03,.50),(.33,.06,.04),0)
    for z in zs: m.box((0,.33,z-.02),(.60,.025,.10),(.30,.17,.09),0)
    m.tube([(0,1.0,4.35),(0,1.75,4.62),(0,2.25,4.50)],[.10,.07,.012],GOLD,0,n=7,met=.85,ro=.35); m.tube([(0,1.3,-4.3),(0,2.1,-4.75),(0,2.9,-4.65)],[.12,.08,.012],GOLD,0,n=7,met=.85,ro=.35)
    m.tube([(0,1.0,-3.75),(0,3.5,-3.95)],[.025,.018],WOODC,0,n=5); bn=[];F=[]
    for i in range(7): t=i/6; bn+=[(.10*math.sin(t*6),3.45-.25*t,-3.97-1.25*t),(.10*math.sin(t*6+.3),2.75+.12*t,-3.92-1.25*t)]
    sheet(m,bn); m.bake('_h',1,1,1); merge('warboat',B,take('_h'),[(MU,(-.24,.14,-.28),1,{}),(MU,(.26,.14,.05),2,{}),(ST,(0,.34,-3.25),3,{})]+it)
    # เรือปืนหัวสัตว์
    zs=[-2.9,-2.15,-.1+.9,1.55]; C,it=crew(5,zs,.50,-.44); B=[('hull',-1,(0,0,0)),('gun',0,(0,.9,3.2)),('gA',0,(-.5,.2,2.5)),('gB',0,(.5,.2,2.3)),('st',0,(0,.3,-3.9))]+C
    m=M(B); hull(m,9.4,1.05,(.20,.03,.025),(.26,.13,.07),sheer=(.55,1.2)); m.box((0,.14,2.2),(.62,.03,.70),(.33,.06,.04),0); m.box((0,.22,-.75),(.72,.10,.72),(.33,.06,.04),0)
    for z in zs: m.box((0,.36,z-.02),(.86,.025,.10),(.30,.17,.09),0)
    m.lathe((0,.98,3.05),[(0,-.14),(.06,-.12),(.05,-.04),(.17,0),(.19,.09),(.17,.14),(.165,.7),(.185,.72),(.185,.78),(.15,.82),(.125,2.3),(.155,2.36),(.17,2.44),(.13,2.5),(.085,2.5),(.08,2.1)],BRONZE,1,n=18,R=rx(math.pi/2-.03),met=.95,ro=.34)
    for s_ in(-1,1): m.box((s_*.22,.58,3.3),(.05,.24,.55),(.26,.15,.08),0)
    for x in(-.62,.62):
        for z in(-1.35,-.15): m.tube([(x,.3,z),(x,1.95,z)],[.035,.03],GOLD,0,n=6,met=.85,ro=.35)
    N=9; v=[];F=[]
    for i in range(N):
        a=(i/(N-1)-.5)*2
        for z,o in((-1.75,1),(.25,1)): v.append((a*.86,2.42-.55*abs(a)**1.5,z))
    sheet(m,v,ro=.6)
    for z in(-1.76,.26): m.tube([((i/8-.5)*1.74,2.44-.55*abs((i/8-.5)*2)**1.5,z) for i in range(9)],[.035]*9,GOLD,0,n=6,met=.85,ro=.35)
    m.tube([(0,2.44,-1.8),(0,2.46,.3)],[.04,.04],GOLD,0,n=6,met=.85,ro=.35)
    m.tube([(0,1.4,-4.7),(0,2.2,-5.2),(0,3.0,-5.05),(0,3.4,-4.75)],[.16,.13,.08,.012],GOLD,0,n=8,met=.85,ro=.35); bn=[];F=[]; m.tube([(0,1.0,-4.2),(0,3.9,-4.35)],[.028,.02],WOODC,0,n=5)
    for i in range(7): t=i/6; bn+=[(.12*math.sin(t*6),3.85-.25*t,-4.37-1.4*t),(.12*math.sin(t*6+.3),3.05+.12*t,-4.32-1.4*t)]
    sheet(m,bn); m.bake('_h',1,1,1); merge('gunboat',B,take('_h'),[(BE,(0,.92,4.62),0,dict(s=1.12)),(GN_,(-.52,.17,2.5),2,{}),(GN_,(.52,.17,2.4),3,dict(mx=1)),(CP,(0,.32,-.75),0,{}),(ST,(0,.36,-3.7),4,{})]+it)
def write(path='models.json',names=None):
    meta={}; buf=b''
    def put(a): 
        nonlocal buf
        o=len(buf); buf+=a.tobytes(); buf+=b'\0'*(-len(buf)%4); return o
    for k,m in OUT.items():
        if names is not None and k not in names: continue
        n=len(m['v']); u=lambda x:np.clip(np.round(x*255),0,255).astype('uint8'); c=np.clip(m['col'],0,1)
        meta[k]=dict(n=n,i=len(m['f'])*3,heads=[[round(x,4) for x in h] for h in m['heads']],bones=[[b[0],b[1],list(map(float,b[2]))] for b in m['bones']],pos=put(m['v'].astype('<f4')),nor=put(np.concatenate([np.round(m['n']*127),np.zeros((n,1))],1).astype('int8')),col=put(np.concatenate([u(c),u(m['team'])[:,None]],1)),aux=put(np.stack([u(m['ao']),u(m['met']),u(m['ro']),u(m['bw'][:,0])],1)),bi=put(np.concatenate([m['ix'],np.round(m['sf']*255).astype(int)],1).astype('uint8')),idx=put(m['f'].astype('<u2').reshape(-1)))
        assert n<65536
    import base64; meta['_b']=base64.b64encode(buf).decode(); json.dump(meta,open(O+path,'w')); print(len(buf))
if __name__=='__main__': units();elephant();elephant(True);elephant(gen=True);horse();oxcart();cannon();boats();write()
