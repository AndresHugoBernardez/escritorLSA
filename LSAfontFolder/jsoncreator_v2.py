
import csv
import json
import re
import unicodedata

# Palabras que no identifican por sí solas un pictograma.
conectores = {
    "a", "al", "de", "del", "el", "la", "las", "lo", "los",
    "un", "una", "unos", "unas",
    "y", "e", "o", "u", "ni",
    "con", "sin", "en", "por", "para", "desde", "hasta",
    "sobre", "entre", "hacia", "contra", "ante", "bajo",
    "tras", "durante", "mediante",
    "que", "se"
}

# Números
numeros = {
    "0", "1", "2", "3", "4", "5", "6", "7", "8", "9"
}

# palabra -> lista de códigos Unicode sin duplicados
mapa_pictogramas = {}

# Sintagma completo -> código Unicode
mapa_sintagmas = {}


def normalizar(texto):
    return texto.strip().lower()


with open("mapa_pictogramas.csv", mode="r", encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)

    for row in reader:
        tag = row["nombre"]
        nombre = normalizar(tag)
        codigo = row["codigo_unicode"].strip()[2:]

        if not nombre or not codigo:
            continue

        # Limpiar sufijos numéricos al final del nombre
        # Ejemplos: '_1', ' 1', '_02'
        nombre = re.sub(r'[\s_]+\d+$', '', nombre).strip()

        if not nombre:
            continue

        # 1. Separar alias mediante guion bajo.
        # Cada alias es una palabra independiente.
        alias = nombre.split("_")

        # 2. Registrar sintagmas (nombres con espacios).
        # Se conserva el sintagma completo como entrada.
        if " " in nombre:
            if nombre not in mapa_sintagmas:
                mapa_sintagmas[nombre] = {
                    "codigos": [],
                    "tags": []
                }

            if codigo not in mapa_sintagmas[nombre]["codigos"]:
                mapa_sintagmas[nombre]["codigos"].append(codigo)
                mapa_sintagmas[nombre]["tags"].append(tag)

        # 3. Procesar cada alias individualmente.
        for item in alias:

            item = item.strip()

            if not item:
                continue

            # Si el alias contiene espacios, es un sintagma.
            # Se indexan sus palabras individuales.
            if item in conectores:
                palabras = [item]
            else:
                palabras = re.findall(
                    r"[^\W_]+",
                    item,
                    flags=re.UNICODE
                )

                palabras = [
                    p for p in palabras
                    if p not in conectores
                ]

            # 4. Guardar palabras en el mapa principal.
            for palabra in palabras:

                if not palabra:
                    continue

                if palabra not in mapa_pictogramas:
                    mapa_pictogramas[palabra] = {
                        "codigos": [],
                        "tags": []
                    }

                if codigo not in mapa_pictogramas[palabra]["codigos"]:
                    mapa_pictogramas[palabra]["codigos"].append(codigo)
                    mapa_pictogramas[palabra]["tags"].append(tag)


# Exportar JSON
with open("LSA_map.json", "w", encoding="utf-8") as f:
    json.dump(mapa_pictogramas, f, ensure_ascii=False, indent=2)

with open("LSA_sintagmas_map.json", "w", encoding="utf-8") as f:
    json.dump(mapa_sintagmas, f, ensure_ascii=False, indent=2)

print("¡JSONs de la fuente creados con éxito!")
print(f"Palabras indexadas: {len(mapa_pictogramas)}")
print(f"Sintagmas registrados: {len(mapa_sintagmas)}")
