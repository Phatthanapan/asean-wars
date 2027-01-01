"""สร้างชุดเสียงของเกมจากเสียงบันทึกจริง ได้ไฟล์ site/assets/snd_*.json (mp3 ฝังเป็น base64)
ใช้: python3 -I tools/audio.py <โฟลเดอร์ 0ad> <โฟลเดอร์ vcsl> <โฟลเดอร์ esc-50>   ต้องมี numpy และ ffmpeg
ที่มาและสัญญาอนุญาตของทุกไฟล์อยู่ใน site/assets/SOUND-CREDITS.md"""
import base64, glob, json, os, subprocess, sys
import numpy as np
SR = 44100
OAD, VC, ESC = sys.argv[1] + '/binaries/data/mods/public/audio/', sys.argv[2] + '/', sys.argv[3] + '/audio/'
ID, MB = VC + 'Idiophones/Struck Idiophones/', VC + 'Membranophones/Struck Membranophones/'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../site/assets/')
rng = np.random.default_rng(7)
used = set()


def rd(p, a=0, b=None, rate=1.0):
    """อ่านเป็นโมโน ตัดช่วง a ถึง b วินาที; rate ต่ำกว่า 1 = เสียงทุ้มและยาวขึ้น"""
    if not os.path.isfile(p): raise SystemExit('ไม่พบ ' + p)
    used.add(p)
    f = ['-af', f'asetrate={int(SR * rate)},aresample={SR}'] if rate != 1 else []
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(float)
    x = x[int(a * SR):None if b is None else int(b * SR)]
    if f:
        x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x)
    return x


def flt(x, lo=None, hi=None, n=2):
    """กรองความถี่แบบนุ่ม lo = ตัดต่ำกว่า, hi = ตัดสูงกว่า"""
    m = len(x) + SR // 4
    X, f = np.fft.rfft(x, m), np.fft.rfftfreq(m, 1 / SR)
    if lo: X *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * n))
    if hi: X *= 1 / np.sqrt(1 + (f / hi) ** (2 * n))
    return np.fft.irfft(X, m)[:len(x)]


def conv(x, h):
    m = len(x) + len(h)
    return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(h, m), m)


def room(x, sec, wet, hi=3000, pre=.02):
    """เสียงสะท้อนกลางแจ้ง"""
    n = int(sec * SR)
    h = flt(rng.standard_normal(n) * np.exp(-6 * np.arange(n) / n), 80, hi)
    h = np.concatenate([np.zeros(int(pre * SR)), h / np.sqrt((h * h).sum())])
    y = conv(x, h)
    y[:len(x)] += x / wet
    return y * wet


def mix(*L):
    """รวมหลายเสียง (คลื่น, เริ่มวินาทีที่, ความดัง)"""
    n = max(len(x) + int(t * SR) for x, t, _ in L)
    y = np.zeros(n)
    for x, t, g in L:
        i = int(t * SR)
        y[i:i + len(x)] += x * g
    return y


def fade(x, a=.002, b=.05):
    x = x.copy()
    a, b = min(len(x), int(a * SR)), min(len(x), int(b * SR))
    x[:a] *= np.linspace(0, 1, a)
    x[-b:] *= np.linspace(1, 0, b) ** 2
    return x


def loud(x):
    w = int(.05 * SR)
    return np.sqrt(np.convolve(x * x, np.ones(w) / w, 'same').max())


def norm(x, t=.25):
    """ปรับให้ดังเท่ากัน วัดจากช่วง 50 มิลลิวินาทีที่ดังที่สุด แล้วกดยอดแหลมไม่ให้แตก"""
    x = x / max(loud(x), 1e-9) * t
    a = np.abs(x)
    k = .6
    return np.sign(x) * np.where(a < k, a, k + (.95 - k) * np.tanh((a - k) / (.95 - k)))


def trim(x, th=.02):
    i = np.argmax(np.abs(x) > np.abs(x).max() * th)
    return x[max(0, i - int(.003 * SR)):]


def shot(x, sec=None, lo=45, hi=None, tail=.06):
    x = trim(flt(x, lo, hi))
    return norm(fade(x[:int(sec * SR)] if sec else x, b=tail))


def enc(x, br):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-map_metadata', '-1', '-c:a', 'libmp3lame', '-b:a', f'{br}k', '-f', 'mp3', '-'], input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    return base64.b64encode(r.stdout).decode()


def loop(x, sec, xf=1.5):
    """ทำให้วนได้เนียน: ไขว้หัวกับท้าย แล้วเผื่อขอบ .15 วินาทีไว้สองข้าง"""
    n, f, p = int(sec * SR), int(xf * SR), int(.15 * SR)
    assert len(x) >= n + f, f'เสียงสั้นไป {len(x) / SR:.1f}'
    k = np.linspace(0, np.pi / 2, f)
    y = x[:n].copy()
    y[:f] = x[:f] * np.sin(k) + x[n:n + f] * np.cos(k)
    y = y / np.sqrt((y * y).mean()) * .1
    a = np.abs(y)
    y = np.sign(y) * np.where(a < .5, a, .5 + .4 * np.tanh((a - .5) / .4))
    return np.concatenate([y[-p:], y, y[:p]])


def save(name, clips, br, loops=(), info=None):
    d = {k: [enc(x, br) for x in v] for k, v in clips.items()}
    o = {'clips': d}
    if loops: o['loops'] = {k: {'n': sec, 'd': enc(x, lb)} for k, (x, sec, lb) in loops.items()}
    if info: o.update(info)
    with open(OUT + f'snd_{name}.json', 'w') as f: json.dump(o, f, separators=(',', ':'))
    print(f'snd_{name}.json {os.path.getsize(OUT + f"snd_{name}.json") / 1024:.0f} KB  {sum(len(v) for v in clips.values())} คลิป {len(loops)} เสียงวน')


# ---------- เสียงรบ ----------
W, I = OAD + 'attack/weapon/', OAD + 'attack/impact/'
AN, HU = OAD + 'actor/fauna/animal/', OAD + 'actor/human/'
musket = [rd(W + 'Musket_1.ogg'), rd(W + 'Musket_3.ogg')]
siege = [rd(I + f'siegeprojectilehit_0{i}.ogg') for i in (1, 2, 3, 4)]
bd = [rd(MB + f'Bass Drum 1/BDrumNew_hit_v7_rr{i}_Sum.wav') for i in (1, 2)]
bdm = rd(MB + 'Bass Drum 1/BDrumNew_hit_v5_rr1_Sum.wav')
fdl = [rd(MB + f'Frame Drum/HDrumL_Hit_v3_rr{i}_Sum.wav') for i in (1, 2)]
gong, gongf = rd(ID + 'Gong 1/gong_mf.wav'), rd(ID + 'Gong 1/gong_f.wav')
cym = rd(ID + 'Clash Cymbals 1/cymbal_crash1_short1.wav')
N = lambda x: x / np.abs(x).max()


def gun(x, r):
    x = N(np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x))
    return shot(room(trim(flt(x, 50), .1), .9, .5, 2600), 1.0, 50, tail=.4)


def cannon(i, r):
    x = musket[i % 2]
    low = N(np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x))
    return shot(room(mix((trim(low, .1), 0, 1), (N(siege[1 + i]), .01, .7), (N(bd[i % 2]), 0, .6)), 1.8, .55, 1400), 2.3, 32, tail=1.0)


def sword(n):
    return shot(room(mix((rd(W + n + '.ogg'), 0, 1), (N(rd(I + f'shield_metal_0{1 + len(n) % 5}.ogg')), .004, .25)), .25, .25, 7000, .005), .55, 250, tail=.2)


drumhit = lambda i, g=1: mix((N(bd[i % 2]), 0, g), (N(fdl[i % 2]), 0, .5 * g))
wardrum = lambda P, sec: shot(room(mix(*[(drumhit(i), t, g) for i, (t, g) in enumerate(P)]), .8, .3, 2500), sec, 35, tail=.5)
wood = [rd(OAD + f'resource/construction/con_wood_0{i}.ogg', .1, .4) for i in range(1, 7)]
tree = lambda n, *a: shot(rd(AN + n + '.ogg', *a), None, 70, tail=.15)
wb = lambda n, sec, r=1: shot(rd(ID + 'Woodblock/' + n + '.wav', rate=r), sec, 120, tail=.05)
bal = lambda n, v=3, r=1: rd(ID + f'Balafon/Traditional Mallet/EthnicXylo_tradM_{n}_vl{v}_rr1_Mid.wav', rate=r)
core = {
    'hit': [sword(n) for n in ('swordhit_10', 'swordhit_11', 'swordhit_12', 'swordhit_13b', 'swordhit_14', 'swordhit_15', 'swordhit_16', 'swordhit_17')],
    'block': [shot(rd(I + f'shield_wood_0{i}.ogg'), .25, 120) for i in (1, 2, 3, 4, 5)],
    'stab': [shot(rd(W + f'spear_attack_0{i}.ogg'), .5, 90, tail=.15) for i in (1, 2, 4, 5)] + [shot(rd(I + f'fleshstab_0{i}.ogg'), .4, 90, tail=.15) for i in (1, 2)],
    'arrow': [shot(rd(W + f'bow_attack_0{i}.ogg', 1.14, 1.75), .5, 110, tail=.2) for i in (1, 2, 3, 4, 5)],
    'land': [shot(rd(I + f'{n}.ogg'), .3, 100, tail=.1) for n in ('arrow_dirt_01', 'arrow_dirt_03', 'arrow_wood_01', 'arrow_wood_05')],
    'gun': [gun(musket[0], 1), gun(musket[1], .92), gun(musket[0], 1.1)],
    'cannon': [cannon(0, .5), cannon(1, .45), cannon(2, .56)],
    'boom': [shot(room(siege[i], .8, .3, 2000), 1.7, 38, tail=.6) for i in (0, 2, 3)],
    'rocket': [shot(room(mix(*[(N(rd(OAD + f'attack/fire/sz1{1 + i % 4}.ogg', .1 + i * .3, .7 + i * .3)), i * .07, .5) for i in range(9)], *[(flt(rng.standard_normal(int(.5 * SR)) * np.exp(-np.arange(int(.5 * SR)) / 5000), 500, 4200), i * .07, .35) for i in range(9)]), .6, .4, 4000), 1.5, 150, tail=.6)],
    'thud': [shot(rd(OAD + 'attack/siege/ram_attack.ogg', 0, .9), .8, 40, tail=.3), shot(mix((N(bdm), 0, 1), (N(rd(I + 'shield_wood_02.ogg')), 0, .5)), .6, 40, 900, tail=.3), shot(siege[3], .7, 40, 700, tail=.35)],
    'trumpet': [tree('elephant_attack2', .4, 2.7), tree('elephant_attack3', .5, 2.7), tree('elephant_attack1', .1), tree('elephant_order1')],
    'eledie': [tree('elephant_death1', .4, 2.5), tree('elephant_death2')],
    'elesel': [tree('elephant_select1'), tree('elephant_select2'), tree('elephant_order2')],
    'neigh': [tree('horse_attack1'), tree('horse_attack3'), tree('horse_death2')],
    'horsesel': [tree('horse_idle1'), tree('horse_idle3'), tree('horse_attack2')],
    'die': [shot(rd(HU + f'death/{n}.ogg'), 1.0, 130, tail=.1) for n in ('death_11', 'death_13', 'death_14', 'death_16', 'death_17', 'male_death_01', 'male_death_02', 'male_death_04', 'male_death_05', 'male_death_06')],
    'collapse': [shot(rd(OAD + f'attack/destruction/building_collapse_large_0{i}.ogg', 0, 4.2), 4, 40, tail=1.2) for i in (1, 2)],
    'sink': [shot(rd(OAD + f'actor/ship/warship_death_0{i}.ogg'), 3.2, 40, tail=.6) for i in (1, 2)],
    'splash': [shot(rd(OAD + 'actor/ship/smove_21.ogg', 0, 1.3), 1.2, 200, tail=.4)],
    'boatsel': [shot(rd(OAD + 'actor/ship/ship_select_01.ogg'), 1.1, 90, tail=.2)],
    'build': [shot(mix(*[(wood[(i * s + s) % 6], t, g) for i, (t, g) in enumerate([(0, 1), (.27, .8), (.55, 1), (.8, .7)])]), 1.2, 150, tail=.1) for s in (1, 2)],
    'drum': [wardrum([(0, 1), (.28, .7), (.56, 1), (.70, .6), (.84, 1)], 2.0), wardrum([(0, 1), (.18, .55), (.36, 1), (.72, .8), (.90, 1)], 2.0)],
    'gong': [shot(gong, 3.6, 60, tail=2.4)],
    'good': [shot(mix((N(gongf), 0, 1), *[(N(bal(n)), .05 + i * .13, .5) for i, n in enumerate(('F4', 'C5', 'F5'))]), 2.6, 60, tail=1.6)],
    'win': [shot(room(mix((N(gongf), 0, .9), *[(drumhit(i), t, .8) for i, t in enumerate((0, .22, .44, .88, 1.1, 1.32, 1.76))], (N(cym), 1.76, .6), (N(gongf), 1.76, 1)), .9, .25, 3000), 5, 40, tail=2.5)],
    'lose': [shot(room(mix((N(gong), 0, 1), (drumhit(0), 0, .7), (drumhit(1), 1.1, .55), (drumhit(0), 2.2, .45)), 1.5, .4, 1200), 5, 35, tail=2.2)],
    'ui': [wb('wood_click_mp', .16), wb('wood_click3_vl1', .16)],
    'order': [shot(mix((N(bal('C5', 2)), 0, .7), (N(bal('F5', 2)), .07, 1)), .4, 200, tail=.15)],
    'bad': [shot(mix((N(rd(ID + 'Slit Drum/LogDrumLo_MedM_v3_rr1_Sum.wav')), 0, 1), (N(rd(ID + 'Slit Drum/LogDrumLo_MedM_v3_rr1_Sum.wav')), .13, .8)), .5, 80, tail=.15)],
}
save('core', core, 72)


# ---------- บรรยากาศและเสียงพื้นของสนามรบ (วนซ้ำ) ----------
def crowd(sec):
    """เสียงตะลุมบอนไกลๆ รวมจากเสียงโลหะ โล่ และคนร้องหลายร้อยครั้ง"""
    P = [(core['hit'], .5, 150), (core['block'], .6, 90), (core['stab'], .5, 60), (core['die'], .55, 46), (core['neigh'], .25, 5)]
    L = [(N(S[rng.integers(len(S))]), rng.uniform(0, sec - 1.2), g * rng.uniform(.3, 1)) for S, g, n in P for _ in range(n)]
    return flt(room(mix((np.zeros(int(sec * SR)), 0, 0), *L), 1.1, .5, 2600), 120, 4200)[:int(sec * SR)]


def steps(n, srcs, sec, hi):
    L = [(N(s[rng.integers(0, max(1, len(s) // 3)):]), rng.uniform(0, sec - 2.5), rng.uniform(.3, 1)) for _ in range(n) for s in srcs]
    return flt(mix((np.zeros(int(sec * SR)), 0, 0), *L), 90, hi)[:int(sec * SR)]


FS = HU + 'movement/Footsteps/'
frog, cric, cric2 = rd(ESC + '5-187201-A-4.wav'), rd(ESC + '4-202749-A-13.wav'), rd(ESC + '3-155766-A-13.wav')
n_ = lambda x: x / np.sqrt((x * x).mean())
rep = lambda x, n: np.concatenate([loop(flt(x, 700), 3.4, 1.4)[int(.15 * SR):-int(.15 * SR)]] * n)
night = mix((n_(rep(cric, 5)), 0, 1), (n_(rep(cric2, 5)), 0, .25), *[(n_(flt(frog, 250, 3500)) * np.hanning(len(frog)), t, .5) for t in (1, 8.5)])
day = flt(rd(OAD + 'ambient/dayscape/day_tropical_11.ogg', .3, 30.3), 400)
amb = {
    'day': (loop(np.clip(day / np.abs(day).max() * 2.2, -1, 1), 16, 2), 16, 48),
    'night': (loop(night, 14, 2), 14, 56),
    'river': (loop(flt(rd(OAD + 'ambient/water/river_med_21.ogg'), 150), 16, 2), 16, 56),
    'rain': (loop(flt(rd(OAD + 'ambient/weather/rain_11.ogg', 5, 30), 120), 14, 2), 14, 64),
    'melee': (loop(crowd(15)[int(.8 * SR):], 12, 1.5), 12, 64),
    'march': (loop(steps(26, [rd(FS + 'Footstep_Grass_Running.ogg'), rd(FS + 'Foorstep_Sand_Running.ogg')], 11, 5000)[int(1.4 * SR):], 6, 1), 6, 56),
    'hoof': (loop(steps(30, [flt(rd(OAD + f'actor/mounted/movement/mstep11{i}.ogg'), 90) for i in (0, 2, 3)], 11, 4500)[int(1.4 * SR):], 6, 1), 6, 56),
}
save('amb', {'thunder': [shot(rd(OAD + 'ambient/weather/thunder_11.ogg', 0, 9), 8, 35, tail=3), shot(rd(OAD + 'ambient/weather/thunder_10.ogg', 1.4, 6), 4.4, 35, tail=1.5)]}, 56, amb)


# ---------- เครื่องดนตรี: เก็บโน้ตพร้อมความถี่จริงที่วัดได้ ----------
def f0(x, n):
    """ความถี่จริงของโน้ต หายอดสเปกตรัมใกล้ชื่อโน้ต (ไฟล์ของ VCSL เรียกต่ำกว่ามาตรฐานหนึ่งขั้นคู่แปด)"""
    want = 440 * 2 ** (('C C#D D#E F F#G G#A A#B '.index(f'{n[:-1]:2}') // 2 + 12 * int(n[-1]) - 45) / 12)
    y = x[int(.02 * SR):int(.9 * SR)]
    S, f = np.abs(np.fft.rfft(y * np.hanning(len(y)), 1 << 19)), np.fft.rfftfreq(1 << 19, 1 / SR)
    k = (f > want * .95) & (f < want * 1.06)
    return f[k][np.argmax(S[k])]


def tuned(name, notes, L, sec, br, tail, lo=80, hi=None):
    X = [shot(rd(p), sec, lo, hi, tail) for p in L]
    F = [round(float(f0(x, n)), 2) for x, n in zip(X, notes)]
    print('  ', name, F)
    save('i_' + name, {'n': X}, br, info={'hz': F})


T = VC + 'Chordophones/Zithers/Dan Tranh/Normal/'
tuned('ranat', ('C#3', 'F3', 'C4', 'F4', 'C5', 'F5'), [ID + f'Balafon/Traditional Mallet/EthnicXylo_tradM_{n}_vl3_rr1_Mid.wav' for n in ('C#3', 'F3', 'C4', 'F4', 'C5', 'F5')], .9, 64, .4)
tuned('khong', ('A2', 'E3', 'B3', 'F4'), [ID + f'Vibraphone/Hard Mallets/Vibes_hard_{n}_v3_rr1_Main.wav' for n in ('A2', 'E3', 'B3', 'F4')], 1.8, 56, 1.5)
tuned('tranh', ('B2', 'D#3', 'G#3', 'B3', 'D#4', 'G#4'), [T + n + '_f_1.wav' for n in ('B2', 'D#3', 'G#3', 'B3', 'D#4', 'G#4')], 2.2, 64, 1.2)
R = VC + 'Aerophones/Edge-blown Aerophones/Baroque Tenor Recorder/SusVib/TenRecorder_SusVib_'
tuned('khlui', ('G3', 'D4', 'A4'), [R + n + '_rr1_Main.wav' for n in ('G3', 'D4', 'A4')], 3.2, 56, .3, 200)
PI = VC + 'Aerophones/Reed Aerophones/Saxello/'
pi = [glob.glob(PI + f'**/BrettSaxello_SusVB_MainSpirit_{n}_vl2_rr1.wav', recursive=True)[0] for n in ('D4', 'F#4', 'A#4')]
tuned('pi', ('D4', 'F#4', 'A#4'), pi, 3.2, 56, .3, 450)
D, S_ = MB + 'Darbuka/Darbuka_', MB + 'Snare Drum, Rope Tension/'
dr = lambda p, sec, tail=.2, lo=40, hi=None: shot(rd(p), sec, lo, hi, tail)
sn = [p for p in sorted(glob.glob(S_ + 'Hi/*_sn_Main_vl*_rr1.wav'))][-1]
hb = ID + 'Hand Bells, Nepalese/HB_'
save('i_perc', {
    'tum': [dr(D + '1_hit_vl2_rr1.wav', .8, .4)], 'tak': [dr(D + '2_hit_vl2_rr1.wav', .3), dr(D + '2_hit_vl2_rr2.wav', .3)], 'ka': [dr(D + '3_hit_vl2_rr1.wav', .3)],
    'klong': [dr(MB + 'Frame Drum/HDrumL_Hit_v3_rr1_Sum.wav', .9, .4), dr(MB + 'Frame Drum/HDrumL_Hit_v3_rr2_Sum.wav', .9, .4)], 'big': [dr(MB + 'Bass Drum 1/BDrumNew_hit_v7_rr1_Sum.wav', 1.3, .7)],
    'ching': [dr(hb + '2.wav', 1.1, .7, 900)], 'chap': [dr(hb + '2.wav', .12, .1, 900)], 'cym': [dr(ID + 'Clash Cymbals 1/cymbal_crash1_short1.wav', .8, .5, 300)],
    'wood': [dr(ID + 'Woodblock/wood_click_f_rr1.wav', .2, .1, 200)], 'snare': [dr(sn, .45, .25, 120)], 'gong': [dr(ID + 'Gong 1/gong_mf.wav', 4, 2.6, 60)],
}, 56)

# ---------- เครดิต ----------
def lst(root, cut=''): return '\n'.join(f'- `{p[len(root):]}`' for p in sorted(used) if p.startswith(root))


with open(OUT + 'SOUND-CREDITS.md', 'w') as f:
    f.write(f"""# ที่มาของเสียงในเกม / Sound credits

ไฟล์ `snd_*.json` ในโฟลเดอร์นี้สร้างด้วย `tools/audio.py` จากเสียงบันทึกด้านล่าง ทุกไฟล์ถูกตัด ปรับความดัง กรองความถี่ เติมเสียงสะท้อน หรือผสมกัน
The `snd_*.json` files are adapted (cut, levelled, filtered, reverberated, pitched or mixed) from the recordings listed below.

**`snd_core.json` และ `snd_amb.json` เผยแพร่ภายใต้ [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)** เพราะมีเสียงจาก 0 A.D. ใครนำไปใช้ต่อต้องให้เครดิตและใช้สัญญาเดียวกัน สัญญานี้ใช้กับไฟล์เสียงเท่านั้น
`snd_core.json` and `snd_amb.json` are licensed under CC BY-SA 3.0. `snd_i_*.json` contain only CC0 material.

## 0 A.D. โดย Wildfire Games (CC BY-SA 3.0)

Copyright (C) 2009 Wildfire Games, http://www.wildfiregames.com/ สัญญา http://creativecommons.org/licenses/by-sa/3.0/
ต้นทาง https://github.com/0ad/0ad โฟลเดอร์ `binaries/data/mods/public/audio/` (commit 61a3b950)

{lst(OAD)}

## Versilian Community Sample Library โดย Versilian Studios (CC0 1.0)

ต้นทาง https://github.com/sgossner/VCSL (commit 7f9e4b50)

{lst(VC)}

## Freesound ผ่านชุดข้อมูล ESC-50 (CC0 1.0 รายไฟล์)

ใช้เฉพาะสามคลิปที่ผู้อัดให้เป็น CC0 ตรวจที่หน้าต้นทางแล้ว

- `5-187201-A-4.wav` จาก "file0306_pond_frog_bird_3.wav" โดย maphill https://freesound.org/people/maphill/sounds/187201/
- `3-155766-A-13.wav` จาก "Crickets and Other Insects" โดย kslagerman https://freesound.org/people/kslagerman/sounds/155766/
- `4-202749-A-13.wav` จาก "Soft, Chilled Crickets Field Recording" โดย rayjensen (ตอนนี้ใช้ชื่อ moto_harmony) https://freesound.org/people/rayjensen/sounds/202749/
""")
