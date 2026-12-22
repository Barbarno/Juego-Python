"""Junta todo en un solo index.html que se abre con doble clic.  python construir.py"""
import base64
from pathlib import Path

RAIZ = Path(__file__).resolve().parent


def leer(ruta):
    return (RAIZ / ruta).read_text(encoding="utf-8")


def montar():
    html = leer("web/plantilla.html")
    css = leer("web/estilo.css")
    for nombre in ("VT323", "Jersey10"):
        datos = base64.b64encode((RAIZ / "assets" / "fuentes" / f"{nombre}.ttf").read_bytes()).decode()
        css = css.replace(f"__{nombre}__", datos)
    datos = "const MESAS={};\nconst ARTE={};\nconst APUNTES={};".format(
        *(leer(f"web/{n}.json").replace("</", "<\\/") for n in ("preguntas", "arte", "apuntes")))
    return (html.replace("/*ESTILO*/", css).replace("/*DATOS*/", datos)
            .replace("/*JUEGO*/", leer("web/juego.js")))


if __name__ == "__main__":
    (RAIZ / "index.html").write_text(montar(), encoding="utf-8")
    print("index.html creado")
