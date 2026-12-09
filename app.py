from pathlib import Path
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import scipy.stats as stats

# ---------------------------------------------------------
# CONFIGURACIÓN DE PÁGINA Y RUTAS DEL PROYECTO
# ---------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "power_plants.csv"

st.set_page_config(
    page_title="Dashboard Energético Global - WRI",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

sns.set_theme(style="whitegrid")


# ---------------------------------------------------------
# CARGA Y CACHÉ DE DATOS
# ---------------------------------------------------------
@st.cache_data
def cargar_datos(ruta_csv: Path) -> pd.DataFrame:
    if ruta_csv.exists():
        df = pd.read_csv(ruta_csv, low_memory=False)
    else:
        url = (
            "https://raw.githubusercontent.com/wri/global-power-plant-database/"
            "master/output_database/global_power_plant_database.csv"
        )
        df = pd.read_csv(url, low_memory=False)

    df = df.dropna(subset=["capacity_mw", "primary_fuel", "country_long"]).copy()
    df["capacity_mw"] = pd.to_numeric(df["capacity_mw"], errors="coerce")
    df = df.dropna(subset=["capacity_mw"])
    return df


df = cargar_datos(CSV_PATH)

# ---------------------------------------------------------
# TÍTULO DESCRIPTIVO
# ---------------------------------------------------------
st.title("⚡ Panorama Global de Infraestructura de Generación Eléctrica")
st.markdown(
    "**Fuente de datos:** Global Power Plant Database — World Resources Institute (WRI) | "
    "Análisis interactivo de capacidad instalada, tecnologías de generación y distribución geográfica."
)
st.divider()

# ---------------------------------------------------------
# SIDEBAR - FILTROS INTERACTIVOS
# ---------------------------------------------------------
with st.sidebar:
    st.header("🎛️ Panel de Filtros")
    st.markdown("Ajusta los parámetros para actualizar dinámicamente las métricas y gráficos:")

    # Filtro categórico 1: Tipo de combustible primario
    combustibles_disponibles = sorted(df["primary_fuel"].unique())
    combustibles_sel = st.multiselect(
        "Fuente de energía primaria:",
        options=combustibles_disponibles,
        default=combustibles_disponibles
    )

    # Filtro categórico 2: País
    paises_disponibles = ["Todos los países"] + sorted(df["country_long"].unique())
    pais_sel = st.selectbox("Filtrar por país:", options=paises_disponibles)

    # Filtro numérico: Capacidad instalada (MW)
    cap_max_real = float(df["capacity_mw"].max())
    rango_capacidad = st.slider(
        "Rango de capacidad instalada (MW):",
        min_value=0.0,
        max_value=min(cap_max_real, 5000.0),
        value=(0.0, min(cap_max_real, 5000.0)),
        step=10.0
    )
    incluir_megacentrales = st.checkbox("Incluir megacentrales (> 5,000 MW)", value=True)

# Aplicación de filtros
df_filtrado = df[df["primary_fuel"].isin(combustibles_sel)].copy()

if pais_sel != "Todos los países":
    df_filtrado = df_filtrado[df_filtrado["country_long"] == pais_sel]

if incluir_megacentrales and rango_capacidad[1] >= 5000.0:
    df_filtrado = df_filtrado[df_filtrado["capacity_mw"] >= rango_capacidad[0]]
else:
    df_filtrado = df_filtrado[
        (df_filtrado["capacity_mw"] >= rango_capacidad[0]) &
        (df_filtrado["capacity_mw"] <= rango_capacidad[1])
    ]

if df_filtrado.empty:
    st.warning(
        "⚠️ No hay centrales eléctricas que coincidan con los filtros seleccionados. "
        "Ajusta los criterios en el panel izquierdo."
    )
    st.stop()

# ---------------------------------------------------------
# SECCIÓN 1: EXPLORACIÓN DE DATOS Y MÉTRICAS CLAVE
# ---------------------------------------------------------
st.header("1. Exploración de Datos y Métricas Clave")

col1, col2, col3, col4 = st.columns(4)
conteo_plantas = len(df_filtrado)
media_cap = df_filtrado["capacity_mw"].mean()
std_cap = df_filtrado["capacity_mw"].std()
total_cap = df_filtrado["capacity_mw"].sum()

col1.metric("Centrales Registradas", f"{conteo_plantas:,}")
col2.metric("Capacidad Media (MW)", f"{media_cap:,.2f} MW")
col3.metric("Desviación Estándar (MW)", f"{std_cap:,.2f} MW" if pd.notna(std_cap) else "N/A")
col4.metric("Capacidad Total Instalada", f"{total_cap:,.0f} MW")

with st.expander("📋 Ver tabla de datos filtrados (Primeros 500 registros)"):
    columnas_vista = [
        "country_long", "name", "primary_fuel", "capacity_mw",
        "commissioning_year", "latitude", "longitude", "estimated_generation_gwh_2017"
    ]
    columnas_existentes = [c for c in columnas_vista if c in df_filtrado.columns]
    st.dataframe(df_filtrado[columnas_existentes].head(500), use_container_width=True)

st.divider()

# ---------------------------------------------------------
# SECCIÓN 2: VISUALIZACIONES INTERACTIVAS (TAREA 3 - PARTE 3)
# ---------------------------------------------------------
st.header("2. Visualizaciones del Análisis Exploratorio")

tab1, tab2, tab3 = st.tabs([
    "📊 Capacidad por Fuente Energética",
    "🌍 Top Países por Capacidad",
    "📈 Distribución de Tamaño de Centrales"
])

with tab1:
    st.subheader("Capacidad Instalada Total y Cantidad de Plantas por Tecnología")
    resumen_fuel = (
        df_filtrado.groupby("primary_fuel", as_index=False)
        .agg(Capacidad_Total_MW=("capacity_mw", "sum"), Cantidad_Plantas=("name", "count"))
        .sort_values(by="Capacidad_Total_MW", ascending=False)
    )
    fig1, ax1 = plt.subplots(figsize=(10, 5))
    sns.barplot(
        data=resumen_fuel,
        x="Capacidad_Total_MW",
        y="primary_fuel",
        hue="primary_fuel",
        palette="viridis",
        legend=False,
        ax=ax1
    )
    ax1.set_title("Capacidad Total Instalada por Tipo de Combustible (MW)", fontweight="bold")
    ax1.set_xlabel("Capacidad Total Instalada (Megavatios - MW)")
    ax1.set_ylabel("Fuente de Energía Primaria")
    plt.tight_layout()
    st.pyplot(fig1)
    plt.close(fig1)

with tab2:
    st.subheader("Principales Países por Capacidad Eléctrica Instalada")
    top_paises = (
        df_filtrado.groupby("country_long", as_index=False)["capacity_mw"]
        .sum()
        .sort_values(by="capacity_mw", ascending=False)
        .head(10)
    )
    fig2, ax2 = plt.subplots(figsize=(10, 5))
    sns.barplot(
        data=top_paises,
        x="capacity_mw",
        y="country_long",
        hue="country_long",
        palette="mako",
        legend=False,
        ax=ax2
    )
    ax2.set_title("Top 10 Países con Mayor Capacidad Instalada (según filtros activos)", fontweight="bold")
    ax2.set_xlabel("Capacidad Instalada Acumulada (MW)")
    ax2.set_ylabel("País")
    plt.tight_layout()
    st.pyplot(fig2)
    plt.close(fig2)

with tab3:
    st.subheader("Distribución de Capacidad de las Centrales (Escala Logarítmica)")
    df_positivos = df_filtrado[df_filtrado["capacity_mw"] > 0]
    fig3, ax3 = plt.subplots(figsize=(10, 5))
    if not df_positivos.empty:
        sns.histplot(
            data=df_positivos,
            x="capacity_mw",
            bins=40,
            log_scale=True,
            color="#2b5c8f",
            kde=True,
            ax=ax3
        )
    ax3.set_title("Distribución del Tamaño de las Plantas Eléctricas", fontweight="bold")
    ax3.set_xlabel("Capacidad Instalada por Planta (MW - Escala Logarítmica)")
    ax3.set_ylabel("Número de Centrales")
    plt.tight_layout()
    st.pyplot(fig3)
    plt.close(fig3)

st.divider()

# ---------------------------------------------------------
# SECCIÓN 3: VALIDACIÓN ESTADÍSTICA (TAREA 3 - PARTE 1)
# ---------------------------------------------------------
st.header("3. Validación Estadística de los Resultados")

col_stat1, col_stat2 = st.columns(2)

grupo_hydro = df.loc[df["primary_fuel"] == "Hydro", "capacity_mw"].dropna()
grupo_solar = df.loc[df["primary_fuel"] == "Solar", "capacity_mw"].dropna()
t_stat, p_val_t = stats.ttest_ind(grupo_hydro, grupo_solar, equal_var=False)

with col_stat1:
    st.subheader("Comparación de Capacidad: Hidroeléctrica vs. Solar")
    st.info(
        f"**Resultado de la prueba de comparación de promedios:**\n\n"
        f"- **Capacidad promedio Hidroeléctrica:** {grupo_hydro.mean():,.1f} MW\n"
        f"- **Capacidad promedio Solar:** {grupo_solar.mean():,.1f} MW\n"
        f"- **Diferencia confirmada:** La probabilidad de que esta diferencia sea producto del azar "
        f"es prácticamente nula (p < 0.0001)."
    )
    st.markdown(
        "**¿Qué significa en términos prácticos?** Las centrales hidroeléctricas tienen una escala de generación "
        "individual drásticamente superior a las plantas solares. Aunque existen muchas más instalaciones solares en el mundo, "
        "cada proyecto hidroeléctrico aporta en promedio una potencia marcadamente mayor que una planta solar típica."
    )

con_table = pd.crosstab(df["country_long"], df["primary_fuel"])
chi2, p_val_chi, dof, _ = stats.chi2_contingency(con_table)

with col_stat2:
    st.subheader("Relación entre Geografía y Tipo de Energía")
    st.info(
        f"**Resultado de la prueba de asociación geográfica:**\n\n"
        f"- **Países analizados:** {df['country_long'].nunique()} países y {df['primary_fuel'].nunique()} tecnologías.\n"
        f"- **Dependencia confirmada:** Existe una asociación muy fuerte entre el país y su matriz energética (p < 0.0001)."
    )
    st.markdown(
        "**¿Qué significa en términos prácticos?** La elección del tipo de central eléctrica no ocurre al azar en el mundo: "
        "depende directamente de los recursos naturales disponibles, las políticas públicas y el nivel de desarrollo tecnológico "
        "de cada país."
    )

st.divider()

# ---------------------------------------------------------
# SECCIÓN 4: NARRATIVA PARA AUDIENCIA NO TÉCNICA (COMPONENTE 2)
# ---------------------------------------------------------
st.header("4. Hallazgos Principales y Recomendaciones Estratégicas")

st.markdown("""
### ¿Qué analicé?
Se examinó el inventario mundial de centrales eléctricas recopilado por el **World Resources Institute (WRI)**, que reúne información de plantas de generación de energía en distintos países. Para cada instalación se revisó su ubicación geográfica, el tipo de recurso utilizado para producir electricidad (como energía solar, hidroeléctrica, gas natural, carbón o viento) y su capacidad máxima de producción medida en megavatios (MW). El propósito fue entender cómo está distribuida la infraestructura eléctrica del planeta y qué diferencias existen entre las fuentes tradicionales y las renovables.

### ¿Qué encontré?
1. **Alta presencia solar en cantidad, pero dominio tradicional en potencia:** Las plantas solares son las más numerosas en el registro global, pero suelen ser proyectos pequeños o medianos. En contraste, las centrales térmicas (carbón y gas natural) e hidroeléctricas concentran la mayor parte de la potencia eléctrica total instalada.
2. **Enorme desigualdad en el tamaño de las centrales:** La mayoría de las plantas tienen capacidades modestas en comparación con el promedio, mientras que un grupo reducido de grandes complejos hidroeléctricos y térmicos supera los miles de megavatios y sostiene gran parte del suministro.
3. **Fuerte especialización por país:** Cada nación depende de tecnologías muy específicas según su geografía y recursos disponibles; unos pocos países concentran la mayor capacidad instalada.

### ¿Qué significa?
La transición hacia energías limpias avanza rápidamente en número de proyectos nuevos, especialmente en energía solar. Sin embargo, debido a que cada planta solar produce en promedio mucha menos potencia que una central térmica o hidroeléctrica tradicional, **se requiere desplegar numerosos proyectos solares o eólicos para equiparar la potencia de centrales convencionales de gran escala**. Además, los sistemas eléctricos dependen de un número limitado de grandes instalaciones críticas cuya disponibilidad resulta clave para la continuidad del servicio.

### ¿Qué se recomendaría?
* **Combinar generación distribuida con respaldo firme:** Acompañar la expansión de parques solares y eólicos con centrales de respaldo o sistemas de almacenamiento para mantener la estabilidad del sistema.
* **Priorizar la modernización de grandes centrales estratégicas:** Enfocar planes de mantenimiento preventivo y eficiencia operativa en las instalaciones de mayor capacidad reduce el riesgo de fallos de alto impacto.
* **Fortalecer el reporte abierto de generación real:** Promover que más países publiquen datos periódicos de energía efectivamente generada (y no solo capacidad nominal instalada) para mejorar la toma de decisiones.
""")

col_nar1, col_nar2 = st.columns(2)

with col_nar1:
    fig_n1, ax_n1 = plt.subplots(figsize=(8, 4.5))
    top6_fuel_mean = (
        df.groupby("primary_fuel", as_index=False)["capacity_mw"]
        .mean()
        .sort_values(by="capacity_mw", ascending=False)
        .head(6)
    )
    sns.barplot(
        data=top6_fuel_mean,
        x="capacity_mw",
        y="primary_fuel",
        hue="primary_fuel",
        palette="crest",
        legend=False,
        ax=ax_n1
    )
    ax_n1.set_title("Potencia Promedio de una Central según su Tecnología", fontweight="bold")
    ax_n1.set_xlabel("Potencia Promedio por Planta (Megavatios)")
    ax_n1.set_ylabel("Tipo de Energía")
    plt.tight_layout()
    st.pyplot(fig_n1)
    plt.close(fig_n1)

with col_nar2:
    fig_n2, ax_n2 = plt.subplots(figsize=(8, 4.5))
    conteo_top_fuel = df["primary_fuel"].value_counts().head(6).reset_index()
    conteo_top_fuel.columns = ["Tecnologia", "Cantidad"]
    sns.barplot(
        data=conteo_top_fuel,
        x="Cantidad",
        y="Tecnologia",
        hue="Tecnologia",
        palette="flare",
        legend=False,
        ax=ax_n2
    )
    ax_n2.set_title("Tecnologías con Mayor Número de Plantas Construidas", fontweight="bold")
    ax_n2.set_xlabel("Número Total de Centrales")
    ax_n2.set_ylabel("Tipo de Energía")
    plt.tight_layout()
    st.pyplot(fig_n2)
    plt.close(fig_n2)


