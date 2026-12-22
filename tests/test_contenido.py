"""Ejecuta de verdad cada pregunta. Lanzar con:  python -m unittest discover tests"""
import builtins
import contextlib
import io
import itertools
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from juego.preguntas import MESAS  # noqa: E402
from juego.reglas import COMODINES, JEFES, Partida, soluciones_validas  # noqa: E402


def ejecutar(codigo, entradas, marcar=False):
    """Devuelve la salida (en una línea) o None si falla o no termina."""
    cola, salida, pasos = list(entradas), io.StringIO(), [0]

    def rastreo(frame, evento, arg):
        pasos[0] += 1
        if pasos[0] > 3000:
            raise TimeoutError
        return rastreo

    def leer(*_):
        if marcar:  # deja constancia de CUÁNDO se pidió el dato
            salida.write("<in>\n")
        return cola.pop(0)

    entorno = {"__builtins__": dict(vars(builtins), input=leer)}
    try:
        obj = compile(codigo, "<pregunta>", "exec")
        with contextlib.redirect_stdout(salida):
            sys.settrace(rastreo)
            try:
                exec(obj, entorno)
            finally:
                sys.settrace(None)
    except Exception:
        return None
    return " ".join(salida.getvalue().split("\n")).strip()


def rellenar(codigo, piezas):
    partes = codigo.split("___")
    return "".join(a + b for a, b in itertools.zip_longest(partes, piezas, fillvalue=""))


def preguntas():
    for mesa in MESAS:
        for n, p in enumerate(mesa["preguntas"]):
            yield f'{mesa["nombre"]} #{n}', p


class Contenido(unittest.TestCase):
    def test_solucion_produce_la_salida(self):
        for nombre, p in preguntas():
            with self.subTest(nombre):
                if p["tipo"] == "imprime":
                    codigo = p["codigo"]
                elif p["tipo"] == "completa":
                    self.assertEqual(p["codigo"].count("___"), len(p["solucion"]))
                    codigo = rellenar(p["codigo"], p["solucion"])
                else:
                    codigo = "\n".join(p["solucion"])
                self.assertEqual(ejecutar(codigo, p["entradas"]), p["salida"])

    def test_ninguna_trampa_vale_en_un_hueco(self):
        for nombre, p in preguntas():
            if p["tipo"] != "completa":
                continue
            for i in range(len(p["solucion"])):
                for trampa in p["trampas"]:
                    piezas = list(p["solucion"])
                    piezas[i] = trampa
                    with self.subTest(nombre, hueco=i, trampa=trampa):
                        self.assertNotEqual(
                            ejecutar(rellenar(p["codigo"], piezas), p["entradas"]), p["salida"])

    def test_orden_alternativo_no_vale(self):
        for nombre, p in preguntas():
            if p["tipo"] != "ordena":
                continue
            casos = [(p["entradas"], p["salida"])] + p["casos"]
            buena = "\n".join(p["solucion"])
            esperado = [ejecutar(buena, e, True) for e, _ in casos]
            for (entradas, salida) in casos:
                with self.subTest(nombre, entradas=entradas):
                    self.assertEqual(ejecutar(buena, entradas), salida)
            validas = soluciones_validas(p)
            for i, j in itertools.combinations(range(len(p["solucion"])), 2):
                lineas = list(p["solucion"])
                lineas[i], lineas[j] = lineas[j], lineas[i]
                obtenido = [ejecutar("\n".join(lineas), e, True) for e, _ in casos]
                with self.subTest(nombre, cambio=(i, j)):
                    if lineas in validas:
                        self.assertEqual(obtenido, esperado)
                    else:
                        self.assertNotEqual(obtenido, esperado)

    def test_cartas_sin_repetidas_engañosas(self):
        for nombre, p in preguntas():
            with self.subTest(nombre):
                self.assertFalse(set(p["solucion"]) & set(p["trampas"]))


class Reglas(unittest.TestCase):
    def test_partida_completa_con_todos_los_comodines(self):
        partida = Partida(semilla=1)
        partida.comodines = list(COMODINES)[:5]
        ciegas = 0
        while True:
            while not partida.ciega_superada:
                self.assertTrue(partida.jugar(partida.pregunta["solucion"]).acierto)
                if not partida.ciega_superada:
                    self.assertGreater(partida.manos, 0)
                    partida.nueva_pregunta()
            ciegas += 1
            partida.cobrar()
            if not partida.avanzar():
                break
            partida.empezar_ciega()
        self.assertEqual(ciegas, 3 * len(JEFES))

    def test_fallar_gasta_manos_hasta_perder(self):
        partida = Partida(semilla=2)
        while not partida.derrota:
            partida.jugar([])
        self.assertEqual(partida.fallos, 4)


if __name__ == "__main__":
    unittest.main()
