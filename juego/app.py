"""Ventana, bucle principal y guardado."""
import json
from pathlib import Path

import pygame

from . import estilo as E
from .efectos import CRT, Efectos, Fondo
from .escenas import Menu
from .sonido import Sonido

GUARDADO = Path(__file__).resolve().parent.parent / "guardado.json"


class App:
    def __init__(self, guardado=GUARDADO):
        pygame.mixer.pre_init(22050, -16, 1, 512)
        pygame.init()
        pygame.display.set_caption("Pyker - aprende Python jugando")
        info = pygame.display.Info()
        escala = min(1.0, (info.current_w - 40) / E.ANCHO, (info.current_h - 100) / E.ALTO)
        if escala <= 0:
            escala = 1.0
        self.ventana = pygame.display.set_mode((int(E.ANCHO * escala), int(E.ALTO * escala)), pygame.RESIZABLE)
        self.lienzo = pygame.Surface((E.ANCHO, E.ALTO))
        self.capa = pygame.Surface((E.ANCHO, E.ALTO), pygame.SRCALPHA)
        self.guardado = guardado
        self.datos = {"mesa_max": 0, "mejor_mano": 0, "sonido": True}
        try:
            self.datos.update(json.loads(guardado.read_text()))
        except (OSError, ValueError):
            pass
        self.fondo, self.efectos, self.crt = Fondo(), Efectos(), CRT()
        self.sonido = Sonido(self.datos["sonido"])
        self.t, self.raton, self.partida = 0.0, (0, 0), None
        self.seguir = True
        self.cortina = 0.0
        self.escena = Menu(self)

    def ir(self, escena):
        self.escena = escena
        self.cortina = 1.0

    def salir(self):
        self.seguir = False

    def guardar(self):
        try:
            self.guardado.write_text(json.dumps(self.datos))
        except OSError:
            pass  # sin permiso de escritura: se juega igual

    def marco(self):
        """Rectángulo de la ventana donde se pinta el lienzo (con bandas)."""
        w, h = self.ventana.get_size()
        k = min(w / E.ANCHO, h / E.ALTO)
        r = pygame.Rect(0, 0, int(E.ANCHO * k), int(E.ALTO * k))
        r.center = (w // 2, h // 2)
        return r

    def a_lienzo(self, pos):
        r = self.marco()
        return (pos[0] - r.x) * E.ANCHO / max(1, r.w), (pos[1] - r.y) * E.ALTO / max(1, r.h)

    def evento(self, ev):
        if ev.type == pygame.QUIT:
            self.salir()
        elif ev.type == pygame.MOUSEMOTION:
            self.raton = self.a_lienzo(ev.pos)
        elif ev.type == pygame.MOUSEBUTTONDOWN:
            self.raton = self.a_lienzo(ev.pos)
            self.escena.clic(self.raton, ev.button)
        elif ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_F11:
                pygame.display.toggle_fullscreen()
            elif ev.key == pygame.K_m:
                self.sonido.alternar()
                self.datos["sonido"] = self.sonido.activo
                self.guardar()
            else:
                self.escena.tecla(ev)

    def paso(self, dt):
        """Avanza y dibuja un fotograma."""
        self.t += dt
        self.escena.actualizar(dt)
        self.efectos.actualizar(dt)
        self.fondo.ambiente(self.escena.ambiente)
        self.fondo.dibujar(self.lienzo, self.t)
        self.capa.fill((0, 0, 0, 0))
        self.escena.dibujar(self.capa, dt)
        self.efectos.dibujar(self.capa)
        self.lienzo.blit(self.capa, self.efectos.desplazamiento())
        if self.efectos.destello > 0:
            velo = pygame.Surface(self.lienzo.get_size())
            velo.fill(self.efectos.color_destello)
            velo.set_alpha(int(self.efectos.destello * 255))
            self.lienzo.blit(velo, (0, 0))
        if self.cortina > 0:  # transición: persianas
            self.cortina = max(0, self.cortina - dt * 3)
            for i in range(10):
                pygame.draw.rect(self.lienzo, E.TINTA, (i * 128, 0, int(129 * self.cortina), E.ALTO))
        self.crt.dibujar(self.lienzo)
        r = self.marco()
        self.ventana.fill((0, 0, 0))
        self.ventana.blit(pygame.transform.smoothscale(self.lienzo, r.size) if r.size != self.lienzo.get_size()
                          else self.lienzo, r)
        pygame.display.flip()

    def ejecutar(self):
        reloj = pygame.time.Clock()
        while self.seguir:
            dt = min(reloj.tick(60) / 1000, 0.1)
            for ev in pygame.event.get():
                self.evento(ev)
            self.paso(dt)
        pygame.quit()
