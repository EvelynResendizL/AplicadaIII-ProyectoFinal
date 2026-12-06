# Datos

Los archivos de marcha vienen de `training/figures/fig_data/Fig2a-d.csv` del repositorio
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

## Tiroides (segundo ejemplo)

`tiroides.csv` es la base *new-thyroid* de UCI ("Thyroid Disease"): 215 pacientes, 5 análisis de
laboratorio y el diagnóstico. Sirve como contraejemplo de la marcha: aquí los grupos sí existen.

- **Origen:** Coomans, D., Broeckaert, M., Jonckheer, M. y Massart, D. L. (1983). Comparison of
  multivariate discriminant techniques for clinical data – Application to the thyroid functional
  state. *Methods of Information in Medicine*, 22, 93–101. Donada a UCI por Stefan Aeberhard (1992).
- **Descarga:** `python datos/descargar_tiroides.py` (desde la raíz del repositorio). El script baja
  la copia de [jbrownlee/Datasets](https://raw.githubusercontent.com/jbrownlee/Datasets/master/new-thyroid.csv),
  le pone encabezados y verifica que no haya faltantes y que los conteos por clase sean los de UCI.
- **Verificación:** comparamos esa copia con `new-thyroid.data` del archivo de UCI: los valores son
  idénticos; la única diferencia es que UCI pone la clase en la primera columna y la copia en la última.
  Los nombres de las columnas salen de `new-thyroid.names` de UCI.

| Archivo | Filas | Descripción |
|---|---|---|
| `tiroides.csv` | 215 | Una fila por paciente; sin valores faltantes |
| `descargar_tiroides.py` | — | Genera `tiroides.csv` |

| Columna | Significado (según UCI) |
|---|---|
| `T3_resina` | Prueba de captación de T3 por resina (porcentaje) |
| `T4_total` | Tiroxina sérica total, medida por desplazamiento isotópico |
| `T3_total` | Triyodotironina sérica total, medida por radioinmunoensayo |
| `TSH_basal` | Hormona estimulante de la tiroides (TSH) basal, medida por radioinmunoensayo |
| `TSH_dif` | Máxima diferencia absoluta de TSH tras inyectar 200 µg de hormona liberadora de tirotropina (TRH), contra el valor basal |
| `diagnostico` | 1 = normal (150), 2 = hipertiroidismo (35), 3 = hipotiroidismo (30). Se basó en el expediente clínico completo, no solo en estos 5 análisis |

UCI no reporta las unidades de los análisis.

**Advertencia de UCI:** la descripción dice que hay "una ligera posibilidad" de que el orden de los
atributos esté mezclado. T4, T3 y TSH se comportan como se espera clínicamente (hiper: T4 y T3 altas,
TSH baja; hipo: T4 baja, TSH alta). En cambio, `T3_resina` sale más baja en hipertiroidismo (95 en
promedio) y más alta en hipotiroidismo (122), al revés de lo habitual para esta prueba. Lo dejamos con
el nombre de UCI, pero conviene no interpretar esa columna por sí sola.
