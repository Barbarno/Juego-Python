"""Efectos y música sintetizados con numpy (no hay archivos de audio)."""
import numpy as np
import pygame

FREC = 22050


def nota(midi, dur, forma="cuadrada", vol=0.2, ataque=0.005, caida=3.0):
    t = np.arange(int(FREC * dur)) / FREC
    f = 440 * 2 ** ((midi - 69) / 12)
    fase = (t * f) % 1
    if forma == "cuadrada":
        onda = np.where(fase < 0.5, 1.0, -1.0) * 0.6
    elif forma == "triangular":
        onda = 4 * np.abs(fase - 0.5) - 1
    elif forma == "ruido":
        onda = np.random.default_rng(int(midi)).uniform(-1, 1, len(t))
    else:
        onda = np.sin(2 * np.pi * fase)
    env = np.minimum(1, t / ataque) * np.exp(-caida * t / dur)
    env[-200:] *= np.linspace(1, 0, len(env[-200:]))
    return onda * env * vol


def _secuencia(notas, paso, dur, **kw):
    largo = int(FREC * (paso * (len(notas) - 1) + dur))
    pista = np.zeros(largo)
    for i, n in enumerate(notas):
        if n is None:
            continue
        o = nota(n, dur, **kw)
        ini = int(FREC * paso * i)
        fin = min(largo, ini + len(o))
        pista[ini:fin] += o[:fin - ini]
    return pista


def _musica():
    paso = 0.24
    acordes = [(57, 60, 64, 67), (53, 57, 60, 64), (48, 55, 59, 64), (55, 59, 62, 65)] * 2
    melodia = [76, None, None, 72, None, 74, None, None, 72, None, None, 69, None, None, None, None,
               71, None, 72, None, 74, None, None, None, 74, None, 71, None, 67, None, None, None]
    total = int(FREC * paso * 8 * len(acordes))
    pista = np.zeros(total)

    def poner(o, pos):
        ini = int(FREC * paso * pos) % total
        idx = (np.arange(len(o)) + ini) % total  # el final empalma con el principio
        np.add.at(pista, idx, o)

    for c, acorde in enumerate(acordes):
        base = c * 8
        for i, n in enumerate((0, 1, 2, 3, 2, 1, 2, 1)):
            poner(nota(acorde[n] + 12, paso * 2.2, "seno", 0.07, 0.01), base + i)
        for i in (0, 3, 6):
            poner(nota(acorde[0] - 12, paso * 2.5, "triangular", 0.16), base + i)
        for i in (2, 6):
            poner(nota(80, 0.09, "ruido", 0.035, caida=5), base + i)
    for i, n in enumerate(melodia * 2):
        if n:
            poner(nota(n, paso * 3, "triangular", 0.07, 0.03), i)
    return pista


class Sonido:
    def __init__(self, activo=True):
        self.activo = activo
        self.ok = False
        try:
            pygame.mixer.init(FREC, -16, 1, 512)
        except pygame.error:
            return
        self.ok = True
        self.fx = {nombre: self._crear(onda) for nombre, onda in {
            "carta": _secuencia([84], 0, 0.06, forma="triangular", vol=0.35),
            "quitar": _secuencia([72], 0, 0.06, forma="triangular", vol=0.3),
            "boton": _secuencia([67, 74], 0.04, 0.08, vol=0.15),
            "ficha": _secuencia([88, 95], 0.03, 0.09, forma="seno", vol=0.35),
            "multi": _secuencia([76, 83, 88], 0.035, 0.12, vol=0.18),
            "bien": _secuencia([72, 76, 79, 84], 0.07, 0.25, forma="triangular", vol=0.35),
            "mal": _secuencia([55, 51, 46], 0.11, 0.25, vol=0.2),
            "moneda": _secuencia([83, 88], 0.07, 0.2, vol=0.14),
            "ganar": _secuencia([72, 72, 72, 76, 79, 76, 79, 84], 0.11, 0.3, vol=0.18),
        }.items()}
        self.musica = self._crear(_musica())
        self.musica.set_volume(0.55)
        if activo:
            self.musica.play(loops=-1)

    def _crear(self, onda):
        datos = (np.clip(onda, -1, 1) * 30000).astype(np.int16)
        canales = pygame.mixer.get_init()[2]
        if canales > 1:
            datos = np.repeat(datos[:, None], canales, axis=1)
        return pygame.sndarray.make_sound(np.ascontiguousarray(datos))

    def tocar(self, nombre):
        if self.ok and self.activo:
            self.fx[nombre].play()

    def alternar(self):
        self.activo = not self.activo
        if self.ok:
            if self.activo:
                self.musica.play(loops=-1)
            else:
                pygame.mixer.stop()
