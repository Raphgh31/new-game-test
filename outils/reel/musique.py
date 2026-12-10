"""Musique et bruitages des vidéos courtes, entièrement synthétisés (aucun échantillon extérieur, aucun droit à
gérer).

Ré mineur, 120 BPM. Le premier temps tombe sur l'impact de la plongeante (0,5 s). Sections calées sur les plans :
accroche (batterie), planage (batterie coupée, nappe et arpège aérien), combat (batterie), fin (tout retombe, et
une montée qui reboucle sur le début).

python3 outils/reel/musique.py <weekNN_sons.json> <sortie.wav> [--sans-musique] [--sombre]
(--sombre : composition de Week 2, ré mineur, 100 BPM, tambours graves, ouverture en fa majeur)
"""
import json
import sys
import wave

import numpy as np

SR = 48000
BPM = 120
TEMPS = 60 / BPM          # un temps = 0,5 s
ORIGINE = 0.5             # premier temps de la première mesure
rng = np.random.default_rng(7)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def filtre(x, bas=None, haut=None, pente=2):
    """Filtre doux dans le domaine fréquentiel (passe-haut à `bas`, passe-bas à `haut`)."""
    n = len(x)
    X = np.fft.rfft(x, n * 2)
    f = np.fft.rfftfreq(n * 2, 1 / SR)
    g = np.ones_like(f)
    if haut:
        g /= np.sqrt(1 + (f / haut) ** (2 * pente))
    if bas:
        g *= 1 / np.sqrt(1 + (bas / np.maximum(f, 1)) ** (2 * pente))
    return np.fft.irfft(X * g)[:n]


def env(n, att, dec, forme=3.0):
    t = np.arange(n) / SR
    a = np.clip(t / max(att, 1e-4), 0, 1)
    d = np.exp(-np.maximum(t - att, 0) / max(dec, 1e-4) * forme / 3)
    return a * d


def ajouter(piste, t, son, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= len(piste):
        return
    son = son[:len(piste) - i]
    g_l, g_r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    piste[i:i + len(son), 0] += son * gain * g_l * 1.414
    piste[i:i + len(son), 1] += son * gain * g_r * 1.414


# ---------------------------------------------------------------- instruments
def pince(m, duree, clarte=0.5):
    """Corde pincée (Karplus-Strong, calculé période par période)."""
    f = hz(m)
    N = int(SR / f)
    n = int(duree * SR)
    y = np.zeros(n + N)
    y[:N] = filtre(rng.uniform(-1, 1, N * 4), haut=2000 + 6000 * clarte)[:N]
    perte = 0.996 ** (220 / f)
    p = N
    while p < n + N:
        prec = y[p - N:p]
        decale = np.concatenate(([y[p - N - 1] if p > N else 0.0], prec[:-1]))
        bloc = 0.5 * (prec + decale) * perte
        q = min(N, n + N - p)
        y[p:p + q] = bloc[:q]
        p += N
    y = y[N:n + N]
    # période entière : on rééchantillonne pour retrouver la hauteur juste
    juste = SR / f
    pos = np.arange(n) * (N / juste)
    y = np.interp(pos, np.arange(n), y, right=0.0)
    return y * env(n, 0.002, duree * 0.6) * 0.6


def nappe(notes, duree, clarte=900):
    n = int(duree * SR)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for m in notes:
        for d in (-0.09, 0.0, 0.08):
            ph = rng.uniform(0, 1)
            s += 2 * ((t * hz(m) * 2 ** (d / 12) + ph) % 1) - 1
    s = filtre(s, bas=90, haut=clarte, pente=2) / (len(notes) * 3)
    a = np.clip(t / 0.35, 0, 1) * np.clip((duree - t) / 0.4, 0, 1)
    return s * a


def basse(m, duree):
    n = int(duree * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * hz(m) * t) + 0.25 * np.sin(4 * np.pi * hz(m) * t)
    s = np.tanh(1.6 * s)
    return s * env(n, 0.006, duree * 0.9) * np.clip((duree - t) / 0.02, 0, 1)


def grosse_caisse(force=1.0):
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    f = 45 + 95 * np.exp(-t / 0.035)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.16)
    s += filtre(rng.uniform(-1, 1, n), bas=1500) * np.exp(-t / 0.004) * 0.3
    return np.tanh(s * 1.4) * force


def claque():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    bruit = filtre(rng.uniform(-1, 1, n), bas=900, haut=6000)
    e = np.exp(-t / 0.11) * (1 + 0.6 * np.exp(-((t - 0.012) / 0.004) ** 2))
    corps = np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.05) * 0.4
    return (bruit * e * 1.6 + corps) * 0.55


def charleston(ouvert=False):
    n = int((0.25 if ouvert else 0.06) * SR)
    t = np.arange(n) / SR
    return filtre(rng.uniform(-1, 1, n), bas=7000) * np.exp(-t / (0.08 if ouvert else 0.018)) * 0.5


# ---------------------------------------------------------------- bruitages
def souffle(duree, bas, haut, att, dec, gain=1.0):
    n = int(duree * SR)
    s = filtre(rng.uniform(-1, 1, n), bas=bas, haut=haut, pente=2)
    return s * env(n, att, dec) * gain / (np.abs(s).max() + 1e-9)


def bruitage(nom):
    if nom == 'chute':        # l'air qui siffle jusqu'à l'impact (0,5 s)
        n = int(0.5 * SR)
        t = np.arange(n) / SR
        s = filtre(rng.uniform(-1, 1, n), bas=500, haut=4500)
        s = s / np.abs(s).max() * (t / 0.5) ** 2.2
        return s * 0.55
    if nom == 'impact':
        n = int(0.9 * SR)
        t = np.arange(n) / SR
        f = 38 + 85 * np.exp(-t / 0.06)
        boum = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.28)
        terre = filtre(rng.uniform(-1, 1, n), haut=1400) * np.exp(-t / 0.12)
        craque = filtre(rng.uniform(-1, 1, n), bas=2500) * np.exp(-t / 0.018)
        s = boum * 1.0 + terre / np.abs(terre).max() * 0.7 + craque / np.abs(craque).max() * 0.45
        return np.tanh(s * 1.5) * 0.95
    if nom in ('estoc', 'estoc_court'):
        s = souffle(0.16, 1800, 7500, 0.012, 0.05, 0.7)
        n = len(s)
        t = np.arange(n) / SR
        s += np.sin(2 * np.pi * 3100 * t) * np.exp(-t / 0.012) * 0.12
        return s * (0.6 if nom == 'estoc_court' else 1.0)
    if nom == 'fente':
        s = souffle(0.3, 900, 6500, 0.03, 0.09, 0.85)
        n = len(s)
        t = np.arange(n) / SR
        s += np.sin(2 * np.pi * (70 + 60 * np.exp(-t / 0.03)) * t) * np.exp(-t / 0.08) * 0.5
        return s
    if nom == 'corolle':     # la corolle s'ouvre et prend l'air
        s = souffle(0.6, 180, 1400, 0.05, 0.2, 0.8)
        n = len(s)
        t = np.arange(n) / SR
        s += np.sin(2 * np.pi * (110 + 80 * t) * t) * env(n, 0.04, 0.15) * 0.25
        return s
    if nom == 'vent':
        n = int(1.75 * SR)
        t = np.arange(n) / SR
        s = filtre(rng.uniform(-1, 1, n), bas=250, haut=1800)
        s /= np.abs(s).max()
        lfo = 0.65 + 0.35 * np.sin(2 * np.pi * 1.7 * t)
        return s * lfo * np.clip(t / 0.4, 0, 1) * np.clip((1.75 - t) / 0.3, 0, 1) * 0.45
    if nom == 'parade':      # claquement de la corolle + tintement du laiton
        n = int(0.7 * SR)
        t = np.arange(n) / SR
        claq = souffle(0.7, 600, 3500, 0.004, 0.035, 0.6)
        tint = sum(a * np.sin(2 * np.pi * 1480 * r * t) * np.exp(-t / d)
                   for r, a, d in ((1, 0.5, 0.35), (2.76, 0.25, 0.18), (5.4, 0.12, 0.08)))
        return claq + tint * 0.5
    if nom == 'ruee':
        return souffle(0.3, 350, 3200, 0.05, 0.08, 0.9)
    if nom == 'saut':
        return souffle(0.18, 600, 3500, 0.01, 0.05, 0.35)
    if nom == 'balayage':    # grand coup circulaire : souffle long et éclat de métal
        s = souffle(0.42, 700, 7000, 0.05, 0.13, 0.9)
        n = len(s)
        t = np.arange(n) / SR
        s += np.sin(2 * np.pi * 2350 * t) * np.exp(-t / 0.05) * 0.10
        s += np.sin(2 * np.pi * (60 + 50 * np.exp(-t / 0.04)) * t) * np.exp(-t / 0.10) * 0.45
        return s
    if nom == 'mecanisme':   # le fermoir glisse, les bras se déplient : petits déclics de laiton
        n = int(0.4 * SR)
        t = np.arange(n) / SR
        s = np.zeros(n)
        for k, t0 in enumerate((0.0, 0.045, 0.10, 0.17)):
            i = int(t0 * SR)
            m = n - i
            tt = t[:m]
            clic = filtre(rng.uniform(-1, 1, m), bas=2500, haut=9000) * np.exp(-tt / 0.004)
            clic += np.sin(2 * np.pi * (2600 + 300 * k) * tt) * np.exp(-tt / 0.012) * 0.4
            s[i:] += clic * (0.8 - 0.12 * k)
        return s * 0.7
    if nom in ('accroupi', 'releve'):
        return souffle(0.22, 250, 2200, 0.02, 0.07, 0.45)
    if nom == 'rampe':       # tissu qui frotte, un appui toutes les 0,19 s
        n = int(1.35 * SR)
        s = np.zeros(n)
        for k in range(7):
            i = int(k * 0.19 * SR)
            b = souffle(0.16, 300, 2600, 0.03, 0.05, 0.35 + 0.05 * (k % 2))
            s[i:i + len(b)] += b[:n - i]
        return s
    if nom == 'vent_court':
        n = int(1.1 * SR)
        t = np.arange(n) / SR
        s = filtre(rng.uniform(-1, 1, n), bas=250, haut=2000)
        s /= np.abs(s).max()
        return s * np.clip(t / 0.3, 0, 1) * np.clip((1.1 - t) / 0.25, 0, 1) * 0.4
    if nom == 'monde':       # ambiance du monde : cascade au loin, brise, lucioles
        n = int(5.8 * SR)
        t = np.arange(n) / SR
        eau = filtre(rng.uniform(-1, 1, n), bas=400, haut=3500)
        eau /= np.abs(eau).max()
        brise = filtre(rng.uniform(-1, 1, n), bas=150, haut=900)
        brise /= np.abs(brise).max()
        s = eau * 0.25 + brise * 0.18 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.4 * t))
        for t0, f in ((0.9, 3520), (1.7, 4180), (2.6, 3950), (3.3, 4700), (4.4, 3700), (5.0, 4300)):
            i = int(t0 * SR)
            tt = t[:n - i]
            s[i:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.25) * 0.05
        return s * np.clip(t / 0.6, 0, 1) * np.clip((5.8 - t) / 0.5, 0, 1)
    raise ValueError(nom)


GAINS = {'chute': 0.6, 'impact': 1.0, 'estoc': 0.5, 'estoc_court': 0.4, 'fente': 0.6, 'corolle': 0.55,
         'vent': 0.5, 'parade': 0.55, 'ruee': 0.55, 'saut': 0.4, 'balayage': 0.6, 'mecanisme': 0.5,
         'accroupi': 0.45, 'releve': 0.4, 'rampe': 0.5, 'vent_court': 0.45, 'monde': 0.6}


# ---------------------------------------------------------------- composition
def composer(duree, debuts, avec_musique=True):
    piste = np.zeros((int((duree + 0.05) * SR), 2))
    envoi = np.zeros_like(piste)          # envoi vers la réverbération
    if not avec_musique:
        return piste, envoi
    d = debuts
    plane = (d[2], d[4])                  # planage : batterie coupée
    fin = d[9]                            # dernière section
    # accords par mesure (mesure 0 = 0,5 s)
    accords = [('Dm', [62, 65, 69], 38), ('Bb', [58, 62, 65], 34), ('F', [57, 60, 65], 41),
               ('C', [55, 60, 64], 36), ('Dm', [62, 65, 69], 38), ('Bb', [58, 62, 65], 34),
               ('A', [57, 61, 64], 33)]
    mesure = 4 * TEMPS

    def accord(t):
        i = int(np.floor((t - ORIGINE) / mesure))
        return accords[i % len(accords)] if i >= 0 else accords[-1]

    # nappe : une par mesure (et la mesure d'avant l'origine pour l'accroche)
    for i in range(-1, int(duree / mesure) + 2):
        t0 = ORIGINE + i * mesure
        if t0 > duree:
            break
        _, notes, _ = accords[i % len(accords)]
        dans_plane = plane[0] - 0.2 < t0 + mesure / 2 < plane[1]
        p = nappe([n - 12 for n in notes] + [notes[0]], mesure + 0.45, clarte=1600 if dans_plane else 900)
        debut = max(t0, 0)
        p = p[int((debut - t0) * SR):]
        g = 0.20 if dans_plane else 0.13
        if t0 < 0.5:
            g *= 0.6
        ajouter(piste, debut, p, g, -0.15)
        ajouter(envoi, debut, p, g * 0.5)
    # grille de doubles croches
    pas = TEMPS / 4
    k = 0
    while ORIGINE + k * pas < duree:
        t = ORIGINE + k * pas
        double = k % 16                   # position dans la mesure
        nom, notes, racine = accord(t)
        en_plane = plane[0] <= t < plane[1]
        en_fin = t >= fin
        # --- arpège pincé
        tons = notes + [n + 12 for n in notes]
        motif = [0, 2, 1, 3, 4, 3, 2, 1, 0, 2, 4, 5, 4, 3, 2, 1]
        if en_plane or en_fin:
            if k % 2 == 0:                  # croches, une octave plus haut, plus aériennes
                m = tons[motif[(k // 2) % 16] % len(tons)] + (12 if en_plane else 0)
                vel = 0.75 if double % 4 == 0 else 0.5
                if en_fin:
                    vel *= max(0.25, 1 - (t - fin) / 3.5)
                s = pince(m, 0.9, 0.35)
                ajouter(piste, t, s, 0.22 * vel, 0.25)
                ajouter(envoi, t, s, 0.3 * vel)
        else:
            m = tons[motif[double] % len(tons)]
            vel = 0.8 if double % 4 == 0 else 0.55
            s = pince(m, 0.5, 0.55)
            ajouter(piste, t, s, 0.2 * vel, 0.25 if k % 2 else -0.1)
            ajouter(envoi, t, s, 0.12 * vel)
        # --- batterie et basse (pas pendant le planage, ni à la fin)
        if not en_plane and not en_fin:
            if double in (0, 8, 11):
                ajouter(piste, t, grosse_caisse(1.0 if double != 11 else 0.7), 0.55)
            if double in (4, 12):
                c = claque()
                ajouter(piste, t, c, 0.32)
                ajouter(envoi, t, c, 0.12)
            if double % 2 == 0:
                ajouter(piste, t, charleston(double == 14), 0.12 if double % 4 else 0.07, 0.35)
            if double % 2 == 0:
                ajouter(piste, t, basse(racine, pas * 1.8), 0.22 if double % 4 == 0 else 0.15)
        elif en_plane and double == 0:
            ajouter(piste, t, basse(racine + 12, mesure * 0.95), 0.10)
            ajouter(piste, t, grosse_caisse(0.6), 0.25)
        elif en_fin and double == 0 and t < fin + 2.2:
            ajouter(piste, t, basse(racine + 12, mesure * 0.9), 0.09)
        k += 1
    # montée finale vers la boucle (la vidéo recommence sur l'accroche)
    for t0, long in ((0.0, 0.5), (duree - 0.5, 0.5)):
        n = int(long * SR)
        tt = np.arange(n) / SR
        r = filtre(rng.uniform(-1, 1, n), bas=300, haut=3000) * (tt / long) ** 2.5
        ajouter(piste, t0, r / np.abs(r).max(), 0.12)
    return piste, envoi


def tambour(force=1.0):
    """Gros tambour grave (peau tendue) : coup sourd, un peu de bois."""
    n = int(0.8 * SR)
    t = np.arange(n) / SR
    f = 72 + 45 * np.exp(-t / 0.04)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.20)
    s += np.sin(2 * np.pi * np.cumsum(f * 2.0) / SR) * np.exp(-t / 0.10) * 0.45
    s += filtre(rng.uniform(-1, 1, n), bas=200, haut=1800) * np.exp(-t / 0.02) * 0.35
    return np.tanh(s * 1.3) * force


def baguette():
    """Coup sec sur le cerclage, avec du corps."""
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    s = filtre(rng.uniform(-1, 1, n), bas=1200, haut=7000) * np.exp(-t / 0.03)
    s += np.sin(2 * np.pi * 330 * t) * np.exp(-t / 0.04) * 0.5
    return s * 0.6


def violoncelle(m, duree, att=0.12):
    n = int(duree * SR)
    t = np.arange(n) / SR
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - 0.25) / 0.3, 0, 1)
    ph = np.cumsum(hz(m) * vib) / SR
    s = 2 * (ph % 1) - 1 + 0.5 * (2 * ((ph * 2.003) % 1) - 1)
    s = filtre(s, bas=50, haut=900, pente=2)
    a = np.clip(t / att, 0, 1) * np.clip((duree - t) / 0.15, 0, 1)
    return s * a * 0.5


def cloche(m, duree=2.5):
    n = int(duree * SR)
    t = np.arange(n) / SR
    f = hz(m)
    s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / d)
            for r, a, d in ((1, 1.0, 1.4), (2.0, 0.35, 0.7), (3.01, 0.18, 0.35), (4.2, 0.08, 0.2)))
    return s * np.clip(t / 0.004, 0, 1) * 0.35


def composer_sombre(duree, debuts, avec_musique=True, sections=None):
    """Week 2 : ré mineur, 100 BPM, tambours graves ; le monde s'ouvre en fa majeur."""
    piste = np.zeros((int((duree + 0.05) * SR), 2))
    envoi = np.zeros_like(piste)
    if not avec_musique:
        return piste, envoi
    d = debuts
    temps = 0.6
    origine = 0.5
    mesure = 4 * temps
    sections = sections or {'rampe': (d[4], d[5]), 'plane': (d[6], d[7]), 'monde': d[7]}
    rampe, plane, monde = tuple(sections['rampe']), tuple(sections['plane']), sections['monde']
    sombres = [('Dm', [50, 53, 57], 38), ('Bb', [46, 50, 53], 34), ('Gm', [43, 46, 50], 31),
               ('A', [45, 49, 52], 33)]

    def accord(t):
        i = int(np.floor((t - origine) / mesure))
        return sombres[i % 4] if i >= 0 else sombres[-1]

    # nappes et violoncelle, mesure par mesure, jusqu'au monde
    i = -1
    while origine + i * mesure < monde:
        t0 = origine + i * mesure
        nom, notes, racine = sombres[i % 4]
        fin = min(t0 + mesure, monde + 0.3)
        debut = max(t0, 0)
        p = nappe([n + 12 for n in notes], fin - t0 + 0.3, clarte=700)[int((debut - t0) * SR):]
        ajouter(piste, debut, p, 0.12 if t0 >= 0.5 else 0.07, -0.1)
        ajouter(envoi, debut, p, 0.06)
        if t0 >= 0.4:
            v = violoncelle(racine + 12, fin - t0 + 0.05)
            ajouter(piste, t0, v, 0.15, 0.1)
            ajouter(envoi, t0, v, 0.05)
        i += 1
    # rythme en doubles croches
    pas = temps / 4
    k = 0
    while origine + k * pas < monde:
        t = origine + k * pas
        dbl = k % 16
        nom, notes, racine = accord(t)
        en_rampe = rampe[0] <= t < rampe[1]
        en_plane = plane[0] <= t < plane[1]
        if not en_plane:
            if dbl in ((0, 8) if en_rampe else (0, 3, 8, 10)):
                ajouter(piste, t, tambour(1.0 if dbl in (0, 8) else 0.6), 0.42)
                ajouter(envoi, t, tambour(0.5), 0.05)
            if dbl in (4, 12) and not en_rampe:
                b = baguette()
                ajouter(piste, t, b, 0.22, 0.2)
                ajouter(envoi, t, b, 0.15)
            if en_rampe and dbl % 2 == 0:       # tic-tac pendant le rampage : tension
                ajouter(piste, t, charleston(), 0.10 if dbl % 4 == 0 else 0.05, 0.3)
            if not en_rampe and dbl % 2 == 1:
                ajouter(piste, t, charleston(), 0.05, 0.35)
            # arpège pincé, grave et clairsemé
            if dbl in (0, 3, 6, 10, 12, 14):
                tons = notes + [n + 12 for n in notes]
                m = tons[[0, 2, 4, 3, 1, 5][[0, 3, 6, 10, 12, 14].index(dbl)]] + 12
                s = pince(m, 0.6, 0.3)
                ajouter(piste, t, s, 0.16, -0.25)
                ajouter(envoi, t, s, 0.12)
        k += 1
    # montée pendant le planage, vers le monde
    n = int((monde - plane[0]) * SR)
    if n > 0:
        tt = np.arange(n) / SR
        r = filtre(rng.uniform(-1, 1, n), bas=400, haut=5000) * (tt / (n / SR)) ** 2
        ajouter(piste, plane[0], r / np.abs(r).max(), 0.10)
        ajouter(envoi, plane[0], r / np.abs(r).max(), 0.08)
    # le monde : fa majeur, lumineux, cloches lentes
    reste = duree - monde
    clairs = [([53, 57, 60, 65], 29), ([58, 62, 65, 70], 34), ([53, 57, 60, 64], 29)]
    pas_m = reste / len(clairs)
    for j, (notes, racine) in enumerate(clairs):
        t0 = monde + j * pas_m
        p = nappe(notes, pas_m + 0.6, clarte=1500)
        ajouter(piste, t0, p, 0.22, 0.0)
        ajouter(envoi, t0, p, 0.18)
        v = violoncelle(racine + 12, pas_m + 0.2, att=0.3)
        ajouter(piste, t0, v, 0.16)
    for t0, m in ((0.0, 81), (0.7, 77), (1.4, 72), (2.5, 82), (3.2, 77), (3.9, 76), (4.8, 72)):
        if monde + t0 < duree - 0.3:
            c = cloche(m)
            ajouter(piste, monde + t0, c, 0.16, 0.2 if m > 78 else -0.2)
            ajouter(envoi, monde + t0, c, 0.35)
    ajouter(piste, monde, tambour(0.8), 0.35)
    # montée d'ouverture (accroche)
    n = int(0.5 * SR)
    tt = np.arange(n) / SR
    r = filtre(rng.uniform(-1, 1, n), bas=200, haut=2500) * (tt / 0.5) ** 2.5
    ajouter(piste, 0, r / np.abs(r).max(), 0.12)
    return piste, envoi


def reverberation(envoi, duree_ir=2.2):
    n = int(duree_ir * SR)
    t = np.arange(n) / SR
    sortie = np.zeros_like(envoi)
    for c in range(2):
        ir = rng.uniform(-1, 1, n) * np.exp(-t / 0.55)
        ir = filtre(ir, bas=200, haut=5000)
        ir /= np.sqrt((ir ** 2).sum())
        m = len(envoi) + n
        y = np.fft.irfft(np.fft.rfft(envoi[:, c], m) * np.fft.rfft(ir, m), m)[:len(envoi)]
        sortie[:, c] = y
    return sortie


def mixer(json_sons, chemin_wav, avec_musique=True, style='clair'):
    info = json.load(open(json_sons))
    duree, debuts, evs = info['duree'], info['debuts'], info['evenements']
    if style == 'sombre':
        piste, envoi = composer_sombre(duree, debuts, avec_musique, info.get('sections'))
    else:
        piste, envoi = composer(duree, debuts, avec_musique)
    effets = np.zeros_like(piste)
    for t, nom in evs:
        s = bruitage(nom)
        pan = {'parade': 0.15, 'ruee': -0.2}.get(nom, 0.0)
        ajouter(effets, t, s, GAINS[nom], pan)
        ajouter(envoi, t, s, GAINS[nom] * (0.25 if nom != 'impact' else 0.15))
    # l'impact fait baisser la musique un instant (laisse la place au coup)
    for t, nom in evs:
        if nom in ('impact', 'fente'):
            i = int(t * SR)
            n = int(0.35 * SR)
            creux = 1 - 0.55 * np.exp(-np.arange(n) / SR / 0.12)
            piste[i:i + n] *= creux[:len(piste[i:i + n]), None]
    rev = reverberation(envoi)
    total = piste + effets + rev * 0.9
    for c in range(2):                     # rien sous 35 Hz (inaudible au téléphone, mange la marge)
        total[:, c] = filtre(total[:, c], bas=35, pente=3)
    # fondu de 15 ms aux bords (pas de clic quand la vidéo reboucle)
    f = int(0.015 * SR)
    total[:f] *= np.linspace(0, 1, f)[:, None]
    total[-f:] *= np.linspace(1, 0, f)[:, None]
    total = np.tanh(total * 1.1) / np.tanh(1.1)
    total /= np.abs(total).max() / 0.89
    data = (total * 32767).astype('<i2')
    with wave.open(chemin_wav, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


if __name__ == '__main__':
    mixer(sys.argv[1], sys.argv[2], '--sans-musique' not in sys.argv,
          'sombre' if '--sombre' in sys.argv else 'clair')
