"""Junta todo en un solo index.html que se abre con doble clic.  python construir.py"""
import base64
import builtins
import contextlib
import io
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent


def leer(ruta):
    return (RAIZ / ruta).read_text(encoding="utf-8")


def trazar(codigo, entradas):
    """Ejecuta el código y apunta, tras cada línea, las variables y lo que ha salido."""
    cola, salida, pasos, pendiente = list(entradas), io.StringIO(), [], [None]

    def apuntar(frame):
        if pendiente[0] is None or len(pasos) >= 120:
            return
        variables = {k: repr(v) for k, v in frame.f_locals.items()
                     if not k.startswith("__") and isinstance(v, (int, float, str, bool, list))}
        dentro = "" if frame.f_code.co_name == "<module>" else frame.f_code.co_name
        pasos.append([pendiente[0], variables, salida.getvalue().rstrip("\n"), dentro])

    def rastreo(frame, evento, _):
        if frame.f_code.co_filename != "<pregunta>":
            return None
        if evento == "line":
            apuntar(frame)
            pendiente[0] = frame.f_lineno
        elif evento == "return":
            apuntar(frame)
            atras = frame.f_back
            pendiente[0] = atras.f_lineno if atras and atras.f_code.co_filename == "<pregunta>" else None
        return rastreo

    entorno = {"__builtins__": dict(vars(builtins), input=lambda *a: cola.pop(0))}
    obj = compile(codigo, "<pregunta>", "exec")
    with contextlib.redirect_stdout(salida):
        antes = sys.gettrace()
        sys.settrace(rastreo)
        try:
            exec(obj, entorno)
        finally:
            sys.settrace(antes)
    return pasos


def preguntas_con_trazas():
    mesas = json.loads(leer("web/preguntas.json"))
    for mesa in mesas:
        for p in mesa["preguntas"]:
            if p["tipo"] == "teoria":
                continue
            if p["tipo"] == "completa":
                partes = p["codigo"].split("___")
                codigo = partes[0] + "".join(v + t for v, t in zip(p["solucion"], partes[1:]))
            else:
                codigo = p["codigo"] or "\n".join(p["solucion"])
            p["traza"] = trazar(codigo, p["entradas"])
    return json.dumps(mesas, ensure_ascii=False, separators=(",", ":"))


def montar():
    html = leer("web/plantilla.html")
    css = leer("web/estilo.css")
    for nombre in ("VT323", "Jersey10"):
        datos = base64.b64encode((RAIZ / "assets" / "fuentes" / f"{nombre}.ttf").read_bytes()).decode()
        css = css.replace(f"__{nombre}__", datos)
    datos = "const MESAS={};\nconst ARTE={};\nconst APUNTES={};".format(
        *(t.replace("</", "<\\/") for t in (preguntas_con_trazas(), leer("web/arte.json"), leer("web/apuntes.json"))))
    return (html.replace("/*ESTILO*/", css).replace("/*DATOS*/", datos)
            .replace("/*JUEGO*/", leer("web/juego.js") + leer("web/extras.js")))


if __name__ == "__main__":
    (RAIZ / "index.html").write_text(montar(), encoding="utf-8")
    print("index.html creado")
