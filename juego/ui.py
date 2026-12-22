"""Botones y cartas animadas."""
import math
import random

import pygame

from . import arte, estilo as E


class Boton:
    def __init__(self, rect, etiqueta, accion, color=E.AZUL, tam=38, activo=None):
        self.rect = pygame.Rect(rect)
        self.etiqueta, self.accion, self.color, self.tam = etiqueta, accion, color, tam
        self.activo = activo or (lambda: True)
        self.brillo = 0.0

    def dibujar(self, sup, raton, dt):
        activo = self.activo()
        encima = activo and self.rect.collidepoint(raton)
        self.brillo += ((1.0 if encima else 0.0) - self.brillo) * min(1, dt * 14)
        r = self.rect.inflate(self.brillo * 10, self.brillo * 6).move(0, -self.brillo * 3)
        color = self.color if activo else (86, 84, 100)
        color = E.mezcla(color, E.BLANCO, self.brillo * 0.2)
        E.panel(sup, r, color, E.mezcla(color, E.BLANCO, 0.35), 10)
        etiqueta = self.etiqueta() if callable(self.etiqueta) else self.etiqueta
        E.texto(sup, etiqueta, r.center, self.tam, E.BLANCO if activo else E.GRIS, "center", titulo=True)

    def clic(self, pos):
        if self.activo() and self.rect.collidepoint(pos):
            self.accion()
            return True
        return False


class Carta:
    """Carta con muelle: persigue a su destino y se inclina al moverse."""

    def __init__(self, valor, larga, casa, indice=0):
        self.valor, self.larga, self.indice = valor, larga, indice
        self.img = arte.carta_larga(valor) if larga else arte.carta_corta(valor)
        self.casa = pygame.math.Vector2(casa)
        self.destino = pygame.math.Vector2(casa)
        self.pos = pygame.math.Vector2(E.ANCHO + 120 + indice * 90, casa[1])
        self.vel = pygame.math.Vector2()
        self.escala, self.golpe = 1.0, 0.0
        self.fase = random.uniform(0, 6.28)
        self.encima = False

    @property
    def rect(self):
        return self.img.get_rect(center=(round(self.pos.x), round(self.pos.y)))

    def actualizar(self, dt):
        dt = min(dt, 1 / 30)
        self.vel += (self.destino - self.pos) * 260 * dt
        self.vel *= math.exp(-22 * dt)
        self.pos += self.vel * dt
        meta = 1.0 + (0.03 if self.larga else 0.1) * self.encima
        self.escala += (meta - self.escala) * min(1, dt * 16)
        self.golpe = max(0.0, self.golpe - dt * 3)

    def dibujar(self, sup, t, raton, tapada=False, orden=None, pista=False):
        img = arte.dorso(*self.img.get_size()) if tapada else self.img
        giro = 0.0
        if not self.larga:
            giro = math.sin(t * 1.6 + self.fase) * 1.6 - self.vel.x * 0.012
            if self.encima:
                giro += (self.pos.x - raton[0]) * 0.08
        escala = self.escala + math.sin(self.golpe * math.pi) * (0.06 if self.larga else 0.22)
        dibujo = pygame.transform.rotozoom(img, giro, escala) if (giro or escala != 1) else img
        flota = 0 if self.larga else math.sin(t * 2 + self.fase) * 2.5
        r = dibujo.get_rect(center=(round(self.pos.x), round(self.pos.y + flota)))
        sombra = pygame.mask.from_surface(dibujo).to_surface(setcolor=(0, 0, 0, 90), unsetcolor=(0, 0, 0, 0))
        lejos = 5 if self.larga else 10 + 6 * self.encima
        sup.blit(sombra, r.move((self.pos.x - E.ANCHO / 2) * 0.012, lejos))
        sup.blit(dibujo, r)
        if pista:
            brillo = 3 + int(2 * math.sin(t * 8))
            pygame.draw.rect(sup, E.ORO, r.inflate(brillo * 2, brillo * 2), 3, border_radius=12)
        if orden is not None:
            c = (r.right - 6, r.top + 6) if not self.larga else (r.right - 20, r.centery)
            pygame.draw.circle(sup, E.TINTA, c, 16)
            pygame.draw.circle(sup, E.ROJO, c, 13)
            E.texto(sup, orden, (c[0] + 1, c[1]), 24, E.BLANCO, "center")
