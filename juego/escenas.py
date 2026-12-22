"""Pantallas del juego."""
import math

import pygame

from . import arte, estilo as E
from .apuntes import APUNTES
from .preguntas import MESAS
from .reglas import COMODINES, JEFES, MAX_COMODINES, NOMBRES_CIEGA, PREMIOS, Partida
from .ui import Boton, Carta


class Escena:
    ambiente = "menu"

    def __init__(self, app):
        self.app = app
        self.botones = []

    def actualizar(self, dt):
        pass

    def clic(self, pos, boton):
        if boton == 1:
            for b in self.botones:
                if b.clic(pos):
                    self.app.sonido.tocar("boton")
                    break

    def tecla(self, ev):
        if ev.key == pygame.K_ESCAPE:
            self.app.ir(Menu(self.app))

    def dibujar_botones(self, sup, dt):
        for b in self.botones:
            b.dibujar(sup, self.app.raton, dt)


def monedas(sup, x, y, n, tam=40):
    pygame.draw.circle(sup, E.TINTA, (x, y), 15)
    pygame.draw.circle(sup, E.ORO, (x, y), 12)
    pygame.draw.circle(sup, (200, 140, 30), (x, y), 7, 2)
    E.texto(sup, n, (x + 24, y), tam, E.ORO, "midleft", titulo=True)


def globo(sup, txt, pos):
    """Tooltip de un comodín."""
    r = pygame.Rect(0, 0, 250, 40 + 22 * len(E.partir(txt[1], 22, 226)))
    r.midtop = pos
    r.clamp_ip(pygame.Rect(4, 4, E.ANCHO - 8, E.ALTO - 8))
    E.panel(sup, r, E.PANEL_OSCURO, E.ORO)
    E.texto(sup, txt[0], (r.centerx, r.y + 18), 28, E.ORO, "center", titulo=True)
    E.parrafo(sup, txt[1], pygame.Rect(r.x + 12, r.y + 32, 226, 80), 22, centrado=True)


class Menu(Escena):
    def __init__(self, app):
        super().__init__(app)
        x = E.ANCHO // 2 - 160
        self.botones = [
            Boton((x, 390, 320, 62), "JUGAR", lambda: app.ir(Mesas(app)), E.ROJO, 52),
            Boton((x, 468, 320, 56), "APUNTES", lambda: app.ir(Apuntes(app)), E.AZUL, 44),
            Boton((x, 540, 320, 56), "CÓMO JUGAR", lambda: app.ir(Ayuda(app)), E.VERDE, 44),
            Boton((x, 612, 320, 50), "SALIR", app.salir, E.MORADO, 36),
        ]
        muestras = ["print", "if", "while", "for", "def", "len", "42", '"uwu"', "==", "math"]
        self.cartas = []
        for i, v in enumerate(muestras):
            lado = -1 if i < 5 else 1
            casa = (640 + lado * (390 + (i % 5) % 2 * 130 + (i % 5) * 12), 120 + (i % 5) * 125)
            self.cartas.append(Carta(v, False, casa, i))

    def actualizar(self, dt):
        for c in self.cartas:
            c.encima = c.rect.collidepoint(self.app.raton)
            c.actualizar(dt)

    def clic(self, pos, boton):
        for c in self.cartas:
            if c.rect.collidepoint(pos):
                c.golpe = 1
                self.app.sonido.tocar("carta")
        super().clic(pos, boton)

    def tecla(self, ev):
        if ev.key == pygame.K_ESCAPE:
            self.app.salir()

    def dibujar(self, sup, dt):
        t = self.app.t
        for c in self.cartas:
            c.dibujar(sup, t, self.app.raton)
        x = 640 - 5 * 49
        for i, letra in enumerate("PYKER"):
            y = 150 + math.sin(t * 2 + i * 0.7) * 9
            for d in range(10, 0, -2):
                E.texto(sup, letra, (x + i * 122, y + d), 190, E.TINTA, "center", titulo=True, sombra=False)
            E.texto(sup, letra, (x + i * 122, y), 190, (E.ORO, E.BLANCO)[i % 2], "center",
                    titulo=True, sombra=False)
        E.texto(sup, "aprende Python jugando cartas", (640, 260), 38, E.ROSA, "center")
        sup.blit(arte.sprite("pipa", 5), arte.sprite("pipa", 5).get_rect(center=(640, 325 + math.sin(t * 3) * 4)))
        self.dibujar_botones(sup, dt)
        E.texto(sup, "M: sonido   F11: pantalla completa", (640, 692), 22, E.GRIS, "center")


class Ayuda(Escena):
    PASOS = [
        ("1. Lee el código", "Cada jugada es un reto de Python: adivinar la salida, rellenar huecos u ordenar líneas."),
        ("2. Elige cartas en orden", "Pincha las cartas (o teclas 1-8). El número rojo indica el orden. Clic derecho: quitar todas."),
        ("3. JUGAR", "Si aciertas ganas FICHAS x MULTI. La racha de aciertos sube el multi."),
        ("4. Supera la ciega", "Llega a la puntuación objetivo antes de quedarte sin manos."),
        ("5. Compra comodines", "Con las monedas compras comodines que multiplican tus puntos. Máximo 5."),
    ]

    def __init__(self, app):
        super().__init__(app)
        self.botones = [Boton((540, 640, 200, 52), "VOLVER", lambda: app.ir(Menu(app)), E.ROJO)]

    def dibujar(self, sup, dt):
        E.texto(sup, "CÓMO JUGAR", (640, 56), 70, E.ORO, "center", titulo=True)
        for i, (titulo, txt) in enumerate(self.PASOS):
            r = pygame.Rect(240, 108 + i * 104, 800, 90)
            E.panel(sup, r)
            E.texto(sup, titulo, (r.x + 20, r.y + 8), 36, E.ROSA, titulo=True)
            E.parrafo(sup, txt, pygame.Rect(r.x + 20, r.y + 44, 760, 50), 24)
        self.dibujar_botones(sup, dt)


class Apuntes(Escena):
    def __init__(self, app, mesa=0, volver=None):
        super().__init__(app)
        self.mesa = mesa
        self.volver = volver or (lambda: app.ir(Menu(app)))
        for i, m in enumerate(MESAS):
            self.botones.append(Boton((24 + i * 177, 24, 170, 48), m["nombre"],
                                      lambda i=i: setattr(self, "mesa", i), E.MORADO, 28))
        self.botones.append(Boton((540, 652, 200, 48), "VOLVER", lambda: self.volver(), E.ROJO))

    def tecla(self, ev):
        if ev.key == pygame.K_ESCAPE:
            self.volver()

    def dibujar(self, sup, dt):
        E.panel(sup, (40, 90, 1200, 545))
        col, y = 0, 108
        for titulo, ejemplo in APUNTES[self.mesa]:
            lineas = ejemplo.split("\n")
            alto = 26 * len(E.partir(titulo, 28, 550)) + 24 * len(lineas) + 34
            if y + alto > 630:
                col, y = 1, 108
            x = 64 + col * 596
            y = E.parrafo(sup, titulo, pygame.Rect(x, y, 550, 60), 28, E.ORO) + 8
            E.panel(sup, (x, y, 556, 24 * len(lineas) + 14), E.PANEL_OSCURO, sombra=0)
            for i, linea in enumerate(lineas):
                E.codigo(sup, linea, (x + 14, y + 7 + i * 24), 25)
            y += 24 * len(lineas) + 32
        self.dibujar_botones(sup, dt)
        b = self.botones[self.mesa].rect
        pygame.draw.polygon(sup, E.ORO, [(b.centerx - 9, 82), (b.centerx + 9, 82), (b.centerx, 92)])


class Mesas(Escena):
    """Elegir el tema por el que empezar."""

    def __init__(self, app):
        super().__init__(app)
        for i, m in enumerate(MESAS):
            x = 82 + (i % 4) * 286 + (143 if i >= 4 else 0)
            y = 130 + (i // 4) * 240
            self.botones.append(Boton((x, y + 168, 258, 46), m["nombre"],
                                      lambda i=i: self.elegir(i), E.ROJO, 34,
                                      activo=lambda i=i: i <= app.datos["mesa_max"]))
        self.botones.append(Boton((540, 646, 200, 50), "VOLVER", lambda: app.ir(Menu(app)), E.MORADO))

    def elegir(self, mesa):
        self.app.partida = Partida(mesa)
        self.app.ir(Ciegas(self.app))

    def clic(self, pos, boton):
        for i, b in enumerate(self.botones[:-1]):
            if b.activo() and b.rect.move(0, -86).inflate(0, 126).collidepoint(pos):
                self.app.sonido.tocar("boton")
                return self.elegir(i)
        super().clic(pos, boton)

    def dibujar(self, sup, dt):
        E.texto(sup, "ELIGE TU MESA", (640, 62), 76, E.ORO, "center", titulo=True)
        for i, b in enumerate(self.botones[:-1]):
            abierta = b.activo()
            r = b.rect.move(0, -168).inflate(0, 0)
            r.h = 224
            E.panel(sup, r, E.PANEL if abierta else E.PANEL_OSCURO)
            img = arte.sprite(f"jefe{i}", 6)
            if not abierta:
                img = pygame.mask.from_surface(img).to_surface(setcolor=E.TINTA, unsetcolor=(0, 0, 0, 0))
            sube = math.sin(self.app.t * 2 + i) * 4 if abierta else 0
            sup.blit(img, img.get_rect(center=(r.centerx, r.y + 90 + sube)))
            E.texto(sup, f"Mesa {i + 1}", (r.x + 14, r.y + 8), 30, E.GRIS, titulo=True)
            if not abierta:
                E.texto(sup, "?", (r.centerx, r.y + 90), 80, E.GRIS, "center", titulo=True)
        self.dibujar_botones(sup, dt)


class Ciegas(Escena):
    def __init__(self, app):
        super().__init__(app)
        p = app.partida
        self.ambiente = p.mesa
        x = 250 + p.ciega * 270
        self.botones = [
            Boton((x + 30, 560, 180, 56), "¡A JUGAR!", self.jugar, E.ROJO),
            Boton((430, 646, 200, 48), "APUNTES",
                  lambda: app.ir(Apuntes(app, p.mesa, lambda: app.ir(Ciegas(app)))), E.AZUL, 34),
            Boton((650, 646, 200, 48), "MENÚ", lambda: app.ir(Menu(app)), E.MORADO, 34),
        ]

    def jugar(self):
        self.app.partida.empezar_ciega()
        self.app.ir(Juego(self.app))

    def tecla(self, ev):
        if ev.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.jugar()
        else:
            super().tecla(ev)

    def dibujar(self, sup, dt):
        p, t = self.app.partida, self.app.t
        E.texto(sup, f"Mesa {p.mesa + 1}: {MESAS[p.mesa]['nombre']}", (640, 70), 76, E.ORO, "center", titulo=True)
        monedas(sup, 610, 130, p.monedas)
        for i in range(3):
            actual = i == p.ciega
            r = pygame.Rect(250 + i * 270, 180 if actual else 210, 240, 420)
            color = (E.AZUL, E.NARANJA, E.ROJO)[i]
            E.panel(sup, r, E.PANEL if actual else E.PANEL_OSCURO, color if actual else E.BORDE)
            E.panel(sup, (r.x + 16, r.y + 16, 208, 46), color, E.BLANCO, sombra=4)
            E.texto(sup, NOMBRES_CIEGA[i], (r.centerx, r.y + 39), 34, ancla="center", titulo=True)
            if i < 2:
                c = (r.centerx, r.y + 140 + (math.sin(t * 2) * 5 if actual else 0))
                pygame.draw.circle(sup, E.TINTA, c, 58)
                pygame.draw.circle(sup, color, c, 52)
                pygame.draw.circle(sup, E.BLANCO, c, 40, 4)
                E.texto(sup, ("S", "L")[i], c, 72, ancla="center", titulo=True)
            else:
                img = arte.sprite(f"jefe{p.mesa}", 7)
                sup.blit(img, img.get_rect(center=(r.centerx, r.y + 140 + math.sin(t * 2) * 5)))
                E.texto(sup, JEFES[p.mesa].nombre, (r.centerx, r.y + 216), 28, E.ROSA, "center", titulo=True)
                E.parrafo(sup, JEFES[p.mesa].regla, pygame.Rect(r.x + 12, r.y + 232, 216, 50), 22, centrado=True)
            E.texto(sup, "Consigue", (r.centerx, r.y + 292), 24, E.GRIS, "center")
            E.texto(sup, p.objetivo(i), (r.centerx, r.y + 326), 60, E.ROJO, "center", titulo=True)
            estado = "SUPERADA" if i < p.ciega else f"Premio: {PREMIOS[i]} monedas"
            E.texto(sup, estado, (r.centerx, r.y + 362), 24, E.VERDE if i < p.ciega else E.ORO, "center")
        self.dibujar_botones(sup, dt)


class Juego(Escena):
    def __init__(self, app):
        super().__init__(app)
        self.p = app.partida
        self.ambiente = self.p.mesa
        self.linea_tiempo = []
        self.puntos_vistos = float(self.p.puntos)
        self.golpe_comodin = {}
        self.aviso_salida = -10
        self.animo, self.frase = "normal", "¡Tú puedes! Lee con calma."
        self.botones_juego = [
            Boton((420, 660, 190, 48), "JUGAR", self.jugar, E.AZUL, activo=lambda: bool(self.elegidas)),
            Boton((626, 660, 150, 48), "BORRAR", self.borrar, E.MORADO, 32, lambda: bool(self.elegidas)),
            Boton((792, 660, 190, 48), "DESCARTAR", self.descartar, E.ROJO, activo=lambda: self.p.descartes > 0),
            Boton((998, 660, 150, 48), "PISTA $1", self.pista, E.NARANJA, 32, self.puede_pista),
        ]
        self.preparar()

    # --- estado ----------------------------------------------------------
    def preparar(self):
        """Reparte las cartas de la pregunta actual."""
        q = self.p.pregunta
        larga = q["tipo"] == "ordena" or any(len(v) > 8 for v in self.p.mano)
        n = len(self.p.mano)
        self.cartas = []
        for i, v in enumerate(self.p.mano):
            if larga:
                casa = (552 + (i % 2) * 476, 501 + (i // 2) * 42)
            else:
                paso = min(124, 820 // max(1, n - 1))
                x = 794 + (i - (n - 1) / 2) * paso
                casa = (x, 565 + abs(i - (n - 1) / 2) ** 2 * 1.5)
            self.cartas.append(Carta(v, larga, casa, i))
        self.elegidas = []
        self.estado = "elegir"
        self.resultado = None
        self.pista_en = None
        self.reloj = self.p.jefe.tiempo if self.p.jefe else 0
        self.fichas, self.multi = 0, 0
        self.botones = self.botones_juego
        for _ in self.cartas[:4]:
            self.app.sonido.tocar("carta")

    def puede_pista(self):
        jefe = self.p.jefe
        return self.p.monedas >= 1 and not (jefe and jefe.sin_pista) and self.pista_en is None

    def pulsar(self, carta):
        if self.estado != "elegir":
            return
        if carta in self.elegidas:
            self.elegidas.remove(carta)
            self.app.sonido.tocar("quitar")
        elif len(self.elegidas) < len(self.p.pregunta["solucion"]):
            self.elegidas.append(carta)
            carta.golpe = 1
            self.app.sonido.tocar("carta")
        elif len(self.p.pregunta["solucion"]) == 1:
            self.elegidas = [carta]
            carta.golpe = 1
            self.app.sonido.tocar("carta")
        self.pista_en = None

    def borrar(self):
        self.elegidas = []

    def descartar(self):
        if self.estado == "elegir" and self.p.descartar():
            self.decir("normal", "¡Fuera! Vienen cartas nuevas.")
            self.preparar()

    def pista(self):
        """Señala la primera carta que falta (o la que sobra)."""
        sol = self.p.pregunta["solucion"]
        n = 0
        while n < len(self.elegidas) and self.elegidas[n].valor == sol[n]:
            n += 1
        del self.elegidas[n:]
        usadas = set(map(id, self.elegidas))
        self.p.monedas -= 1
        self.pista_en = next((c for c in self.cartas if id(c) not in usadas and c.valor == sol[n]), None)
        self.decir("normal", "Psst... mira la carta que brilla.")

    def decir(self, animo, frase):
        self.animo, self.frase = animo, frase

    def despues(self, segundos, accion):
        base = self.linea_tiempo[-1][0] if self.linea_tiempo else 0
        self.linea_tiempo.append([base + segundos, accion])

    def jugar(self):
        if self.estado != "elegir" or not self.elegidas:
            return
        self.estado = "animando"
        self.pista_en = None
        res = self.p.jugar([c.valor for c in self.elegidas])
        self.resultado = res
        for i, c in enumerate(self.elegidas):
            c.destino = c.casa + ((10, 0) if c.larga else (0, -74))
        if res.acierto:
            self.animar_acierto(res)
        else:
            self.animar_fallo(res)

    def animar_acierto(self, res):
        fx, son = self.app.efectos, self.app.sonido
        _, _, fichas, multi = res.pasos[0]
        por_carta = fichas / len(self.elegidas)

        def carta(i, c):
            c.golpe = 1
            self.fichas = round(por_carta * (i + 1))
            fx.flotante(f"+{round(por_carta)}", c.pos.x, c.pos.y - (30 if c.larga else 90), E.AZUL)
            fx.estallido(c.pos.x, c.pos.y, E.AZUL, 10, 150)
            son.tocar("ficha")

        for i, c in enumerate(self.elegidas):
            self.despues(0.22, lambda i=i, c=c: carta(i, c))

        def base():
            self.multi = multi
            fx.estallido(228, 318, E.ROJO, 14, 160)
            son.tocar("multi")

        self.despues(0.3, base)

        def paso(clave, txt, f, m):
            self.golpe_comodin[clave] = 1.0
            self.fichas, self.multi = f, m
            i = self.p.comodines.index(clave)
            fx.flotante(txt, self.x_comodin(i), 165, E.ORO if "moneda" in txt else E.ROJO)
            fx.estallido(self.x_comodin(i), 80, E.ORO, 16, 180)
            son.tocar("moneda" if "moneda" in txt else "multi")

        for datos in res.pasos[1:]:
            self.despues(0.45, lambda d=datos: paso(*d))

        def total():
            fx.flotante(f"+{res.puntos}", 160, 228, E.ORO, 72)
            fx.estallido(160, 228, E.ORO, 40)
            fx.temblor = min(14, 4 + res.puntos / 80)
            son.tocar("bien")
            self.decir("feliz", "¡Siii! ¡Eso es!")
            self.estado = "revisar"
            self.poner_seguir()

        self.despues(0.5, total)

    def animar_fallo(self, res):
        fx = self.app.efectos

        def mal():
            fx.temblor = 16
            fx.flash(E.ROJO, 0.45)
            fx.flotante("¡ESCUDO!" if res.protegido else "¡Casi!", 794, 300, E.ROJO, 100)
            self.app.sonido.tocar("mal")
            self.decir("triste", "No pasa nada, fallar también es aprender.")
            self.estado = "revisar"
            self.poner_seguir()

        self.despues(0.25, mal)

    def poner_seguir(self):
        if self.p.ciega_superada:
            etiqueta, color = "COBRAR", E.ORO
        elif self.p.derrota:
            etiqueta, color = "VER FINAL", E.ROJO
        else:
            etiqueta, color = "SIGUIENTE", E.VERDE
        self.botones = [Boton((684, 660, 220, 48), etiqueta, self.seguir, color)]

    def seguir(self):
        if self.p.ciega_superada:
            self.app.sonido.tocar("ganar")
            self.app.ir(Tienda(self.app, self.p.cobrar()))
        elif self.p.derrota:
            self.app.ir(Final(self.app, False))
        else:
            self.p.nueva_pregunta()
            self.decir("normal", "Siguiente reto. ¡Vamos!")
            self.preparar()

    # --- entrada ---------------------------------------------------------
    def clic(self, pos, boton):
        if boton == 3:
            if self.estado == "elegir":
                self.borrar()
            return
        if boton == 1 and self.estado == "elegir":
            for c in reversed(self.cartas):
                if c.rect.collidepoint(pos):
                    return self.pulsar(c)
        super().clic(pos, boton)

    def tecla(self, ev):
        k = ev.key
        if k == pygame.K_ESCAPE:  # dos veces, para no perder la partida sin querer
            if self.app.t - self.aviso_salida < 2.5:
                self.app.ir(Menu(self.app))
            else:
                self.aviso_salida = self.app.t
                self.decir("triste", "¿Salir? Pulsa Esc otra vez.")
        elif k in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            if self.estado == "revisar":
                self.seguir()
            else:
                self.jugar()
        elif self.estado != "elegir":
            return
        elif k == pygame.K_BACKSPACE and self.elegidas:
            self.elegidas.pop()
        elif k == pygame.K_d:
            self.descartar()
        elif k == pygame.K_h and self.puede_pista():
            self.pista()
        elif pygame.K_1 <= k <= pygame.K_9 and k - pygame.K_1 < len(self.cartas):
            self.pulsar(self.cartas[k - pygame.K_1])

    def actualizar(self, dt):
        for item in self.linea_tiempo:
            item[0] -= dt
        while self.linea_tiempo and self.linea_tiempo[0][0] <= 0:
            self.linea_tiempo.pop(0)[1]()
        raton = self.app.raton
        encima = next((c for c in reversed(self.cartas) if c.rect.collidepoint(raton)), None)
        for c in self.cartas:
            c.encima = c is encima and self.estado == "elegir"
            if self.estado == "elegir":
                if c.larga:  # las tiras se deslizan de lado para no taparse
                    c.destino = c.casa + (10 if c in self.elegidas else 0, 0)
                else:
                    c.destino = c.casa - (0, 34 if c in self.elegidas else 10 * c.encima)
            c.actualizar(dt)
        pendiente = self.estado == "animando" and self.resultado and self.resultado.acierto
        meta = self.p.puntos - (self.resultado.puntos if pendiente else 0)
        self.puntos_vistos += (meta - self.puntos_vistos) * min(1, dt * 7)
        for k in self.golpe_comodin:
            self.golpe_comodin[k] = max(0, self.golpe_comodin[k] - dt * 2.5)
        if self.estado == "elegir" and self.reloj > 0:
            self.reloj -= dt
            if self.reloj <= 0:
                self.reloj = 0
                self.estado = "animando"
                self.resultado = self.p.jugar([])
                self.animar_fallo(self.resultado)

    # --- dibujo ----------------------------------------------------------
    def x_comodin(self, i):
        return 390 + i * 116

    def dibujar(self, sup, dt):
        self.dibujar_lateral(sup)
        self.dibujar_codigo(sup)
        self.dibujar_comodines(sup)
        if self.estado == "revisar":
            self.dibujar_repaso(sup)
        else:
            tapadas = self.p.jefe and self.p.jefe.tapadas
            for c in sorted(self.cartas, key=lambda c: c.encima):
                orden = self.elegidas.index(c) + 1 if c in self.elegidas else None
                c.dibujar(sup, self.app.t, self.app.raton,
                          tapada=bool(tapadas and not c.encima and orden is None),
                          orden=orden, pista=c is self.pista_en)
        self.dibujar_botones(sup, dt)

    def dibujar_lateral(self, sup):
        p, t = self.p, self.app.t
        color = (E.AZUL, E.NARANJA, E.ROJO)[p.ciega]
        E.panel(sup, (12, 12, 296, 168), E.PANEL, color)
        E.panel(sup, (22, 20, 276, 40), color, E.BLANCO, sombra=3)
        nombre = p.jefe.nombre if p.jefe else NOMBRES_CIEGA[p.ciega]
        E.texto(sup, nombre, (160, 40), 32, ancla="center", titulo=True)
        if p.jefe:
            img = arte.sprite(f"jefe{p.mesa}", 5)
            sup.blit(img, img.get_rect(center=(70, 118 + math.sin(t * 2.5) * 4)))
        else:
            c = (70, 118)
            pygame.draw.circle(sup, E.TINTA, c, 40)
            pygame.draw.circle(sup, color, c, 35)
            E.texto(sup, ("S", "L")[p.ciega], c, 52, ancla="center", titulo=True)
        E.texto(sup, "Consigue", (208, 82), 24, E.GRIS, "center")
        E.texto(sup, p.objetivo(), (208, 116), 58, E.ROJO, "center", titulo=True)
        if p.jefe:
            E.parrafo(sup, p.jefe.regla, pygame.Rect(128, 134, 164, 44), 19, E.ROSA, centrado=True)
        else:
            E.texto(sup, f"Premio {PREMIOS[p.ciega]} monedas", (208, 152), 20, E.ORO, "center")

        E.panel(sup, (12, 190, 296, 76))
        E.texto(sup, "Puntos", (26, 216), 26, E.GRIS)
        E.texto(sup, round(self.puntos_vistos), (292, 222), 56, ancla="midright", titulo=True)
        prog = min(1, self.puntos_vistos / p.objetivo())
        pygame.draw.rect(sup, E.TINTA, (26, 248, 268, 10), border_radius=5)
        pygame.draw.rect(sup, E.VERDE if prog >= 1 else E.ORO, (26, 248, 268 * prog, 10), border_radius=5)

        E.panel(sup, (12, 276, 296, 84))
        if self.multi >= 8:  # llamas
            for i in range(14):
                h = 18 + 14 * math.sin(t * 13 + i * 1.7)
                x = 178 + i * 8
                pygame.draw.polygon(sup, E.NARANJA if i % 2 else E.ORO, [(x - 8, 292), (x, 288 - h), (x + 8, 292)])
        for x, col, val in ((22, E.AZUL, self.fichas), (176, E.ROJO, f"{self.multi:g}")):
            E.panel(sup, (x, 288, 122, 60), col, E.mezcla(col, E.BLANCO, 0.4), sombra=3)
            E.texto(sup, val, (x + 61, 318), 54, ancla="center", titulo=True)
        E.texto(sup, "x", (160, 316), 48, E.ROJO, "center", titulo=True)

        for x, rot, val, col in ((12, "Manos", p.manos, E.AZUL), (114, "Descartes", p.descartes, E.ROJO),
                                 (216, "Racha", p.racha, E.VERDE)):
            E.panel(sup, (x, 372, 92, 74))
            E.texto(sup, rot, (x + 46, 386), 22, E.GRIS, "center")
            E.texto(sup, val, (x + 46, 420), 52, col, "center", titulo=True)
        E.panel(sup, (12, 458, 194, 52))
        monedas(sup, 42, 484, p.monedas)
        E.panel(sup, (216, 458, 92, 52))
        E.texto(sup, f"{p.mesa + 1}-{p.ciega + 1}", (262, 484), 40, ancla="center", titulo=True)
        self.dibujar_pipa(sup)

    def dibujar_pipa(self, sup):
        t = self.app.t
        E.panel(sup, (12, 522, 296, 78), E.PAPEL, E.TINTA, 16)
        pygame.draw.polygon(sup, E.PAPEL, [(70, 598), (96, 598), (82, 618)])
        lineas = E.partir(self.frase, 24, 270)
        for i, linea in enumerate(lineas):
            E.texto(sup, linea, (160, 561 + (i - (len(lineas) - 1) / 2) * 22), 24, E.TINTA, "center", sombra=False)
        vel, alto = {"feliz": (9, 12), "triste": (1.2, 2), "normal": (2.5, 4)}[self.animo]
        img = arte.sprite("pipa", 6)
        sup.blit(img, img.get_rect(midbottom=(82, 718 - abs(math.sin(t * vel)) * alto)))
        if self.reloj:
            col = E.ROJO if self.reloj < 10 else E.BLANCO
            E.panel(sup, (168, 640, 140, 66), E.PANEL, col)
            E.texto(sup, math.ceil(self.reloj), (238, 672), 58, col, "center", titulo=True)

    def lineas_codigo(self):
        """Líneas a mostrar, con los huecos ya rellenos por lo elegido."""
        q = self.p.pregunta
        puestas = [c.valor for c in self.elegidas]
        if q["tipo"] == "ordena":
            total = len(q["solucion"])
            return [(puestas[i], True) if i < len(puestas) else ("___", False) for i in range(total)]
        partes = q["codigo"].split("___")
        txt = partes[0]
        for i, parte in enumerate(partes[1:]):
            txt += (f"\x01{puestas[i]}\x02" if i < len(puestas) else "___") + parte
        return [(linea, False) for linea in txt.split("\n")]

    def dibujar_codigo(self, sup):
        q = self.p.pregunta
        r = pygame.Rect(320, 160, 948, 310)
        E.panel(sup, r, E.PANEL_OSCURO)
        pygame.draw.rect(sup, E.PANEL, (r.x + 3, r.y + 3, r.w - 6, 38), border_top_left_radius=10,
                         border_top_right_radius=10)
        for i, col in enumerate((E.ROJO, E.ORO, E.VERDE)):
            pygame.draw.circle(sup, col, (r.x + 24 + i * 22, r.y + 22), 7)
        E.texto(sup, q["enunciado"], (r.x + 96, r.y + 22), 28, E.ORO, "midleft")
        lineas = self.lineas_codigo()
        paso = min(26, 224 // max(1, len(lineas)))
        for i, (linea, _) in enumerate(lineas):
            y = r.y + 50 + i * paso
            E.texto(sup, i + 1, (r.x + 34, y), 24, E.BORDE, "topright")
            self.linea_con_huecos(sup, linea, r.x + 52, y)
        pie = []
        if q["entradas"]:
            pie.append("El usuario escribe: " + ", ".join(q["entradas"]))
        if q["tipo"] != "imprime":
            pie.append("Debe salir: " + q["salida"])
        ancho = 0
        for txt, col in zip(pie, (E.GRIS, E.VERDE) if q["entradas"] else (E.VERDE,)):
            ancho += E.texto(sup, txt, (r.x + 20 + ancho, r.bottom - 30), 24, col).w + 40

    def linea_con_huecos(self, sup, linea, x, y):
        f = E.fuente(26)
        resto = linea
        while resto:
            cortes = [i for i in (resto.find("___"), resto.find("\x01")) if i >= 0]
            if not cortes:
                E.codigo(sup, resto, (x, y))
                return
            i = min(cortes)
            x = E.codigo(sup, resto[:i], (x, y))
            if resto[i] == "\x01":
                fin = resto.index("\x02")
                dentro, resto = resto[i + 1:fin], resto[fin + 1:]
                ancho = f.size(dentro)[0]
                pygame.draw.rect(sup, E.PAPEL, (x - 2, y, ancho + 6, 25), border_radius=5)
                E.codigo(sup, dentro, (x + 1, y), claro=True)
                x += ancho + 6
            else:
                resto = resto[i + 3:]
                pulso = E.mezcla(E.BORDE, E.ORO, (math.sin(self.app.t * 5) + 1) / 2)
                pygame.draw.rect(sup, pulso, (x + 1, y + 2, 46, 21), 2, border_radius=5)
                x += 50

    def dibujar_comodines(self, sup):
        encima = None
        for i in range(MAX_COMODINES):
            r = pygame.Rect(0, 0, arte.ANCHO_C, arte.ALTO_C)
            r.center = (self.x_comodin(i), 80)
            if i >= len(self.p.comodines):
                pygame.draw.rect(sup, E.PANEL_OSCURO, r, border_radius=10)
                pygame.draw.rect(sup, E.BORDE, r, 2, border_radius=10)
                continue
            clave = self.p.comodines[i]
            golpe = self.golpe_comodin.get(clave, 0)
            raton_encima = r.collidepoint(self.app.raton)
            img = pygame.transform.rotozoom(
                arte.carta_comodin(clave, COMODINES[clave].nombre),
                math.sin(self.app.t * 1.5 + i) * 2 + math.sin(golpe * 20) * golpe * 10,
                1 + golpe * 0.25 + 0.08 * raton_encima)
            sup.blit(img, img.get_rect(center=r.center))
            if raton_encima:
                encima = (clave, r)
        x = 960
        E.texto(sup, f"Comodines {len(self.p.comodines)}/{MAX_COMODINES}", (x, 40), 30, E.BLANCO, titulo=True)
        E.parrafo(sup, "Teclas: 1-8 elegir, Enter jugar, D descartar, H pista, Esc menú",
                  pygame.Rect(x, 76, 300, 70), 20, E.GRIS)
        if encima:
            c = COMODINES[encima[0]]
            globo(sup, (c.nombre, c.texto), (encima[1].centerx, encima[1].bottom + 8))

    def dibujar_repaso(self, sup):
        res, q = self.resultado, self.p.pregunta
        r = pygame.Rect(320, 482, 948, 166)
        col = E.VERDE if res.acierto else E.ROJO
        E.panel(sup, r, E.PANEL, col)
        if res.acierto:
            titulo = f"¡Correcto!  {res.fichas} x {res.multi:g} = {res.puntos}"
        else:
            titulo = "Tu escudo te salvó la mano" if res.protegido else "La respuesta correcta era:"
        E.texto(sup, titulo, (r.x + 20, r.y + 8), 38, col, titulo=True)
        y = r.y + 50
        if not res.acierto:
            sol = q["solucion"]
            if q["tipo"] == "ordena":
                mitad = (len(sol) + 1) // 2
                paso = min(22, 84 // mitad)
                for i, linea in enumerate(sol):
                    E.codigo(sup, linea, (r.x + 24 + (i >= mitad) * 460, y - 6 + (i % mitad) * paso),
                             min(22, paso + 3), puntos=True)
                y += mitad * paso
            else:
                E.codigo(sup, "   ".join(sol), (r.x + 24, y), 30)
                y += 36
        E.parrafo(sup, q["explica"], pygame.Rect(r.x + 20, y, r.w - 40, 50), 24)


class Tienda(Escena):
    ambiente = "tienda"

    def __init__(self, app, cobro):
        super().__init__(app)
        self.p, self.cobro = app.partida, cobro
        self.oferta = self.p.oferta_tienda()
        self.precio_cambio = 3
        self.botones = [
            Boton((900, 520, 260, 62), "SIGUIENTE", self.siguiente, E.ROJO, 46),
            Boton((900, 440, 260, 56), lambda: f"CAMBIAR ${self.precio_cambio}", self.cambiar, E.VERDE,
                  activo=lambda: self.p.monedas >= self.precio_cambio),
        ]

    def cambiar(self):
        self.p.monedas -= self.precio_cambio
        self.precio_cambio += 1
        self.oferta = self.p.oferta_tienda()

    def siguiente(self):
        mesa = self.p.mesa
        if not self.p.avanzar():
            return self.app.ir(Final(self.app, True))
        if self.p.mesa != mesa:
            self.app.datos["mesa_max"] = max(self.app.datos["mesa_max"], self.p.mesa)
            self.app.guardar()
        self.app.ir(Ciegas(self.app))

    def r_oferta(self, i):
        return pygame.Rect(360 + i * 170, 190, 150, 204)

    def r_mio(self, i):
        return pygame.Rect(360 + i * 130, 500, arte.ANCHO_C, arte.ALTO_C)

    def clic(self, pos, boton):
        if boton != 1:
            return
        for i, clave in enumerate(self.oferta):
            if clave and self.r_oferta(i).inflate(0, 70).collidepoint(pos):
                if self.p.comprar(clave):
                    self.oferta[i] = None
                    self.app.sonido.tocar("moneda")
                    self.app.efectos.estallido(*self.r_oferta(i).center, E.ORO, 40)
                else:
                    self.app.sonido.tocar("mal")
                    lleno = len(self.p.comodines) >= MAX_COMODINES
                    self.app.efectos.flotante("Vende uno antes" if lleno else "No te llega", *pos, E.ROJO)
                return
        for i, clave in enumerate(list(self.p.comodines)):
            if self.r_mio(i).collidepoint(pos):
                self.p.vender(clave)
                self.app.sonido.tocar("moneda")
                return
        super().clic(pos, boton)

    def tecla(self, ev):
        if ev.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.siguiente()
        else:
            super().tecla(ev)

    def dibujar(self, sup, dt):
        t, raton, info = self.app.t, self.app.raton, None
        E.panel(sup, (24, 100, 290, 300))
        E.texto(sup, "¡Ciega superada!", (169, 134), 38, E.VERDE, "center", titulo=True)
        for i, (nombre, v) in enumerate(self.cobro):
            E.texto(sup, nombre, (40, 180 + i * 50), 22, E.GRIS)
            E.texto(sup, f"+{v}", (298, 180 + i * 50), 34, E.ORO, "topright", titulo=True)
        E.texto(sup, "Total", (40, 340), 30)
        E.texto(sup, f"+{sum(v for _, v in self.cobro)}", (298, 332), 52, E.ORO, "topright", titulo=True)

        E.texto(sup, "TIENDA", (640, 60), 90, E.ORO, "center", titulo=True)
        monedas(sup, 960, 60, self.p.monedas, 56)
        E.panel(sup, (340, 120, 540, 320))
        E.texto(sup, "Pincha para comprar", (610, 150), 26, E.GRIS, "center")
        for i, clave in enumerate(self.oferta):
            r = self.r_oferta(i)
            if not clave:
                E.texto(sup, "vendido", r.center, 30, E.BORDE, "center")
                continue
            c = COMODINES[clave]
            encima = r.collidepoint(raton)
            img = pygame.transform.rotozoom(arte.carta_comodin(clave, c.nombre),
                                            math.sin(t * 1.5 + i * 2) * 3, 1.5 + 0.12 * encima)
            sup.blit(img, img.get_rect(center=r.center))
            E.panel(sup, (r.centerx - 34, r.bottom + 6, 68, 32), E.ORO if self.p.monedas >= c.precio else E.GRIS,
                    E.TINTA, sombra=3)
            E.texto(sup, f"${c.precio}", (r.centerx, r.bottom + 22), 32, ancla="center", titulo=True)
            if encima:
                info = (c, (r.centerx, r.bottom + 44))
        E.texto(sup, "Tus comodines (pincha para vender)", (360, 466), 26, E.BLANCO)
        for i, clave in enumerate(self.p.comodines):
            r, c = self.r_mio(i), COMODINES[clave]
            sup.blit(arte.carta_comodin(clave, c.nombre), r)
            if r.collidepoint(raton):
                info = (c, (r.centerx, r.bottom + 8))
                E.texto(sup, f"vender +{max(1, c.precio // 2)}", (r.centerx, r.top - 12), 24, E.ORO, "center")
        if not self.p.comodines:
            E.texto(sup, "Todavía no tienes ninguno.", (360, 540), 28, E.GRIS)
        img = arte.sprite("pipa", 8)
        sup.blit(img, img.get_rect(midbottom=(170, 690 - abs(math.sin(t * 2.5)) * 6)))
        self.dibujar_botones(sup, dt)
        if info:
            globo(sup, (info[0].nombre, info[0].texto), info[1])


class Final(Escena):
    def __init__(self, app, victoria):
        super().__init__(app)
        self.victoria = victoria
        p = app.partida
        self.ambiente = p.mesa
        app.datos["mejor_mano"] = max(app.datos["mejor_mano"], p.mejor_mano)
        app.guardar()
        if victoria:
            app.efectos.confeti(300)
            app.sonido.tocar("ganar")
        self.botones = [
            Boton((420, 590, 210, 58), "REINTENTAR", self.otra, E.ROJO),
            Boton((650, 590, 210, 58), "MENÚ", lambda: app.ir(Menu(app)), E.AZUL),
        ]

    def otra(self):
        self.app.partida = Partida(0 if self.victoria else self.app.partida.mesa)
        self.app.ir(Ciegas(self.app))

    def dibujar(self, sup, dt):
        p, t = self.app.partida, self.app.t
        titulo = "¡HAS GANADO!" if self.victoria else "FIN DE LA PARTIDA"
        E.texto(sup, titulo, (640, 110), 110, E.ORO if self.victoria else E.ROJO, "center", titulo=True)
        img = arte.sprite("pipa" if self.victoria else f"jefe{p.mesa}", 10)
        sup.blit(img, img.get_rect(center=(640, 270 + math.sin(t * 3) * 8)))
        E.panel(sup, (420, 380, 440, 180))
        datos = [("Mesa alcanzada", f"{p.mesa + 1} - {MESAS[p.mesa]['nombre']}"), ("Aciertos", p.aciertos),
                 ("Fallos", p.fallos), ("Mejor mano", p.mejor_mano), ("Récord", self.app.datos["mejor_mano"])]
        for i, (a, b) in enumerate(datos):
            E.texto(sup, a, (444, 392 + i * 32), 28, E.GRIS)
            E.texto(sup, b, (836, 392 + i * 32), 28, E.ORO, "topright")
        self.dibujar_botones(sup, dt)
