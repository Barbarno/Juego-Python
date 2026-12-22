"""Fondo de pintura en movimiento, partículas, textos flotantes y filtro CRT."""
import math
import random

import numpy as np
import pygame

from . import estilo as E

# (oscuro, medio, claro) para cada ambiente
PALETAS = {
    "menu": ((52, 24, 70), (150, 46, 92), (40, 100, 140)),
    "tienda": ((50, 28, 30), (146, 76, 40), (96, 40, 62)),
    0: ((18, 52, 52), (32, 106, 86), (20, 70, 86)),
    1: ((28, 34, 78), (52, 86, 154), (70, 46, 122)),
    2: ((46, 24, 70), (112, 56, 142), (50, 40, 110)),
    3: ((60, 34, 24), (150, 92, 44), (96, 50, 40)),
    4: ((14, 40, 68), (30, 112, 136), (24, 64, 112)),
    5: ((66, 22, 48), (156, 52, 96), (92, 38, 90)),
    6: ((40, 14, 22), (138, 34, 44), (52, 24, 52)),
}


class Fondo:
    W, H = 320, 180

    def __init__(self):
        y, x = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        x = (x - self.W / 2) / self.H
        y = (y - self.H / 2) / self.H
        self.radio = np.hypot(x, y).T
        self.angulo = np.arctan2(y, x).T
        self.pequeno = pygame.Surface((self.W, self.H))
        self.colores = np.array(PALETAS["menu"], np.float32)
        self.destino = self.colores

    def ambiente(self, clave):
        self.destino = np.array(PALETAS[clave], np.float32)

    def dibujar(self, sup, t):
        self.colores = self.colores + (self.destino - self.colores) * 0.03
        a = self.angulo + self.radio * 4.0 - t * 0.12
        u = np.cos(a) * self.radio * 7
        v = np.sin(a) * self.radio * 7
        for i in range(1, 4):
            u, v = (u + np.sin(v * 1.3 + t * 0.35 + i) * 0.8,
                    v + np.cos(u * 1.1 - t * 0.27 + i * 2) * 0.8)
        n = np.sin(u) + np.cos(v)
        indice = np.digitize(n, (-0.45, 0.55))
        rgb = self.colores[indice]
        rgb = rgb * (1.08 - self.radio[..., None] * 0.45)
        pygame.surfarray.blit_array(self.pequeno, np.clip(rgb, 0, 255).astype(np.uint8))
        pygame.transform.scale(self.pequeno, sup.get_size(), sup)


class Efectos:
    def __init__(self):
        self.particulas = []  # x, y, vx, vy, vida, total, color, tam
        self.flotantes = []   # texto, x, y, vida, color, tam
        self.temblor = 0.0
        self.destello = 0.0
        self.color_destello = E.ROJO

    def estallido(self, x, y, color, n=26, fuerza=260):
        for _ in range(n):
            a, v = random.uniform(0, math.tau), random.uniform(fuerza * 0.3, fuerza)
            vida = random.uniform(0.4, 1.0)
            self.particulas.append([x, y, math.cos(a) * v, math.sin(a) * v - 80, vida, vida,
                                    color, random.choice((4, 6, 8))])

    def confeti(self, n=160):
        for _ in range(n):
            vida = random.uniform(2, 3.5)
            self.particulas.append([random.uniform(0, E.ANCHO), random.uniform(-200, 0),
                                    random.uniform(-40, 40), random.uniform(20, 120), vida, vida,
                                    random.choice((E.ORO, E.ROSA, E.AZUL, E.VERDE, E.MORADO)), 8])

    def flotante(self, txt, x, y, color=E.BLANCO, tam=40):
        self.flotantes.append([txt, x, y, 1.1, color, tam])

    def flash(self, color, fuerza=0.6):
        self.color_destello, self.destello = color, fuerza

    def actualizar(self, dt):
        for p in self.particulas:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[3] += 420 * dt
            p[4] -= dt
        self.particulas = [p for p in self.particulas if p[4] > 0 and p[1] < E.ALTO + 20]
        for f in self.flotantes:
            f[2] -= 45 * dt
            f[3] -= dt
        self.flotantes = [f for f in self.flotantes if f[3] > 0]
        self.temblor = max(0.0, self.temblor - dt * 30)
        self.destello = max(0.0, self.destello - dt * 2)

    def dibujar(self, sup):
        for x, y, _, _, vida, total, color, tam in self.particulas:
            lado = max(2, int(tam * min(1, vida / total * 2)))
            pygame.draw.rect(sup, color, (x - lado // 2, y - lado // 2, lado, lado))
        for txt, x, y, vida, color, tam in self.flotantes:
            salto = max(0, vida - 0.9) * 60
            E.texto(sup, txt, (x, y), int(tam + salto), color, "center", titulo=True)

    def desplazamiento(self):
        if self.temblor <= 0:
            return 0, 0
        return random.uniform(-1, 1) * self.temblor, random.uniform(-1, 1) * self.temblor


class CRT:
    """Líneas de barrido y viñeta, precalculadas."""

    def __init__(self):
        self.capa = pygame.Surface((E.ANCHO, E.ALTO), pygame.SRCALPHA)
        y, x = np.mgrid[0:E.ALTO, 0:E.ANCHO].astype(np.float32)
        d = ((x / E.ANCHO - 0.5) ** 2 + (y / E.ALTO - 0.5) ** 2).T
        alfa = np.clip((d - 0.14) * 330, 0, 120)
        alfa[:, ::3] += 24
        pygame.surfarray.pixels_alpha(self.capa)[:] = alfa.astype(np.uint8)

    def dibujar(self, sup):
        sup.blit(self.capa, (0, 0))
