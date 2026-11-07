# Fuentes de datos de 01-eda (morosidad bancaria)

Verificación hecha el 2026-10-17. Criterio: solo dominios oficiales (`cmfchile.cl`, `bcentral.cl`, `ine.gob.cl` y subdominios). Las páginas se leyeron con una herramienta que resume su contenido, así que cada dato debe confirmarse una vez más al abrir el archivo real. Las descargas de mora (132 archivos) y de las series macro se hicieron a mano; ver cada sección.

## Confirmado

### 1. Morosidad de 90 días o más por banco (CMF)

- Página: https://www.cmfchile.cl/portal/estadisticas/626/w4-propertyvalue-28914.html
- Nombre: "Indicador de morosidad de 90 días o más individual del Sistema Bancario".
- Contenido: indicador mensual para cada banco y para el sistema, por colocaciones comerciales, personas (consumo y vivienda) y adeudado por bancos.
- Formato: Excel, un archivo por mes (`.xlsx`; `.xls` en octubre a diciembre de 2015). Sin CSV.
- Cobertura: octubre 2015 a agosto 2026, unos 130 archivos mensuales de 28 a 154 KB.
- No indicado en la página: fórmula y unidades (el Informe Anual 2025 de la CMF la define como monto en mora sobre stock de colocaciones), si consumo y vivienda vienen separados dentro del archivo, lista de bancos, tratamiento de fusiones.
- Errores de la página: la entrada de marzo 2026 figura con fecha 28/02/2026 y una de 2019 dice "Agosoto". Verificar el período dentro de cada archivo, no por el nombre.

### 2. Morosidad por cartera y región (CMF)

- Página: https://www.cmfchile.cl/portal/estadisticas/626/w4-propertyvalue-29503.html
- Nombre: "Morosidad, índice de mora por cartera (mora 90 días o más)".
- Contenido: reporte mensual por región y por cartera (comercial, consumo, vivienda). No consta desglose por banco.
- Formato: Excel (`.xlsx`, unos 3 MB). La página lista una sola entrada (31/07/2026); el primer período no está indicado.

### 3. Colocaciones por institución (Banco Central)

- Serie de Datos Bancarios, publicación mensual con páginas por mes, por ejemplo https://www.bcentral.cl/contenido/-/details/serie-de-datos-bancarios-febrero-de-2025
- Según los resultados de búsqueda del sitio: colocaciones, depósitos e inversiones por institución, desde enero de 2008, en Excel y CSV, con un rezago de unos 3 meses.
- Las páginas no se pudieron leer completas en la herramienta (vinieron vacías), así que formato y cobertura quedan por confirmar abriendo la página en el navegador.

### 4. Tasa de política monetaria (Banco Central)

- Base de Datos Estadísticos: https://si3.bcentral.cl/siete/ES/Siete/Cuadro/CAP_ESTADIST_MACRO/MN_EST_MACRO_IV/PEM_TPMyTASAS?idSerie=F022.TPM.TIN.D001.NO.Z.M
- Código de serie `F022.TPM.TIN.D001.NO.Z.M` (promedio mensual), tomado de la URL y de resultados de búsqueda; el archivo descargado no incluye código.
- Descargado el 2026-11-07 a `data/raw/macro/`: enero 2015 a octubre 2026, porcentaje, columnas Periodo y "1. Tasa de política monetaria (TPM) (porcentaje)".

### 5. Tasa de desocupación (INE, publicada por el Banco Central)

- Base de Datos Estadísticos: https://si3.bcentral.cl/Siete/ES/Siete/Cuadro/CAP_EMP_REM_DEM/MN_EMP_REM_DEM13/ED_TDNRM2?idSerie=F049.DES.TAS.INE9.10.M
- Código de serie `F049.DES.TAS.INE9.10.M`, de la URL y de resultados de búsqueda; el archivo no incluye código.
- Descargado el 2026-11-07: enero 2015 a octubre 2026, porcentaje mensual, serie original. El archivo no indica metodología (la página menciona `ENE_20` vigente y `ENE_18` discontinuada hasta 2018) ni si el valor es un trimestre móvil. Ver D14. A verificar: si la serie cruza un cambio de metodología.

### 6. IMACEC (Banco Central)

- Base de Datos Estadísticos: https://si3.bcentral.cl/Siete/ES/Siete/Cuadro/CAP_CCNN/MN_CCNN76/CCNN2018_IMACEC_01_A
- Descargado el 2026-11-07: enero 1997 a septiembre 2026, índice, serie original y serie empalmada. El archivo no trae código. A verificar: cuál es la base de referencia y cómo se empalma, antes de calcular variaciones a 12 meses.

## No verificado
- La CMF menciona la plataforma BEST ("Base Estadística en Series Temporales") en el dominio `www.best-cmf.cl`, con series de provisiones por riesgo de crédito por banco, cartera y grupo de clasificación (enero 2011 a mayo 2021 según un comunicado de 2021). Ese dominio no es `cmfchile.cl`: no se usará hasta confirmar que `cmfchile.cl` enlaza a él.
- Una serie histórica de mora desde 2008 (por comuna e institución, de la antigua SBIF) aparece en un documento de la CMF, pero la lista indexada llegaba solo a marzo de 2020. No se usa.
- Reglas de acceso automatizado de cmfchile.cl: no verificadas (robots.txt no accesible). Se descarga a mano.

## Consecuencia para el alcance

La comparación entre bancos solo es posible desde octubre de 2015. Los archivos mensuales traen las carteras comercial, consumo y vivienda por separado (el formato cambia en enero de 2022, ver D9). El cambio de régimen de 2020-2021 queda dentro de la ventana de 2015 a 2026 (unas 130 observaciones mensuales), más corta que los 200 meses imaginados en el diseño.

## Descargas pendientes

Pendientes: mora por cartera y región (fuente 2) y colocaciones por institución (fuente 3), solo si se necesitan como peso; antes se probará reconstruir el stock dividiendo monto moroso entre índice.
