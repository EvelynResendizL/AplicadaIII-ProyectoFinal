# Datos

Todos los archivos vienen de `training/figures/fig_data/Fig2a-d.csv` del repositorio
[stanfordnmbl/mobile-gaitlab](https://github.com/stanfordnmbl/mobile-gaitlab) (licencia Apache 2.0),
que acompaña a Kidziński et al. (2020), *Nature Communications* 11:4054.

Son los datos del **conjunto de prueba** de la Figura 3a–d del artículo: pacientes con parálisis
cerebral atendidos en Gillette Children's Specialty Healthcare. Las métricas se midieron con captura
óptica de movimiento en laboratorio.

| Archivo | Filas | Descripción |
|---|---|---|
| `Fig2a-d.csv` | 190 | Original: valores medidos y predicciones del modelo (`*_pred_corrected`) |
| `marcha_190.csv` | 190 | Solo valores medidos; una fila por pierna |
| `marcha_95.csv` | 95 | Promedio de cada par de filas (pierna izquierda y derecha); una fila por visita |

## Variables

| Columna | Unidad | Significado |
|---|---|---|
| `speed` | m/s | Velocidad promedio al caminar |
| `cadence` | zancadas/s | Cadencia |
| `KneeFlex_maxExtension` | grados | Flexión de rodilla en su punto de máxima extensión; valores altos indican que la rodilla no se estira |
| `GDI` | puntos | Gait Deviation Index: 100 o más es una marcha sin alteraciones; cada 10 puntos menos es una desviación estándar más lejos |
| `nino` | — | Identificador de la visita (solo en `marcha_95.csv`) |

## Nota sobre los pares de filas

El archivo original no trae columnas de paciente ni de lado. En el código del repositorio, los datos
se organizan por `videoid` y `side` (L/R), y cada par de filas consecutivas tiene velocidad y cadencia
casi iguales (correlación 0.99), pero GDI y flexión de rodilla distintos. Por eso interpretamos que cada
par corresponde a la pierna izquierda y la derecha de una misma visita.
