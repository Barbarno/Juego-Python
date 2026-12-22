"""Reglas de la partida. Aquí no hay nada de pygame."""
import math
import random
from dataclasses import dataclass, field

from .preguntas import MESAS

MAX_COMODINES = 5
MAX_MANO = 7


@dataclass(frozen=True)
class Comodin:
    clave: str
    nombre: str
    texto: str
    precio: int


COMODINES = {c.clave: c for c in [
    Comodin("print", "Loro print()", "+4 multi en «¿Qué sale?»", 4),
    Comodin("upper", "Don upper()", "+40 fichas al completar", 4),
    Comodin("pow", "Rayo pow()", "x2 multi al ordenar", 6),
    Comodin("len", "Regla len()", "+12 fichas por carta jugada", 4),
    Comodin("math", "Búho math", "+3 multi siempre", 6),
    Comodin("max", "Corona max()", "x1.5 con racha de 3 o más", 6),
    Comodin("abs", "Imán abs()", "x3 en tu última mano", 5),
    Comodin("while", "Uróboros", "+1 multi fijo por cada acierto", 7),
    Comodin("def", "Robot def", "x2 contra jefes", 5),
    Comodin("round", "Bola round()", "Redondea a la centena de arriba", 4),
    Comodin("int", "Hucha int()", "+2 monedas por acierto", 5),
    Comodin("break", "Martillo break", "+1 mano por ciega", 5),
    Comodin("split", "Tijeras split()", "+2 descartes por ciega", 4),
    Comodin("else", "Escudo else", "El 1er fallo de la ciega no gasta mano", 6),
]}


@dataclass(frozen=True)
class Jefe:
    nombre: str
    regla: str
    manos: int = 4
    descartes: int = 3
    tiempo: int = 0        # segundos por pregunta (0 = sin límite)
    sin_pista: bool = False
    tapadas: bool = False  # las cartas solo se ven al pasar el ratón


JEFES = [
    Jefe("Sintax, el Gremlin", "Sin descartes", descartes=0),
    Jefe("Condesa Elif", "Sin pistas", sin_pista=True),
    Jefe("El Bucle Eterno", "60 segundos por pregunta", tiempo=60),
    Jefe("Gólem Range", "Solo 3 manos", manos=3),
    Jefe("Profesor Módulo", "45 segundos por pregunta", tiempo=45),
    Jefe("La Censora", "Cartas tapadas: pasa el ratón", tapadas=True),
    Jefe("Gran Depurador", "75 s, sin pistas ni descartes", descartes=0, tiempo=75, sin_pista=True),
]

NOMBRES_CIEGA = ["Ciega pequeña", "Ciega grande", "Jefe"]
PREMIOS = [3, 4, 5]


def soluciones_validas(pregunta):
    """La solución y sus variantes con líneas intercambiables."""
    validas = [list(pregunta["solucion"])]
    for i, j in pregunta.get("libres", ()):
        for base in list(validas):
            otra = list(base)
            otra[i], otra[j] = otra[j], otra[i]
            validas.append(otra)
    return validas


def preparar_mano(pregunta, rng):
    """Cartas de la mano: las buenas más las trampas, barajadas."""
    buenas = pregunta["solucion"]
    trampas = pregunta["trampas"][:max(0, MAX_MANO + 1 - len(buenas))]
    cartas = list(buenas) + list(trampas)
    for _ in range(20):
        rng.shuffle(cartas)
        if cartas[:len(buenas)] != buenas:
            break
    return cartas


@dataclass
class Resultado:
    acierto: bool
    fichas: int = 0
    multi: float = 0
    puntos: int = 0
    pasos: list = field(default_factory=list)  # (clave comodín o None, texto, fichas, multi)
    protegido: bool = False


class Partida:
    def __init__(self, mesa=0, semilla=None):
        self.rng = random.Random(semilla)
        self.mesa = mesa
        self.ciega = 0
        self.monedas = 4
        self.comodines = []
        self.crecimiento = 0
        self.aciertos = 0
        self.fallos = 0
        self.mejor_mano = 0
        self._mazos = {}
        self.pregunta = None
        self.empezar_ciega()

    # --- ciegas ----------------------------------------------------------
    @property
    def jefe(self):
        return JEFES[self.mesa] if self.ciega == 2 else None

    def objetivo(self, ciega=None):
        ciega = self.ciega if ciega is None else ciega
        return int(round([200, 320, 450][ciega] * (1 + 0.15 * self.mesa) / 10) * 10)

    def tiene(self, clave):
        return clave in self.comodines

    def empezar_ciega(self):
        jefe = self.jefe
        self.puntos = 0
        self.racha = 0
        self.manos = (jefe.manos if jefe else 4) + (1 if self.tiene("break") else 0)
        self.descartes = jefe.descartes if jefe else 3
        if self.tiene("split"):
            self.descartes += 2
        self.escudo = self.tiene("else")
        self.nueva_pregunta()

    def nueva_pregunta(self):
        mazo = self._mazos.get(self.mesa)
        if not mazo:
            mazo = list(MESAS[self.mesa]["preguntas"])
            self.rng.shuffle(mazo)
            if len(mazo) > 1 and mazo[-1] is self.pregunta:
                mazo.insert(0, mazo.pop())
            self._mazos[self.mesa] = mazo
        self.pregunta = mazo.pop()
        self.mano = preparar_mano(self.pregunta, self.rng)

    def descartar(self):
        if self.descartes <= 0:
            return False
        self.descartes -= 1
        self.nueva_pregunta()
        return True

    # --- jugar -----------------------------------------------------------
    def es_correcta(self, jugada):
        return list(jugada) in soluciones_validas(self.pregunta)

    def jugar(self, jugada):
        if not self.es_correcta(jugada):
            self.fallos += 1
            self.racha = 0
            if self.escudo:
                self.escudo = False
                return Resultado(False, protegido=True)
            self.manos -= 1
            return Resultado(False)

        ultima = self.manos == 1
        self.manos -= 1
        self.racha += 1
        self.aciertos += 1
        tipo = self.pregunta["tipo"]
        n = len(jugada)
        fichas = {"imprime": 40, "completa": 40 + 10 * n, "ordena": 30 + 12 * n}[tipo]
        multi = 2 + min(self.racha - 1, 4)
        res = Resultado(True)
        res.pasos.append((None, f"{fichas} fichas x {multi} multi", fichas, multi))

        def paso(clave, texto):
            res.pasos.append((clave, texto, fichas, multi))

        for clave in self.comodines:
            if clave == "print" and tipo == "imprime":
                multi += 4
                paso(clave, "+4 multi")
            elif clave == "upper" and tipo == "completa":
                fichas += 40
                paso(clave, "+40 fichas")
            elif clave == "pow" and tipo == "ordena":
                multi *= 2
                paso(clave, "x2")
            elif clave == "len":
                fichas += 12 * n
                paso(clave, f"+{12 * n} fichas")
            elif clave == "math":
                multi += 3
                paso(clave, "+3 multi")
            elif clave == "max" and self.racha >= 3:
                multi *= 1.5
                paso(clave, "x1.5")
            elif clave == "abs" and ultima:
                multi *= 3
                paso(clave, "x3")
            elif clave == "while":
                self.crecimiento += 1
                multi += self.crecimiento
                paso(clave, f"+{self.crecimiento} multi")
            elif clave == "def" and self.jefe:
                multi *= 2
                paso(clave, "x2")
            elif clave == "int":
                self.monedas += 2
                paso(clave, "+2 monedas")

        puntos = int(fichas * multi)
        if self.tiene("round"):
            puntos = math.ceil(puntos / 100) * 100
            paso("round", "redondeo")
        res.fichas, res.multi, res.puntos = fichas, multi, puntos
        self.puntos += puntos
        self.mejor_mano = max(self.mejor_mano, puntos)
        return res

    @property
    def ciega_superada(self):
        return self.puntos >= self.objetivo()

    @property
    def derrota(self):
        return self.manos <= 0 and not self.ciega_superada

    def cobrar(self):
        desglose = [("Premio de la ciega", PREMIOS[self.ciega]), ("Manos sin gastar", self.manos),
                    ("Interés (1 por cada 5)", min(self.monedas // 5, 3))]
        self.monedas += sum(v for _, v in desglose)
        return desglose

    def avanzar(self):
        """Pasa a la siguiente ciega. Devuelve False si ya no queda ninguna."""
        if self.ciega < 2:
            self.ciega += 1
        elif self.mesa < len(MESAS) - 1:
            self.mesa += 1
            self.ciega = 0
        else:
            return False
        return True

    # --- tienda ----------------------------------------------------------
    def oferta_tienda(self):
        libres = [c for c in COMODINES if c not in self.comodines]
        return self.rng.sample(libres, min(3, len(libres)))

    def comprar(self, clave):
        precio = COMODINES[clave].precio
        if self.monedas < precio or len(self.comodines) >= MAX_COMODINES or self.tiene(clave):
            return False
        self.monedas -= precio
        self.comodines.append(clave)
        return True

    def vender(self, clave):
        self.comodines.remove(clave)
        self.monedas += max(1, COMODINES[clave].precio // 2)
