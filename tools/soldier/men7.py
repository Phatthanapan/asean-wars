"""ทหารของ 7 อาณาจักร: ยะไข่ มากัสซาร์ วิชัยนคร ออตโตมัน สเปน ซองไฮ มัมลูก"""
from kit7 import *
AS, CA, AF = 'asian_male', 'caucasian_male', 'african_male'
TH = (.78, .655, .565)
def P(race, skin, tone, **b):
    def mk(muscle=.66, weight=.42, age=.2, H=1.70, old=0, hose=None, **k): return Man7(skin=('middleage_' if old else 'young_')+skin, tone=tone, hose=hose, race=race, muscle=muscle, weight=weight, age=age, H=H, **{**b, **k})
    return mk
AR = P({'asian': 1}, AS, TH); MK = P({'asian': 1}, AS, (.72, .59, .50)); VI = P({'caucasian': .5, 'asian': .25, 'african': .25}, CA, (.58, .43, .345)); OT = P({'caucasian': .9, 'asian': .1}, CA, (.80, .665, .565)); ES = P({'caucasian': 1}, CA, (.90, .775, .69)); SO = P({'african': 1}, AF, (1.05, 1., .96)); MA = P({'caucasian': .8, 'african': .2}, CA, (.73, .58, .48))
M = {}
def reg(f): M[f.__name__] = f; return f
def ank(m): return m.J['ftR'][1]+.045
# ---------- ยะไข่ ----------
def gaung(m, mat='turbant'): m.hair(); m.turban(mat, n=3, fat=.015, cap='hair', h=.055, tilt=.26)
@reg
def arakan_sword(): m = AR(.80, .38, .10); m.jong(mat='check'); m.sash(mat='white'); m.kraben('white'); m.armcloth(); gaung(m, 'turban'); m.eyes(); daab(m); rnd(m, 'dhal', R=.27, bosses=4, boss=0); scabbard(m, mat='woodsaya'); return m
@reg
def arakan_spear(): m = AR(.66, .44, .3); m.jong(mat='indigo'); m.shirt(sleeve=.5, mat='quilt'); m.sash(mat='white'); gaung(m, 'turban'); m.eyes(); spearL(m, 2.45, .95); scabbard(m, L=.42, mat='woodsaya'); return m
@reg
def arakan_bow(): m = AR(.68, .36, .05); m.jong(mat='check'); m.shirt(sleeve=.14, mat='white', neck=.100, opening=.030, off=(.014, .016), trim=2); m.sash(); gaung(m); m.eyes(); bow(m); quiver(m); return m
@reg
def arakan_gun(): m = AR(.58, .44, .25); m.jong(mat='indigo'); m.shirt(sleeve=1.78, mat='tcloth'); m.sash(mat='white'); m.hair(); m.kub(); m.eyes(); musket(m); bandolier(m); return m
@reg
def arakan_elite(): # เฟรินจี ทหารปืนโปรตุเกสรับจ้าง
    m = ES(.62, .48, .35, 1.72, old=1, hose=(.60, .55, .46)); m.jong(ky=m.J['shR'][1]+.055, mat='slops', bag=.075, hem=.018); m.shirt(sleeve=1.78, mat='doublet', hy=m.J['hips'][1]-.03); m.armor(tass=0, arms=0, gorget=0); m.sash(tail=False); m.shoes(.13); m.hair(); m.beard(1); m.morion(comb=0, plume=0); m.eyes(); musket(m); bandolier(m); return m
@reg
def arakan_ewar(): m = AR(.72, .44, .22); m.jong(mat='indigo'); m.shirt(sleeve=.50, mat='quilt'); m.sash(mat='white'); gaung(m, 'turban'); m.eyes(); ngao(m); return m
@reg
def arakan_elord(): m = AR(.64, .56, .42); m.jong(mat='jonggold'); m.shirt(sleeve=1.78, mat='goldcloth'); m.sash(mat='white'); m.hair(); m.turban('turban', n=5, fat=.018, cap='red'); m.spike(.11, .11, .012, flag=1); m.eyes(); ngao(m, L=2.35); scabbard(m, L=.66); return m
# ---------- มากัสซาร์ ----------
@reg
def makas_sword(): m = MK(.78, .36, .12, 1.66); m.jong(mat='brown', bag=.03); m.skirt(m.J['shR'][1]+.16, 'check', flare=.06); m.sash(); m.destar(); m.hair(); m.eyes(); kris(m); rnd(m, 'hide', R=.25, rim='rattan'); return m
@reg
def makas_spear(): m = MK(.64, .42, .28, 1.66); m.jong(ky=ank(m)+.12, mat='indigo', bag=.03); m.shirt(sleeve=.66, mat='tcloth'); m.skirt(m.J['shR'][1]+.18, 'check', flare=.065); m.sash(mat='batik'); m.hair(); m.destar(); m.eyes(); spearL(m, 2.5, .95, tassel=1); scabbard(m, L=.42, mat='woodsaya'); return m
@reg
def makas_bow(): m = MK(.74, .34, .05, 1.65); m.jong(mat='brown', bag=.025); m.skirt(m.J['shR'][1]+.20, 'batik', flare=.055); m.sash(); m.armcloth(); m.hair(); m.destar(); m.eyes(); blowpipe(m); dartcase(m); return m
@reg
def makas_gun(): m = MK(.58, .42, .2, 1.66); m.jong(ky=ank(m)+.10, mat='black', bag=.03); m.shirt(sleeve=1.78, mat='tcloth'); m.skirt(m.J['shR'][1]+.18, 'batik', flare=.065); m.sash(mat='red'); m.hair(); m.songkok(); m.eyes(); musket(m); bandolier(m); return m
@reg
def makas_elite(): m = MK(.68, .46, .32, 1.68); m.jong(ky=ank(m)+.10, mat='red', bag=.03); m.shirt(sleeve=.55, mat='mail', hy=m.J['hips'][1]-.20, off=(.014, .018)); m.sash(); m.hair(); m.dome(.105, nasal=0, cheeks=0, aven='mail'); m.eyes(); musket(m); scabbard(m, L=.42, mat='woodsaya'); return m
@reg
def makas_elephant(): m = MK(.84, .50, .28, 1.70); m.jong(ky=ank(m)+.06, mat='black', bag=.035); m.shirt(sleeve=1.78, mat='mail', hy=m.J['hips'][1]-.24, off=(.016, .020)); m.skirt(m.J['shR'][1]+.10, 'check', flare=.075) if 0 else None; m.sash(); m.hair(); m.dome(.125, nasal=1, cheeks=1); m.spike(.16, .118, .010, flag=1); m.eyes(); sabre(m, L=.70, w=.028, curve=.06); rnd(m, 'dhal', R=.30, bosses=4, boss=0); return m
@reg
def makas_rlord(): m = MK(.62, .54, .42, 1.68); m.jong(ky=ank(m)+.05, mat='jonggold', bag=.035); m.shirt(sleeve=1.78, mat='goldcloth', hy=m.J['hips'][1]-.12); m.sash(mat='red'); m.hair(); m.beard(0); m.songkok('black', .12, gold=1); m.eyes(); sabre(m, L=.72, w=.025, curve=.05); rnd(m, 'dhal', R=.24, bosses=4, boss=0); scabbard(m, L=.6); return m
# ---------- วิชัยนคร ----------
@reg
def vijaya_sword(): m = VI(.80, .40, .15); m.dhoti('white'); m.sash(); m.kraben('white'); m.armcloth(); m.hair(); m.turban('turbant', n=4, fat=.018, cap='red', h=.07); m.beard(0); m.eyes(); sabre(m, L=.68, w=.028, curve=.09); rnd(m, 'dhal', R=.28, bosses=4, boss=0); return m
@reg
def vijaya_spear(): m = VI(.68, .44, .28); m.dhoti('ochre'); m.robe(m.J['shR'][1]+.10, sleeve=.62, mat='quilt'); m.sash(mat='white'); m.hair(); m.turban('turban', n=4, fat=.018, cap='red', h=.07); m.beard(1); m.eyes(); spearL(m, 2.5, .95); return m
@reg
def vijaya_bow(): m = VI(.74, .36, .08); m.dhoti('white'); m.sash(); m.kraben('white'); m.armcloth(); m.hair(); m.turban('turbant', n=3, fat=.016, cap='hair', h=.055); m.beard(0); m.eyes(); bow(m); quiver(m); return m
@reg
def vijaya_gun(): m = VI(.60, .46, .25); m.dhoti('white'); m.shirt(sleeve=.72, mat='quilt', hy=m.J['hips'][1]-.14); m.sash(mat='white'); m.hair(); m.turban('turban', n=4, fat=.018, cap='red', h=.07); m.beard(0); m.eyes(); musket(m); bandolier(m); return m
@reg
def vijaya_elite(): m = VI(.86, .48, .3, 1.74); m.dhoti('red'); m.robe(m.J['shR'][1]+.14, sleeve=.60, mat='quilt'); m.sash(mat='white'); m.hair(); m.dome(.14, 'plate', nasal=0, cheeks=0, aven='scale'); m.spike(.08, .13); m.beard(0); m.eyes(); sabre(m, L=.66, w=.030, curve=.07); bigshield(m); m.vamb('bronze'); return m
@reg
def vijaya_ewar(): m = VI(.74, .44, .25); m.dhoti('white'); m.shirt(sleeve=.55, mat='quilt'); m.sash(mat='white'); m.hair(); m.turban('turbant', n=4, fat=.018, cap='red', h=.07); m.beard(0); m.eyes(); ngao(m); return m
@reg
def vijaya_elord(): m = VI(.66, .56, .42, old=1); m.jong(mat='jonggold'); m.shirt(sleeve=1.78, mat='goldcloth', hy=m.J['hips'][1]-.14); m.sash(mat='red'); m.hair(); m.helm([(.108, -.014), (.112, .0), (.104, .045), (.092, .10), (.074, .165), (.045, .205), (1e-4, .222)], 'goldcloth'); m.spike(.05, .21, .009); m.beard(1); m.eyes(); ngao(m, L=2.35); scabbard(m, L=.66); return m
# ---------- ออตโตมัน ----------
def salvar(m, mat='blue'): m.jong(ky=ank(m), mat=mat, bag=.062, hem=.016, grow=.20)
@reg
def otto_sword(): m = OT(.74, .42, .12, 1.72); salvar(m, 'indigo'); m.shoes(.10, 'bootr'); m.shirt(sleeve=1.78, mat='kaftan', hy=m.J['hips'][1]-.09); m.sash(mat='ochre'); m.hair(); m.turban('turban', n=4, fat=.019, cap='felt2', h=.06); m.beard(0); m.eyes(); sabre(m, L=.72, curve=.16); rnd(m, 'kalkan', R=.29); scabbard(m, L=.66, r=.015); return m
@reg
def otto_spear(): m = OT(.66, .46, .3, 1.72); salvar(m, 'brown'); m.shoes(.10, 'boot'); m.robe(m.J['shR'][1]+.10, sleeve=1.78, mat='tcloth'); m.sash(mat='white'); m.hair(); m.dome(.13, nasal=0, cheeks=0, aven='mail'); m.beard(1); m.eyes(); spearL(m, 2.6, 1.0, pen=1); return m
@reg
def otto_bow(): m = OT(.68, .38, .1, 1.71); salvar(m, 'cream'); m.shoes(.10, 'bootr'); m.robe(m.J['shR'][1]+.02, sleeve=1.78, mat='kaftan'); m.sash(mat='indigo'); m.hair(); m.turban('turban', n=5, fat=.021, cap='felt2', h=.08); m.beard(0); m.eyes(); recurve(m); hipquiver(m, 'bootr'); return m
@reg
def otto_gun(): m = OT(.62, .44, .25, 1.71); salvar(m, 'red'); m.shoes(.10, 'boot'); m.robe(m.J['shR'][1]+.10, sleeve=1.78, mat='olive', trim=2); m.sash(); m.hair(); m.turban('turban', n=4, fat=.020, cap='felt2', h=.07); m.beard(1); m.eyes(); musket(m); bandolier(m); return m
@reg
def otto_elite(): m = OT(.72, .44, .22, 1.75); salvar(m, 'blue'); m.shoes(.20, 'bootr'); m.robe(m.J['shR'][1]-.06, sleeve=1.78, mat='kaftan', flare=.09); m.sash(mat='white'); m.hair(); m.bork(); m.beard(0, L=.02); m.eyes(); musket(m); scabbard(m, L=.66, r=.015); return m
@reg
def otto_rheavy(): m = OT(.76, .48, .3, 1.74); salvar(m, 'indigo'); m.shoes(.22, 'boot'); m.robe(m.J['shR'][1]+.12, sleeve=.72, mat='mail', flare=.075); m.armor('plateg', arms=.24, tass=0, gorget=0, peas=.004, off=.030); m.sash(tail=False); m.hair(); m.dome(.17, 'plateg', brim=1, nasal=1, cheeks=1); m.spike(.10, .16, .009); m.beard(1); m.eyes(); m.vamb('plateg'); spearL(m, 2.9, 1.1, tassel=0, pen=1); return m
@reg
def otto_rhorse(): m = OT(.70, .36, .08, 1.70); salvar(m, 'brown'); m.shoes(.24, 'bootr'); m.robe(m.J['shR'][1]+.14, sleeve=1.78, mat='tcloth'); m.sash(mat='ochre'); m.hair(); m.songkok('felt2', .11); m.beard(0); m.eyes(); sabre(m, L=.74, curve=.17); rnd(m, 'kalkan', R=.26); return m
@reg
def otto_rlord(): m = OT(.62, .56, .45, 1.73, old=1); salvar(m, 'red'); m.shoes(.24, 'bootr'); m.robe(m.J['shR'][1]-.02, sleeve=1.78, mat='goldcloth', flare=.09); m.sash(mat='white'); m.hair(); m.turban('turban', n=8, fat=.022, big=.55, cap='felt2', h=.13, tail=False); m.spike(.13, .22, .010, flag=0); m.beard(1, hc=(.20, .17, .15), L=.03); m.eyes(); macew(m); rnd(m, 'kalkan', R=.25); scabbard(m, L=.62, r=.015); return m
# ---------- สเปน ----------
HOSE = (.66, .60, .50)
def span(mk=ES, hose=HOSE, dbl='doublet', **k): m = mk(hose=hose, **k); m.jong(ky=m.J['shR'][1]+.06, mat='slops', bag=.085, hem=.018, grow=.22); m.shoes(.11); m.shirt(sleeve=1.78, mat=dbl, hy=m.J['hips'][1]-.02); return m
@reg
def spain_sword(): m = span(muscle=.74, weight=.44, age=.2, H=1.72); m.armor(tass=0, arms=0); m.sash(tail=False); m.hair(); m.beard(1); m.morion(plume=0); m.eyes(); straight(m); rnd(m, 'plate', R=.28, h=.06, rim='brass'); scabbard(m, L=.72, r=.011, mat='leather'); return m
@reg
def spain_spear(): m = span(muscle=.70, weight=.48, age=.3, H=1.73); m.armor(tass=1, arms=.34); m.hair(); m.beard(1); m.morion(plume=0, comb=.05); m.eyes(); spearL(m, 4.3, 1.35, tassel=0, tip=.8); return m
@reg
def spain_bow(): m = span(muscle=.64, weight=.40, age=.12, H=1.70, hose=(.34, .12, .09)); m.ruff(.095); m.sash(tail=False, mat='brown'); m.hair(); m.beard(0); m.turban('black', n=1, fat=.020, cap='black', h=.085, tilt=.10, tail=False); m.eyes(); crossbow(m); hipquiver(m); return m
@reg
def spain_gun(): m = span(muscle=.60, weight=.42, age=.2, H=1.70, hose=(.30, .28, .26)); m.sash(tail=False, mat='brown'); m.hair(); m.beard(1); m.morion(plume=1, comb=.06); m.eyes(); musket(m); bandolier(m); return m
@reg
def spain_elite(): m = span(muscle=.64, weight=.48, age=.35, H=1.73, old=1); m.ruff(.100); m.sash(mat='red'); m.hair(); m.beard(1); m.widehat(); m.eyes(); musket(m); bandolier(m); rest(m); scabbard(m, L=.72, r=.011, mat='leather'); return m
@reg
def spain_rheavy(): m = span(muscle=.70, weight=.48, age=.28, H=1.73, hose=(.16, .11, .08)); m.shoes(.40, 'boot', off=.014); m.armor('plateb', tass=1, arms=.55); m.vamb('plateb'); m.hair(); m.beard(1); m.morion('plateb', comb=.045, plume=1); m.eyes(); pistol(m); scabbard(m, L=.72, r=.011, mat='leather'); return m
@reg
def spain_rhorse(): m = span(muscle=.66, weight=.40, age=.15, H=1.71, hose=(.20, .13, .09)); m.shoes(.38, 'boot', off=.014); m.armor(tass=0, arms=0); m.sash(tail=False); m.hair(); m.beard(0); m.morion(plume=1, comb=.05); m.eyes(); spearL(m, 2.9, 1.1, tassel=0, pen=1); return m
@reg
def spain_rlord(): m = span(muscle=.64, weight=.54, age=.42, H=1.73, old=1, hose=(.20, .13, .09)); m.shoes(.40, 'boot', off=.014); m.armor('plateg', tass=1, arms=.50); m.ruff(.112); m.sash(mat='red'); m.hair(); m.beard(1, hc=(.16, .13, .11)); m.morion(plume=1, gold=1); m.eyes(); straight(m, L=.90); scabbard(m, L=.72, r=.011, mat='leather'); return m
# ---------- ซองไฮ ----------
def coil(m, mat='turban'): m.turban(mat, n=5, fat=.019, cap='indigo', h=.075)
@reg
def songhai_sword(): m = SO(.80, .38, .12, 1.76); m.jong(ky=m.J['shR'][1]-.10, mat='white', bag=.055); m.shirt(sleeve=.20, mat='stripe', hy=m.J['hips'][1]-.12, off=(.016, .022)); m.sash(mat='indigo'); m.hair(top=.006); m.turban('turbant', n=3, fat=.016, cap='hair', h=.055); m.eyes(); straight(m, L=.74, w=.021, cup=0); rnd(m, 'hide', R=.31, h=.05, rim='leather', back='hide'); return m
@reg
def songhai_spear(): m = SO(.72, .42, .28, 1.75); m.jong(ky=m.J['shR'][1]-.08, mat='indigo', bag=.05); m.robe(m.J['shR'][1]+.10, sleeve=.40, mat='tcloth', off=(.016, .020)); m.sash(mat='leather', tail=False); m.hair(top=.006); coil(m); m.eyes(); spearL(m, 2.5, .95, tassel=0); return m
@reg
def songhai_bow(): m = SO(.76, .34, .06, 1.75); m.jong(ky=m.J['shR'][1]-.06, mat='ochre', bag=.05); m.sash(); m.hair(top=.007); m.songkok('felt2', .07); m.eyes(); bow(m); quiver(m); return m
@reg
def songhai_gun(): m = SO(.78, .36, .15, 1.76); m.jong(ky=m.J['shR'][1]-.06, mat='brown', bag=.05); m.shirt(sleeve=.16, mat='tcloth', hy=m.J['hips'][1]-.10, neck=.100, off=(.016, .020)); m.sash(mat='white'); m.hair(top=.007); m.songkok('white', .07); m.eyes(); javelins(m); return m
@reg
def songhai_relite(): m = SO(.80, .46, .28, 1.77); m.jong(ky=ank(m), mat='white', bag=.055); m.shoes(.10); m.robe(m.J['shR'][1]+.06, sleeve=.78, mat='mail', flare=.08, off=(.016, .020)); m.sash(mat='indigo'); m.hair(top=.006); m.dome(.12, nasal=1, cheeks=0, aven='mail'); m.spike(.07, .115, flag=0); m.eyes(); spearL(m, 2.8, 1.05, tassel=0, pen=1); return m
@reg
def songhai_rhorse(): m = SO(.74, .36, .12, 1.75); m.jong(ky=ank(m)+.04, mat='white', bag=.055); m.robe(m.J['shR'][1]+.12, sleeve=.60, mat='quilt', off=(.016, .020)); m.sash(mat='white'); m.hair(top=.006); coil(m); m.eyes(); spearL(m, 2.7, 1.0, tassel=0); return m
@reg
def songhai_rlord(): m = SO(.66, .54, .42, 1.76, old=1); m.jong(ky=ank(m), mat='white', bag=.055); m.shoes(.10, 'bootr'); m.robe(m.J['shR'][1]-.06, sleeve=1.78, mat='goldcloth', flare=.10, off=(.020, .024)); m.sash(mat='red'); m.hair(top=.006); m.turban('turban', n=7, fat=.022, big=.30, cap='felt2', h=.11); m.beard(1, L=.014); m.eyes(); straight(m, L=.76, w=.022, cup=0); rnd(m, 'dhal', R=.25, boss=1); return m
# ---------- มัมลูก ----------
@reg
def mamluk_sword(): m = MA(.72, .42, .15, 1.72); salvar(m, 'white'); m.shoes(.12, 'bootr'); m.robe(m.J['shR'][1]+.04, sleeve=1.78, mat='tcloth'); m.sash(mat='white'); m.hair(); m.turban('turban', n=5, fat=.020, cap='felt2', h=.08); m.beard(1); m.eyes(); sabre(m, L=.74, curve=.11); rnd(m, 'kalkan', R=.30); scabbard(m, L=.66, r=.015); return m
@reg
def mamluk_spear(): m = MA(.66, .46, .3, 1.72); salvar(m, 'brown'); m.shoes(.12, 'boot'); m.robe(m.J['shR'][1]+.10, sleeve=.72, mat='quilt'); m.sash(mat='red'); m.hair(); m.dome(.14, nasal=1, cheeks=0, aven='mail'); m.beard(1); m.eyes(); spearL(m, 2.6, 1.0, pen=1); return m
@reg
def mamluk_bow(): m = MA(.70, .38, .1, 1.71); salvar(m, 'cream'); m.shoes(.12, 'bootr'); m.robe(m.J['shR'][1]+.06, sleeve=1.78, mat='stripe'); m.sash(mat='red'); m.hair(); m.turban('turban', n=4, fat=.019, cap='felt2', h=.07); m.beard(0); m.eyes(); recurve(m); hipquiver(m, 'bootr'); return m
@reg
def mamluk_gun(): m = MA(.60, .42, .2, 1.70); salvar(m, 'indigo'); m.shoes(.12, 'boot'); m.robe(m.J['shR'][1]+.10, sleeve=1.78, mat='cream', trim=1); m.sash(); m.hair(); m.turban('turbant', n=4, fat=.019, cap='felt2', h=.07); m.beard(0); m.eyes(); musket(m); bandolier(m); return m
@reg
def mamluk_elite(): m = MA(.80, .48, .28, 1.76); salvar(m, 'black'); m.shoes(.20, 'bootr'); m.robe(m.J['shR'][1]+.0, sleeve=1.78, mat='kaftan', flare=.09); m.armor('plateg', tass=0, arms=0, gorget=0, peas=.0, off=.030); m.sash(mat='white'); m.hair(); m.songkok('felt2', .10, gold=1); m.beard(1); m.eyes(); tabar(m); return m
@reg
def mamluk_rheavy(): m = MA(.78, .48, .3, 1.74); salvar(m, 'red'); m.shoes(.24, 'boot'); m.robe(m.J['shR'][1]+.10, sleeve=.72, mat='mail', flare=.078); m.armor('plateg', arms=.26, tass=0, gorget=0, peas=.0, off=.030); m.sash(mat='white'); m.hair(); m.dome(.18, 'plateg', brim=0, nasal=1, cheeks=1); m.spike(.13, .17, .009, flag=1); m.beard(1); m.eyes(); m.vamb('plateg'); sabre(m, L=.78, curve=.10, w=.024); rnd(m, 'plateg', R=.27, h=.07); return m
@reg
def mamluk_rhorse(): m = MA(.70, .40, .14, 1.71); salvar(m, 'white'); m.shoes(.22, 'bootr'); m.robe(m.J['shR'][1]+.10, sleeve=1.78, mat='kaftan'); m.sash(mat='red'); m.hair(); m.turban('turban', n=5, fat=.020, cap='felt2', h=.08); m.beard(1); m.eyes(); spearL(m, 3.0, 1.15, tassel=1, pen=1); return m
@reg
def mamluk_elegun(): m = MA(.66, .42, .25, 1.70); salvar(m, 'black'); m.shoes(.16, 'boot'); m.robe(m.J['shR'][1]+.08, sleeve=1.78, mat='brown'); m.sash(); m.hair(); m.turban('turbant', n=4, fat=.018, cap='black', h=.06); m.beard(1); m.eyes(); pot(m); satchel(m); return m
@reg
def mamluk_rlord(): m = MA(.64, .56, .45, 1.73, old=1); salvar(m, 'white'); m.shoes(.24, 'bootr'); m.robe(m.J['shR'][1]-.02, sleeve=1.78, mat='goldcloth', flare=.09); m.sash(mat='red'); m.hair(); m.turban('turban', n=8, fat=.022, big=.42, cap='felt2', h=.12); m.spike(.07, .19, .009); m.beard(1, hc=(.24, .21, .19), L=.03); m.eyes(); macew(m); rnd(m, 'dhal', R=.25, bosses=4, boss=0); scabbard(m, L=.62, r=.015); return m
MEN = M
KINDS = dict(makas_bow='pipe', spain_bow='gun', songhai_gun='jav', mamluk_elite='axe', vijaya_elite='sword', **{f'{f}_elite': 'gun' for f in ('arakan', 'makas', 'otto', 'spain')})
# คนบนหลังสัตว์: ชื่อในเกม -> (โมเดลต้นทาง, ชุดท่า)   ท่า ('h', แบบ, ที่นั่ง) มาจาก anim7
_h = lambda n, who, src=None, seat='horse', s='h': (n, src or n, {s: ('h', who, seat)})
RIDERS = dict(arakan=[_h('arakan_rhorse', 'lance', 'arakan_spear')], makas=[_h('makas_rhorse', 'lance', 'makas_spear'), _h('makas_rlord', 'saber')], vijaya=[_h('vijaya_rhorse', 'lance', 'vijaya_spear'), _h('vijaya_rbow', 'bow', 'vijaya_bow', 'deck')],
  otto=[_h('otto_rhorse', 'saber'), _h('otto_rheavy', 'lance'), _h('otto_rlord', 'saber')], spain=[_h('spain_rhorse', 'lance'), _h('spain_rheavy', 'pistol'), _h('spain_rlord', 'saber')],
  songhai=[_h('songhai_rhorse', 'lance'), _h('songhai_relite', 'lance'), _h('songhai_rlord', 'saber'), _h('songhai_rcamel', 'bow', 'songhai_bow', 'camel')], mamluk=[_h('mamluk_rhorse', 'lance'), _h('mamluk_rheavy', 'saber'), _h('mamluk_rlord', 'saber')])
FOOT = dict(makas=[('makas_elephant', 'sword')], mamluk=[('mamluk_elegun', 'pot')])

# พลปืนใหญ่ใช้โมเดลทหารเดินเท้า ซ่อนอาวุธ เพิ่มท่าเข็น จุดชนวน และปิดหู
for _f, _u in dict(arakan='gun', makas='gun', vijaya='gun', otto='gun', spain='gun', songhai='sword', mamluk='gun').items(): RIDERS[_f].append((f'{_f}_ccrew', f'{_f}_{_u}', dict(match=('crew', 'match'), cover=('crew', 'cover'))))
