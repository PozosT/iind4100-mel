"""
Taller 3 · IIND-4100 · Separaciones del Caribe S.A.S. (Mamonal, Cartagena)
Generación de los datos del taller: bloques 1 a 4.

Corre solo, sin archivos de entrada:   python generar_datos_taller3.py
Deja en memoria tres tablas (registro, nuevos, anterior) y los pliegues de
validación, e imprime el control de generación.
"""
import numpy as np
import pandas as pd

# ---------------------------------------------------------------------
# El perfil base de la columna: plato 1 = cima, plato 30 = fondo
# ---------------------------------------------------------------------
PLATOS = np.arange(1, 31)
FORMA = 1 / (1 + np.exp(-(PLATOS - 15) / 5))
PERFIL = 69 + 29 * (FORMA - FORMA[0]) / (FORMA[-1] - FORMA[0])   # °C, de 69 a 98
PENDIENTE = np.gradient(PERFIL)   # °C que cambia el perfil de un plato al siguiente


def generar_registro(semilla, n_cargas, lotes_por_carga):
    """Un registro de lotes con el mecanismo de la columna.

    Las variables marcadas «no se registra» existen en el proceso pero no
    llegan a la tabla."""
    rng = np.random.default_rng(semilla)
    n = n_cargas * lotes_por_carga

    # 1) La carga: el laboratorio la analiza una vez, al recibir el tanque
    pesado_c = rng.normal(45, 4, n_cargas)                    # % de heptano
    densidad_c = 0.6659 + 0.000247 * (pesado_c - 45) + rng.normal(0, 0.0008, n_cargas)  # g/mL
    aromaticos_c = rng.normal(1.5, 0.4, n_cargas)             # % en masa
    azufre_c = 5 + 4 * (aromaticos_c - 1.5) + rng.normal(0, 1.5, n_cargas)  # ppm
    agua_c = rng.normal(120, 30, n_cargas)                    # ppm
    benceno_c = 40 + 30 * (aromaticos_c - 1.5) + rng.normal(0, 15, n_cargas)  # ppm
    olefinas_c = rng.normal(0.8, 0.3, n_cargas)               # % en masa
    bromo_c = 50 + 30 * (olefinas_c - 0.8) + rng.normal(0, 10, n_cargas)  # índice de bromo, mg/100 g
    color_c = rng.normal(15, 5, n_cargas)                     # unidades APHA
    cloruros_c = rng.normal(2, 0.6, n_cargas)                 # ppm
    residuo_c = rng.normal(3, 1, n_cargas)                    # residuo no volátil, mg/100 mL
    u_c = rng.normal(0, 40, n_cargas)    # isómeros y trazas sin analizar (ppm); no se registra

    # cada lote hereda los valores de su carga
    carga = np.repeat(np.arange(1, n_cargas + 1), lotes_por_carga)
    pesado = pesado_c[carga - 1]

    # 2) La operación del lote
    reflujo = 2.2 + 0.04 * (pesado - 45) + rng.normal(0, 0.25, n)   # relación de reflujo
    alimentacion = rng.normal(5000, 300, n)                         # kg/h
    temp_alim = rng.normal(78, 2, n)                                # °C
    presion = rng.normal(105, 1.2, n)                               # kPa
    vapor = (1500 + 550 * (reflujo - 2.2) + 0.25 * (alimentacion - 5000)
             + rng.normal(0, 50, n))                                # kg/h al rehervidor
    temp_ambiente = rng.normal(30, 1.5, n)                          # °C

    # 3) El perfil de temperaturas del lote
    frente = rng.normal(0, 1, n)    # corrimiento del frente de composición (platos); no se registra
    desvio_superior = 0.15 * (temp_ambiente - 30) + rng.normal(0, 1.2, n)
    # desvio_superior: pérdidas de calor de la sección superior (°C); no se registra
    temperaturas = np.zeros((n, 30))
    suave = rng.normal(0, 0.5, n)   # ruido que cambia despacio de un plato al siguiente
    for k in range(30):             # k = 0 es el plato 1
        if k > 0:
            suave = 0.85 * suave + np.sqrt(1 - 0.85**2) * rng.normal(0, 0.5, n)
        temperaturas[:, k] = (PERFIL[k]
                              - 2.0 * np.exp(-k / 10) * (reflujo - 2.2)
                              + 0.15 * (pesado - 45)
                              + 0.25 * (presion - 105)
                              + PENDIENTE[k] * frente
                              + suave
                              + rng.normal(0, 0.15, n))
        if k < 12:                  # platos 1 a 12: la sección superior
            temperaturas[:, k] = temperaturas[:, k] + desvio_superior
    T06r = temperaturas[:, 5] + rng.normal(0, 0.10, n)   # termómetro de respaldo del plato 6

    # 4) La impureza del destilado (ppm de heptano)
    desvio_platos_4a8 = temperaturas[:, 3:8] - PERFIL[3:8]
    impureza = (600 + 12 * desvio_platos_4a8.sum(axis=1)
                - 150 * (reflujo - 2.2) + 5 * (pesado - 45)
                + u_c[carga - 1] + rng.normal(0, 30, n))

    # 5) La tabla del registro
    tabla = pd.DataFrame({
        "carga": carga,
        "lote": np.arange(1, n + 1),
        "pesado_alim": pesado,
        "densidad_alim": densidad_c[carga - 1],
        "aromaticos_pct": aromaticos_c[carga - 1],
        "azufre_ppm": azufre_c[carga - 1],
        "agua_alim_ppm": agua_c[carga - 1],
        "benceno_ppm": benceno_c[carga - 1],
        "olefinas_pct": olefinas_c[carga - 1],
        "indice_bromo": bromo_c[carga - 1],
        "color_apha": color_c[carga - 1],
        "cloruros_ppm": cloruros_c[carga - 1],
        "residuo_mg100ml": residuo_c[carga - 1],
        "reflujo": reflujo,
        "alimentacion_kgh": alimentacion,
        "temp_alim": temp_alim,
        "presion_cima_kpa": presion,
        "vapor_kgh": vapor,
        "temp_ambiente": temp_ambiente,
    })
    for k in range(30):
        tabla[f"T{k + 1:02d}"] = temperaturas[:, k]
        if k == 5:
            tabla["T06r"] = T06r
    tabla["impureza_ppm"] = impureza
    return tabla


# ---------------------------------------------------------------------
# Bloques 1 a 3: los tres registros
# ---------------------------------------------------------------------
registro = generar_registro(4300, n_cargas=16, lotes_por_carga=5)   # bloque 1: entrenamiento
nuevos = generar_registro(4301, n_cargas=200, lotes_por_carga=5)    # bloque 2: cargas nuevas
anterior = generar_registro(4302, n_cargas=16, lotes_por_carga=5)   # bloque 3: año anterior

# ---------------------------------------------------------------------
# Bloque 4: pliegues de validación
# ---------------------------------------------------------------------
rng_pliegues = np.random.default_rng(4303)
pliegue_azar = rng_pliegues.permutation(np.arange(len(registro)) % 5) + 1   # 5 pliegues de 16 lotes
pliegue_carga = (registro["carga"].to_numpy() - 1) // 2 + 1                 # 8 pliegues de 2 cargas
pliegue_carga_anterior = (anterior["carga"].to_numpy() - 1) // 2 + 1        # lo mismo en el bloque 3

# ---------------------------------------------------------------------
# Control de generación
# ---------------------------------------------------------------------
print("Control de generación")
for nombre, tabla in [("registro", registro), ("nuevos", nuevos), ("anterior", anterior)]:
    print(f"{nombre:9s} lotes {len(tabla):5d}  cargas {tabla['carga'].nunique():4d}  "
          f"media impureza {tabla['impureza_ppm'].mean():.4f}  "
          f"media T06 {tabla['T06'].mean():.4f}  media reflujo {tabla['reflujo'].mean():.4f}")
print("lotes por pliegue al azar:", np.bincount(pliegue_azar)[1:])
print("lotes por pliegue por carga:", np.bincount(pliegue_carga)[1:])
print("primeros diez pliegues al azar:", pliegue_azar[:10])
