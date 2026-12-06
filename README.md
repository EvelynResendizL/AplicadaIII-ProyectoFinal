# Clustering con mezclas de normales y el algoritmo EM

Proyecto de Estadística Aplicada III. Ilustramos cómo se usa un **modelo de mezcla de normales** (GMM, por sus siglas en inglés) para hacer clustering, con énfasis en el cómputo y la interpretación de resultados.

**Equipo:** Sofía Jiménez Salgado, Evelyn Montserrat Reséndiz Lara y Mauricia Peña López Ostolaza.

## La pregunta

Con datos de la marcha de niños con parálisis cerebral, ¿podemos identificar la severidad de daño derivado de la parálisis cerebral usando **velocidad, cadencia y flexión de rodilla**? Después comparamos esos grupos con el **GDI** (Gait Deviation Index), un puntaje de qué tan alterada está la marcha que **no entra al modelo**.

## Estructura

```
proyecto-gmm-marcha/
├── README.md
├── requirements.txt
├── datos/
│   ├── README.md          ← origen y descripción de los datos
│   ├── Fig2a-d.csv        ← archivo original (Kidziński et al., 2020)
│   ├── marcha_190.csv     ← 190 piernas, solo valores medidos
│   └── marcha_95.csv      ← 95 niños (promedio de ambas piernas)
├── codigo/
│   └── gmm_em.py          ← EM desde cero + selección por BIC + comparación
└── pagina/
    ├── index.html         ← página interactiva (se abre en el navegador)
    ├── plantilla.html     ← fuente de la página
    └── construir.py       ← genera index.html a partir de la plantilla
```

## Cómo correr el código

```bash
pip install -r requirements.txt
cd codigo
python gmm_em.py ../datos/marcha_95.csv \
    --vars speed cadence KneeFlex_maxExtension \
    --comparar GDI --cortes 70 80 90 --validar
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

## Limitaciones

- En `marcha_190.csv`, cada par de filas son la pierna izquierda y la derecha de una misma visita, así que no son independientes. Lo inferimos de la estructura del código original y de la similitud entre filas consecutivas (correlación de 0.99 en velocidad y cadencia).
- La flexión de rodilla es parte del cálculo del GDI, así que parte de la coincidencia entre los grupos y el GDI viene "de fábrica".
- Son datos del conjunto de prueba de un solo centro clínico.

## Referencias

- Kidziński, Ł., Yang, B., Hicks, J. L., Rajagopal, A., Delp, S. L. y Schwartz, M. H. (2020). Deep neural networks enable quantitative movement analysis using single-camera videos. *Nature Communications*, 11, 4054. https://doi.org/10.1038/s41467-020-17807-z
- Izenman, A. J. (2008). *Modern Multivariate Statistical Techniques*. Springer. Capítulo 12.
- Schwartz, M. H. y Rozumalski, A. (2008). The Gait Deviation Index: a new comprehensive index of gait pathology. *Gait & Posture*, 28(3), 351–357.
- Kass, R. E. y Raftery, A. E. (1995). Bayes factors. *Journal of the American Statistical Association*, 90(430), 773–795.
