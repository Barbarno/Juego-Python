"""Colores, fuentes y piezas de dibujo comunes."""
import keyword
import re
from functools import lru_cache
from pathlib import Path

import pygame

ANCHO, ALTO = 1280, 720
FUENTES = Path(__file__).resolve().parent.parent / "assets" / "fuentes"

TINTA = (24, 20, 37)
PANEL = (44, 42, 62)
PANEL_OSCURO = (30, 28, 44)
BORDE = (104, 98, 140)
BLANCO = (244, 240, 232)
GRIS = (150, 146, 170)
PAPEL = (246, 238, 220)
AZUL = (46, 148, 240)
ROJO = (240, 82, 84)
ORO = (255, 196, 66)
VERDE = (78, 196, 132)
MORADO = (164, 110, 232)
ROSA = (255, 130, 180)
NARANJA = (255, 146, 60)


@lru_cache(maxsize=None)
def fuente(tam, titulo=False):
    nombre = "Jersey10.ttf" if titulo else "VT323.ttf"
    return pygame.font.Font(str(FUENTES / nombre), tam)


@lru_cache(maxsize=2000)
def _render(txt, tam, color, titulo):
    return fuente(tam, titulo).render(txt, False, color)


def texto(sup, txt, pos, tam=26, color=BLANCO, ancla="topleft", titulo=False, sombra=True):
    img = _render(str(txt), tam, tuple(color), titulo)
    r = img.get_rect(**{ancla: (round(pos[0]), round(pos[1]))})
    if sombra:
        sup.blit(_render(str(txt), tam, TINTA, titulo), r.move(2, 2))
    sup.blit(img, r)
    return r


def partir(txt, tam, ancho, titulo=False):
    f, lineas, actual = fuente(tam, titulo), [], ""
    for palabra in txt.split():
        prueba = f"{actual} {palabra}".strip()
        if actual and f.size(prueba)[0] > ancho:
            lineas.append(actual)
            actual = palabra
        else:
            actual = prueba
    return lineas + [actual]


def parrafo(sup, txt, rect, tam=24, color=BLANCO, centrado=False):
    y = rect.y
    for linea in partir(txt, tam, rect.w):
        if centrado:
            texto(sup, linea, (rect.centerx, y), tam, color, "midtop")
        else:
            texto(sup, linea, (rect.x, y), tam, color)
        y += tam - 2
    return y


def panel(sup, rect, color=PANEL, borde=BORDE, radio=12, grosor=3, sombra=6):
    rect = pygame.Rect(rect)
    if sombra:
        pygame.draw.rect(sup, TINTA, rect.move(0, sombra), border_radius=radio)
    pygame.draw.rect(sup, color, rect, border_radius=radio)
    if grosor:
        pygame.draw.rect(sup, borde, rect, grosor, border_radius=radio)


def mezcla(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


# --- resaltado de sintaxis ------------------------------------------------
_TOKENS = re.compile(r'(#.*)|("[^"]*"?|\'[^\']*\'?)|(___)|(\b\d+(?:\.\d+)?\b)|(\w+)|(\s+)|(.)')
_CLAVES = set(keyword.kwlist) | {"match", "case"}


def colores_codigo(linea, claro=False):
    """Trocea una línea en (texto, color). claro=True para fondo de papel."""
    base = TINTA if claro else BLANCO
    pal = {
        "clave": (190, 40, 110) if claro else (255, 122, 170),
        "texto": (20, 122, 70) if claro else (150, 230, 140),
        "numero": (190, 100, 0) if claro else (255, 186, 90),
        "funcion": (30, 96, 200) if claro else (112, 196, 255),
    }
    for m in _TOKENS.finditer(linea):
        t = m.group()
        if m.group(1):
            yield t, GRIS
        elif m.group(2):
            yield t, pal["texto"]
        elif m.group(4):
            yield t, pal["numero"]
        elif t in _CLAVES:
            yield t, pal["clave"]
        elif m.group(5) and linea[m.end():m.end() + 1] == "(":
            yield t, pal["funcion"]
        else:
            yield t, base


def codigo(sup, linea, pos, tam=26, claro=False, puntos=False):
    x, y = pos
    sangria = len(linea) - len(linea.lstrip(" "))
    ancho = fuente(tam).size(" ")[0]
    if puntos:
        for i in range(sangria):
            pygame.draw.rect(sup, GRIS, (x + i * ancho + ancho // 2 - 1, y + tam // 2, 2, 2))
    x += sangria * ancho
    for trozo, color in colores_codigo(linea.lstrip(" "), claro):
        texto(sup, trozo, (x, y), tam, color, sombra=not claro)
        x += fuente(tam).size(trozo)[0]
    return x
