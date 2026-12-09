# ⚡ Dashboard Interactivo: Análisis Global de Centrales Eléctricas (WRI)

## Descripción del Proyecto
Esta aplicación web interactiva transforma el Análisis Exploratorio de Datos (EDA) desarrollado sobre la **Global Power Plant Database** del *World Resources Institute (WRI)* en un dashboard dinámico construido con **Streamlit**. Su propósito es comunicar de forma visual, interactiva y comprensible para tomadores de decisiones o audiencias no técnicas cómo se distribuye la infraestructura de generación eléctrica a nivel mundial.

El conjunto de datos reúne **34,936 centrales eléctricas en 167 países**, incorporando información sobre capacidad instalada (`capacity_mw`), fuente de energía primaria (`primary_fuel`), ubicación geográfica, año de entrada en operación y generación estimada. A través de un panel de filtros reactivos, métricas clave, gráficos actualizables, pruebas estadísticas explicadas en lenguaje sencillo y una narrativa estratégica, el usuario puede explorar las diferencias entre tecnologías renovables y convencionales.

## Vista Previa del Dashboard


<img width="1365" height="717" alt="captura_dashboard" src="https://github.com/user-attachments/assets/669e4fbc-9077-44fb-b4d7-449e1b4711d8" />


## 🔗 Enlace al Dashboard Publicado
👉 **Aplicación en vivo:** `https://dashboard-energia-wri-mgqz87kxzlfa9eyvnmmy5u.streamlit.app/` 

## Hallazgos Principales del EDA
* **Liderazgo numérico solar vs. potencia convencional:** La energía solar concentra el mayor número de plantas registradas a nivel mundial (10,665 centrales), mientras que las fuentes térmicas (carbón y gas natural) e hidroeléctricas concentran la mayor capacidad total instalada.
* **Alta asimetría en el tamaño de las instalaciones:** La mediana de capacidad instalada es de 16.75 MW frente a una media de 163.36 MW, lo que evidencia que un grupo reducido de grandes centrales concentra buena parte de la potencia global.
* **Diferencia significativa entre hidroeléctricas y solares:** Las plantas hidroeléctricas presentan una capacidad instalada promedio significativamente mayor que las centrales solares (prueba *t* de Welch, $p < 0.0001$).
* **Dependencia geográfica de la matriz energética:** La distribución de tipos de combustible varía de forma fuertemente asociada al país (prueba Chi-Cuadrado de Pearson, $p < 0.0001$).

## Instalación y Ejecución Local
Sigue estos pasos para ejecutar la aplicación en tu equipo local:

1. Clona este repositorio y entra a la carpeta del proyecto:
   ```bash
   git clone https://github.com/YgUnad/dashboard-energia-wri.git
   cd dashboard-energia-wri
