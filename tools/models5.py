"""ปืนใหญ่ รถศึก และเกราะม้าแบบไม่มีคนของ 13 อาณาจักรเดิม เติมท้ายไฟล์ m_*.json ที่มีอยู่ (คนเป็นทหารแบบละเอียด): python3 tools/models5.py [ชื่อไฟล์ ...]
รันซ้ำได้ ของที่เคยเติมจะถูกแทนที่ ถ้าสร้าง m_<f>.json ใหม่ด้วย models2/models3 ต้องรันไฟล์นี้ต่อ"""
import sys,os,json,base64; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from models4 import *
_T=f'_t{os.getpid()}.json'; ADD=('cb_','cl_','cr_','cw_','cm_','hb_','hg_'); DIM=dict(pos=('<f4',3),nor=('i1',4),col=('u1',4),aux=('u1',4),bi=('u1',4),idx=('<u2',1))
def append(path):
    K.write(_T); T=json.load(open(K.O+_T)); os.remove(K.O+_T); M_=json.load(open(K.O+path)); D=base64.b64decode(T.pop('_b')); B=base64.b64decode(M_.pop('_b')); old=[k for k in M_ if k.startswith(ADD)]
    if old: B=B[:min(M_[k]['pos'] for k in old)]; [M_.pop(k) for k in old]
    for k,h in T.items():
        for q in DIM: h[q]+=len(B)
        M_[k]=h
    M_['_b']=base64.b64encode(B+D).decode(); json.dump(M_,open(K.O+path,'w')); print(path,list(T),len(D)//1024,'KB'); K.OUT.clear()
def bare(mod,fn,names): # สร้างรถเดิมซ้ำโดยตัดคนออก
    nop=lambda *a,**k:None; sv={}; B0=M.bake
    for m in (K,Z,Y):
        for n in ('crew2','horse_crew','ele_crew','boats2','joseon_boats','portu_boats','body','hats','man','cann','rider','rename'):
            if hasattr(m,n): sv[m,n]=getattr(m,n); setattr(m,n,nop)
    M.bake=lambda s,name,*a:B0(s,names[name],1,1,1) if name in names else None
    try: getattr(mod,fn)()
    except KeyError as e: print('ข้าม',e)
    finally:
        M.bake=B0; [setattr(m,n,v) for (m,n),v in sv.items()]; [K.OUT.pop(k) for k in list(K.OUT) if k not in names.values()]
def rows(q,c,k2=2): # เกราะเกล็ดเป็นแถวแนบตัวม้า แบ่งหน้าสามเหลี่ยมให้ละเอียดพอจะเห็นแถว ขอบเป็นแถบสี
    f=q['f']; v=q['v']; K_=('v','n','col','team','met','ro','ao','sf','bw','ix')
    for _ in range(k2):
        E=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1); u,ix=np.unique(E,axis=0,return_inverse=True); ix=ix.ravel(); n0=len(q['v']); F=len(f); a,b,c_=ix[:F]+n0,ix[F:2*F]+n0,ix[2*F:]+n0
        for k in K_: q[k]=np.concatenate([q[k],q[k][u[:,0]] if k=='ix' else (q[k][u[:,0]]+q[k][u[:,1]])/2])
        q['bw'][n0:]=np.where((q['ix'][u[:,0]]==q['ix'][u[:,1]]).all(1)[:,None],q['bw'][n0:],q['bw'][u[:,0]]); f=np.concatenate([np.stack([f[:,0],a,c_],1),np.stack([a,f[:,1],b],1),np.stack([c_,b,f[:,2]],1),np.stack([a,b,c_],1)])
    q['f']=f; q['n']/=np.linalg.norm(q['n'],axis=1,keepdims=True); v=q['v']; t=(v[:,1]*9)%1; br=(np.floor(v[:,1]*9)%2)*.5; s_=(v[:,2]*13+br)%1; q['v']=v+q['n']*(.016*(1-t))[:,None]
    sh=(.55+.55*t)*np.where(s_<.14,.55,1.); q['col']=np.array(c)[None]*sh[:,None]; q['ao']=.6+.4*t; return q
def armor(name,c,team=0,met=0,ro=.5,cloth=None,head=1,neck=1,fin=None): # เกราะม้าแนบตัว ตัวม้าเป็นเกล็ด คอเป็นผ้าหรือเกล็ด
    m=M(HOB); fin and fin(m)
    if head: m.tube([(0,1.84,.97),(0,1.72,1.10),(0,1.56,1.25)],[.075,.070,.050],c,1,n=8,flat=1.05,up=(1,0,0),team=team,met=met,ro=ro); m.lathe((0,1.80,1.055),[(0,0),(.035,.01),(.02,.04),(0,.05)],GOLD,1,n=10,R=rx(.9),met=.95,ro=.3)
    m.bake(name,1,1,1); o=take(name); K.OUT[name]=o; q=rows(shell(o,c,team,met,ro,neck=0,low=.86,out=.030),c,1 if name[:2]=='hb' else 2); L_=[q]
    if neck:
        k=shell(o,cloth or c,0,0,.85,neck=1,low=9,out=.024); L_.append(k)
    take(name); merge(name,HOB,o,[(q,(0,0,0),list(range(len(HOB))),{}) for q in L_])
pole=lambda w=.95,h=1.05,y=4.3:lambda m:flagpole(m,w,h,y)
def nobori(m): # ธงผืนยาวกับพู่น้ำเต้าทองหลังแม่ทัพญี่ปุ่น
    m.tube([(0,1.7,-.26),(0,4.9,-.34)],[.022,.015],LAC,11,n=5); m.tube([(0,4.85,-.34),(.62,4.85,-.34)],[.012,.010],LAC,11,n=4); m.box((.31,3.95,-.34),(.30,.88,.008),TC,11,team=1,ro=.85)
    for z,a in((-.33,1),(-.35,-1)): m.lathe((.31,4.38,z),[(0,0),(.17,.001),(.17,.008),(0,.009)],(.86,.83,.75),11,n=16,R=rx(a*math.pi/2))
    m.lathe((0,4.9,-.34),[(0,0),(.11,.06),(.13,.14),(.05,.24),(0,.26)],GOLD,11,n=12,met=.95,ro=.25)
def ayr(): std('sea').bake('cb_sea',1,1,1)
def viet(): std('viet',(.36,.06,.04)).bake('cb_viet',1,1,1)
def lanna(): std('lanna',(.20,.11,.06)).bake('cb_lanna',1,1,1)
def aceh(): std('aceh').bake('cb_aceh',1,1,1)
def ming(): std('ming',(.38,.07,.045)).bake('cb_ming',1,1,1); k=take('cb_ming'); bare(Z,'ming',dict(ming_wagon='cw_ming',ming_rocket='cr_ming')); K.OUT['cb_ming']=k; armor('hg_ming',(.80,.62,.26),met=.8,ro=.4,cloth=(.42,.06,.045),fin=pole())
def japan(): std('japan',(.10,.07,.05)).bake('cb_japan',1,1,1); armor('hg_japan',(.34,.045,.035),ro=.5,cloth=(.16,.10,.08),neck=0,head=0,fin=nobori)
def joseon(): std('joseon',(.28,.15,.08)).bake('cb_joseon',1,1,1); k=take('cb_joseon'); bare(Y,'joseon',dict(joseon_hwacha='cr_joseon')); K.OUT['cb_joseon']=k; armor('hb_joseon',(.50,.50,.50),team=1,ro=.7,cloth=(.24,.20,.19)); armor('hg_joseon',(.46,.45,.46),met=.8,ro=.4,cloth=(.30,.06,.05),fin=pole())
def mughal(): std('mughal',(.36,.08,.05)).bake('cb_mughal',1,1,1); k=take('cb_mughal'); R=K.rider; K.rider=lambda *a,**q:None; zamb(); K.rider=R; K.OUT.update(cm_mughal=take('mughal_camel'),cb_mughal=k); armor('hb_mughal',(.46,.46,.48),met=.9,ro=.36,cloth=(.40,.10,.06))
def mataram(): std('mataram',(.24,.13,.07)).bake('cb_mataram',1,1,1); lg_('mataram','ceb')
def portu(): std('portu',(.33,.20,.11)).bake('cb_portu',1,1,1); lg_('portu','ber'); armor('hg_portu',(.46,.46,.48),met=.9,ro=.34,cloth=(.30,.24,.20),fin=pole(1.05,1.0,4.4))
def lg_(f,st): c=Y.crew2; Y.crew2=lambda *a,**k:None; Y.lightgun(f,0,0,0,0,0,st); Y.crew2=c; K.OUT['cl_'+f]=take(f+'_lgun')
# ---------- เรือและเกวียน: ตัดคนออก จำตำแหน่งไว้ใน crew ให้เกมวางทหารแบบละเอียดแทน ----------
def boats_(file,mod,fn,names): # สร้างเรือเดิมซ้ำโดยไม่มีคน แล้วแทนที่ในไฟล์เดิม  fn=None คือ models.json
    nop=lambda *a,**k:None; import models4 as W4; mods=(K,Z,Y,W4); sv={}; WHO=('_row','_mus','_steer','_gnr','_cap'); CR={}; B0=M.bake; mg=K.merge; tk=K.take; cur=[None]
    def bake(s,name,*a):
        if name in('_mus','_gnr','_cap'): K.OUT[name]=dict(who=name[1:]); return
        if name in('_h','_beast','oxcart') or name in names or name in WHO: B0(s,name,*a); name in WHO and K.OUT[name].update(who=name[1:])
    def merge_(name,bones,base,items):
        it=[]; c=CR[name]=[]
        for o,off,bn,k in items:
            if 'who' in o: c.append([o['who'],*[round(float(x),3) for x in off],bones[bn][0],int(bool(k.get('mx')))]);
            if 'v' in o: it.append((o,off,bn,k))
        mg(name,bones,base,it)
    P=dict(hb=nop,human=nop,head=nop,musket=nop,sword=nop,rider=nop,merge=merge_)
    for m in mods:
        for n,v in P.items():
            if hasattr(m,n): sv[m,n]=getattr(m,n); setattr(m,n,v)
    M.bake=bake
    try: getattr(mod,fn)()
    finally: M.bake=B0; [setattr(m,n,v) for (m,n),v in sv.items()]
    [K.OUT.pop(k) for k in list(K.OUT) if k not in names]; assert set(K.OUT)==set(names),(fn,list(K.OUT)); K.write(_T); T=json.load(open(K.O+_T)); os.remove(K.O+_T); D=base64.b64decode(T.pop('_b')); F_=json.load(open(K.O+file)); B=base64.b64decode(F_.pop('_b')); O_=bytearray(); R_={}
    for k,h in F_.items(): # เรียงข้อมูลใหม่ทั้งไฟล์ ชื่อเดิมลำดับเดิม
        b=B
        if k in T: h,b=T[k],D; h['crew']=[['drive',0,.98,-.62,'cart',0]] if k=='oxcart' else CR.get(k,CR.get(k[:3]+'aceh'))
        for q,(t,c) in DIM.items():
            n=(h['i'] if q=='idx' else h['n'])*c*np.dtype(t).itemsize; a=b[h[q]:h[q]+n]; h[q]=len(O_); O_+=a; O_+=bytes(-len(O_)%4)
        R_[k]=h
    R_['_b']=base64.b64encode(bytes(O_)).decode(); json.dump(R_,open(K.O+file,'w')); print(file,{k:(T[k]['n'],T[k]['i']//3,len(R_[k]['crew'])) for k in T},len(B)//1024,'->',len(O_)//1024,'KB'); K.OUT.clear()
def boats(f):
    import models4 as W4
    if f=='sea': boats_('models.json',K,'boats',('warboat','gunboat')); boats_('models.json',K,'oxcart',('oxcart',)); return
    mod=W4 if f in('arakan','makas','vijaya','otto','spain','songhai','mamluk') else Y if f in('joseon','mughal','mataram','portu') else Z; boats_(f'm_{f}.json',mod,f,('wb_'+f,'gb_'+f))
BOATS=('sea','viet','aceh','ming','japan','joseon','mughal','mataram','portu','arakan','makas','vijaya','otto','spain','songhai','mamluk')
ALL=('ayr','lanna','viet','aceh','ming','japan','joseon','mughal','mataram','portu')
if __name__=='__main__': # ไม่ใส่ชื่อ = ทำทุกอย่าง   boat:<f> = เฉพาะเรือ
    for f in sys.argv[1:] or [*ALL,*('boat:'+b for b in BOATS)]:
        K.OUT.clear()
        if f[:5]=='boat:': boats(f[5:])
        else: globals()[f](); append(f'm_{f}.json')
