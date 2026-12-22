# Pyker

Juego de cartas para aprender Python, inspirado en los *roguelike* de puntuación
como Balatro. El arte, las animaciones y la música son propios y se generan por código.

## Cómo abrirlo

Descarga **`index.html`** y ábrelo con doble clic en cualquier navegador (PC o móvil).
No hace falta instalar nada ni tener internet.

## Cómo se juega

1. Cada jugada es un reto: **adivinar la salida**, **rellenar huecos**, **ordenar líneas** o teoría.
2. Toca las cartas en orden y pulsa **JUGAR**. Puntúas **fichas x multi**.
3. Alcanza la puntuación de cada ciega antes de quedarte sin manos.
4. Gasta las monedas en **comodines** en la tienda.

Hay 8 mesas: los temas del resumen de clase y una mesa con los 10 ejercicios.

Además: **modo estudio** sin vidas, **repaso de tus fallos**, ejecución **paso a paso** de cada
respuesta, continuar la partida guardada y ajustes de sonido y efectos.

## Cambiar el juego

Los fuentes están en `web/` (las preguntas, en `web/preguntas.json`).
Después de editar, con Python:

```bash
python construir.py
```

```bash
python -m unittest discover tests
```

Las pruebas ejecutan de verdad el código de cada pregunta.

Fuentes tipográficas: VT323 y Jersey 10, con licencia OFL (ver `assets/fuentes/`).
