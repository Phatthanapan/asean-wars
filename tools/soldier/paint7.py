"""วัสดุของ 7 อาณาจักร (ยะไข่ มากัสซาร์ วิชัยนคร ออตโตมัน สเปน ซองไฮ มัมลูก) ต่อเข้ากับ paint.py"""
import paint
from paint import *
# ผ้าสีพื้น: สี, ซีด, เปื้อน
CL = dict(white=((.80, .77, .70), .1, .35), cream=((.72, .64, .50), .2, .4), indigo=((.115, .15, .26), .25, .35), black=((.085, .08, .085), .12, .3), brown=((.36, .24, .15), .25, .4), red=((.46, .085, .06), .15, .3), olive=((.34, .32, .20), .25, .4), ochre=((.62, .42, .17), .2, .35), blue=((.16, .25, .42), .2, .35), hosew=((.70, .66, .58), .1, .4))
MT = ('mail', 'plate', 'plateg', 'plateb', 'bronze')
_h, _c = paint.height, paint.color
def height(mat, P, p):
    x, y, z = P.T; a = np.arctan2(x, z)
    if mat in CL or mat in ('tcloth', 'kaftan', 'doublet', 'slops', 'batik', 'check', 'goldcloth', 'stripe', 'turban', 'turbant', 'felt', 'felt2'):
        h = .0005*noise(P, 70, 9, 3)
        if mat.startswith('turban'): h = h+.0022*noise(np.stack([a*5, y*75, z*8], 1), 1, 3, 3)
        if mat == 'doublet': h = h+.0016*np.abs(np.sin(a*.17/.026*math.pi))**.5
        if mat == 'slops': h = h+.005*np.abs(np.sin(a*9))**.6
        return h
    if mat == 'mail': u, w = a*.17/.0105, y/.0085; return .0016*np.abs(np.sin(u*math.pi+math.pi/2*(np.floor(w) % 2)))*np.abs(np.sin(w*math.pi))
    if mat in ('plate', 'plateg', 'plateb'): return .0001*noise(P, 40, 4, 2)
    if mat == 'scale': u, w = a*.17/.022, y/.019; return .0022*(1-(w % 1))*(np.abs(np.sin(math.pi*(u+.5*(np.floor(w) % 2)))) > .18)
    if mat in ('hide', 'dhal'): return .0008*noise(P, 55, 4, 3)
    if mat == 'kalkan': r = np.hypot(x, y); return .0022*np.abs(np.sin(r*math.pi/.012))
    if mat == 'boot': return .0006*noise(P, 60, 4, 3)
    if mat == 'beard': return .0022*noise(np.stack([a*40, y*12, z*30], 1), 1, 6, 3)
    return _h(mat, P, p)
def color(mat, P, N, ao, uv0, p, man):
    x, y, z = P.T; a = np.arctan2(x, z); O = np.ones((len(P), 3))
    known = mat in CL or mat in MT or mat in ('tcloth', 'kaftan', 'doublet', 'slops', 'batik', 'check', 'goldcloth', 'stripe', 'turban', 'turbant', 'felt', 'felt2', 'scale', 'hide', 'dhal', 'kalkan', 'boot', 'bootr', 'beard', 'plume', 'plumew', 'clay', 'flame', 'bigsh', 'ebony')
    if mat == 'skin' and man.get('tone'): # คิ้ว และไรหนวดใต้เครา
        c, r = _c(mat, P, N, ao, uv0, p, man); e = man['eye']; X = np.abs(x); f = z > e[2]-.045; t = (X-.012)/.040; yb = e[1]+.0165+.009*np.sin(np.clip(t, 0, 1)*2.2); w = .0042*(1-.55*np.clip(t, 0, 1)); b = sm(w+.0016, w*.5, np.abs(y-yb))*sm(-.05, .06, t)*sm(1.08, .9, t)*f; n_ = noise(np.stack([x*260, y*700, z*200], 1), 1, 5, 2); c = mix(c, C(.07, .05, .04)*O, b*(.55+.5*n_))
        if man.get('beard'): d = sm(e[1]-.058, e[1]-.074, y+.045*sm(e[2]-.05, e[2]-.10, z)*-1)*sm(e[1]-.158, e[1]-.138, y)*sm(e[2]-.125, e[2]-.095, z)*(1-sm(.012, .006, np.abs(y-e[1]+.079))*(X < .026)); c = mix(c, c*C(.42, .38, .36), np.clip(d, 0, 1)*.75*(.6+.6*n_))
        return c, r
    if not known: return _c(mat, P, N, ao, uv0, p, man)
    n1, n2, n3 = noise(P, 7, 11), noise(P, 30, 12), noise(P, 110, 13, 3); cav = sm(.35, .95, ao); h = p.get('hem', -9); GD = C(.80, .58, .22)*(.72+.45*n2)[:, None]
    def cloth(c, fade=.2, dirt=.4):
        c = C(*c)*O; c = c*(.84+.30*n2+.12*(n3-.5))[:, None]; c = mix(c, c*.85+.15*c.mean(1, keepdims=True)+.07, fade*sm(.45, .75, n1)*cav); c = mix(c, C(.36, .28, .19)*O*.8, dirt*sm(.95, .30, y)*sm(.35, .7, n1*.5+n2*.5)); return c*(.55+.45*cav)[:, None]
    if mat in CL:
        c = cloth(*CL[mat]); c = mix(c, c*.6, sm(.004, .0025, np.abs(y-h-.014)))
        if p.get('trim'): c = mix(c, GD if p['trim'] == 2 else cloth((.80, .76, .68)), sm(.016, .014, np.abs(y-h-.022)))
        return c, np.full(len(P), .9)
    if mat == 'tcloth': c = cloth((.84, .81, .78), .15, .25); c = mix(c, c*.6, sm(.004, .0025, np.abs(y-h-.014))); return c, np.full(len(P), .88)
    if mat in ('turban', 'turbant'): cav = sm(.05, .6, ao); c = cloth((.80, .77, .70) if mat == 'turban' else (.85, .82, .80), .1, 0); return c, np.full(len(P), .9)
    if mat in ('felt', 'felt2'): c = cloth((.84, .81, .74) if mat == 'felt' else (.48, .07, .05), .1, 0); return c, np.full(len(P), .95)
    if mat == 'kaftan': # เสื้อคลุมผ่าหน้า ขลิบทอง กระดุมเชือกถัก
        c = cloth((.84, .80, .77), .12, .2); fr = z > 0; g = sm(.009, .007, np.abs(np.abs(x)-.012))*fr; g = np.maximum(g, sm(.008, .006, np.abs(y-h-.018))); b = (np.abs(x) < .075)*fr*(y > .98)*sm(.005, .0035, np.abs(((y-.98)/.048) % 1-.5)*.048); g = np.maximum(g, b); return mix(c, GD, g*.92), .87-.3*g
    if mat == 'doublet': # เสื้อรัดรูปแบบยุโรป มีแนวเย็บและกระดุมกลางอก
        c = cloth((.82, .78, .75), .12, .2); s = np.abs(np.sin(a*.17/.026*math.pi)); c = c*(.72+.28*sm(0, .3, s))[:, None]; g = (np.hypot(x, (((y-.9)/.032) % 1-.5)*.032) < .0055)*(z > 0)*1.; return mix(c, GD, g), .88-.4*g
    if mat == 'slops': c = cloth((.84, .80, .77), .1, .25); s = np.sin(a*18) > .25; c = mix(c, C(.78, .62, .30)*(.6+.6*n2)[:, None]*(.5+.5*cav)[:, None], s*.9); return c, np.full(len(P), .85)
    if mat == 'batik':
        c = cloth((.27, .15, .09), .15, .25); u, w = a*.17/.042, y/.042; d = np.hypot((u+w) % 1-.5, (u-w) % 1-.5); g = sm(.20, .16, d)-sm(.10, .07, d); l = sm(.035, .02, np.minimum(np.abs((u+w) % 1-.0), np.abs((u-w) % 1-.0))); return mix(c, C(.74, .60, .38)*(.7+.4*n2)[:, None], np.clip(g+l, 0, 1)*.8), np.full(len(P), .88)
    if mat == 'check': # ผ้าตาของบูกิส มากัสซาร์
        c = cloth((.80, .76, .73), .12, .3); u, w = (a*.17/.060) % 1, (y/.060) % 1; k = (u < .38)*1.+(w < .38)*1.; c = c*(1-.34*k)[:, None]; l = np.maximum(sm(.022, .012, np.abs(u-.69)), sm(.022, .012, np.abs(w-.69))); return mix(c, GD, l*.75), np.full(len(P), .88)
    if mat == 'stripe': c = cloth((.84, .80, .77), .1, .3); k = np.sin(a*.17/.034*math.pi) > .35; return mix(c, cloth((.78, .72, .58)), k*.9)*1., np.full(len(P), .88)
    if mat == 'goldcloth': # ผ้ายกทองลายก้านขด
        c = cloth((.84, .79, .75), .08, .1); u, w = a*.17/.070, y/.085; w = w+.5*(np.floor(u) % 2); d = np.hypot((u % 1-.5)*1.3, w % 1-.5); g = np.maximum(sm(.34, .31, d)-sm(.27, .24, d), sm(.15, .12, d)*(np.abs(np.sin(np.arctan2(w % 1-.5, u % 1-.5)*3)) > .35)); fr = (z > 0)*sm(.020, .017, np.abs(x)); g = np.maximum.reduce([g, fr, sm(.030, .027, np.abs(y-h-.030))]); return mix(c, GD, g*.95), .84-.3*g
    if mat == 'mail': r = np.abs(np.sin(a*.17/.0105*math.pi+math.pi/2*(np.floor(y/.0085) % 2)))*np.abs(np.sin(y/.0085*math.pi)); c = C(.50, .49, .475)*(.42+.75*r)[:, None]*(.72+.5*n2)[:, None]; c = mix(c, C(.30, .21, .14)*O, .35*sm(.55, .8, n2)); e = sm(.014, .012, np.abs(y-h-.012)); return mix(c*(.45+.55*cav)[:, None], GD, e*.8), .42+.2*n2
    if mat in ('plate', 'plateg', 'plateb'):
        c = (C(.13, .125, .13) if mat == 'plateb' else C(.62, .62, .625))*(.88+.12*n3+.08*(n2-.5))[:, None]; c = mix(c, C(.34, .25, .17)*O, .28*sm(.6, .85, n2)*(mat == 'plate')); y0, y1 = P[:, 1].min(), P[:, 1].max(); g = 0
        if mat != 'plate': g = np.maximum(sm(.010, .008, np.minimum(y-y0, y1-y)), sm(.006, .004, np.abs(np.abs(x)-.045-.02*np.sin(y*40)))*(z > 0)*(mat == 'plateg')); c = mix(c, GD, g)
        return c*(.55+.45*cav)[:, None], .30+.22*n2
    if mat == 'bronze': c = C(.46, .33, .17)*(.65+.55*n2)[:, None]; return mix(c, C(.20, .22, .15)*O, .4*sm(.55, .8, n1)), .42+.2*n2
    if mat == 'scale': u, w = a*.17/.022, y/.019; e = (w % 1 < .14)+(np.abs(np.sin(math.pi*(u+.5*(np.floor(w) % 2)))) < .16); c = C(.50, .48, .44)*(.7+.5*n2)[:, None]; return c*(1-.6*np.clip(e, 0, 1))[:, None]*(.5+.5*cav)[:, None], .4+.2*n2
    if mat == 'hide': # หนังสัตว์ขึงแห้ง มีด่าง
        r = np.hypot(x, y); c = C(.56, .41, .25)*(.7+.5*n2)[:, None]; c = mix(c, C(.20, .12, .075)*O*(.7+.6*n3)[:, None], sm(.52, .58, n1)); return mix(c, cloth((.80, .76, .70)), sm(.008, .006, np.abs(r-p.get('R', .3)*.80))), .62+.15*n2
    if mat == 'dhal': # โล่หนังลงรัก มีแถบสีทัพ
        r = np.hypot(x, y); R = p.get('R', .28); th = np.arctan2(y, x); c = C(.10, .062, .045)*(.75+.7*n2)[:, None]; g = np.maximum.reduce([sm(.005, .0035, np.abs(r-R*.93)), sm(.004, .003, np.abs(r-R*.62)), sm(.02, .0, np.abs(np.sin(th*4))*.2)*(r > R*.66)*(r < R*.88)*.9]); return mix(c, GD, g), .30+.25*n2
    if mat == 'kalkan': # โล่หวายพันไหมเป็นวง
        r = np.hypot(x, y); R = p.get('R', .3); th = np.arctan2(y, x); k = (r/R*6).astype(int); c = cloth((.84, .80, .77), .1, 0); z_ = ((np.sin(th*8+r*30) > .3) & (k % 2 == 1)); c = mix(c, C(.80, .70, .44)*O*(.7+.5*n2)[:, None], z_*.95); c = mix(c, C(.10, .12, .20)*O, (k % 3 == 0)*.85); return c, np.full(len(P), .7)
    if mat == 'bigsh': # โล่ใหญ่บังทั้งตัว ทาสีทัพ ขอบทอง ลายบัว
        u, w = x/p['w'], (y-p['yc'])/p['h']; c = C(.80, .77, .74)*(.70+.42*n2)[:, None]; r = np.hypot(x, y-p['yc']); th = np.arctan2(y-p['yc'], x); e = np.maximum(np.abs(u), np.abs(w)); pet = .11+.045*np.abs(np.cos(th*4)); g = np.maximum.reduce([sm(.05, .04, np.abs(e-.90)), sm(.007, .005, np.abs(r-pet)), sm(.006, .004, np.abs(r-.185)), (np.abs(np.abs(w)-.68) < .03)*1.]); return mix(c, GD, g*(1-.6*sm(.58, .7, n3*.5+n2*.5))), .5+.25*n2
    if mat in ('boot', 'bootr'): c = (C(.17, .105, .07) if mat == 'boot' else C(.42, .09, .055))*(.65+.7*n2)[:, None]; c = mix(c, C(.36, .28, .19)*O, .5*sm(.14, .02, y)*sm(.35, .65, n2)); return c*(.5+.5*cav)[:, None], .55+.25*n2
    if mat == 'beard': c = C(*p.get('hc', (.075, .058, .048)))*(.55+.9*n3)[:, None]; return c*(.5+.5*cav)[:, None], .7+.2*n3
    if mat in ('plume', 'plumew'): c = cloth((.84, .80, .78) if mat == 'plume' else (.84, .80, .72), .05, 0)*(.75+.5*n3)[:, None]; return c, np.full(len(P), .95)
    if mat == 'clay': return C(.50, .29, .17)*(.7+.5*n2)[:, None], np.full(len(P), .75)
    if mat == 'flame': k = np.clip((y-p['y0'])/.16, 0, 1); return mix(C(1, .80, .30)*O, C(.95, .28, .04)*O, k), np.full(len(P), 1.)
    if mat == 'ebony': return C(.13, .085, .06)*(.6+.8*n2)[:, None], .4+.2*n2
paint.height, paint.color = height, color
T_ = (0, 1, 0)
paint.ATT.update(tcloth=T_, kaftan=T_, doublet=T_, slops=T_, check=T_, stripe=T_, goldcloth=T_, turbant=T_, kalkan=T_, bigsh=T_, plume=T_, mail=(.75, 0, 0), plate=(.9, 0, 0), plateg=(.9, 0, 0), plateb=(.8, 0, 0), bronze=(.85, 0, 0), scale=(.8, 0, 0))
