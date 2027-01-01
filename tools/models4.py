"""ปืนใหญ่ เรือ สัตว์ศึก และเกราะม้าของ 7 อาณาจักร (ตัวทหารอยู่ใน tools/soldier): python3 tools/models4.py <arakan|makas|vijaya|otto|spain|songhai|mamluk>"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import models as K, models2 as Z, models3 as Y
from models3 import *
W_=(.30,.18,.10); IR=(.30,.30,.31)
K.SK+=[(.62,.44,.34),(.20,.115,.07)]
# ---------- ปืน (ไม่มีคน พลปืนเป็นทหารแบบละเอียด) ----------
def std(f,c=(.26,.15,.08),br=BRONZE,L=1.,fat=1.,wh=.5,spoke=.46):
    m=M(CB); m.lathe((0,wh+.30,-.75*L),[(0,-.12),(.05,-.10),(.045,-.04),(.15*fat,0),(.17*fat,.08),(.155*fat,.12),(.15*fat,.6*L),(.165*fat,.62*L),(.165*fat,.67*L),(.135*fat,.70*L),(.115*fat,1.45*L),(.14*fat,1.5*L),(.15*fat,1.56*L),(.12*fat,1.6*L),(.075,1.6*L),(.07,1.3*L)],br,1,n=18,R=rx(math.pi/2),met=.95,ro=.36)
    for s in(-1,1): m.box((s*.21*fat,wh+.12,-.25),(.045,.13,.62*L),c,0); m.tube([(s*.21*fat,wh+.12,-.8*L),(s*.17,.18,-1.7*L)],[.08,.06],c,0,n=6); m.lathe((s*.15*fat,wh+.34,-.05),[(.035,0),(.035,.10)],br,1,n=8,R=rz(-s*math.pi/2),met=.9)
    wheels(m,2,.42*fat,wh,(0,),r=spoke); m.tube([(-.45*fat,wh,0),(.45*fat,wh,0)],[.05,.05],WOODC,2,n=6); m.box((0,.3,-1.55*L),(.2,.05,.06),c,0)
    for s in(-1,1): m.box((s*.21*fat,wh+.255,-.25),(.05,.012,.5*L),TC,0,team=1)
    return m
def light(f,style):
    m=M(CB); c=dict(darb=(.34,.06,.045),falc=(.33,.20,.11))[style]; wheels(m,2,.40,.46,(0,),r=.43); m.tube([(-.42,.46,0),(.42,.46,0)],[.045,.045],WOODC,2,n=6)
    for s in(-1,1): m.box((s*.15,.60,-.15),(.035,.10,.50),c,0); m.tube([(s*.15,.58,-.6),(s*.10,.16,-1.45)],[.065,.05],c,0,n=6); m.box((s*.155,.60,-.15),(.036,.03,.42),GOLD if style=='darb' else IRON,0,met=.8,ro=.4)
    L=1.75 if style=='darb' else 1.95; r=.082 if style=='darb' else .070; m.lathe((0,.84,-.60),[(0,-.10),(.03,-.07),(.025,-.03),(r*1.25,0),(r*1.25,.06),(r,.09),(r*.95,.55),(r*1.15,.57),(r*1.15,.63),(r*.85,.65),(r*.70,L-.2),(r*.95,L-.12),(r*1.05,L-.04),(r*.9,L),(r*.45,L),(r*.42,L-.3)],BRONZE,1,n=16,R=rx(math.pi/2-.02),met=.95,ro=.33); m.box((-.38,.25,-1.2),(.13,.12,.12),WOODC,0)
    m.bake(f+'_lgun',.0155,10,1)
def lela(): # ปืนหมุนเลลาบนขาตั้ง
    m=M(CB); [m.tube([(0,.78,0),(math.sin(a)*.48,.02,math.cos(a)*.48)],[.040,.030],W_,0,n=6) for a in(.0,2.2,4.1)]; m.tube([(0,.62,0),(0,.92,0)],[.055,.045],IRON,0,n=8,met=.9,ro=.4); [m.tube([(0,.90,0),(s*.085,.95,0),(s*.085,1.06,0)],[.018]*3,IRON,0,n=6,met=.9) for s in(-1,1)]
    m.lathe((0,1.05,-.55),[(0,-.05),(.055,-.03),(.072,.0),(.072,.08),(.058,.10),(.055,.50),(.068,.52),(.068,.57),(.050,.60),(.042,1.30),(.060,1.36),(.082,1.48),(.088,1.52),(.045,1.52),(.032,1.2)],BRONZE,1,n=16,R=rx(math.pi/2-.03),met=.95,ro=.36); m.tube([(0,1.04,-.58),(0,1.03,-.95)],[.030,.022],WOODC,1,n=7)
    for s in(-1,1): m.tube([(s*.02,1.10,.05),(s*.07,1.18,.02),(s*.05,1.24,.12)],[.016,.018,.006],GOLD,1,n=5,met=.9,ro=.3)
    m.tube([(0,1.09,.80),(0,1.16,.86),(0,1.14,.93)],[.018,.022,.005],GOLD,1,n=5,met=.9); m.box((-.55,.14,-.55),(.16,.12,.12),W_,0); m.box((-.55,.27,-.55),(.17,.015,.13),TC,0,team=1); m.bake('makas_lgun',1,1,1)
# ---------- สัตว์ ----------
def bulls():
    B=quad_bones((.15,.98,-.48),(.14,.95,.42),.52,.55,(0,1.15,.62),(0,1.22,-.78),'neck')+[('rider',0,(0,1.45,0)),('riderArm',11,(-.2,2,0))]; m=M(B); c=m.cone; e=m.ell
    for i,(x,C) in enumerate(((0,(.36,.20,.10)),(-.92,(.50,.43,.34)),(.92,(.15,.10,.075)))):
        D=(.07,.05,.045); k=dict(ro=.65); e((x,1.05,-.05),(.28,.33,.72),C,0,k=.12,**k); e((x,1.10,-.50),(.27,.30,.30),C,0,k=.12,**k); e((x,1.12,.42),(.27,.35,.32),C,0,k=.12,**k); e((x,1.42,.30),(.10,.17,.20),C,0,k=.12,**k)
        c((x,1.16,.55),(x,1.28,.98),.20,.13,C,1,k=.12,**k); c((x,1.32,1.00),(x,1.06,1.32),.125,.078,C,1,k=.05,**k); c((x,1.05,1.30),(x,1.02,1.35),.072,.066,D,1,k=.03,**k); c((x,.92,.70),(x,.88,.95),.05,.03,C,1,k=.10,sq=(.4,1.8,1),**k)
        for s in(-1,1): c((x+s*.11,1.34,.97),(x+s*.24,1.30,.95),.040,.018,C,1,k=.03,**k); m.dot((x+s*.105,1.26,1.10),.022,(.01,.01,.01),ro=.1); m.tube([(x+s*.07,1.42,1.00),(x+s*.24,1.52,1.02),(x+s*.38,1.72,1.00),(x+s*.36,1.98,.92),(x+s*.27,2.14,.86)],[.045,.042,.034,.022,.004],(.72,.66,.54),1,n=8,ro=.35)
        for (q,z,u,l,kn,bk) in((-.14,.42,2,3,.52,0),(.14,.42,4,5,.52,0),(-.15,-.48,6,7,.55,1),(.15,-.48,8,9,.55,1)): c((x+q,.95,z),(x+q*.85,kn,z-.07*bk),.135 if bk else .11,.060,C,u,k=.08,**k); c((x+q*.85,kn,z-.07*bk),(x+q*.85,.14,z),.052,.038,C,l,k=.04,**k); c((x+q*.85,.12,z),(x+q*.85,.03,z+.03),.045,.058,D,l,k=.02,ro=.6)
        c((x,1.24,-.78),(x,.80,-.92),.035,.022,C,10,k=.04,**k); c((x,.80,-.92),(x,.55,-.92),.022,.045,D,10,k=.03)
        m.tube([(x+math.sin(a)*.235,1.12+math.cos(a)*.27,.66) for a in np.linspace(0,6.283,17)],[.030]*17,TC,0,n=6,team=1,ro=.85); m.lathe((x,.84,.72),[(0,.06),(.03,.04),(.05,-.04),(.03,-.05)],GOLD,0,n=8,met=.9,ro=.35)
    m.bake('songhai_bulls',.0195,6800,1.5)
def camelb():
    m=M(Y.CAM); Y.camel(m); N=9; v=[];F=[]
    for z in(-.60,.42):
        for i in range(N): a=(i/(N-1)-.5)*2; v.append((.42*math.sin(a*1.35),1.95-.78*abs(a)**1.7,z))
    for i in range(N-1): F+=[(i,i+1,i+N+1),(i,i+N+1,i+N)]
    two(m,np.array(v),F,TC,0,team=1,ro=.85); [m.tube([(.42*math.sin(a*1.35),1.955-.78*abs(a)**1.7,z) for a in np.linspace(-1,1,11)],[.022]*11,(.80,.74,.60),0,n=5,ro=.8) for z in(-.60,.42)]
    m.box((0,2.06,-.14),(.17,.05,.26),(.34,.11,.06),0); m.tube([(0,2.05,.14),(0,2.38,.20)],[.05,.025],(.30,.17,.09),0,n=7); m.tube([(0,2.05,-.42),(0,2.30,-.50)],[.09,.05],(.30,.17,.09),0,n=7); [m.tube([(s*.085,2.24,1.66),(s*.10,2.12,1.20),(s*.10,2.05,.35)],[.012]*3,RED,0,n=4) for s in(-1,1)]; [m.tube([(s*.30,1.62,-.52),(s*.35,1.34,-.54)],[.10,.08],(.36,.18,.09),0,n=7) for s in(-1,1)]
    m.bake('songhai_camel',.0185,4000,1.6)
def _horse(): # ผิวม้าจริงจาก m_common ใช้ขยายเป็นเปลือกเกราะที่แนบตัว
    import json,base64; M_=json.load(open(K.O+'m_common.json')); b=base64.b64decode(M_['_b']); h=M_['horse_b']; n=h['n']; g=lambda k,t,c:np.frombuffer(b,t,n*c,h[k]).reshape(n,c)
    return dict(v=g('pos','<f4',3).astype(float),n=g('nor','i1',4)[:,:3]/127.,bi=g('bi','u1',4),bw=g('aux','u1',4)[:,3]/255.,f=np.frombuffer(b,'<u2',h['i'],h['idx']).reshape(-1,3).astype(int))
def shell(o,c,team=0,met=0,ro=.6,low=.92,neck=1,rump=1,out=.022):
    H=_horse(); v=H['v']; w1=np.where(H['bi'][:,0]==1,H['bw'],np.where(H['bi'][:,1]==1,1-H['bw'],0)); legs=(H['bi'][:,0]>=2)&(H['bw']>.75); nk=w1>.5
    ok=((~nk)&(v[:,1]>low)&(~legs)&(np.abs(v[:,0])<.5)&((v[:,2]>.16)|(v[:,2]<-.30) if rump else v[:,2]>.16)&(v[:,2]>-.92))|(nk&(v[:,2]<1.0)&(neck>0)); F=H['f'];
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; kk=np.unique(np.round(v,4),axis=0,return_inverse=True)[1].ravel(); G=kk[F]; lb=connected_components(coo_matrix((np.ones(len(G)*2),(np.r_[G[:,0],G[:,1]],np.r_[G[:,1],G[:,2]])),shape=(kk.max()+1,)*2),directed=False)[1][kk]; ok=ok&(lb==np.bincount(lb).argmax()) # เฉพาะตัวม้า ไม่เอาบังเหียนกับอาน
    F=F[ok[F].all(1)]; u,ix=np.unique(F,return_inverse=True); N=len(u); nn=H['n'][u]; vv=v[u]+nn*out
    X=dict(o); k=o['v'].shape[0]; z=vv[:,2]; y=vv[:,1]; t=np.arctan2(vv[:,0],y-1.1); ck=(np.floor(z*11)+np.floor(t*5))%2; col=np.array(c)[None]*(.80+.35*ck)[:,None]
    q=dict(v=vv,n=nn,f=ix.reshape(-1,3),col=col,team=np.full(N,float(team)),met=np.full(N,float(met)),ro=np.full(N,float(ro)),ao=np.ones(N),sf=np.zeros((N,2)),bw=np.stack([H['bw'][u],1-H['bw'][u]],1),ix=H['bi'][u][:,:o['ix'].shape[1]].astype(int),heads=[]); return q
def hb(name,c,team=0,met=0,ro=.5,head=1,neck=1,cloth=None,fin=None): # เกราะม้า วางทับ horse_b
    m=M(HOB); Y.barding(m,c,team=team,met=met,ro=ro); fin and fin(m)
    if head: m.tube([(0,1.84,.97),(0,1.72,1.10),(0,1.56,1.25)],[.075,.070,.050],c,1,n=8,flat=1.05,up=(1,0,0),team=team,met=met,ro=ro); m.lathe((0,1.80,1.055),[(0,0),(.035,.01),(.02,.04),(0,.05)],GOLD,1,n=10,R=rx(.9),met=.95,ro=.3)
    m.bake(name,1,1,1); o=take(name); K.OUT[name]=o; q=shell(o,cloth or c,0 if cloth else team,0 if cloth else met,.85 if cloth else ro,neck=neck); take(name); merge(name,HOB,o,[(q,(0,0,0),list(range(len(HOB))),{})])
def flagpole(m,w=.95,h=.9,y=4.3): m.tube([(0,1.9,-.28),(0,y,-.42)],[.022,.016],WOODC,11,n=5); m.lathe((0,y,-.42),[(.04,0),(.02,.08),(0,.22)],GOLD,11,n=6,met=.9,ro=.3); flag2(m,11,0,-.44,y-.08,w,h)
def howdah():
    m=M(EB); c=(.33,.10,.06); m.box((0,2.90,-.42),(.56,.045,.72),c,0)
    for s in(-1,1): m.box((s*.56,3.06,-.42),(.030,.15,.72),c,0); m.box((s*.595,3.06,-.42),(.008,.09,.64),TC,0,team=1); m.tube([(s*.56,3.22,-1.14),(s*.56,3.22,.30)],[.028,.028],GOLD,0,n=6,met=.85,ro=.35); m.tube([(s*.50,2.88,-.9),(s*.80,2.1,-.9),(s*.75,1.35,-.9)],[.020]*3,(.45,.30,.16),0,n=5); m.tube([(s*.50,2.88,.1),(s*.80,2.1,.1),(s*.75,1.35,.1)],[.020]*3,(.45,.30,.16),0,n=5)
    for z in(-1.14,.30): m.box((0,3.00,z),(.56,.10,.030),c,0); [m.lathe((s*.56,3.20,z),[(.035,0),(.05,.05),(0,.14)],GOLD,0,n=8,met=.9,ro=.3) for s in(-1,1)]
    m.bake('hd_vijaya',1,1,1)
def tusks(): # ปลอกทองกับใบดาบต่อปลายงา
    m=M(EB)
    for s in(-1,1): m.tube([(s*.262,1.69,2.33),(s*.29,1.60,2.55),(s*.29,1.60,2.88),(s*.27,1.66,3.02)],[.080,.072,.056,.048],GOLD,1,n=10,met=.95,ro=.30); m.tube([(s*.28,1.64,2.96),(s*.25,1.72,3.22),(s*.17,1.92,3.52),(s*.08,2.16,3.68)],[.052,.075,.060,.004],STEEL,1,n=8,flat=.20,up=(1,0,0),met=.95,ro=.26)
    m.bake('eb_vijaya',1,1,1)
def royal(f,c,tiers,bw=.8,bh=.95): m=M(EB); parasol(m,0,-.10,4.7,1.05,c,tiers); banner(m,-.5,-1.0,4.7,bw,bh); banner(m,.5,-1.0,4.7,bw,bh,1); m.bake('gp_'+f,1,1,1)
# ---------- เรือ ----------
def lat(m,z,y0,L_,h,c=(.80,.75,.64),team=0,st=None): # ใบสามเหลี่ยม
    m.tube([(0,.2,z),(0,h,z)],[.065,.045],WOODC,0,n=6); a,b=V(.1,y0,z+L_*.55),V(.1,h+.75,z-L_*.45); m.tube([a,(a+b)/2,b],[.03,.05,.02],WOODC,0,n=5); q0=V(.16,y0-.1,z-L_*.5); N=9; v=[];F=[];G=[]
    for i in range(N):
        t=i/(N-1); p=a*(1-t)+b*t; q=a*(1-t)+q0*t
        for j in range(6): u=j/5; v.append(p*(1-u)+q*u+V(.34*math.sin(u*3.14)*math.sin(t*3.14),0,0))
    for i in range(N-1):
        for j in range(5): k=i*6+j; (G if st and i%3==2 else F).extend([(k,k+1,k+7),(k,k+7,k+6)])
    two(m,v,F,c,0,ro=.9,team=team); G and two(m,v,G,st,0,ro=.9,team=1)
def sq(m,z,y0,y1,w,c=(.80,.75,.64),cr=0): # ใบสี่เหลี่ยมกินลม cr=กากบาทเบอร์กันดี
    N=9;Q=6; v=[];F=[]; P=lambda u,t,e=0:V(u*w*(1-.10*t),y0+(y1-y0)*t,z+.10+.42*(1-u*u)*math.sin(min(t,1)*3.14)**.7+e)
    for j in range(Q+1):
        for i in range(N): v.append(P((i/(N-1)-.5)*2,j/Q))
    for j in range(Q):
        for i in range(N-1): a=j*N+i; F+=[(a,a+1,a+N+1),(a,a+N+1,a+N)]
    two(m,v,F,c,0,ro=.92); m.tube([(-w,y1+.03,z+.08),(0,y1+.05,z+.08),(w,y1+.03,z+.08)],[.03,.05,.03],WOODC,0,n=6)
    if cr:
        for e in(.025,-.025):
            for d in(-1,1):
                vv=[];G=[]
                for i in range(13): t=.12+.76*i/12; u=d*(t-.5)*1.5; w_=.055+.022*(i%2); vv+=[P(u-w_,t,e),P(u+w_,t,e)]
                for i in range(12): k=2*i; G+=[(k,k+1,k+3),(k,k+3,k+2)]
                m.add(vv,G if e>0 else [q[::-1] for q in G],(.60,.035,.03),0,ro=.9)
def rect(m,z,y0,y1,w,c=(.66,.56,.38),x=0,tilt=.35): # ใบตันจา ใบเสื่อสี่เหลี่ยมเอียงแบบนูซันตารา บนเสาสามขา
    [m.tube([(s*.30*(a!=0)+0*a,.3,z+a*.35),(0,y1*.86,z)],[.05,.035],WOODC,0,n=6) for s,a in((-1,-1),(1,-1),(0,1))]; N=8;Q=5; v=[];F=[];G=[]
    for j in range(Q+1):
        for i in range(N): u=i/(N-1)-.42; t=j/Q; v.append(V(x+.34*math.sin(t*3.14)*math.sin(i/(N-1)*3.14)+.05,y0+(y1-y0)*t+u*w*tilt,z-u*w))
    for j in range(Q):
        for i in range(N-1): a=j*N+i; (G if i%3==1 else F).extend([(a,a+1,a+N+1),(a,a+N+1,a+N)])
    two(m,v,F,c,0,ro=.9); two(m,v,G,TC,0,ro=.9,team=1); m.tube([v[i] for i in range(N)],[.03]*N,(.45,.32,.16),0,n=5); m.tube([v[Q*N+i] for i in range(N)],[.03]*N,(.45,.32,.16),0,n=5)
def prow(m,kind,z,y):
    if kind=='ram': m.tube([(0,y,z-.2),(0,y+.06,z+.7),(0,y+.16,z+1.5)],[.12,.08,.02],(.24,.14,.08),0,n=7); m.tube([(0,y+.14,z+1.25),(0,y+.17,z+1.55)],[.05,.01],BRONZE,0,n=7,met=.95)
    if kind=='curl': m.tube([(0,y,z-.2),(0,y+.55,z+.25),(0,y+1.05,z+.15),(0,y+1.15,z-.15),(0,y+.95,z-.20)],[.13,.10,.07,.05,.02],GOLD,0,n=8,met=.85,ro=.35)
    if kind=='naga': Y.dragon and m.tube([(0,y,z-.3),(0,y+.5,z+.15),(0,y+.95,z+.35)],[.16,.13,.12],(.16,.26,.15),0,n=8,ro=.5); m.tube([(0,y+.95,z+.28),(0,y+.95,z+.72)],[.14,.06],(.16,.26,.15),0,n=8,ro=.5); [m.tube([(s*.07,y+1.05,z+.30),(s*.14,y+1.30,z+.10)],[.035,.006],GOLD,0,n=5,met=.9) for s in(-1,1)]
def gunbow(m,y=.82,z=2.5,r=1.): m.box((0,y-.32,z+.5),(.45,.05,.55),(.34,.21,.12),0); m.lathe((0,y,z),[(0,-.1),(.10*r,0),(.11*r,.1),(.085*r,1.2),(.11*r,1.25),(.11*r,1.34),(.06*r,1.35),(.055*r,1.1)],BRONZE,0,n=14,R=rx(math.pi/2-.03),met=.95,ro=.34)
def crewm(f,top,h1,h2,hc,sk,lg): return Y.men(f,top,h1,h2,hc,sk,lg)
def fast(f,MU,CP,c1,c2,sheer,bow,zs=(-2.5,-1.7,-.9,.5,1.3,2.1),L=8.8,W=.92,sail=None,roof=None,gun=0):
    m=M(Y.WB([])); hull(m,L,W,c1,c2,sheer=sheer); C=Y.oars(m,4,zs,W*.87,.42); m.b=Y.WB(C); m.box((0,.20,-.15),(.58,.03,.55),(.34,.21,.12),0); [m.box((0,.40,z),(W*.76,.025,.10),(.34,.21,.12),0) for z in zs]; prow(m,bow,L*.478,.45+sheer[0]*.55); gun and gunbow(m); sail and sail(m); roof and awn(m,roof if roof!=1 else TC,roof==1,-L*.475,-L*.33); Y.pennant(m,0,-L*.47,3.2); m.bake('_h',1,1,1); merge('wb_'+f,Y.WB(C),take('_h'),[(MU,(-.24,.22,-.30),1,{}),(MU,(.26,.22,.05),2,{}),(CP,(0,.44,-L*.375),3,{})])
def galley(f,MU,GN,CP,c1,sheer,bow,sails,zs=(-2.6,-1.9,-1.2,1.0),L=9.6,W=1.12,roof=1,side=1):
    m=M(Y.GB([])); hull(m,L,W,c1,(.28,.17,.09),sheer=sheer); C=Y.oars(m,5,zs,W*.90,.45); m.b=Y.GB(C); m.box((0,.30,2.2),(W*.62,.04,.95),(.34,.21,.12),0); prow(m,bow,L*.478,.45+sheer[0]*.5)
    m.lathe((0,.98,2.75),[(0,-.14),(.06,-.12),(.05,-.04),(.17,0),(.19,.09),(.17,.14),(.165,.7),(.185,.72),(.185,.78),(.15,.82),(.125,2.0),(.155,2.06),(.17,2.14),(.13,2.2),(.085,2.2),(.08,1.9)],BRONZE,1,n=18,R=rx(math.pi/2-.03),met=.95,ro=.34); [m.box((s*.22,.58,3.0),(.05,.24,.55),(.26,.15,.08),0) for s in(-1,1)]
    if side:
        for s in(-1,1):
            for z in(-.3,.45): m.lathe((s*W*.55,.72,z),[(0,-.05),(.06,0),(.05,.5),(.065,.55),(.04,.56)],BRONZE,0,n=10,R=rz(-s*math.pi/2),met=.95,ro=.36)
    sails(m); roof and awn(m,TC if roof==1 else roof,roof==1,-L*.47,-L*.31); Y.pennant(m,0,-L*.46,3.6,1.2,.6); m.bake('_h',1,1,1); merge('gb_'+f,Y.GB(C),take('_h'),[(GN,(-.58,.34,1.9),2,{}),(GN,(.58,.34,1.8),3,dict(mx=1)),(CP,(0,.44,-L*.38),4,{}),(MU,(-.35,.30,-.75),0,{}),(MU,(.38,.30,.65),0,{})])
def galleon():
    lg=(.30,.10,.08); MU,GN,CP=crewm('spain','plate','po','po2','po_g',(.62,.44,.34),lg); CW=(.80,.75,.64); SB=(.66,.46,.12)
    fast('spain',MU,CP,(.30,.10,.06),(.32,.20,.11),(.30,.85),'ram',zs=(-2.6,-1.9,-1.2,-.5,.6,1.3,2.0),sail=lambda m:lat(m,.35,1.25,3.9,3.5,st=TC),roof=1,gun=1)
    L,W=9.2,1.38; f=lambda t:1-.60*max(0,t)**3.2-.24*max(0,-t)**4; y1=lambda t:1.10+.34*max(0,t)**3+1.25*max(0,-t)**2.6; m=M(Y.GB([])); Y.shape(m,L,W,(.20,.115,.06),-.44,y1,f); C=[(f'r{i}{n}',0,(0,.3,0)) for i in range(4) for n in'RL']; m.b=Y.GB(C); Y.deck(m,L*.96,W,f,1.05); Y.ports(m,W,f,L,(-2.8,-1.9,-1.0,-.1,.8,1.7),.50); Y.ports(m,W,f,L,(-2.3,-1.3,.3,1.3),1.02)
    for s in(-1,1): m.tube([(s*(W*f(t)+.035),.78,t*L/2) for t in np.linspace(-.97,.97,19)],[.075]*19,SB,0,n=6,ro=.6); m.tube([(s*(W*f(t)+.02),1.24+1.1*max(0,-t)**2.6,t*L/2) for t in np.linspace(-.97,.97,19)],[.085]*19,TC,0,n=6,team=1,ro=.7)
    for z0,z1,y,h in((-4.55,-2.2,1.05,1.15),(-4.70,-3.0,2.20,.85),(-4.80,-3.8,3.05,.55),(2.7,4.1,1.20,.70)):
        zc,zl=(z0+z1)/2,(z1-z0)/2; w=W*f(zc*2/L)*.90; m.box((0,y+h/2,zc),(w,h/2,zl),(.25,.145,.08),0); m.box((0,y+h,zc),(w+.06,.035,zl+.06),(.36,.23,.13),0)
        for s in(-1,1): m.box((s*(w+.01),y+h*.55,zc),(.012,h*.20,zl*.92),SB,0); [m.box((s*(w+.02),y+h*.55,zc+q*zl*.6),(.014,h*.15,.10),(.03,.04,.05),0) for q in(-1,0,1)]; m.tube([(s*w,y+h+.28,z0),(s*w,y+h+.28,z1)],[.022,.022],(.24,.14,.08),0,n=5); [m.tube([(s*w,y+h,z0+(z1-z0)*i/4),(s*w,y+h+.28,z0+(z1-z0)*i/4)],[.018,.018],(.24,.14,.08),0,n=4) for i in range(5)]
    [m.box((x,2.1,-4.62),(.13,.18,.02),(.60,.46,.18),0,met=.3) for x in(-.45,0,.45)]; m.tube([(0,1.6,4.1),(0,2.1,5.1),(0,2.7,6.2)],[.10,.075,.04],WOODC,0,n=7); m.tube([(0,1.2,4.1),(0,1.25,4.8),(0,1.10,5.3)],[.20,.13,.04],(.30,.18,.10),0,n=7)
    for x in(-.35,.35): m.lathe((x,3.75,-4.75),[(.03,0),(.10,.06),(.11,.26),(.04,.36),(0,.46)],GOLD,0,n=8,met=.8,ro=.3)
    for z,h in((.35,7.2),(2.9,6.0)): m.tube([(0,.6,z),(0,h,z)],[.095,.045],WOODC,0,n=7); m.lathe((0,h*.68,z),[(.05,-.12),(.22,.10),(.23,.16),(.05,.14)],(.28,.16,.09),0,n=10)
    sq(m,.35,2.05,4.6,1.65,CW,1); sq(m,.35,5.05,6.7,1.08,CW); sq(m,2.9,2.45,4.55,1.2,CW,1); sq(m,2.9,4.85,5.8,.8,CW); lat(m,-2.7,3.9,3.2,5.6,CW); Y.pennant(m,0,.32,8.0,1.5,.55); m.bake('_h',1,1,1); merge('gb_spain',Y.GB(C),take('_h'),[(CP,(0,3.32,-3.5),4,{}),(MU,(-.5,1.09,-1.2),0,{}),(MU,(.5,1.09,.5),0,{}),(MU,(0,1.94,3.3),0,{})])
# ---------- อาณาจักร ----------
def arakan():
    std('arakan',(.20,.11,.06)).bake('cb_arakan',1,1,1); MU,GN,CP=crewm('arakan','vest','ma','ma','ma_g',MD,(.12,.14,.24)); PM,PG,PC=crewm('arakan','doub','po','po2','po_g',(.62,.44,.34),(.30,.10,.08))
    fast('arakan',MU,CP,(.10,.10,.17),(.26,.15,.08),(.65,1.25),'naga',L=9.0,W=.78,zs=(-2.7,-2.0,-1.3,-.6,.5,1.2)); galley('arakan',PM,PG,CP,(.13,.12,.18),(.55,1.15),'ram',lambda m:(lat(m,-1.5,1.3,3.4,3.8,st=TC),lat(m,1.1,1.2,2.6,3.0,st=TC)),zs=(-2.9,-2.2,1.2,1.9))
    royal('arakan',(.82,.78,.66),3)
def makas():
    std('makas',(.24,.13,.07)).bake('cb_makas',1,1,1); lela(); MU,GN,CP=crewm('makas','vest','ma','ma2','ma_g',MD,(.10,.075,.07))
    fast('makas',MU,CP,(.20,.12,.065),(.30,.18,.10),(.75,1.0),'curl',W=.86,zs=(-2.5,-1.8,-1.1,.9,1.6,2.3),sail=lambda m:rect(m,-.1,1.35,3.5,2.3)); galley('makas',MU,GN,CP,(.19,.11,.06),(.65,1.2),'curl',lambda m:(rect(m,-1.1,1.5,4.5,3.1),rect(m,1.35,1.3,3.3,1.9)),L=10.2,W=1.2,zs=(-3.0,-2.3,.9,1.9),roof=(.55,.42,.24))
    hb('hg_makas',(.50,.50,.50),team=1,ro=.7,cloth=(.30,.20,.08),neck=0,fin=lambda m:flagpole(m,.45,1.5))
def vijaya():
    std('vijaya',(.34,.09,.05),fat=1.05).bake('cb_vijaya',1,1,1); tusks(); howdah(); royal('vijaya',(.66,.07,.10),2,1.0,.8); MU,GN,CP=crewm('vijaya','vest','mu','mu','mu_g',MD,(.60,.56,.48))
    fast('vijaya',MU,CP,(.26,.10,.055),(.32,.20,.11),(.55,1.05),'curl',sail=lambda m:lat(m,.55,1.25,3.2,3.2,st=TC)); galley('vijaya',MU,GN,CP,(.24,.10,.055),(.5,1.1),'curl',lambda m:(lat(m,-1.2,1.35,3.8,4.1,st=TC),lat(m,1.3,1.2,2.5,3.0)))
def otto():
    std('otto',(.28,.15,.08),L=1.55,fat=1.75,wh=.62,spoke=.58).bake('cb_otto',1,1,1); light('otto','darb'); LGT=(.62,.44,.34); MU,GN,CP=crewm('otto','tunic','mu','mu','mu_g',LGT,(.12,.17,.32))
    fast('otto',MU,CP,(.34,.05,.04),(.32,.20,.11),(.35,.95),'ram',zs=(-2.6,-1.9,-1.2,-.5,.6,1.3,2.0),L=9.4,sail=lambda m:lat(m,.35,1.25,4.0,3.6,st=TC),roof=1,gun=1); galley('otto',MU,GN,CP,(.30,.05,.04),(.45,1.15),'ram',lambda m:(lat(m,-1.1,1.35,4.3,4.3,st=TC),lat(m,1.35,1.2,3.0,3.3,st=TC)),L=10.4,W=1.22,zs=(-3.1,-2.4,-.9,1.4))
    hb('hb_otto',(.46,.46,.48),met=.9,ro=.36,cloth=(.30,.24,.20)); hb('hg_otto',(.80,.62,.26),met=.9,ro=.38,cloth=(.42,.05,.05),neck=0,fin=lambda m:flagpole(m,1.05,.95))
def spain():
    std('spain',(.33,.20,.11),L=1.1).bake('cb_spain',1,1,1); light('spain','falc'); galleon(); hb('hg_spain',(.46,.46,.48),met=.9,ro=.34,fin=lambda m:flagpole(m,1.05,1.0,4.4))
def songhai():
    std('songhai',(.36,.24,.14),IR).bake('cb_songhai',1,1,1); bulls(); camelb(); DK=(.20,.115,.07); MU,GN,CP=crewm('songhai','vest','mu','mu','mu_g',DK,(.60,.56,.48))
    fast('songhai',MU,CP,(.30,.19,.11),(.36,.24,.14),(.45,.75),'none',L=10.2,W=.66,zs=(-3.1,-2.4,-1.7,-1.0,1.0,1.8)); galley('songhai',MU,GN,CP,(.30,.19,.11),(.4,.7),'none',lambda m:awn(m,(.62,.50,.30),0,-2.6,.2),L=10.6,W=.96,zs=(-3.3,.8,1.5,2.2),roof=1,side=0)
    hb('hb_songhai',(.78,.70,.52),ro=.9,cloth=(.62,.54,.38)); hb('hg_songhai',(.55,.55,.55),team=1,ro=.9,cloth=(.74,.68,.54),fin=lambda m:flagpole(m,.9,1.1))
def mamluk():
    std('mamluk',(.30,.17,.09)).bake('cb_mamluk',1,1,1); SK=(.56,.37,.25); K.SK.append(SK); MU,GN,CP=crewm('mamluk','tunic','mu','mu','mu_g',SK,(.60,.56,.48))
    fast('mamluk',MU,CP,(.36,.24,.12),(.34,.22,.12),(.5,.9),'ram',sail=lambda m:lat(m,.45,1.25,4.0,3.5,st=TC)); galley('mamluk',MU,GN,CP,(.34,.22,.11),(.5,1.1),'ram',lambda m:(lat(m,-1.2,1.35,4.2,4.2,st=TC),lat(m,1.35,1.2,2.8,3.1)))
    hb('hb_mamluk',(.52,.50,.46),met=.85,ro=.38,cloth=(.46,.33,.12)); hb('hg_mamluk',(.80,.62,.26),met=.8,ro=.4,cloth=(.14,.20,.34),fin=lambda m:flagpole(m,.95,.95))
if __name__=='__main__': f=sys.argv[1]; globals()[f](); write(f'm_{f}.json')
