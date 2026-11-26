# AquaData - Simulador de consumo y ahorro de agua

Aplicacion web educativa hecha con **Streamlit** para estimar el consumo
de agua de un hogar en Nuevo Leon, calcular la tarifa **SADM** y proponer
un plan de ahorro usando **metodos numericos**.

## Que incluye

- **Estimacion por actividad**: ducha, sanitario, lavabo, lavadora,
  trastes, riego, lavado de auto, alberca y otros usos.
- **Tarifa SADM** (categoria domestica metropolitana, PDF 535).
- **Propuesta de reduccion** con calculo del ahorro real mensual y anual.
- **Metodos numericos aplicados**:
  - Interpolacion de **Newton** (diferencias divididas).
  - Integracion de **Simpson 1/3**.
  - **Biseccion** sobre la tarifa continua.
  - **Busqueda binaria discreta** para el consumo maximo.
- **Reporte PDF** descargable con resumen y recomendaciones.
- Casos de ejemplo: **San Nicolas de los Garza** y generador aleatorio.

## Como ejecutar

1. Instala dependencias:

   ```bash
   pip install -r requirements.txt
2. Ejecuta la app:
streamlit run app.py

3. Abre tu navegador en http://localhost:8501
Tambien puedes correr python app.py y la app se encarga de abrir
Streamlit automaticamente.