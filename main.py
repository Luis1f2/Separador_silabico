# separador_silabico.py
# Proyecto final - Práctica 3: Separador Silábico Básico
# LENGUAJES Y AUTÓMATAS - UP Chiapas

# Vocales fuertes y débiles (incluyendo acentos)
VF = set("aeoáéó")       # Vocal fuerte
VD = set("iuíúü")        # Vocal débil (ü tratada como débil)

# Grupos consonánticos irrompibles (segunda consonante = l o r, según RAE)
# Se excluye "tl" a propósito (ejemplo típico: a-tlas).
GRUPOS_CONSONANTICOS = {
    "pr", "tr", "cr", "br", "dr", "fr", "gr",
    "pl", "cl", "bl", "fl", "gl"
}

# Dígrafos especiales (se tratan como UNA sola consonante)
DIGRAFOS = ("ch", "ll", "rr")


def es_vocal(token: str) -> bool:
    return token in VF or token in VD


def clasifica(token: str) -> str:
    """Regresa 'VF', 'VD' o 'C' según el alfabeto lógico."""
    if token in VF:
        return "VF"
    if token in VD:
        return "VD"
    return "C"


def tiene_acento(token: str) -> bool:
    return token in "áéíóú"


def tokenizar(palabra: str):
    """
    Convierte la palabra en una lista de 'tokens':
    - Letras sueltas
    - Dígrafos ch, ll, rr como un solo token.
    """
    palabra = palabra.lower()
    tokens = []
    i = 0
    while i < len(palabra):
        if i + 1 < len(palabra):
            par = palabra[i:i+2]
            if par in DIGRAFOS:
                tokens.append(par)
                i += 2
                continue
        tokens.append(palabra[i])
        i += 1
    return tokens


def es_hiato(v1: str, v2: str) -> bool:
    """
    Aplica reglas básicas de hiato:
    - VF + VF  -> hiato
    - VD acentuada con cualquier otra vocal -> hiato
    """
    t1 = clasifica(v1)
    t2 = clasifica(v2)

    # Dos vocales fuertes: se separan
    if t1 == "VF" and t2 == "VF":
        return True

    # Vocal débil acentuada: actúa como fuerte y rompe diptongo
    if t1 == "VD" and tiene_acento(v1):
        return True
    if t2 == "VD" and tiene_acento(v2):
        return True

    return False


def construir_unidades(tokens):
    """
    Construye una lista de unidades:
    - ('V', [indices]) para núcleos vocálicos (una o dos vocales si hay diptongo)
    - ('C', [indice]) para consonantes
    También registra cortes (splits) debidos a HIATOS V-V.
    """
    i = 0
    n = len(tokens)
    unidades = []       
    splits = set()      

    while i < n:
        tok = tokens[i]
        if es_vocal(tok):
            # mirar la siguiente para VV
            if i + 1 < n and es_vocal(tokens[i + 1]):
                if es_hiato(tok, tokens[i + 1]):
                    # se separan: V - V
                    unidades.append(("V", [i]))
                    splits.add(i + 1)  # corte antes de la segunda vocal
                    i += 1
                else:
                    # diptongo: van juntas en la misma unidad vocálica
                    unidades.append(("V", [i, i + 1]))
                    i += 2
            else:
                unidades.append(("V", [i]))
                i += 1
        else:
            # consonante (incluye dígrafos ch/ll/rr)
            unidades.append(("C", [i]))
            i += 1

    return unidades, splits


def aplicar_reglas_consonantes(tokens, unidades, splits):
    """
    Aplica las reglas V-C, V-CC, V-CCC, etc. entre núcleos vocálicos.
    Los cortes se añaden al conjunto 'splits' (índices de token).
    """
    m = len(unidades)

    def token_de(unidad_idx):
        # cada unidad consonántica tiene un índice de token
        return tokens[unidades[unidad_idx][1][0]]

    for idx, (tipo, indices) in enumerate(unidades):
        if tipo != "V":
            continue

        # buscar consonantes consecutivas después de este núcleo vocálico
        j = idx + 1
        cons_idxs = []
        while j < m and unidades[j][0] == "C":
            cons_idxs.append(j)
            j += 1

        if not cons_idxs:
            continue

        # deben estar entre este núcleo y el siguiente núcleo vocálico
        if j >= m or unidades[j][0] != "V":
            continue

        k = len(cons_idxs)

        if k == 1:
            # V C V -> la C se va con la segunda vocal
            c1 = cons_idxs[0]
            t_index = unidades[c1][1][0]
            splits.add(t_index)

        elif k == 2:
            # V C C V -> depende si hay grupo consonántico irrompible
            c1, c2 = cons_idxs
            t1 = token_de(c1)
            t2 = token_de(c2)
            grupo = t1 + t2

            idx_c1 = unidades[c1][1][0]
            idx_c2 = unidades[c2][1][0]

            if grupo in GRUPOS_CONSONANTICOS:
                # V - CCV
                splits.add(idx_c1)
            else:
                # VC - CV
                splits.add(idx_c2)

        elif k == 3:
            # V C C C V
            c1, c2, c3 = cons_idxs
            t2 = token_de(c2)
            t3 = token_de(c3)
            grupo23 = t2 + t3

            idx_c2 = unidades[c2][1][0]
            idx_c3 = unidades[c3][1][0]

            if grupo23 in GRUPOS_CONSONANTICOS:
                # VC - CCV (las dos últimas forman grupo irrompible)
                splits.add(idx_c2)
            else:
                # VCC - CV (las dos primeras con la primera vocal)
                splits.add(idx_c3)

        else:
            # V C C C C V (caso raro): V CC - CCV
            c3 = cons_idxs[2]
            idx_c3 = unidades[c3][1][0]
            splits.add(idx_c3)

    return splits


def separar_silabas(palabra: str) -> str:
    """
    Punto de entrada principal: regresa la palabra con guiones silábicos.
    """
    tokens = tokenizar(palabra)
    unidades, splits = construir_unidades(tokens)
    splits = aplicar_reglas_consonantes(tokens, unidades, splits)

    # reconstruir la cadena con guiones
    resultado = ""
    for i, tok in enumerate(tokens):
        if i in splits and resultado:
            resultado += "-"
        resultado += tok
    return resultado


def main():
    entrada = "palabras_entrada.txt"
    salida = "tokens_salida.txt"

    resultados = []


    with open(entrada, "r", encoding="utf-8") as f:
        for linea in f:
            palabra = linea.strip()
            if not palabra:
                continue
            silabeada = separar_silabas(palabra)
            resultados.append((palabra, silabeada))

    # Mostrar tabla en consola
    print(f"{'Palabra Original':<20}  Separación Silábica")
    print("-" * 45)
    for original, sep in resultados:
        print(f"{original:<20}  {sep}")

    # Guardar archivo de salida
    with open(salida, "w", encoding="utf-8") as f:
        f.write("Palabra Original\tSeparacion Silabica\n")
        for original, sep in resultados:
            f.write(f"{original}\t{sep}\n")


if __name__ == "__main__":
    main()
