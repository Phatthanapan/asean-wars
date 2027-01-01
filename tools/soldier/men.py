"""ทหารอยุธยา 5 แบบ"""
from kit import *
def sword():
    m = Man(muscle=.80, weight=.40, age=.10, face={'head/head-oval': .3}); m.jong(); m.sash(); m.kraben(); m.armcloth(); m.hair(); m.headband(); m.eyes(); daab(m); shield(m); scabbard(m, mat='woodsaya'); return m
def spear_():
    m = Man(muscle=.62, weight=.46, age=.35); m.jong(); m.shirt(sleeve=.66, mat='quilt'); m.sash(); m.kraben(); m.hair(); m.kub(); m.eyes(); spear(m); scabbard(m, L=.42, mat='woodsaya'); return m
def bow_():
    m = Man(muscle=.68, weight=.36, age=.05); m.jong(); m.shirt(sleeve=.14, mat='vest', neck=.100, opening=.030, off=(.014, .016)); m.sash(); m.kraben(); m.hair(); m.headband(); m.eyes(); bow(m); quiver(m); scabbard(m, L=.42, mat='woodsaya'); return m
def gun():
    m = Man(muscle=.58, weight=.44, age=.22); m.jong(); m.shirt(sleeve=.80, mat='shirt'); m.sash(); m.kraben(); m.hair(); m.kub(); m.eyes(); musket(m); bandolier(m); return m
def elite():
    m = Man(muscle=.66, weight=.50, age=.30, H=1.68); m.jong(ky=m.J['shR'][1]-.085, mat='hakama', bag=.050, hem=.020); m.shirt(sleeve=1.02, mat='kimono', hy=m.J['hips'][1]-.02, off=(.008, .010)); m.sash(tail=False); cuirass(m); m.hair(); m.eyes(); jingasa(m); katana(m); scabbard(m, L=.72, r=.0165, c=(.215, .965, .07), d=(.06, -.30, -.95)); m.armoured = 1; return m
MEN = dict(ay_sword=sword, ay_spear=spear_, ay_bow=bow_, ay_gun=gun, ay_elite=elite)
