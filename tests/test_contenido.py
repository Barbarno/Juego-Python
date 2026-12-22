"""Ejecuta de verdad cada pregunta del juego.  python -m unittest discover tests"""
import builtins
import contextlib
import io
import itertools
import json
import re
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MESAS = json.loads((RAIZ / "web" / "preguntas.json").read_text(encoding="utf-8"))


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
    except BaseException:
        return None
    return " ".join(salida.getvalue().split("\n")).strip()


def rellenar(codigo, piezas):
    partes = codigo.split("___")
    return "".join(a + b for a, b in itertools.zip_longest(partes, piezas, fillvalue=""))


def validas(p):
    lista = [list(p["solucion"])]
    for i, j in p.get("libres", ()):
        for base in list(lista):
            otra = list(base)
            otra[i], otra[j] = otra[j], otra[i]
            lista.append(otra)
    return lista


def preguntas():
    for mesa in MESAS:
        for n, p in enumerate(mesa["preguntas"]):
            yield f'{mesa["nombre"]} #{n}', p


class Contenido(unittest.TestCase):
    def test_solucion_produce_la_salida(self):
        for nombre, p in preguntas():
            if p["tipo"] == "teoria":
                continue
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
                        self.assertNotEqual(ejecutar(rellenar(p["codigo"], piezas), p["entradas"]), p["salida"])

    def test_orden_alternativo_no_vale(self):
        for nombre, p in preguntas():
            if p["tipo"] != "ordena":
                continue
            casos = [(p["entradas"], p["salida"])] + p["casos"]
            buena = "\n".join(p["solucion"])
            esperado = [ejecutar(buena, e, True) for e, _ in casos]
            for entradas, salida in casos:
                with self.subTest(nombre, entradas=entradas):
                    self.assertEqual(ejecutar(buena, entradas), salida)
            for i, j in itertools.combinations(range(len(p["solucion"])), 2):
                lineas = list(p["solucion"])
                lineas[i], lineas[j] = lineas[j], lineas[i]
                if lineas == p["solucion"]:
                    continue
                obtenido = [ejecutar("\n".join(lineas), e, True) for e, _ in casos]
                with self.subTest(nombre, cambio=(i, j)):
                    if lineas in validas(p):
                        self.assertEqual(obtenido, esperado)
                    else:
                        self.assertNotEqual(obtenido, esperado)

    def test_cartas_sin_repetidas_engañosas(self):
        for nombre, p in preguntas():
            with self.subTest(nombre):
                self.assertFalse(set(p["solucion"]) & set(p["trampas"]))

    def test_solo_lo_dado_en_clase(self):
        fuera = re.compile(r"\.append|\.title|%|\+=|-=|\bNone\b|\bclass\b|\btry\b|\blambda\b")
        for nombre, p in preguntas():
            with self.subTest(nombre):
                self.assertIsNone(fuera.search("\n".join([p["codigo"], *p["solucion"]])))


class Compilado(unittest.TestCase):
    def test_paso_a_paso_acaba_en_la_salida_correcta(self):
        sys.path.insert(0, str(RAIZ))
        from construir import preguntas_con_trazas
        for mesa in json.loads(preguntas_con_trazas()):
            for p in mesa["preguntas"]:
                if p["tipo"] != "teoria":
                    with self.subTest(p["enunciado"], codigo=p["codigo"]):
                        self.assertEqual(" ".join(p["traza"][-1][2].split("\n")).strip(), p["salida"])

    def test_index_html_esta_al_dia(self):
        sys.path.insert(0, str(RAIZ))
        from construir import montar
        self.assertEqual((RAIZ / "index.html").read_text(encoding="utf-8"), montar())


if __name__ == "__main__":
    unittest.main()
