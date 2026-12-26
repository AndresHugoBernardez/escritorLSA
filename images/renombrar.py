
from pathlib import Path

# Carpeta donde están las imágenes PNG
CARPETA = Path(__file__).parent

# Contadores
genero = 0
internacional = 0
bariloche = 0
signos = 0
sin_cambios = 0
errores = 0


def transformar_genero(nombre):
    partes = nombre.split("_")
    resultado = []
    cambios = 0

    i = 0

    while i < len(partes):

        parte = partes[i]

        # Detectar estructura masculino_femenino:
        # abogado_a, doctor_a, amigo_a, etc.
        if parte and i + 1 < len(partes) and partes[i + 1] == "a":

            masculino = parte

            # Si termina en o, sustituimos o por a.
            # Si no termina en o, agregamos a.
            if masculino.endswith("o"):
                femenino = masculino[:-1] + "a"
            else:
                femenino = masculino + "a"

            resultado.append(masculino)
            resultado.append(femenino)

            cambios += 1
            i += 2

        else:
            resultado.append(parte)
            i += 1

    return "_".join(resultado), cambios


for archivo in CARPETA.iterdir():

    if not archivo.is_file() or archivo.suffix.lower() != ".png":
        continue

    nombre = archivo.stem
    nuevo = nombre

    # 1. Transformación de género
    nuevo, cambios_genero = transformar_genero(nuevo)
    genero += cambios_genero

    # 2. Internacional: (Int.) -> 2
    if nuevo.endswith(" (Int.)"):
        nuevo = nuevo[:-7] + " 2"
        internacional += 1

    # 3. Eliminar (Bariloche)
    if nuevo.endswith(" (Bariloche)"):
        nuevo = nuevo[:-12]
        bariloche += 1

    # 4. Eliminar signos de interrogación y exclamación
    nuevo_sin_signos = nuevo.translate(
        str.maketrans("", "", "¿?¡!")
    )

    if nuevo_sin_signos != nuevo:
        signos += sum(1 for c in nuevo if c in "¿?¡!")
        nuevo = nuevo_sin_signos

    # Si no hubo modificaciones
    if nuevo == nombre:
        sin_cambios += 1
        continue

    destino = archivo.with_name(nuevo + archivo.suffix)

    try:
        if destino.exists():
            print(f"OMITIDO (ya existe): {archivo.name}")
            errores += 1
            continue

        archivo.rename(destino)
        print(f"{archivo.name} ---> {destino.name}")

    except OSError as e:
        print(f"ERROR: {archivo.name}: {e}")
        errores += 1


# Resumen
print("\n========== RESUMEN ==========")
print(f"Cambios de género:       {genero}")
print(f"Internacionales (Int.):  {internacional}")
print(f"Eliminados (Bariloche):  {bariloche}")
print(f"Signos eliminados:       {signos}")
print(f"Sin modificaciones:      {sin_cambios}")
print(f"Errores / omitidos:      {errores}")
print("=============================")
