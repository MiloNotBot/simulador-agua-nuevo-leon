# -*- coding: utf-8 -*-
"""
SIMULADOR DE CONSUMO Y AHORRO DE AGUA - NUEVO LEON
Interfaz web educativa con Streamlit.

Uso:  python app.py
"""

from __future__ import annotations

import importlib, os, subprocess, sys

DEPENDENCIAS = {
    "streamlit": "streamlit>=1.35",
    "numpy":     "numpy>=1.24",
    "pandas":    "pandas>=2.0",
    "plotly":    "plotly>=5.18",
    "reportlab": "reportlab>=4.0",
}

def _modulo_disponible(nombre):
    try:
        importlib.import_module(nombre)
        return True
    except ImportError:
        return False

def _instalar(paquete):
    base = [sys.executable, "-m", "pip", "install", "--quiet", "--disable-pip-version-check"]
    for cmd in (base + [paquete], base + ["--user", paquete], base + ["--break-system-packages", paquete]):
        try:
            subprocess.check_call(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            importlib.invalidate_caches()
            return True
        except (subprocess.CalledProcessError, FileNotFoundError, PermissionError):
            continue
    return False

def verificar_e_instalar_dependencias():
    faltantes = [s for m, s in DEPENDENCIAS.items() if not _modulo_disponible(m)]
    if not faltantes:
        return
    print(f"Instalando dependencias faltantes: {', '.join(faltantes)}")
    for spec in faltantes:
        print(f"  -> {spec} ...")
        if not _instalar(spec):
            sys.stderr.write(f"\nNo se pudo instalar {spec}.\n")
            sys.exit(1)

verificar_e_instalar_dependencias()

import io, math, random
from datetime import datetime
from html import escape
from typing import Any

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

if __name__ == "__main__":
    from streamlit import runtime as _st_runtime
    if not _st_runtime.exists():
        from streamlit.web import cli as _stcli
        print("=" * 60)
        print("Iniciando AquaData...")
        print("Abre en tu navegador: http://localhost:8501")
        print("=" * 60)
        sys.argv = ["streamlit", "run", os.path.abspath(__file__)]
        sys.exit(_stcli.main())

st.set_page_config(
    page_title="AquaData | Simulador de agua",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: linear-gradient(180deg, #f4f9ff 0%, #f8fcfa 100%); }
h1 { color: #075985; font-weight: 800; letter-spacing: -0.04em; }
h2 { color: #075985; font-weight: 750; border-bottom: 2px solid #bae6fd; padding-bottom: .35rem; }
h3 { color: #166534; font-weight: 700; }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #e0f2fe 0%, #ecfdf5 100%); }
.hero {
    padding: 1.4rem 1.6rem; border-radius: 22px;
    background: linear-gradient(120deg, #075985 0%, #0284c7 52%, #16a34a 100%);
    color: white; margin-bottom: 1.2rem; box-shadow: 0 12px 35px rgba(2,132,199,.18);
}
.hero h1 { color: white; margin: 0; font-size: 2.35rem; }
.hero p { color: #e0f2fe; margin: .45rem 0 0 0; font-size: 1rem; }
footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ============================== TARIFA SADM ==============================
FUENTE_TARIFA = "https://sadm.gob.mx"
FECHA_TARIFA = "noviembre de 2026"
CARGO_FIJO_0_6 = 76.20
CARGO_FIJO_7_10 = 90.65
CARGO_FIJO_11_MAS = 104.78
CARGO_ADICIONAL_MAYOR_200 = 133.35

VALORES_BASE_TEXTO = """
0 2.66 5.34 8.00 10.67 13.34 16.01 40.00 61.01 81.97 102.86
173.21 202.60 231.95 261.25 290.60 328.24 352.98 377.75 402.38 427.05
478.59 530.10 606.74 660.56 714.64 804.05 864.28 924.36 984.26 1086.15
1150.06 1213.77 1277.47 1341.12 1512.97 1588.16 1662.74 1737.52 1812.79 1888.04
1969.06 2050.28 2132.06 2213.09 2295.35 2383.07 2471.14 2559.60 2648.18 2736.48
2829.27 2921.92 3013.75 3105.91 3198.68 3294.93 3391.73 3487.32 3584.71 3681.10
3782.13 3882.41 3983.03 4084.67 4184.85 4285.72 4385.92 4486.00 4587.32 4688.32
4793.45 4897.95 5002.45 5107.71 5212.34 5316.44 5422.33 5526.21 5632.54 5737.40
5844.50 5954.65 6064.30 6174.45 6283.87 6394.16 6502.68 6612.94 6721.66 6832.53
6946.61 7060.24 7175.14 7288.90 7402.12 7518.64 7631.54 7746.71 7860.15 8828.44
8916.72 9005.00 9093.29 9181.58 9269.85 9358.14 9446.43 9534.70 9623.00 9711.28
9799.56 9887.85 9976.13 10064.42 10152.70 10240.99 10329.27 10417.55 10505.84 10594.12
10682.41 10770.69 10858.98 10947.26 11035.54 14662.86 14779.23 14895.60 15011.98 15128.34
15244.72 15361.09 15477.46 15593.83 15710.20 15826.58 15942.95 16059.33 16175.70 16292.06
16408.44 16524.81 16641.19 16757.55 16873.92 16990.30 17106.66 17223.04 17339.41 17455.79
22144.99 22291.65 22438.31 22584.96 22731.61 22878.27 23024.93 23171.59 23318.24 23464.89
23611.54 23758.20 23904.86 24051.51 24198.17 24344.83 24491.49 24638.13 24784.79 24931.45
25078.11 25224.76 25371.41 25518.08 25664.73 25811.38 25958.03 26104.69 26251.35 26398.01
26544.66 26691.32 26837.97 26984.63 27131.28 27277.94 27424.60 27571.25 27717.91 27864.55
28011.21 28157.87 28304.53 28451.18 28597.84 28744.50 28891.15 29037.80 29184.46 29331.12
"""
VALORES_BASE = [float(x) for x in VALORES_BASE_TEXTO.split()]
if len(VALORES_BASE) != 201:
    raise ValueError(f"La tabla de tarifa debe tener 201 datos y tiene {len(VALORES_BASE)}.")

# ============================== UTILIDADES ==============================
def formato_numero(valor, decimales=2):
    try:
        if valor is None or (isinstance(valor, float) and not math.isfinite(valor)):
            return "-"
        return f"{float(valor):,.{decimales}f}"
    except (TypeError, ValueError):
        return str(valor)

def pesos(valor):
    return "$" + formato_numero(valor, 2)

def parsear_lista(texto, etiqueta):
    if not texto or not texto.strip():
        return []
    partes = [p.strip() for p in texto.replace(";", ",").split(",") if p.strip()]
    try:
        valores = [float(p) for p in partes]
    except ValueError as exc:
        raise ValueError(f"{etiqueta}: escribe solo numeros separados por coma.") from exc
    if not all(math.isfinite(v) for v in valores):
        raise ValueError(f"{etiqueta}: sin valores infinitos.")
    return valores

# ============================== TARIFA ==============================
def cargo_fijo(consumo_entero):
    if consumo_entero <= 6: return CARGO_FIJO_0_6
    if consumo_entero <= 10: return CARGO_FIJO_7_10
    return CARGO_FIJO_11_MAS

def tarifa_sadm_discreta(consumo_m3):
    n = max(0, int(math.floor(float(consumo_m3) + 0.5)))
    if n <= 200:
        valor_consumo = VALORES_BASE[n]
    else:
        valor_consumo = VALORES_BASE[200] + (n - 200) * CARGO_ADICIONAL_MAYOR_200
    return valor_consumo + cargo_fijo(n)

def tarifa_sadm_continua(consumo_m3):
    v = max(0.0, float(consumo_m3))
    if v >= 200:
        return VALORES_BASE[200] + (v - 200) * CARGO_ADICIONAL_MAYOR_200 + CARGO_FIJO_11_MAS
    inferior, superior = int(math.floor(v)), int(math.ceil(v))
    if inferior == superior:
        return tarifa_sadm_discreta(float(inferior))
    fraccion = v - inferior
    return tarifa_sadm_discreta(float(inferior)) + fraccion * (
        tarifa_sadm_discreta(float(superior)) - tarifa_sadm_discreta(float(inferior))
    )

# ============================== METODOS NUMERICOS ==============================
def diferencias_divididas(xs, ys):
    if len(xs) != len(ys) or len(xs) < 2:
        raise ValueError("Interpolacion requiere al menos dos pares de datos.")
    if len(set(xs)) != len(xs):
        raise ValueError("Los valores de x no pueden repetirse.")
    tabla = np.array(ys, dtype=float)
    coeficientes = [float(tabla[0])]
    for orden in range(1, len(xs)):
        tabla = (tabla[1:] - tabla[:-1]) / (np.array(xs[orden:]) - np.array(xs[:-orden]))
        coeficientes.append(float(tabla[0]))
    return coeficientes

def evaluar_newton(xs, coeficientes, x):
    resultado = coeficientes[-1]
    for i in range(len(coeficientes) - 2, -1, -1):
        resultado = coeficientes[i] + (x - xs[i]) * resultado
    return float(resultado)

def simpson_13(tasas, intervalo_dias=30.0):
    if len(tasas) < 3 or len(tasas) % 2 == 0:
        raise ValueError("Simpson 1/3 requiere un numero impar de puntos.")
    if not all(math.isfinite(float(y)) and float(y) >= 0 for y in tasas):
        raise ValueError("Las tasas deben ser finitas no negativas.")
    n = len(tasas) - 1
    h = intervalo_dias / n
    suma = float(tasas[0]) + float(tasas[-1])
    for i in range(1, n):
        suma += (4 if i % 2 else 2) * float(tasas[i])
    return h * suma / 3

def biseccion_tarifa(presupuesto, limite=500.0, tolerancia=1e-5, max_iter=120):
    if presupuesto < tarifa_sadm_continua(0):
        return 0.0, [], "El presupuesto es menor que el cargo minimo."
    if presupuesto >= tarifa_sadm_continua(limite):
        return limite, [], f"La busqueda llego al limite de {limite:.0f} m3."
    a, b = 0.0, limite
    filas = []
    fa = tarifa_sadm_continua(a) - presupuesto
    fb = tarifa_sadm_continua(b) - presupuesto
    if fa * fb > 0:
        return 0.0, [], "No se encontro un intervalo que encierre la raiz."
    for k in range(1, max_iter + 1):
        c = (a + b) / 2
        fc = tarifa_sadm_continua(c) - presupuesto
        error = (b - a) / 2
        filas.append({"Iteracion": k, "a (m3)": a, "b (m3)": b, "c (m3)": c,
                      "Tarifa(c) - presupuesto ($)": fc, "Error (m3)": error})
        if abs(fc) <= tolerancia or error <= tolerancia:
            return c, filas, "Convergencia alcanzada."
        if fa * fc < 0:
            b, fb = c, fc
        else:
            a, fa = c, fc
    return (a + b) / 2, filas, "Se alcanzo el maximo de iteraciones."

def busqueda_binaria_discreta(presupuesto, max_consumo=500):
    filas = []
    if presupuesto < tarifa_sadm_discreta(0):
        return 0, filas, False, "Ni el cargo minimo cabe en el presupuesto."
    if presupuesto >= tarifa_sadm_discreta(max_consumo):
        return max_consumo, filas, True, f"Limite de {max_consumo} m3."
    izquierda, derecha = 0, max_consumo
    while izquierda < derecha:
        medio = (izquierda + derecha + 1) // 2
        pago = tarifa_sadm_discreta(medio)
        cumple = pago <= presupuesto
        filas.append({"Paso": len(filas) + 1, "Limite inferior": izquierda,
                      "Limite superior": derecha, "Consumo probado (m3)": medio,
                      "Tarifa estimada ($)": pago, "Cabe en presupuesto?": "Si" if cumple else "No"})
        if cumple: izquierda = medio
        else: derecha = medio - 1
    return izquierda, filas, True, "Busqueda binaria discreta terminada."

# ============================== ESTIMACION POR ACTIVIDAD ==============================
def estimar_actividades(datos, dias_mes=30.0):
    personas = float(datos["personas"])
    ducha = float(datos["ducha_min"]) * float(datos["caudal_ducha"]) * float(datos["ducha_frec"]) * personas * dias_mes
    litros_descarga = {"Convencional (8 L/descarga)": 8.0,
                       "Ahorrador/dual (6 L/descarga)": 6.0,
                       "Eficiente (4.8 L/descarga)": 4.8}.get(datos["tipo_sanitario"], 8.0)
    sanitario = litros_descarga * float(datos["descargas_persona"]) * personas * dias_mes
    manos = float(datos["minutos_llave"]) * float(datos["caudal_lavabo"]) * float(datos["eventos_lavabo"]) * personas * dias_mes
    litros_carga = {"Carga superior estandar (100 L)": 100.0,
                    "Carga superior eficiente (75 L)": 75.0,
                    "Carga frontal eficiente (55 L)": 55.0}.get(datos["tipo_lavadora"], float(datos["litros_carga_custom"]))
    lavadora = litros_carga * float(datos["cargas_lavadora_sem"]) * (52.0 / 12.0)
    litros_trastes = {"A mano con llave abierta (50 L/lavado)": 50.0,
                      "A mano con tina (20 L/lavado)": 20.0,
                      "Lavavajillas (15 L/ciclo)": 15.0}.get(datos["metodo_trastes"], 20.0)
    trastes = litros_trastes * float(datos["lavados_trastes_dia"]) * dias_mes
    riego = (float(datos["litros_por_riego"]) * float(datos["riegos_sem"]) * (52.0 / 12.0)
             if datos.get("tiene_jardin", True) else 0.0)
    auto = {"Cubeta (60 L/lavado)": 60.0, "Manguera (300 L/lavado)": 300.0,
            "Autolavado (40 L asignados al hogar)": 40.0}.get(datos["metodo_auto"], 60.0) * float(datos["lavados_auto_mes"])
    otros = float(datos["otros_litros_mes"])
    alberca = float(datos["alberca_litros_mes"])
    return {
        "Ducha": ducha / 1000, "Sanitario": sanitario / 1000,
        "Lavado de manos y dientes": manos / 1000, "Lavadora": lavadora / 1000,
        "Lavado de trastes": trastes / 1000, "Riego de jardin": riego / 1000,
        "Lavado de auto": auto / 1000, "Otros / limpieza": otros / 1000,
        "Alberca u otra actividad": alberca / 1000,
    }

# ============================== ESTADO INICIAL Y CASOS ==============================
VALORES_PREDETERMINADOS = {
    "municipio": "Monterrey", "colonia": "", "codigo_postal": "",
    "personas": 4, "edad_promedio": 35, "tipo_vivienda": "Casa",
    "banos_completos": 2, "medios_banos": 1, "regaderas": 2, "sanitarios": 2,
    "lavadoras": 1, "lavavajillas": 0, "tiene_jardin": True,
    "ingreso_mensual": 15000.0, "usar_porcentaje_presupuesto": True,
    "porcentaje_presupuesto": 5.0, "presupuesto_manual": 750.0,
    "mostrar_facturado": False, "consumo_facturado": 20.0,
    "mostrar_pago_recibo": False, "pago_recibo": 500.0,
    "ducha_min": 10, "caudal_ducha": 10.0, "ducha_frec": 1,
    "tipo_sanitario": "Convencional (8 L/descarga)", "descargas_persona": 5,
    "minutos_llave": 0.25, "caudal_lavabo": 6.0, "eventos_lavabo": 6,
    "cargas_lavadora_sem": 4, "tipo_lavadora": "Carga superior eficiente (75 L)",
    "litros_carga_custom": 75.0, "lavados_trastes_dia": 2,
    "metodo_trastes": "A mano con tina (20 L/lavado)",
    "riegos_sem": 1, "litros_por_riego": 150.0,
    "lavados_auto_mes": 1, "metodo_auto": "Cubeta (60 L/lavado)",
    "otros_litros_mes": 600.0, "alberca_litros_mes": 0.0,
    "meses_hist": "1, 2, 4, 5", "lecturas_hist": "18, 20.5, 19.5, 22",
    "tasas_diarias": "0.65, 0.72, 0.68, 0.75, 0.70, 0.67, 0.73, 0.69, 0.71",
}

def inicializar_estado():
    for clave, valor in VALORES_PREDETERMINADOS.items():
        if clave not in st.session_state:
            st.session_state[clave] = valor

def normalizar_datos_para_calculo():
    return {k: st.session_state.get(k, v) for k, v in VALORES_PREDETERMINADOS.items()}

def _aplicar_caso(datos):
    for clave, valor in datos.items():
        st.session_state[clave] = valor
    st.rerun()

def cargar_caso_san_nicolas_ui():
    """Caso de ejemplo: hogar de 16 personas en San Nicolas de los Garza."""
    datos = dict(VALORES_PREDETERMINADOS)
    datos.update({
        "municipio": "San Nicolas de los Garza",
        "colonia": "",
        "codigo_postal": "66420",
        "personas": 16,
        "tipo_vivienda": "Casa",
        "tiene_jardin": False,
        "ingreso_mensual": 80000.0,
        "usar_porcentaje_presupuesto": True,
        "porcentaje_presupuesto": 5.0,
        "presupuesto_manual": 2000.0,
        "mostrar_facturado": True,
        "consumo_facturado": 37.0,
        "mostrar_pago_recibo": True,
        "pago_recibo": 1821.0,
        "ducha_min": 7,
        "caudal_ducha": 7.5,
        "ducha_frec": 1,
        "tipo_sanitario": "Ahorrador/dual (6 L/descarga)",
        "descargas_persona": 5,
        "minutos_llave": 0.15,
        "caudal_lavabo": 6.0,
        "eventos_lavabo": 2,
        "cargas_lavadora_sem": 14,
        "tipo_lavadora": "Carga superior eficiente (75 L)",
        "lavados_trastes_dia": 10,
        "metodo_trastes": "Lavavajillas (15 L/ciclo)",
        "riegos_sem": 0,
        "litros_por_riego": 0.0,
        "lavados_auto_mes": 0,
        "otros_litros_mes": 200.0,
        "alberca_litros_mes": 0.0,
        "meses_hist": "1, 2, 4, 5",
        "lecturas_hist": "36.89, 28.11, 37.31, 34.55",
        "tasas_diarias": "0.9438, 1.1445, 1.3178, 1.0225, 0.881, 1.3029, 0.8596, 1.0501, 0.8949",
    })
    _aplicar_caso(datos)

def generar_caso_hipotetico_ui():
    datos = dict(VALORES_PREDETERMINADOS)
    personas = random.choice([2, 3, 4, 4, 5, 6])
    datos.update({
        "municipio": random.choice(["Monterrey", "Guadalupe", "San Nicolas de los Garza", "Apodaca",
                                    "General Escobedo", "Santa Catarina", "San Pedro Garza Garcia",
                                    "Juarez", "Garcia"]),
        "colonia": random.choice(["Centro", "", "Del Valle", "Mitras", "Contry", "Linda Vista"]),
        "codigo_postal": random.choice(["", "64000", "67100", "66400", "66220"]),
        "personas": personas, "edad_promedio": random.choice([22, 29, 36, 43, 51]),
        "tipo_vivienda": random.choice(["Casa", "Departamento", "Duplex"]),
        "banos_completos": random.choice([1, 1, 2, 3]),
        "medios_banos": random.choice([0, 1, 1, 2]),
        "regaderas": random.choice([1, 1, 2, 3]),
        "sanitarios": random.choice([1, 2, 2, 3]),
        "lavadoras": random.choice([1, 1, 2]),
        "lavavajillas": random.choice([0, 0, 1]),
        "tiene_jardin": random.choice([True, False, True]),
        "ingreso_mensual": float(random.choice([12000, 15000, 18000, 22000, 28000, 35000])),
        "usar_porcentaje_presupuesto": random.choice([True, True, False]),
        "porcentaje_presupuesto": random.choice([3.0, 4.0, 5.0]),
        "presupuesto_manual": float(random.choice([400, 600, 800, 1000, 1300])),
        "mostrar_facturado": random.choice([True, False, True]),
        "consumo_facturado": round(random.uniform(12, 35), 1),
        "mostrar_pago_recibo": random.choice([True, False]),
        "pago_recibo": float(random.choice([350, 480, 650, 900, 1200])),
        "ducha_min": random.choice([6, 8, 10, 12, 15]),
        "caudal_ducha": random.choice([7.0, 9.0, 10.0, 12.0]),
        "ducha_frec": random.choice([1, 1, 2]),
        "tipo_sanitario": random.choice(["Convencional (8 L/descarga)",
                                          "Ahorrador/dual (6 L/descarga)",
                                          "Eficiente (4.8 L/descarga)"]),
        "descargas_persona": random.choice([3, 4, 5, 6, 7]),
        "minutos_llave": random.choice([0.10, 0.15, 0.25, 0.40]),
        "caudal_lavabo": random.choice([4.0, 5.0, 6.0, 8.0]),
        "eventos_lavabo": random.choice([4, 5, 6, 8]),
        "cargas_lavadora_sem": random.choice([2, 3, 4, 5, 6]),
        "tipo_lavadora": random.choice(["Carga superior estandar (100 L)",
                                         "Carga superior eficiente (75 L)",
                                         "Carga frontal eficiente (55 L)"]),
        "lavados_trastes_dia": random.choice([1, 2, 3]),
        "metodo_trastes": random.choice(["A mano con llave abierta (50 L/lavado)",
                                          "A mano con tina (20 L/lavado)",
                                          "Lavavajillas (15 L/ciclo)"]),
        "riegos_sem": random.choice([0, 1, 2, 3]),
        "litros_por_riego": random.choice([80.0, 120.0, 150.0, 220.0]),
        "lavados_auto_mes": random.choice([0, 1, 2, 3]),
        "metodo_auto": random.choice(["Cubeta (60 L/lavado)",
                                       "Manguera (300 L/lavado)",
                                       "Autolavado (40 L asignados al hogar)"]),
        "otros_litros_mes": float(random.choice([300, 600, 900, 1200])),
        "alberca_litros_mes": float(random.choice([0, 0, 0, 500, 1500])),
        "meses_hist": "1, 2, 4, 5",
    })
    estimacion = sum(estimar_actividades(datos).values())
    datos["lecturas_hist"] = ", ".join(
        str(round(max(0.1, estimacion * random.uniform(0.84, 1.16)), 2)) for _ in range(4)
    )
    prom_dia = max(0.08, estimacion / 30.0)
    datos["tasas_diarias"] = ", ".join(
        str(round(max(0.01, prom_dia * random.uniform(0.78, 1.22)), 4)) for _ in range(9)
    )
    _aplicar_caso(datos)

# ============================== FORMULARIO ==============================
def construir_formulario():
    inicializar_estado()
    municipios = ["Monterrey", "Guadalupe", "San Nicolas de los Garza", "Apodaca",
                  "General Escobedo", "Santa Catarina", "San Pedro Garza Garcia",
                  "Juarez", "Garcia", "Otro municipio de Nuevo Leon"]
    with st.sidebar:
        st.markdown("## AquaData")
        st.button("Cargar caso ejemplo (San Nicolas)", on_click=cargar_caso_san_nicolas_ui,
                  use_container_width=True, type="secondary")
        st.button("Generar caso hipotetico aleatorio", on_click=generar_caso_hipotetico_ui,
                  use_container_width=True, type="primary")
        with st.expander("1. Ubicacion", expanded=True):
            st.selectbox("Ciudad / municipio", municipios, key="municipio")
            st.text_input("Colonia (opcional)", key="colonia")
            st.text_input("Codigo postal (opcional)", key="codigo_postal", max_chars=5)
        with st.expander("2. Datos del hogar", expanded=False):
            st.number_input("Personas que habitan la vivienda", 1, 20, step=1, key="personas")
            st.selectbox("Tipo de vivienda", ["Casa", "Departamento", "Duplex"], key="tipo_vivienda")
            st.checkbox("La vivienda tiene jardin o patio con riego", key="tiene_jardin")
        with st.expander("3. Habitos de consumo", expanded=True):
            st.slider("Minutos por ducha", 1, 30, step=1, key="ducha_min")
            st.number_input("Caudal de regadera (L/min)", 1.0, 25.0, step=0.5, key="caudal_ducha")
            st.select_slider("Duchas por persona al dia", options=[1, 2, 3], key="ducha_frec")
            st.selectbox("Tipo de sanitario",
                         ["Convencional (8 L/descarga)", "Ahorrador/dual (6 L/descarga)",
                          "Eficiente (4.8 L/descarga)"], key="tipo_sanitario")
            st.slider("Descargas por persona al dia", 1, 12, key="descargas_persona")
            st.number_input("Minutos de llave abierta por evento", 0.0, 5.0, step=0.05, key="minutos_llave")
            st.number_input("Caudal del lavabo (L/min)", 1.0, 20.0, step=0.5, key="caudal_lavabo")
            st.number_input("Eventos diarios por persona (lavabo)", 0, 30, step=1, key="eventos_lavabo")
            st.number_input("Cargas de lavadora por semana", 0, 25, step=1, key="cargas_lavadora_sem")
            st.selectbox("Tipo de lavadora",
                         ["Carga superior estandar (100 L)", "Carga superior eficiente (75 L)",
                          "Carga frontal eficiente (55 L)"], key="tipo_lavadora")
            st.number_input("Litros por carga si es personalizada", 0.0, 400.0, step=5.0, key="litros_carga_custom")
            st.number_input("Lavados de trastes por dia", 0, 10, step=1, key="lavados_trastes_dia")
            st.selectbox("Metodo de lavado de trastes",
                         ["A mano con llave abierta (50 L/lavado)", "A mano con tina (20 L/lavado)",
                          "Lavavajillas (15 L/ciclo)"], key="metodo_trastes")
            st.number_input("Riegos por semana", 0, 14, step=1, key="riegos_sem")
            st.number_input("Litros estimados por riego", 0.0, 5000.0, step=25.0, key="litros_por_riego")
            st.number_input("Lavados de auto al mes", 0, 20, step=1, key="lavados_auto_mes")
            st.selectbox("Metodo de lavado de auto",
                         ["Cubeta (60 L/lavado)", "Manguera (300 L/lavado)",
                          "Autolavado (40 L asignados al hogar)"], key="metodo_auto")
            st.number_input("Otros usos / limpieza (L/mes)", 0.0, 100000.0, step=100.0, key="otros_litros_mes")
            st.number_input("Alberca u otra actividad (L/mes)", 0.0, 1000000.0, step=500.0, key="alberca_litros_mes")
        with st.expander("4. Ingreso, presupuesto y recibo", expanded=True):
            st.number_input("Ingreso mensual familiar neto (MXN)", 0.0, 100000000.0, step=1000.0, key="ingreso_mensual")
            st.checkbox("Calcular presupuesto como porcentaje del ingreso", key="usar_porcentaje_presupuesto")
            st.slider("Porcentaje del ingreso destinado al agua", 0.0, 20.0, step=0.5, key="porcentaje_presupuesto")
            st.number_input("Presupuesto manual de agua (MXN)", 0.0, 1000000.0, step=50.0, key="presupuesto_manual")
            st.checkbox("Tengo el consumo de mi ultimo recibo", key="mostrar_facturado")
            st.number_input("Consumo facturado (m3)", 0.0, 1000000.0, step=1.0, key="consumo_facturado")
            st.checkbox("Tengo el monto que pague en el recibo", key="mostrar_pago_recibo")
            st.number_input("Monto pagado (MXN)", 0.0, 100000000.0, step=50.0, key="pago_recibo")
        with st.expander("5. Mediciones para metodos numericos", expanded=False):
            st.text_input("Meses con lectura (separados por coma)", key="meses_hist")
            st.text_input("Consumos de esos meses en m3 (mismo orden)", key="lecturas_hist")
            st.text_area("Tasas de consumo (m3/dia, separadas por coma)", key="tasas_diarias", height=85)
    return normalizar_datos_para_calculo()

# ============================== REPORTE PDF ==============================
def crear_reporte_pdf(resumen, actividades, recomendaciones, ubicacion, propuesta=None):
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter,
                            rightMargin=0.55*inch, leftMargin=0.55*inch,
                            topMargin=0.55*inch, bottomMargin=0.55*inch)
    estilos = getSampleStyleSheet()
    estilos.add(ParagraphStyle(name="TituloAgua", parent=estilos["Title"], fontName="Helvetica-Bold",
                               fontSize=20, leading=24, textColor=colors.HexColor("#075985"), alignment=TA_LEFT))
    estilos.add(ParagraphStyle(name="SubtituloAgua", parent=estilos["Normal"], fontSize=9, leading=13,
                               textColor=colors.HexColor("#475569")))
    estilos.add(ParagraphStyle(name="EncabezadoAgua", parent=estilos["Heading2"], fontSize=13, leading=16,
                               textColor=colors.HexColor("#166534"), spaceBefore=10, spaceAfter=6))

    elementos = [
        Paragraph("AquaData - Simulador de consumo y ahorro de agua", estilos["TituloAgua"]),
        Spacer(1, 5),
        Paragraph(f"Reporte generado: {datetime.now().strftime('%d/%m/%Y %H:%M')} - Ubicacion: {escape(ubicacion)}",
                  estilos["SubtituloAgua"]),
        Spacer(1, 12),
        Paragraph("Resumen ejecutivo", estilos["EncabezadoAgua"]),
    ]

    filas = [
        ["Indicador", "Resultado"],
        ["Consumo por habitos", f"{formato_numero(resumen['consumo'], 2)} m3/mes"],
        ["Pago mensual estimado", pesos(resumen["pago_actual"])],
        ["Presupuesto para agua", pesos(resumen["presupuesto"])],
        ["Consumo maximo para tu presupuesto", f"{resumen['consumo_objetivo']} m3/mes"],
        ["Pago al consumo objetivo", pesos(resumen["pago_objetivo"])],
        ["Ahorro potencial mensual", pesos(resumen["ahorro_mensual"])],
        ["Ahorro potencial anual", pesos(resumen["ahorro_anual"])],
    ]
    tabla = Table(filas, colWidths=[3.4*inch, 2.6*inch])
    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#075985")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f8fafc")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
        ("PADDING", (0, 0), (-1, -1), 7),
    ]))
    elementos.extend([tabla, Spacer(1, 12),
                     Paragraph("Desglose estimado por actividad", estilos["EncabezadoAgua"])])

    filas_act = [["Actividad", "Consumo (m3/mes)", "% del total"]]
    total = sum(actividades.values())
    for nombre, volumen in sorted(actividades.items(), key=lambda p: p[1], reverse=True):
        porcentaje = (volumen / total * 100) if total > 0 else 0
        filas_act.append([nombre, formato_numero(volumen, 2), f"{porcentaje:.1f}%"])
    tabla_act = Table(filas_act, colWidths=[3.25*inch, 1.4*inch, 1.35*inch])
    tabla_act.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#166534")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#cbd5e1")),
        ("PADDING", (0, 0), (-1, -1), 5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
    ]))
    elementos.extend([tabla_act, Spacer(1, 12)])

    if propuesta is not None:
        elementos.append(Paragraph("Propuesta de reduccion", estilos["EncabezadoAgua"]))
        filas_prop = [
            ["Indicador", "Actual", "Propuesto", "Diferencia"],
            ["Consumo (m3/mes)", formato_numero(propuesta["consumo_actual"], 2),
             formato_numero(propuesta["consumo_prop"], 2),
             f"-{formato_numero(propuesta['reduccion_m3'], 2)}"],
            ["Pago mensual", pesos(propuesta["pago_actual"]), pesos(propuesta["pago_prop"]),
             f"-{pesos(propuesta['ahorro_mensual'])}"],
            ["Pago anual", pesos(propuesta["pago_actual"] * 12), pesos(propuesta["pago_prop"] * 12),
             f"-{pesos(propuesta['ahorro_anual'])}"],
        ]
        tabla_prop = Table(filas_prop, colWidths=[1.8*inch, 1.4*inch, 1.4*inch, 1.4*inch])
        tabla_prop.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0284c7")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#cbd5e1")),
            ("PADDING", (0, 0), (-1, -1), 5),
        ]))
        elementos.append(tabla_prop)
        elementos.append(Spacer(1, 8))
        elementos.append(Paragraph("<b>Cambios propuestos:</b>", estilos["BodyText"]))
        for cambio in propuesta["cambios"]:
            elementos.append(Paragraph(f"- {escape(cambio)}", estilos["BodyText"]))
        elementos.append(Spacer(1, 12))

    elementos.append(Paragraph("Recomendaciones generales", estilos["EncabezadoAgua"]))
    for rec in recomendaciones:
        elementos.append(Paragraph("- " + escape(rec), estilos["BodyText"]))
    doc.build(elementos)
    return buffer.getvalue()

# ============================== APLICACION PRINCIPAL ==============================
def main():
    datos = construir_formulario()
    municipio = str(datos["municipio"])
    colonia = str(datos["colonia"]).strip()
    cp = str(datos["codigo_postal"]).strip()
    ubicacion = ", ".join(x for x in [colonia, municipio, "Nuevo Leon", cp] if x)

    ingreso = float(datos["ingreso_mensual"])
    presupuesto = (ingreso * float(datos["porcentaje_presupuesto"]) / 100.0
                   if datos["usar_porcentaje_presupuesto"]
                   else float(datos["presupuesto_manual"]))

    actividades = estimar_actividades(datos)
    consumo_habitos = float(sum(actividades.values()))
    pago_actual = tarifa_sadm_continua(consumo_habitos)

    st.markdown(
        '<div class="hero">'
        '<p style="font-size:.8rem;letter-spacing:.14em;font-weight:800;color:#bae6fd;">'
        'ANALISIS NUMERICO APLICADO - NUEVO LEON</p>'
        '<h1>Simulador de consumo y ahorro de agua</h1>'
        '<p>Estima tu consumo por habitos, tu tarifa SADM y tu presupuesto objetivo.</p>'
        '</div>', unsafe_allow_html=True)

    consumo_objetivo_continuo, iter_biseccion, estado_biseccion = biseccion_tarifa(presupuesto)
    consumo_objetivo_discreto, iter_binaria, cumple_minimo, estado_binaria = busqueda_binaria_discreta(presupuesto)
    pago_objetivo = tarifa_sadm_continua(consumo_objetivo_discreto)
    ahorro_potencial = max(0.0, pago_actual - pago_objetivo)
    ahorro_potencial_anual = 12 * ahorro_potencial
    reduccion_m3 = max(0.0, consumo_habitos - consumo_objetivo_discreto)
    reduccion_pct = (100 * reduccion_m3 / consumo_habitos) if consumo_habitos > 0 else 0.0

    # ---------- RESUMEN ----------
    st.markdown("## Resumen de resultados")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Consumo mensual (habitos)", f"{formato_numero(consumo_habitos)} m3")
    c2.metric("Pago mensual estimado", pesos(pago_actual))
    c3.metric("Ahorro potencial mensual", pesos(ahorro_potencial))
    c4.metric("Consumo maximo para tu presupuesto", f"{consumo_objetivo_discreto} m3")
    st.caption(
        f"Reduccion requerida para ajustarse al presupuesto: {formato_numero(reduccion_m3)} m3 "
        f"({reduccion_pct:.1f}%) - Ahorro potencial anual: {pesos(ahorro_potencial_anual)}"
    )
    with st.expander("Que significa cada dato del resumen"):
        st.markdown(
            "- **Consumo mensual (habitos):** suma de todas las actividades estimadas en un mes (m3).\n"
            "- **Pago mensual estimado:** lo que pagarias con la tarifa SADM por ese consumo.\n"
            "- **Ahorro potencial mensual:** lo que pagarias de menos si tu consumo bajara al maximo que permite tu presupuesto. Es un techo, no un plan.\n"
            "- **Consumo maximo para tu presupuesto:** m3 maximos que puedes consumir sin exceder el presupuesto asignado."
        )

    # ---------- DESGLOSE ----------
    st.markdown("## En que se consume el agua")
    df_act = pd.DataFrame({"Actividad": list(actividades.keys()),
                           "Consumo (m3/mes)": list(actividades.values())})
    df_filt = df_act[df_act["Consumo (m3/mes)"] > 0]
    if not df_filt.empty:
        fig_pie = px.pie(df_filt, values="Consumo (m3/mes)", names="Actividad", hole=0.48,
                         color_discrete_sequence=px.colors.sequential.Teal)
        st.plotly_chart(fig_pie, use_container_width=True)
    st.dataframe(df_act, use_container_width=True, hide_index=True)

    # ---------- PROPUESTA DE REDUCCION ----------
    st.markdown("## Propuesta de reduccion")
    st.write("Ajusta los valores propuestos y observa el ahorro real que obtendrias si aplicas los cambios.")

    with st.expander("Configurar propuesta", expanded=True):
        cp1, cp2 = st.columns(2)
        with cp1:
            prop_ducha_min = st.number_input("Minutos por ducha (propuesta)", 1, 30,
                                              value=max(1, int(datos["ducha_min"]) - 2),
                                              step=1, key="prop_ducha_min")
            prop_sanitario = st.selectbox(
                "Tipo de sanitario (propuesta)",
                ["Convencional (8 L/descarga)", "Ahorrador/dual (6 L/descarga)", "Eficiente (4.8 L/descarga)"],
                index=2 if "Convencional" in datos["tipo_sanitario"] or "Ahorrador" in datos["tipo_sanitario"] else 2,
                key="prop_sanitario")
            prop_descargas = st.number_input("Descargas por persona al dia (propuesta)", 1, 12,
                                              value=max(1, int(datos["descargas_persona"]) - 1),
                                              step=1, key="prop_descargas")
            prop_cargas = st.number_input("Cargas de lavadora por semana (propuesta)", 0, 25,
                                           value=max(0, int(datos["cargas_lavadora_sem"]) - 4),
                                           step=1, key="prop_cargas")
        with cp2:
            prop_tipo_lavadora = st.selectbox(
                "Tipo de lavadora (propuesta)",
                ["Carga superior estandar (100 L)", "Carga superior eficiente (75 L)", "Carga frontal eficiente (55 L)"],
                index=2, key="prop_tipo_lavadora")
            prop_lavados_trastes = st.number_input("Lavados de trastes por dia (propuesta)", 0, 10,
                                                    value=max(0, int(datos["lavados_trastes_dia"]) - 2),
                                                    step=1, key="prop_lavados_trastes")
            prop_metodo_trastes = st.selectbox(
                "Metodo de lavado de trastes (propuesta)",
                ["A mano con llave abierta (50 L/lavado)", "A mano con tina (20 L/lavado)", "Lavajillas (15 L/ciclo)"],
                index=2, key="prop_metodo_trastes")
            prop_ducha_frec = st.select_slider("Duchas por persona al dia (propuesta)",
                                                options=[1, 2, 3], value=1, key="prop_ducha_frec")

    datos_prop = dict(datos)
    datos_prop["ducha_min"] = prop_ducha_min
    datos_prop["tipo_sanitario"] = prop_sanitario
    datos_prop["descargas_persona"] = prop_descargas
    datos_prop["cargas_lavadora_sem"] = prop_cargas
    datos_prop["tipo_lavadora"] = prop_tipo_lavadora
    datos_prop["lavados_trastes_dia"] = prop_lavados_trastes
    datos_prop["metodo_trastes"] = prop_metodo_trastes
    datos_prop["ducha_frec"] = prop_ducha_frec

    actividades_prop = estimar_actividades(datos_prop)
    consumo_prop = float(sum(actividades_prop.values()))
    pago_prop = tarifa_sadm_continua(consumo_prop)
    ahorro_real_mensual = max(0.0, pago_actual - pago_prop)
    ahorro_real_anual = 12 * ahorro_real_mensual
    reduccion_real_m3 = max(0.0, consumo_habitos - consumo_prop)
    reduccion_real_pct = (100 * reduccion_real_m3 / consumo_habitos) if consumo_habitos > 0 else 0.0

    st.markdown("### Resultado de la propuesta")
    rp1, rp2, rp3, rp4 = st.columns(4)
    rp1.metric("Consumo propuesto", f"{formato_numero(consumo_prop)} m3")
    rp2.metric("Pago propuesto", pesos(pago_prop))
    rp3.metric("Ahorro real mensual", pesos(ahorro_real_mensual))
    rp4.metric("Ahorro real anual", pesos(ahorro_real_anual))
    st.caption(
        f"Reduccion real: {formato_numero(reduccion_real_m3)} m3 "
        f"({reduccion_real_pct:.1f}% menos respecto al consumo actual)"
    )

    df_comp = pd.DataFrame({
        "Actividad": list(actividades.keys()),
        "Actual (m3)": list(actividades.values()),
        "Propuesto (m3)": list(actividades_prop.values()),
    })
    df_comp["Reduccion (m3)"] = df_comp["Actual (m3)"] - df_comp["Propuesto (m3)"]
    st.dataframe(df_comp, use_container_width=True, hide_index=True)

    cambios_propuestos = []
    if prop_ducha_min != int(datos["ducha_min"]):
        cambios_propuestos.append(f"Reducir ducha de {datos['ducha_min']} a {prop_ducha_min} minutos")
    if prop_ducha_frec != int(datos["ducha_frec"]):
        cambios_propuestos.append(f"Duchas al dia: de {datos['ducha_frec']} a {prop_ducha_frec}")
    if prop_sanitario != datos["tipo_sanitario"]:
        cambios_propuestos.append(f"Cambiar sanitario a: {prop_sanitario}")
    if prop_descargas != int(datos["descargas_persona"]):
        cambios_propuestos.append(f"Descargas por persona: de {datos['descargas_persona']} a {prop_descargas}")
    if prop_cargas != int(datos["cargas_lavadora_sem"]):
        cambios_propuestos.append(f"Cargas de lavadora/semana: de {datos['cargas_lavadora_sem']} a {prop_cargas}")
    if prop_tipo_lavadora != datos["tipo_lavadora"]:
        cambios_propuestos.append(f"Cambiar lavadora a: {prop_tipo_lavadora}")
    if prop_lavados_trastes != int(datos["lavados_trastes_dia"]):
        cambios_propuestos.append(f"Lavados de trastes al dia: de {datos['lavados_trastes_dia']} a {prop_lavados_trastes}")
    if prop_metodo_trastes != datos["metodo_trastes"]:
        cambios_propuestos.append(f"Metodo de trastes: {prop_metodo_trastes}")

    if cambios_propuestos:
        st.markdown("**Cambios que aplicarias:**")
        for c in cambios_propuestos:
            st.write(f"- {c}")
    else:
        st.info("Aun no has propuesto cambios. Ajusta los valores arriba para ver el ahorro real.")

    # ---------- NEWTON ----------
    st.markdown("## Interpolacion de Newton")
    try:
        meses = parsear_lista(str(datos["meses_hist"]), "Meses")
        lecturas = parsear_lista(str(datos["lecturas_hist"]), "Lecturas")
        if len(meses) == len(lecturas) and len(meses) >= 2:
            coefs = diferencias_divididas(meses, lecturas)
            interpolado = evaluar_newton(meses, coefs, max(meses) + 1)
            st.success(f"Consumo estimado del siguiente mes: {formato_numero(interpolado)} m3")
            st.dataframe(pd.DataFrame({"Coeficiente de Newton": coefs}),
                         use_container_width=True, hide_index=True)
        else:
            st.info("Introduce al menos 2 meses y sus lecturas (misma cantidad).")
    except ValueError as e:
        st.warning(f"Newton: {e}")

    # ---------- SIMPSON ----------
    st.markdown("## Integracion de Simpson 1/3")
    try:
        tasas = parsear_lista(str(datos["tasas_diarias"]), "Tasas")
        if len(tasas) >= 3 and len(tasas) % 2 != 0:
            vol_simp = simpson_13(tasas, 30.0)
            st.metric("Volumen estimado (Simpson 1/3)", f"{vol_simp:.2f} m3/mes")
        else:
            st.info("Introduce un numero impar de tasas (3, 5, 7, ...).")
    except ValueError as e:
        st.warning(f"Simpson: {e}")

    # ---------- BISECCION ----------
    st.markdown("## Ajuste de presupuesto (metodos numericos)")
    st.write(f"Raiz continua por biseccion: **{consumo_objetivo_continuo:.3f} m3** - {estado_biseccion}")
    st.write(f"Consumo discreto maximo (busqueda binaria): **{consumo_objetivo_discreto} m3** - {estado_binaria}")
    if iter_biseccion:
        with st.expander("Ver iteraciones de biseccion"):
            st.dataframe(pd.DataFrame(iter_biseccion), use_container_width=True, hide_index=True)
    if iter_binaria:
        with st.expander("Ver iteraciones de busqueda binaria"):
            st.dataframe(pd.DataFrame(iter_binaria), use_container_width=True, hide_index=True)

    # ---------- PDF ----------
    recomendaciones = [
        "Reduce el tiempo en la ducha: cada minuto menos ahorra decenas de litros.",
        "Repara fugas visibles en llaves y sanitarios.",
        "Cambia a inodoros de bajo consumo o usa la modalidad dual.",
        "Lava el auto con cubeta en lugar de manguera.",
        "Ajusta el riego de jardin a las horas de menor evaporacion.",
        "Usa lavadora con carga completa y en ciclo corto cuando sea posible.",
    ]
    resumen_pdf = {
        "consumo": consumo_habitos, "pago_actual": pago_actual, "presupuesto": presupuesto,
        "consumo_objetivo": consumo_objetivo_discreto, "pago_objetivo": pago_objetivo,
        "ahorro_mensual": ahorro_potencial, "ahorro_anual": ahorro_potencial_anual,
    }
    propuesta_pdf = {
        "consumo_actual": consumo_habitos, "consumo_prop": consumo_prop,
        "pago_actual": pago_actual, "pago_prop": pago_prop,
        "ahorro_mensual": ahorro_real_mensual, "ahorro_anual": ahorro_real_anual,
        "reduccion_m3": reduccion_real_m3, "cambios": cambios_propuestos,
    } if cambios_propuestos else None

    try:
        pdf_bytes = crear_reporte_pdf(resumen_pdf, actividades, recomendaciones, ubicacion, propuesta_pdf)
        st.download_button("Descargar reporte PDF", data=pdf_bytes,
                           file_name="reporte_agua.pdf", mime="application/pdf")
    except Exception as e:
        st.warning(f"Error al generar PDF: {e}")

if __name__ == "__main__":
    main()