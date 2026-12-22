# Pyker

Juego de cartas para aprender Python, inspirado en los *roguelike* de puntuación
como Balatro. El arte, las animaciones y la música son propios y se generan por código.

## Cómo ejecutarlo

Necesitas Python 3.10 o superior. En Windows basta con hacer doble clic en `jugar.bat`.
A mano:

```bash
pip install -r requirements.txt
```

```bash
python main.py
```

## Cómo se juega

1. Cada jugada es un reto: **adivinar la salida**, **rellenar huecos** u **ordenar líneas**.
2. Elige las cartas en orden y pulsa **JUGAR**. Puntúas **fichas x multi**.
3. Alcanza la puntuación de cada ciega antes de quedarte sin manos.
4. Gasta las monedas en **comodines** en la tienda.

Hay 7 mesas (variables, condicionales, while, for y listas, matemáticas, cadenas y
funciones), cada una con su jefe.

| Tecla | Acción |
|---|---|
| 1-8 | elegir carta |
| Enter | jugar / seguir |
| Retroceso | quitar la última (clic derecho: todas) |
| D | descartar (cambiar de pregunta) |
| H | pista (1 moneda) |
| M | sonido |
| F11 | pantalla completa |
| Esc | volver al menú |

## Añadir preguntas

Están en `juego/preguntas.py`. Después de tocarlas, comprueba que son correctas:

```bash
python -m unittest discover tests
```

Las pruebas ejecutan el código de cada pregunta de verdad.

Fuentes: VT323 y Jersey 10, con licencia OFL (ver `assets/fuentes/`).
