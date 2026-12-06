"""
Clustering con mezclas de normales: algoritmo EM desde cero.

Sigue el Algoritmo EM de Izenman (Tabla 12.11):
  1. Entrada: valor inicial psi(0) (k-medias, con varios arranques).
  2. Datos completos: D_obs = {x_i} observados, D_mis = {z_ik} faltantes.
  3. Iterar paso E y paso M.
  4. Parar cuando la log-verosimilitud converja.

Uso:
    python gmm_em.py ../datos/marcha_95.csv \
        --vars speed cadence KneeFlex_maxExtension --comparar GDI

    # comparar contra scikit-learn:
    python gmm_em.py ../datos/marcha_95.csv --vars speed cadence KneeFlex_maxExtension --validar
"""
import argparse

import numpy as np
import pandas as pd
from scipy.linalg import solve_triangular
from scipy.special import logsumexp

TIPOS = ["full", "tied", "diag", "spherical"]
NOMBRES_TIPO = {"full": "completa", "tied": "compartida",
                "diag": "diagonal", "spherical": "esférica"}


# --- Paso 1: Entrada ---
def estandarizar(X):
    media, desv = X.mean(axis=0), X.std(axis=0)
    return (X - media) / desv, media, desv


def k_medias(Z, K, rng, max_iter=100):
    """k-medias con arranque k-means++; regresa la etiqueta de cada punto."""
    n = len(Z)
    centros = [Z[rng.integers(n)]]
    while len(centros) < K:
        d2 = np.min([((Z - c) ** 2).sum(axis=1) for c in centros], axis=0)
        centros.append(Z[rng.choice(n, p=d2 / d2.sum())])
    centros = np.array(centros)
    for _ in range(max_iter):
        etiquetas = ((Z[:, None, :] - centros[None]) ** 2).sum(axis=2).argmin(axis=1)
        nuevos = np.array([Z[etiquetas == k].mean(axis=0) if np.any(etiquetas == k)
                           else centros[k] for k in range(K)])
        if np.allclose(nuevos, centros):
            break
        centros = nuevos
    return etiquetas
# --- fin Paso 1 ---


# --- Paso 2: Datos completos ---
# D_obs = Z (las variables medidas, n x r).
# D_mis = z_ik: indicadora de que el punto i viene del grupo k. Nunca se observa;
# el algoritmo solo trabaja con su valor esperado, gamma_ik = E[z_ik | x_i, psi].
def indicadoras(etiquetas, K):
    return np.eye(K)[etiquetas]
# --- fin Paso 2 ---


# --- Paso 3E: Paso E ---
def log_normal(Z, mu, Sigma):
    """log N(z | mu, Sigma) para cada fila de Z, usando la factorización de Cholesky."""
    r = Z.shape[1]
    L = np.linalg.cholesky(Sigma)                  # Sigma = L L^T, falla si es singular
    sol = solve_triangular(L, (Z - mu).T, lower=True)
    mahal = (sol ** 2).sum(axis=0)                 # forma cuadrática, O(n r^2)
    log_det = 2 * np.log(np.diag(L)).sum()
    return -0.5 * (r * np.log(2 * np.pi) + log_det + mahal)


def paso_E(Z, pi, mu, Sigma):
    K = len(pi)
    log_p = np.column_stack([np.log(pi[k]) + log_normal(Z, mu[k], Sigma[k])
                             for k in range(K)])
    log_f = logsumexp(log_p, axis=1)               # log f(x_i) de la mezcla
    gamma = np.exp(log_p - log_f[:, None])         # responsabilidades
    return gamma, log_f.sum()                      # gamma_ik y log-verosimilitud
# --- fin Paso 3E ---


# --- Paso 3M: Paso M ---
def paso_M(Z, gamma, tipo="full", reg_covar=1e-6):
    n, r = Z.shape
    Nk = gamma.sum(axis=0) + 1e-10                 # tamaño efectivo de cada grupo
    pi = Nk / n
    mu = (gamma.T @ Z) / Nk[:, None]               # promedios ponderados
    S = np.array([(gamma[:, k, None] * (Z - mu[k])).T @ (Z - mu[k]) / Nk[k]
                  for k in range(len(Nk))])        # covarianzas ponderadas
    if tipo == "tied":                             # una sola Sigma para todos
        S[:] = (Nk[:, None, None] * S).sum(axis=0) / n
    elif tipo == "diag":                           # elipses alineadas a los ejes
        S = np.array([np.diag(np.diag(s)) for s in S])
    elif tipo == "spherical":                      # círculos
        S = np.array([np.eye(r) * np.trace(s) / r for s in S])
    return pi, mu, S + reg_covar * np.eye(r)       # reg_covar evita Sigma singular
# --- fin Paso 3M ---


# --- Paso 4: Iterar y parar ---
def em(Z, K, tipo, rng, tol=1e-3, max_iter=100, reg_covar=1e-6):
    gamma = indicadoras(k_medias(Z, K, rng), K)    # psi(0) a partir de k-medias
    pi, mu, Sigma = paso_M(Z, gamma, tipo, reg_covar)
    n = len(Z)
    cota, historial, convergio = -np.inf, [], False
    for n_iter in range(1, max_iter + 1):
        previa = cota
        gamma, ell = paso_E(Z, pi, mu, Sigma)
        cota = ell / n                             # log-verosimilitud por observación
        historial.append(ell)
        pi, mu, Sigma = paso_M(Z, gamma, tipo, reg_covar)
        if abs(cota - previa) < tol:
            convergio = True
            break
    gamma, ell = paso_E(Z, pi, mu, Sigma)
    return dict(pi=pi, mu=mu, Sigma=Sigma, gamma=gamma, ell=ell,
                historial=historial, converged_=convergio, n_iter_=n_iter)


def ajustar(Z, K, tipo="full", n_init=10, semilla=0, **kw):
    """Corre EM desde n_init arranques y se queda con el de mayor log-verosimilitud."""
    rng = np.random.default_rng(semilla)
    return max((em(Z, K, tipo, rng, **kw) for _ in range(n_init)),
               key=lambda m: m["ell"])
# --- fin Paso 4 ---


# --- Paso 5: Elegir K y la forma de Sigma ---
def n_parametros(K, r, tipo):
    cov = {"full": K * r * (r + 1) / 2, "tied": r * (r + 1) / 2,
           "diag": K * r, "spherical": K}[tipo]
    return int((K - 1) + K * r + cov)


def bic(modelo, K, tipo, n, r):
    return -2 * modelo["ell"] + n_parametros(K, r, tipo) * np.log(n)


def tabla_bic(Z, Ks=range(1, 7), tipos=TIPOS, n_init=10, semilla=0):
    n, r = Z.shape
    filas, modelos = [], {}
    for tipo in tipos:
        for K in Ks:
            m = ajustar(Z, K, tipo, n_init, semilla)
            modelos[(K, tipo)] = m
            filas.append(dict(K=K, covarianza=tipo, BIC=bic(m, K, tipo, n, r)))
    return pd.DataFrame(filas), modelos
# --- fin Paso 5 ---


# --- Paso 6: Resultados ---
def resultados(modelo, media, desv, variables):
    gamma = modelo["gamma"]
    cluster = gamma.argmax(axis=1)                 # asignación dura
    incertidumbre = 1 - gamma.max(axis=1)
    perfiles = pd.DataFrame(modelo["mu"] * desv + media, columns=variables)
    perfiles.insert(0, "pi", modelo["pi"])
    perfiles.insert(1, "n", np.bincount(cluster, minlength=len(modelo["pi"])))
    return cluster, incertidumbre, perfiles
# --- fin Paso 6 ---


# --- Paso 7: Comparar con una variable externa ---
def rand_ajustado(a, b):
    """Índice de Rand ajustado (ARI) entre dos particiones."""
    from scipy.special import comb
    tabla = pd.crosstab(a, b).values
    suma = comb(tabla, 2).sum()
    filas, cols = comb(tabla.sum(axis=1), 2).sum(), comb(tabla.sum(axis=0), 2).sum()
    esperado = filas * cols / comb(tabla.sum(), 2)
    maximo = (filas + cols) / 2
    return (suma - esperado) / (maximo - esperado)


def comparar(cluster, externa, cortes=None):
    resumen = pd.DataFrame({"cluster": cluster, "externa": externa}) \
        .groupby("cluster")["externa"].agg(["count", "mean", "std"])
    if cortes is None:
        cortes = np.quantile(externa, [0.25, 0.5, 0.75])
    niveles = np.digitize(externa, cortes)         # 0, 1, 2, ... por intervalo
    return resumen, pd.crosstab(cluster, niveles), rand_ajustado(cluster, niveles)
# --- fin Paso 7 ---


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv")
    p.add_argument("--vars", nargs="+", required=True, help="variables para el clustering")
    p.add_argument("--comparar", help="variable externa (no entra al modelo)")
    p.add_argument("--cortes", nargs="+", type=float, help="cortes para los niveles de la variable externa")
    p.add_argument("--kmax", type=int, default=6)
    p.add_argument("--n_init", type=int, default=10)
    p.add_argument("--semilla", type=int, default=0)
    p.add_argument("--validar", action="store_true", help="comparar contra sklearn")
    a = p.parse_args()

    d = pd.read_csv(a.csv)
    columnas = a.vars + ([a.comparar] if a.comparar else [])
    d = d.dropna(subset=columnas)
    X = d[a.vars].values
    Z, media, desv = estandarizar(X)
    n, r = Z.shape
    print(f"Datos: {n} observaciones, {r} variables: {', '.join(a.vars)}")

    tabla, modelos = tabla_bic(Z, range(1, a.kmax + 1), n_init=a.n_init, semilla=a.semilla)
    print("\nBIC (menor es mejor):")
    print(tabla.pivot(index="K", columns="covarianza", values="BIC")[TIPOS].round(1))
    mejor = tabla.loc[tabla.BIC.idxmin()]
    K, tipo = int(mejor.K), mejor.covarianza
    m = modelos[(K, tipo)]
    print(f"\nModelo elegido: K = {K}, covarianza {NOMBRES_TIPO[tipo]}, "
          f"log L = {m['ell']:.2f}, converged_ = {m['converged_']}, n_iter_ = {m['n_iter_']}")

    cluster, incert, perfiles = resultados(m, media, desv, a.vars)
    print("\nPerfiles (unidades originales):")
    print(perfiles.round(2))
    print(f"\nObservaciones con asignación incierta (gamma máx < 0.8): {(incert > 0.2).sum()}")

    if a.comparar:
        resumen, cruce, ari = comparar(cluster, d[a.comparar].values, a.cortes)
        print(f"\n{a.comparar} por cluster:")
        print(resumen.round(2))
        print("\nTabla cruzada cluster x nivel:")
        print(cruce)
        print(f"ARI = {ari:.3f}")

    if a.validar:
        from sklearn.mixture import GaussianMixture
        g = GaussianMixture(K, covariance_type=tipo, n_init=a.n_init, random_state=0).fit(Z)
        print(f"\nsklearn: log L = {g.score(Z) * n:.2f}, BIC = {g.bic(Z):.1f}, "
              f"pi = {np.sort(g.weights_).round(3)}")
        print(f"nuestro: log L = {m['ell']:.2f}, BIC = {mejor.BIC:.1f}, "
              f"pi = {np.sort(m['pi']).round(3)}")


if __name__ == "__main__":
    main()
