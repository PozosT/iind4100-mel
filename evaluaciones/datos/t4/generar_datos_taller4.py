"""
Taller 4 · IIND-4100 · Yubarta Pacífico S.A.S. (Bahía Solano, Chocó)
Generación de los datos del taller: bloques 1 a 3.

Corre solo, sin archivos de entrada:   python generar_datos_taller4.py
Deja en memoria tres tablas (salidas, reciente, censo) e imprime el
control de generación.
"""
import numpy as np
import pandas as pd


def generar_salidas(semilla, n_salidas):
    """Un registro de salidas de avistamiento con el mecanismo del taller."""
    rng = np.random.default_rng(semilla)

    # 1) El calendario: la temporada dura 16 semanas; las semanas 5 a 12
    #    son la temporada plena
    semana = rng.integers(1, 17, n_salidas)
    plena = ((semana >= 5) & (semana <= 12)).astype(int)

    # 2) El mar y el plan de la salida, conocidos antes de zarpar
    oleaje_m = np.clip(rng.normal(1.0, 0.35, n_salidas), 0.2, 2.2)   # pronóstico de ola (m)
    prob_lluvia = 1 / (1 + np.exp(-(-0.8 + 1.5 * (oleaje_m - 1.0))))
    lluvia = rng.binomial(1, prob_lluvia)                            # 1 = llueve al zarpar
    horas = rng.choice([2.0, 3.0, 4.0], n_salidas, p=[0.3, 0.5, 0.2])  # duración del recorrido

    # 3) El hidrófono: un sorteo antes de cada salida decide si se lleva
    hidrofono = rng.binomial(1, 0.5, n_salidas)

    # 4) El avistamiento (1 = se vio al menos una ballena)
    logit = (0.30 + 1.60 * plena - 1.80 * (oleaje_m - 1.0)
             + 0.50 * (horas - 3.0) + 1.00 * hidrofono + 0.00 * lluvia)
    prob = 1 / (1 + np.exp(-logit))
    avistamiento = rng.binomial(1, prob)

    return pd.DataFrame({
        "salida": np.arange(1, n_salidas + 1),
        "semana": semana,
        "plena": plena,
        "oleaje_m": oleaje_m,
        "lluvia": lluvia,
        "horas": horas,
        "hidrofono": hidrofono,
        "avistamiento": avistamiento,
    })


def generar_censo(semilla, n_jornadas):
    """El censo desde tierra: cada jornada, un observador en cada mirador."""
    rng = np.random.default_rng(semilla)
    n = 2 * n_jornadas

    # 1) La jornada y el mirador (0 = norte, 1 = sur)
    jornada = np.repeat(np.arange(1, n_jornadas + 1), 2)
    sur = np.tile([0, 1], n_jornadas)
    semana = np.repeat(rng.integers(1, 17, n_jornadas), 2)
    plena = ((semana >= 5) & (semana <= 12)).astype(int)
    oleaje_m = np.repeat(np.clip(rng.normal(1.0, 0.35, n_jornadas), 0.2, 2.2), 2)

    # 2) Las horas de observación: el mirador del norte queda junto al
    #    muelle y se atiende más tiempo
    horas_obs = np.where(sur == 1, rng.uniform(2.5, 4.5, n), rng.uniform(5.0, 8.0, n))
    horas_obs = np.round(horas_obs, 1)

    # 3) El conteo: la tasa de cada fila varía por condiciones de ese mirador
    #    en esa jornada que no se registran (la visibilidad, por ejemplo); un
    #    multiplicador propio de cada fila, de media 1 y varianza 0.5, la recoge
    tasa_hora = np.exp(0.20 + 0.00 * sur + 0.70 * plena - 0.50 * (oleaje_m - 1.0))
    multiplicador = rng.gamma(shape=2.0, scale=0.5, size=n)
    ballenas = rng.poisson(horas_obs * tasa_hora * multiplicador)

    return pd.DataFrame({
        "jornada": jornada,
        "mirador": np.where(sur == 1, "sur", "norte"),
        "sur": sur,
        "semana": semana,
        "plena": plena,
        "oleaje_m": oleaje_m,
        "horas_obs": horas_obs,
        "ballenas": ballenas,
    })


# ---------------------------------------------------------------------
# Bloques 1 a 3
# ---------------------------------------------------------------------
salidas = generar_salidas(4404, n_salidas=900)    # bloque 1: las dos temporadas anteriores
reciente = generar_salidas(4405, n_salidas=450)   # bloque 2: la temporada más reciente
censo = generar_censo(4408, n_jornadas=100)       # bloque 3: el censo desde los dos miradores

# ---------------------------------------------------------------------
# Control de generación
# ---------------------------------------------------------------------
print("Control de generación")
for nombre, tabla in [("salidas", salidas), ("reciente", reciente)]:
    print(f"{nombre:9s} filas {len(tabla):4d}  avistamiento {tabla['avistamiento'].mean():.4f}  "
          f"hidrofono {tabla['hidrofono'].mean():.4f}  oleaje {tabla['oleaje_m'].mean():.4f}  "
          f"horas {tabla['horas'].mean():.4f}")
print(f"censo     filas {len(censo):4d}  ballenas {censo['ballenas'].mean():.4f}  "
      f"horas_obs {censo['horas_obs'].mean():.4f}  oleaje {censo['oleaje_m'].mean():.4f}")
