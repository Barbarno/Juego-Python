"""Todo el arte es pixel art definido aquí, sin imágenes externas."""
from functools import lru_cache

import pygame

from . import estilo as E

COLORES = {
    "k": (24, 20, 37), "w": (250, 248, 240), "g": (150, 146, 170), "d": (84, 80, 108),
    "r": (232, 64, 80), "o": (255, 146, 60), "y": (255, 210, 70), "v": (84, 200, 110),
    "V": (40, 134, 90), "b": (60, 150, 240), "B": (44, 84, 170), "m": (164, 96, 228),
    "M": (100, 56, 160), "p": (255, 140, 185), "c": (110, 224, 230), "n": (150, 92, 62),
    "s": (255, 210, 170),
}

# Cada dibujo es media imagen (8 columnas) que se refleja, o 16 columnas enteras.
DIBUJOS = {
    # comodines
    "print": """....rr..
...rrrr.
..vvvvvv
.vvvvvvv
.vwwvvvv
.vwkvvoo
.vvvvooo
..vvvvoo
..vyyvvv
.vvyyyvv
.vvyyyyv
..vyyyyv
..vvyyvv
...vvvvv
....oo..
...ooo..""",
    "upper": """....kkkk
....kkkk
....kkkk
....rrrr
..kkkkkk
...sssss
..ssssss
..swksss
..ssssss
..snnnnn
..nnnsss
...sssss
....ssss
..BBBrrr
.BBBBBrr
.BBBBBBr""",
    "pow": """.......yyyy.....
......yyyy......
.....yyyy.......
....yyyy........
...yyyyy........
..yyyyyyyyyy....
.yyyyyyyyyy.....
......yyyy......
.....yyyy.......
....ooo.........
...ooo..........
..ooo...........
.ooo............
.oo.............
.o..............
................""",
    "len": """................
.............yy.
............yyyy
...........yyyyy
..........yyykyy
.........yyyyyy.
........yykyyy..
.......yyyyyy...
......yyyyyy....
.....yykyyy.....
....yyyyyy......
...yyyyyy.......
..yykyyy........
.yyyyyy.........
.yyyyy..........
..yyy...........""",
    "math": """........
.nn.....
.nnnnnnn
.nnnnnnn
.nwwwnnn
.wwkwwnn
.wwkkwwo
.nwwwwoo
.nnnnnno
nnnsssss
nnssnsss
nnsssssn
nnssnsss
.nnsssss
..nnnnnn
...oo...""",
    "max": """........
........
.r.....r
.yy...yy
.yy..yyy
.yyy.yyy
.yyyyyyy
.yyyyyyy
.yybyyyr
.yyyyyrr
.yyyyyyr
.ooooooo
.yyyyyyy
........
........
........""",
    "abs": """........
....rrrr
..rrrrrr
.rrrrrrr
.rrrr...
.rrr....
.rrr....
.rrr....
.rrr....
.rrr....
.www....
.www....
........
.y......
..y....y
........""",
    "while": """........
.....vvv
...vvvvv
..vvvVVV
.vvVV...
.vvV....
vvV.....
vvV.....
vvV.....
vvV.....
.vvV....
.vvvV...
..vvvvvv
...vvvvv
.....vkv
......rr""",
    "def": """.......r
.......d
..gggggg
.ggggggg
.gkkkkkk
dgkcckkk
dgkcckkk
.gkkkkkk
.ggggggg
..gdwdwd
...ggggg
.bbbbbbb
dbbbbyyb
d.bbbbbb
..bbb...
..ddd...""",
    "round": """........
.....mmm
...mmmmm
..mmwwmm
..mwwmmm
.mmwmmmm
.mmmmmmm
.mmmmmmm
.mmmmmmm
..mmmmmm
..Mmmmmm
...MMmmm
.....MMM
....nnnn
..nnnnnn
..nnnnnn""",
    "int": """........
.......y
......yy
..p...yy
..pp.kkk
..pppppp
.ppppppp
ppkppppp
pppppppp
ppppprrr
pppprkrk
pppppppp
.ppppppp
..pppppp
..pp..pp
..pp..pp""",
    "break": """................
....ggggggg.....
...gggggggggg...
...gggggggggg...
...dgggggggdd...
....ddddnnd.....
........nn......
........nn......
.......nn.......
.......nn.......
......nn........
......nn........
.....nn.........
.....rr.........
....rr..........
................""",
    "split": """........
.g......
.gg.....
..gg....
...gg...
....gg..
.....gg.
......gg
.......d
......gg
..rrrgg.
.rr.rr..
.r...r..
.rr.rr..
..rrr...
........""",
    "else": """........
.ggggggg
.gbbbbbb
.gbbbbbb
.gbbbbbw
.gbbbbww
.gbwwwww
.gbbwwww
.gbbbwww
.gbbwwbb
..gbbbbb
..gbbbbb
...gbbbb
....gbbb
.....ggb
.......g""",
    # jefes
    "jefe0": """........
.v......
.vv.....
.vvv.vvv
..vvvvvv
..vvvvvv
.vyyyvvv
.vyykvvv
.vvvvvvv
.vvvvvVV
.vkkkkkk
.vkwkkwk
..vkkkkk
...vvvvv
..MMMMrr
.MMMMMMr""",
    "jefe1": """....y..y
....yyyy
....yryy
..mmmmmm
.mmmmmmm
.mmssssm
.mssssss
.mskksss
.msswsss
.msssssr
.mssssss
.mmsssrr
.mm.ssss
..wwwwyw
.MMMMMMM
MMMMMMMM""",
    "jefe2": """........
....cccc
..cccccc
.ccbbbbb
.cbbwwww
cbbwwwww
cbwwwrrr
cbwwrrkk
cbwwrrkk
cbwwwrrr
cbbwwwww
.cbbwwww
.ccbbbbb
..cccccc
....cccc
........""",
    "jefe3": """........
....gggg
...ggggg
...gkkgg
...gyygg
...ggggg
.ddddkkk
gggddddd
ggggdccc
gggddccc
ggg.gddd
ggg.gggg
ddd..ggg
....ggg.
...dddd.
..ddddd.""",
    "jefe4": """........
.g...www
.gg.wwss
.wwwssss
.wwsssss
.wssssss
.kkkkkkk
.kcckkss
.kkkksss
..ssssso
..swwwww
..swkkkk
...sssss
..wwwwrr
.wwwwwwr
.wwwwwwr""",
    "jefe5": """........
....rrrr
..rrrrrr
.rrrrrrr
.rrsssss
.rssssss
.kkkkkkk
.kkkkkkk
.rssssss
.rssssss
.rsssrrr
.rrsssss
.rr.ssss
..dddkkk
.ddddkyk
dddddkkk""",
    "jefe6": """..r.....
..rr....
...rr...
....rrrr
...rrrrr
..rrkrrr
..ryykrr
..rryyrr
..rrrrrr
..rkwkwk
...rrrrr
.kkkkkyy
kkrkkkky
kkrrkkkk
rr.kkkkk
...rr...""",
    # mascota: Pipa la serpiente
    "pipa": """................
.....vvvvvv.....
....vvvvvvvv....
...vwwvvvwwvv...
...vwkvvvwkvv...
...vvvvvvvvvv...
...pvvvvvvvvp...
....vvvrrvvv....
.....vvrvvv.....
......vvvv......
....vvvvyyv.....
...vvyyyvvvvv...
..vvvvvvvvyyvv..
..vyyvvvvvvvvv..
...vvvvvvvvvv...
................""",
}


@lru_cache(maxsize=None)
def sprite(clave, escala=5):
    filas = DIBUJOS[clave].split("\n")
    if len(filas[0]) == 8:
        filas = [f + f[::-1] for f in filas]
    base = pygame.Surface((18, 18), pygame.SRCALPHA)
    llenos = {}
    for y, fila in enumerate(filas):
        for x, c in enumerate(fila):
            if c != ".":
                color = COLORES[c]
                if y > 10 and c not in "kw":  # sombreado inferior
                    color = E.mezcla(color, E.TINTA, 0.15)
                llenos[x + 1, y + 1] = color
    for (x, y) in llenos:  # contorno
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) not in llenos:
                base.set_at((x + dx, y + dy), E.TINTA)
    for pos, color in llenos.items():
        base.set_at(pos, color)
    return pygame.transform.scale(base, (18 * escala, 18 * escala))


FONDOS_COMODIN = {
    "print": (255, 204, 120), "upper": (150, 200, 250), "pow": (130, 100, 210), "len": (120, 200, 190),
    "math": (90, 110, 190), "max": (190, 70, 110), "abs": (190, 196, 220), "while": (250, 170, 200),
    "def": (246, 190, 90), "round": (80, 70, 140), "int": (150, 214, 150), "break": (230, 130, 90),
    "split": (140, 220, 230), "else": (240, 210, 130),
}

ANCHO_C, ALTO_C = 100, 136


def _carta_base(ancho, alto, color, radio=10):
    s = pygame.Surface((ancho, alto), pygame.SRCALPHA)
    pygame.draw.rect(s, E.TINTA, (0, 0, ancho, alto), border_radius=radio)
    pygame.draw.rect(s, color, (3, 3, ancho - 6, alto - 6), border_radius=radio - 2)
    return s


@lru_cache(maxsize=None)
def carta_comodin(clave, nombre):
    color = FONDOS_COMODIN[clave]
    s = _carta_base(ANCHO_C, ALTO_C, E.PAPEL)
    dentro = pygame.Rect(8, 8, ANCHO_C - 16, ALTO_C - 40)
    pygame.draw.rect(s, color, dentro, border_radius=5)
    s.set_clip(dentro)
    claro = E.mezcla(color, E.BLANCO, 0.25)
    for i in range(12):  # rayos de fondo
        a = pygame.math.Vector2(90, 0).rotate(i * 30)
        b = pygame.math.Vector2(90, 0).rotate(i * 30 + 14)
        c = pygame.math.Vector2(dentro.center)
        pygame.draw.polygon(s, claro, [c, c + a, c + b])
    img = sprite(clave, 4)
    s.blit(img, img.get_rect(center=dentro.center))
    s.set_clip(None)
    pygame.draw.rect(s, E.TINTA, dentro, 2, border_radius=5)
    tam = 20 if E.fuente(20, True).size(nombre)[0] <= ANCHO_C - 10 else 16
    E.texto(s, nombre, (ANCHO_C / 2, ALTO_C - 19), tam, E.TINTA, "center", titulo=True, sombra=False)
    return s


def _palo(valor):
    """Color y símbolo según la clase de carta."""
    if valor.startswith(("\"", "'")):
        return (40, 150, 90), "corazon"
    if valor.replace(".", "").replace("-", "").replace(" ", "").isdigit():
        return (224, 126, 20), "estrella"
    if valor in ("if", "else", "elif", "for", "in", "while", "def", "return", "break",
                 "match", "case", "import", "True", "False", "not"):
        return (206, 50, 120), "rombo"
    if valor.isidentifier():
        return (36, 108, 214), "circulo"
    return (136, 80, 200), "triangulo"


def _simbolo(s, forma, c, x, y, r):
    if forma == "circulo":
        pygame.draw.circle(s, c, (x, y), r)
    elif forma == "rombo":
        pygame.draw.polygon(s, c, [(x, y - r - 1), (x + r, y), (x, y + r + 1), (x - r, y)])
    elif forma == "triangulo":
        pygame.draw.polygon(s, c, [(x, y - r), (x + r, y + r), (x - r, y + r)])
    elif forma == "corazon":
        pygame.draw.circle(s, c, (x - r // 2, y - r // 3), r // 2 + 1)
        pygame.draw.circle(s, c, (x + r // 2, y - r // 3), r // 2 + 1)
        pygame.draw.polygon(s, c, [(x - r, y - r // 4), (x + r, y - r // 4), (x, y + r)])
    else:
        pts = [pygame.math.Vector2(0, -(r + 2) if i % 2 == 0 else -r / 2).rotate(i * 36) + (x, y)
               for i in range(10)]
        pygame.draw.polygon(s, c, pts)


@lru_cache(maxsize=None)
def carta_corta(valor):
    w, h = 112, 156
    color, forma = _palo(valor)
    s = _carta_base(w, h, E.PAPEL, 12)
    pygame.draw.rect(s, color, (9, 9, w - 18, h - 18), 2, border_radius=7)
    _simbolo(s, forma, color, 22, 24, 7)
    _simbolo(s, forma, color, w - 22, h - 24, 7)
    _simbolo(s, forma, E.mezcla(color, E.PAPEL, 0.75), w // 2, h // 2, 34)
    tam = 44
    while tam > 18 and E.fuente(tam).size(valor)[0] > w - 24:
        tam -= 2
    E.texto(s, valor, (w / 2 + 1, h / 2), tam, E.mezcla(color, E.TINTA, 0.35), "center", sombra=False)
    return s


@lru_cache(maxsize=None)
def carta_larga(valor):
    w, h = 462, 38
    s = _carta_base(w, h, E.PAPEL, 9)
    color = _palo(valor.strip())[0]
    pygame.draw.rect(s, color, (3, 3, 12, h - 6), border_top_left_radius=7, border_bottom_left_radius=7)
    tam = 26
    while tam > 16 and E.fuente(tam).size(valor)[0] > w - 56:
        tam -= 1
    E.codigo(s, valor, (26, (h - tam) // 2), tam, claro=True, puntos=True)
    return s


@lru_cache(maxsize=None)
def dorso(w, h):
    s = _carta_base(w, h, (150, 46, 66), 10)
    for x in range(-h, w, 14):
        pygame.draw.line(s, (186, 64, 84), (x, h - 5), (x + h, 5), 4)
    pygame.draw.rect(s, E.TINTA, (0, 0, w, h), 3, border_radius=10)
    pygame.draw.rect(s, E.PAPEL, (5, 5, w - 10, h - 10), 2, border_radius=7)
    E.texto(s, "?", (w / 2, h / 2), min(56, h), E.PAPEL, "center")
    return s
