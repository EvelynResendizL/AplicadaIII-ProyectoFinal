# Clustering con mezclas de normales y el algoritmo EM

Proyecto de Estadística Aplicada III. Ilustramos cómo se usa un **modelo de mezcla de normales** (GMM, por sus siglas en inglés) para hacer clustering, con énfasis en el cómputo y la interpretación de resultados.

**Equipo:** Sofía Jiménez Salgado, Evelyn Montserrat Reséndiz Lara y Mauricia Peña López Ostolaza.

## La pregunta

Con datos de la marcha de niños con parálisis cerebral, ¿podemos identificar la severidad de daño derivado de la parálisis cerebral usando **velocidad, cadencia y flexión de rodilla**? Después comparamos esos grupos con el **GDI** (Gait Deviation Index), un puntaje de qué tan alterada está la marcha que **no entra al modelo**.

Como contraste, agregamos un **segundo ejemplo con datos de tiroides** (UCI), donde los grupos sí existen y el diagnóstico es conocido, para mostrar cuándo el método funciona bien y cuándo no.

## Contexto de las bases

### Marcha en niños con parálisis cerebral

El estándar para el diagnóstico clínico de las patologías del movimiento es la captura óptica de movimiento en laboratorio (*laboratory-based optical motion capture*). Esta técnica se usa para diagnosticar, planear el tratamiento y dar seguimiento a sus resultados, pero su costo y el tiempo que requiere limitan su uso rutinario. Algunas métricas de la marcha, como la velocidad, la cadencia y el ángulo de flexión de la rodilla en su máxima extensión, forman parte del diagnóstico y de la planeación del tratamiento de la parálisis cerebral.

Usamos los datos publicados por Kidziński et al. (2020) de 95 niños con parálisis cerebral atendidos en el Gillette Children's Specialty Healthcare. Ellos usaron estos datos para entrenar redes neuronales que predicen las métricas a partir de video, es decir, un enfoque supervisado. Nuestro objetivo es otro: explorar si los niños se agrupan por sí solos según la severidad de su marcha, sin darle esa información al modelo. Para evaluarlo, comparamos los grupos con el *Gait Deviation Index* (GDI), que vale 100 para una marcha típica y disminuye 10 puntos por cada desviación estándar que la marcha se aleja de la normalidad.

### Función tiroidea

La glándula tiroides regula el metabolismo mediante las hormonas tiroxina (T4) y triyodotironina (T3), cuya producción es controlada por la hormona estimulante de la tiroides (TSH). Si la glándula produce una mayor cantidad de estas hormonas, se habla de hipertiroidismo, y si produce una menor cantidad, de hipotiroidismo. El diagnóstico se hace con análisis de sangre: en el hipertiroidismo la T4 y la T3 suben y la TSH baja, y en el hipotiroidismo ocurre lo contrario. La base que usamos (Coomans et al., 1983) contiene 215 pacientes con cinco de estas mediciones y su diagnóstico: normal (150), hipertiroidismo (35) o hipotiroidismo (30). Como el diagnóstico se basa en gran parte en estas mismas mediciones, se espera que los pacientes de cada diagnóstico formen grupos separados.

## Estructura

```
proyecto-gmm-marcha/
├── README.md
├── requirements.txt
├── datos/
│   ├── Fig2a-d.csv        ← archivo original (Kidziński et al., 2020)
│   ├── marcha_190.csv     ← 190 piernas, solo valores medidos
│   ├── marcha_95.csv      ← 95 niños (promedio de ambas piernas)
│   ├── tiroides.csv       ← 215 pacientes de tiroides (UCI), segundo ejemplo
│   └── descargar_tiroides.py ← descarga y genera tiroides.csv
├── codigo/
│   └── gmm_em.py          ← EM desde cero + selección por BIC + comparación
└── pagina/
    ├── index.html         ← página interactiva (se abre en el navegador)
    ├── plantilla.html     ← fuente de la página
    └── construir.py       ← genera index.html a partir de la plantilla
```

## Datos

### Marcha (ejemplo principal)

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

| Columna | Unidad | Significado |
|---|---|---|
| `speed` | m/s | Velocidad promedio al caminar |
| `cadence` | zancadas/s | Cadencia |
| `KneeFlex_maxExtension` | grados | Flexión de rodilla en su punto de máxima extensión; valores altos indican que la rodilla no se estira |
| `GDI` | puntos | Gait Deviation Index: 100 o más es una marcha sin alteraciones; cada 10 puntos menos es una desviación estándar más lejos |
| `nino` | — | Identificador de la visita (solo en `marcha_95.csv`) |

**Nota sobre los pares de filas.** El archivo original no trae columnas de paciente ni de lado. En el
código del repositorio, los datos se organizan por `videoid` y `side` (L/R), y cada par de filas
consecutivas tiene velocidad y cadencia casi iguales (correlación 0.99), pero GDI y flexión de rodilla
distintos. Por eso interpretamos que cada par corresponde a la pierna izquierda y la derecha de una
misma visita.

### Tiroides (segundo ejemplo)

`tiroides.csv` es la base *new-thyroid* de UCI ("Thyroid Disease"): 215 pacientes, 5 análisis de
laboratorio y el diagnóstico. Sirve como contraejemplo de la marcha: aquí los grupos sí existen.

- **Origen:** Coomans, D., Broeckaert, M., Jonckheer, M. y Massart, D. L. (1983). Donada a UCI por
  Stefan Aeberhard (1992).
- **Descarga:** `python datos/descargar_tiroides.py` (desde la raíz del repositorio). El script baja
  la copia de [jbrownlee/Datasets](https://raw.githubusercontent.com/jbrownlee/Datasets/master/new-thyroid.csv),
  le pone encabezados y verifica que no haya faltantes y que los conteos por clase sean los de UCI.
- **Verificación:** comparamos esa copia con `new-thyroid.data` del archivo de UCI: los valores son
  idénticos; la única diferencia es que UCI pone la clase en la primera columna y la copia en la última.
  Los nombres de las columnas salen de `new-thyroid.names` de UCI.

| Columna | Significado (según UCI) |
|---|---|
| `T3_resina` | Prueba de captación de T3 por resina (porcentaje) |
| `T4_total` | Tiroxina sérica total, medida por desplazamiento isotópico |
| `T3_total` | Triyodotironina sérica total, medida por radioinmunoensayo |
| `TSH_basal` | Hormona estimulante de la tiroides (TSH) basal, medida por radioinmunoensayo |
| `TSH_dif` | Máxima diferencia de TSH tras inyectar 200 µg de hormona liberadora de tirotropina (TRH), contra el valor basal. UCI la llama "absoluta", pero hay valores negativos |
| `diagnostico` | 1 = normal (150), 2 = hipertiroidismo (35), 3 = hipotiroidismo (30). Se basó en el expediente clínico completo, no solo en estos 5 análisis |

UCI no reporta las unidades de los análisis.

**Advertencia de UCI:** la descripción dice que hay "una ligera posibilidad" de que el orden de los
atributos esté mezclado. T4, T3 y TSH se comportan como se espera clínicamente (hiper: T4 y T3 altas,
TSH baja; hipo: T4 baja, TSH alta). En cambio, `T3_resina` sale más baja en hipertiroidismo (95 en
promedio) y más alta en hipotiroidismo (122), al revés de lo habitual para esta prueba. Lo dejamos con
el nombre de UCI, pero conviene no interpretar esa columna por sí sola.

## Cómo correr el código

```bash
pip install -r requirements.txt
cd codigo
python gmm_em.py ../datos/marcha_95.csv \
    --vars speed cadence KneeFlex_maxExtension \
    --comparar GDI --cortes 70 80 90 --validar
```

Segundo ejemplo (tiroides):

```bash
python datos/descargar_tiroides.py   # solo si falta datos/tiroides.csv
cd codigo
python gmm_em.py ../datos/tiroides.csv \
    --vars T3_resina T4_total T3_total TSH_basal TSH_dif \
    --comparar diagnostico --cortes 1.5 2.5 --validar
```

El script:

1. Estandariza las variables.
2. Ajusta el GMM con EM para K = 1, …, 6 y las cuatro formas de covarianza (completa, compartida, diagonal y esférica), con 10 arranques cada uno.
3. Elige el modelo con menor BIC.
4. Imprime los perfiles de cada grupo, las observaciones con asignación incierta y la comparación con la variable externa: promedios, tabla cruzada e índice de Rand ajustado (ARI).
5. Con `--validar`, compara contra `sklearn.mixture.GaussianMixture`.

## El algoritmo (Izenman, Tabla 12.11)

| Paso | En el código |
|---|---|
| 1. Entrada ψ⁽⁰⁾ | `estandarizar`, `k_medias`; se repite desde `n_init = 10` arranques y se queda el de mayor ℓ |
| 2. Datos completos | 𝒟_obs = {xᵢ}; 𝒟_mis = {zᵢₖ}, indicadoras de grupo que nunca se observan |
| 3. Paso E | `paso_E`: responsabilidades γᵢₖ con Cholesky de cada Σₖ |
| 3. Paso M | `paso_M`: promedios ponderados; `reg_covar = 1e-6` evita Σ singulares |
| 4. Parar | `em`: cuando la ganancia de ℓ por observación es menor que `tol = 1e-3`, o tras `max_iter = 100` iteraciones; se reportan `converged_` y `n_iter_` |

## La página interactiva

Abre `pagina/index.html` en cualquier navegador. Recorre los pasos del algoritmo sobre los datos: en cada paso, la gráfica muestra lo que pasa, aparece el pedazo de código que lo hace y una explicación de cómo interpretarlo.

- Funciona con **cualquier CSV**: en el paso 1, elige "Subir mi propio CSV", marca las variables del modelo y, si quieres, una variable de comparación.
- En el paso 1 también puedes elegir la base de **tiroides**; ya trae marcadas sus 5 variables y el diagnóstico como comparación (cortes 1.5 y 2.5).
- Con el botón **2D / 3D** puedes ver los datos y los elipsoides de cada normal en tres variables a la vez (se gira arrastrando). La vista 3D usa la librería Plotly, que se descarga al elegirla, así que necesita internet; la 2D funciona sin conexión.
- El algoritmo de la página es el mismo que el de `codigo/gmm_em.py` (escrito en JavaScript).
- Si cambias `gmm_em.py` o `plantilla.html`, regenera la página con `python pagina/construir.py`.

**Publicarla en GitHub Pages** (requiere repositorio público o GitHub Education): en Settings → Pages, elige la rama `main` y la carpeta `/ (root)`. La página quedará en `https://<usuario>.github.io/<repositorio>/pagina/`.

## Resultados principales (95 niños)

| Grupo | π | Velocidad (m/s) | Cadencia (zancadas/s) | Flexión de rodilla (°) | GDI promedio |
|---|---|---|---|---|---|
| Marcha general | 0.69 | 1.00 | 1.00 | 7.6 | 79.4 |
| Pasos rápidos | 0.15 | 1.05 | 1.29 | 10.9 | 77.8 |
| Rodilla muy flexionada | 0.09 | 0.87 | 0.95 | 33.6 | 66.5 |
| Marcha muy lenta | 0.06 | 0.41 | 0.57 | 6.0 | 69.0 |

- El BIC elige K = 4 con covarianza compartida (BIC 792.9), pero un solo grupo queda a menos de 3 puntos: **la evidencia de grupos es débil**.
- Los grupos de rodilla muy flexionada y marcha lenta tienen un GDI más bajo, aunque el modelo nunca vio el GDI. El ARI contra niveles de GDI es bajo (≈ 0.06): el grupo "general" contiene todos los niveles.

### Nota sobre máximos locales

Con K = 3 y covarianza compartida existe un máximo local poco frecuente (ℓ = −356.5, BIC 790.5) que solo se alcanza en ~1% de los arranques desde k-medias. Con más arranques podría ganarle a K = 4. Lo reportamos como ejemplo de que el EM converge a máximos locales y de que la elección de K aquí no es contundente.

## Segundo ejemplo: tiroides (215 pacientes)

Mismo procedimiento con los 5 análisis de sangre (ver la sección [Datos](#datos)). El diagnóstico (normal, hiper, hipo) **no entra al modelo**; se usa solo para comparar.

| Grupo | π | n | T4 total | T3 total | TSH basal | Cambio de TSH tras TRH | Diagnóstico real |
|---|---|---|---|---|---|---|---|
| Normal | 0.71 | 153 | 9.1 | 1.7 | 1.3 | 2.5 | 148 normal, 1 hiper, 4 hipo |
| Hipertiroidismo | 0.16 | 34 | 17.7 | 4.3 | 1.0 | 0.0 | 34 hiper |
| Hipotiroidismo (TSH muy alta) | 0.08 | 16 | 2.6 | 0.8 | 18.3 | 11.5 | 16 hipo |
| Hipotiroidismo (respuesta fuerte a TRH) | 0.05 | 12 | 5.6 | 1.5 | 7.3 | 29.2 | 10 hipo, 2 normal |

- El BIC elige K = 4 con covarianza diagonal (BIC 1178.0). El mejor modelo de un solo grupo queda ~1,615 puntos arriba: **la evidencia de grupos es abrumadora**, al contrario que en la marcha. Entre K = 3, 4 y 5 (diagonal) la diferencia es menor a 5 puntos, así que el número exacto de grupos no es contundente; con K = 3 los hipotiroideos quedan juntos.
- **ARI = 0.88** contra el diagnóstico (en la marcha fue ≈ 0.06). Si juntamos los dos grupos de hipotiroidismo, 208 de 215 pacientes (97%) caen en el grupo de su diagnóstico.
- 6 pacientes quedan con asignación incierta (γ máxima < 0.8).
- Contra `sklearn`: log L −471.4 (sklearn) contra −473.5 (nuestro), con los mismos pesos π. Ambos llegan prácticamente a la misma solución.
- En la página interactiva el BIC elige K = 5 diagonal (ARI 0.88): usa otra semilla y otro generador de números aleatorios, y esos modelos están a menos de 5 puntos de BIC. Es otro ejemplo de la nota sobre máximos locales.

## ¿Por qué falla en la marcha y funciona en la tiroides?

| | Marcha (95 niños) | Tiroides (215 pacientes) |
|---|---|---|
| Ventaja del mejor modelo sobre un solo grupo (BIC) | menos de 3 puntos: evidencia débil | ~1,615 puntos: evidencia abrumadora |
| ARI contra la variable externa | ≈ 0.06 (GDI) | 0.88 (diagnóstico) |
| Cómo se ven los datos | una nube principal con colas; los grupos se traslapan | nubes separadas, una por diagnóstico |
| ¿La variable externa se define con las variables del modelo? | solo en parte: el GDI usa muchos otros ángulos | en gran parte: el diagnóstico se basa sobre todo en estas hormonas |

**Marcha.** En este caso el modelo no recupera la severidad (ARI ≈ 0.06), y tiene sentido en el contexto clínico particular. Primero, el GDI también depende de los ángulos de la pelvis, la cadera, la rodilla y el tobillo a lo largo de todo el ciclo de la marcha. Segundo, la parálisis cerebral se manifiesta de formas distintas: un niño puede caminar lento, otro con la rodilla flexionada y otro con alteraciones en el tobillo o la cadera, y todos pueden tener el mismo GDI. De lo anterior, pareciera que los grupos del modelo más bien describen patrones de marcha, mas no reproducen los niveles de severidad.

**Tiroides.** Aquí el modelo sí recupera el diagnóstico (ARI = 0.88), y también tiene sentido clínico. El hipertiroidismo y el hipotiroidismo mueven las hormonas en direcciones opuestas (T4 y T3 altas con TSH baja, o T4 baja con TSH alta), así que cada diagnóstico ocupa su propia región del espacio y una mezcla de normales la encuentra sin ver la etiqueta. El modelo incluso separa a los pacientes con hipotiroidismo en dos grupos (TSH muy alta, o respuesta fuerte a la TRH): son variantes del mismo diagnóstico, no errores. Como el diagnóstico se basa en gran parte en estas mismas mediciones, parte de la coincidencia viene "de fábrica" (ver Limitaciones).

**En resumen:** el GMM recupera una clasificación cuando esa clasificación corresponde a regiones separadas en las variables que usa el modelo. Si la variable externa depende de información que el modelo no ve, o si una misma categoría se manifiesta de formas distintas, los grupos describen otra cosa (aquí, patrones de marcha) y no la variable que queríamos reproducir.

## Limitaciones

- En `marcha_190.csv`, cada par de filas son la pierna izquierda y la derecha de una misma visita, así que no son independientes. Lo inferimos de la estructura del código original y de la similitud entre filas consecutivas (correlación de 0.99 en velocidad y cadencia).
- La flexión de rodilla es parte del cálculo del GDI, así que parte de la coincidencia entre los grupos y el GDI viene "de fábrica".
- Son datos del conjunto de prueba de un solo centro clínico.
- Tiroides: el diagnóstico se hizo con el expediente completo, pero depende en gran parte de estos mismos análisis, así que el ARI alto también tiene algo de "de fábrica". Además, UCI advierte que el orden de los atributos podría estar mezclado (ver la sección [Datos](#datos)).

## Referencias

- Kidziński, Ł., Yang, B., Hicks, J. L., Rajagopal, A., Delp, S. L. y Schwartz, M. H. (2020). Deep neural networks enable quantitative movement analysis using single-camera videos. *Nature Communications*, 11, 4054. https://doi.org/10.1038/s41467-020-17807-z
- Izenman, A. J. (2008). *Modern Multivariate Statistical Techniques*. Springer. Capítulo 12.
- Schwartz, M. H. y Rozumalski, A. (2008). The Gait Deviation Index: a new comprehensive index of gait pathology. *Gait & Posture*, 28(3), 351–357.
- Kass, R. E. y Raftery, A. E. (1995). Bayes factors. *Journal of the American Statistical Association*, 90(430), 773–795.
- Coomans, D., Broeckaert, M., Jonckheer, M. y Massart, D. L. (1983). Comparison of multivariate discriminant techniques for clinical data – Application to the thyroid functional state. *Methods of Information in Medicine*, 22, 93–101. Datos: UCI Machine Learning Repository, "Thyroid Disease" (new-thyroid).
