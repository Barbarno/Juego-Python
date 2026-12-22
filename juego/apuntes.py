"""Chuletas por mesa, resumidas de los apuntes de clase."""

APUNTES = [
    [("Variable: guarda un dato que puede cambiar.", 'edad = 17\nnombre = "Leo"'),
     ("Tipos: int, float, str y bool.", 'a = 15      # int\nb = 3.14    # float\nc = True    # bool'),
     ("input() SIEMPRE devuelve texto: conviértelo.", 'n = int(input())\nprint(n + 1)')],
    [("if / elif / else. Ojo a los : y la sangría.", 'if nota >= 9:\n    print("Sobresaliente")\nelif nota >= 5:\n    print("Aprobado")\nelse:\n    print("Suspenso")'),
     ("Comparar: == != > < >= <=    Unir: and or not", 'if x > 0 and x % 2 == 0:\n    print("par positivo")'),
     ("Según: match-case (Python 3.10+).", 'match dia:\n    case 1:\n        print("lunes")\n    case _:\n        print("otro")')],
    [("while repite mientras la condición sea True.", 'i = 0\nwhile i < 3:\n    print(i)\n    i += 1'),
     ("No hay Repetir-Hasta: se usa while True + break.", 'while True:\n    n = int(input())\n    if n >= 0:\n        break')],
    [("for repite un número de veces. El fin no entra.", 'for i in range(1, 5):\n    print(i)    # 1 2 3 4'),
     ("Listas: los índices empiezan en 0.", 'notas = [4, 7, 9]\nprint(notas[0])   # 4\nnotas.append(10)'),
     ("Matriz: lista de listas, [fila][columna].", 'm = [[1, 2], [3, 4]]\nprint(m[1][0])    # 3')],
    [("Sin importar nada:", 'abs(-3)         # 3\nround(3.456, 1) # 3.5\nmax(2, 9)       # 9\nmin(2, 9)       # 2\npow(2, 3)       # 8'),
     ("Con import math:", 'import math\nmath.sqrt(16)   # 4.0\nmath.pi         # 3.14159...')],
    [("Las cadenas no cambian: los métodos devuelven otra.", 'len("hola")          # 4\n"Hola".upper()       # HOLA\n"Hola".lower()       # hola'),
     ("Limpiar, sustituir y separar.", '"  Ana  ".strip()    # Ana\n"tonto".replace("o", "a")\n"a b".split()        # [\'a\', \'b\']')],
    [("Función: recibe datos y devuelve con return.", 'def suma(a, b):\n    return a + b\n\ntotal = suma(2, 3)'),
     ("Procedimiento: hace algo y no devuelve nada.", 'def saludar(nombre):\n    print("Hola " + nombre)\n\nsaludar("Sam")')],
]
