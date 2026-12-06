"""
Descarga los datos de tiroides (UCI "Thyroid Disease", new-thyroid) y genera datos/tiroides.csv.

Fuente: copia en GitHub de jbrownlee/Datasets, idéntica a
https://archive.ics.uci.edu/ml/machine-learning-databases/thyroid-disease/new-thyroid.data
pero con la clase en la última columna en vez de la primera.

Uso (desde la raíz del repositorio):
    python datos/descargar_tiroides.py
"""
import io
import urllib.request
from pathlib import Path

import pandas as pd

URL = "https://raw.githubusercontent.com/jbrownlee/Datasets/master/new-thyroid.csv"
SALIDA = Path(__file__).resolve().parent / "tiroides.csv"

# Orden de columnas del archivo, según new-thyroid.names de UCI (atributos 2 a 6 y luego la clase).
COLUMNAS = [
    "T3_resina",    # prueba de captación de T3 por resina (%)
    "T4_total",     # tiroxina sérica total (desplazamiento isotópico)
    "T3_total",     # triyodotironina sérica total (radioinmunoensayo)
    "TSH_basal",    # hormona estimulante de la tiroides basal (radioinmunoensayo)
    "TSH_dif",      # máxima diferencia de TSH tras inyectar 200 µg de TRH, contra la basal
    "diagnostico",  # 1 = normal, 2 = hipertiroidismo, 3 = hipotiroidismo
]
# Conteos por clase que reporta UCI; sirven para verificar que la descarga es la correcta.
CONTEOS_ESPERADOS = {1: 150, 2: 35, 3: 30}


def descargar(url: str) -> str:
    with urllib.request.urlopen(url, timeout=30) as respuesta:
        return respuesta.read().decode("utf-8")


def leer(texto: str) -> pd.DataFrame:
    return pd.read_csv(io.StringIO(texto), header=None, names=COLUMNAS)


def verificar(datos: pd.DataFrame) -> None:
    """Falla con un mensaje claro si los datos no coinciden con la descripción de UCI."""
    if datos.isna().any().any():
        raise ValueError("Hay valores faltantes; UCI reporta que no hay ninguno.")
    conteos = datos["diagnostico"].value_counts().to_dict()
    if conteos != CONTEOS_ESPERADOS:
        raise ValueError(f"Conteos por clase {conteos}; se esperaban {CONTEOS_ESPERADOS}.")


def main() -> None:
    datos = leer(descargar(URL))
    verificar(datos)
    datos.to_csv(SALIDA, index=False)
    print(f"{SALIDA.name}: {len(datos)} filas, {len(COLUMNAS)} columnas")


if __name__ == "__main__":
    main()
