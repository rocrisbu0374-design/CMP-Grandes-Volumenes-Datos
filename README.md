# CMP | Pipeline integrado de datos - Evidencia 5

**Maestría en Ciencia de Datos · Manejo de Grandes Volúmenes de Datos**  
**Equipo:** David Hernández Castañeda y Juan Roberto Lemus Millán  
**Nombre de entrega:** `Hernandez-Lemus_E5_Pipeline`

## 1. Objetivo y procedencia

Este repositorio contiene un pipeline didáctico **ejecutable** de recolección/ingesta, diagnóstico, limpieza reversible, análisis mediante funciones ventana de SQL y exportación de datos. Su finalidad es estudiar la calidad de la telemetría de un generador de campos magnéticos pulsantes (CMP), con objetivos tecnológicos de **30 Hz y 30 G**.

**Importante:** la base de este ejercicio es **sintética**. Las 30,000 filas NO son 30,000 mediciones físicas y NO deben confundirse con las 90 corridas experimentales reales de otra bitácora de investigación. No se imputa una lectura ausente ni se altera una lectura por estar lejos del valor objetivo.

**Fuente:** `datos/cmp_muestra_30000.csv` (19 columnas, UTF-8, 30,000 filas).  
**Huella SHA-256 fuente:** `48642142d327d69095ba11df2ddce0d6e24d9deaabe43e283fda88f73db10138`.

## 2. Ejecución rápida - reproducible de inicio a fin

Requisitos **modo portable:** Ubuntu/Linux, macOS, Windows o Colab con Python 3.10+; únicamente bibliotecas estándar de Python, incluyendo `sqlite3`. En Ubuntu se puede ejecutar:

```bash
git clone https://github.com/rocrisbu0374-design/CMP-Grandes-Volumenes-Datos.git
cd CMP-Grandes-Volumenes-Datos
python3 scripts/pipeline_e5.py --modo portable
python3 -m unittest discover -s pruebas -v
```

**Si trabajas con una copia ZIP del repositorio, omite `git clone`** y abre la terminal directamente en la carpeta descomprimida. También funciona:

```bash
bash scripts/ejecutar_pipeline_e5.sh portable
```

En Windows PowerShell (desde la carpeta raíz):

```powershell
py -3 scripts/pipeline_e5.py --modo portable
py -3 -m unittest discover -s tests -v
```

**Resultado de control:** `30,000` lecturas de origen, `29,956` válidas, `44` en cuarentena, `6` corridas en el resumen SQL. Los scripts **nunca modifican** el CSV original.

### Modalidad completa: DuckDB y Parquet

Esta modalidad recupera el formato Parquet utilizado en la Evidencia 3. Requiere conexión a Internet para instalar DuckDB (o tenerlo ya instalado):

```bash
python3 -m pip install -r requirements-e5.txt
python3 scripts/pipeline_e5.py --modo completo
```

Esta segunda opción sustituye la compresión GZIP de la etapa 5 por **Parquet ZSTD y una consulta ventana en DuckDB**. El script comprueba que el Parquet tenga el mismo número de registros que el CSV validado. No debe confundirse el resultado portable GZIP con una medición real de Parquet. **Las métricas numéricas más abajo corresponden únicamente al modo portable ejecutado y probado aquí.** Si ejecutas `--modo completo`, utiliza las métricas NUEVAS que se generen en tu computadora/Colab para reportar Parquet.

## 3. Arquitectura del pipeline

```text
datos/cmp_muestra_30000.csv (30,000; 19 columnas)
     |
     v
01 INGESTA y verificacion del esquema + SHA-256
     |
     v
02 DIAGNOSTICO por fila: campo vacio, frecuencia negativa, ID/estructura
     |
     v
03 LIMPIEZA REVERSIBLE: 29,956 validos + 44 cuarentena
     |
     v
04 ANALISIS SQL SQLite: LAG() + 6 grupos por corrida
     |
     v
05 EXPORTACION: CSV.GZ (portable) / Parquet ZSTD (completo, DuckDB)
     |
     v
metricas_etapas.csv + reporte_ejecucion.json
```

La etapa SQL agrupa las corridas y calcula las medias de campo y frecuencia con pulso encendido, los cambios entre lecturas consecutivas mediante `LAG()` y el conteo simultáneo dentro de tolerancias **didácticas** de ±1.5 Hz y ±1.5 G. No son criterios de aceptación clínica ni valores calibrados del prototipo.

## 4. Artefactos de cada etapa

| Etapa | Archivo(s) creado(s) dentro de `resultados/e5/` | Comprobación |
|---|---|---|
| 1. Ingesta | `01_ingesta.csv` | Huella SHA-256 idéntica al origen |
| 2. Diagnóstico | `02_diagnostico.csv` | Estado y motivo por registro (30,000 filas) |
| 3. Limpieza | `03_validos.csv` y `03_cuarentena.csv` | 29,956 + 44 = 30,000, sin pérdida |
| 4. SQL | `04_analisis_sqlite.sqlite`, `04_lag_muestra.csv`, `04_resumen_por_corrida.csv` | 6 corridas; 29,956 lecturas SQL |
| 5. Exportación | `05_validos.csv.gz` (portable) **o** `05_validos.parquet` y `05_ventana_duckdb.csv` (completo) | Las filas exportadas coinciden con las válidas |
| Reporte | `metricas_etapas.csv`, `reporte_ejecucion.json` | Tiempo, tamaños, conteos, fecha y plataforma |

> Los resultados son regenerables; la carpeta `resultados/e5/` está excluida de Git por `.gitignore`. La tabla de referencia medida se guarda en `docs/metricas_e5_portable.csv`. Para entregar nuevas mediciones, actualiza esa evidencia desde tu propia ejecución.

## 5. Métricas medidas: ejecución real del modo portable

**Entorno de esta medición:** GNU/Linux, Python 3.13.5, SQLite 3.46.1. Los tiempos dependen de la máquina y cada ejecución; la tabla no representa los tiempos de Google Colab ni una ejecución DuckDB/Parquet.

**Definición de tamaño:** «Tamaño de salida» es la **suma de bytes de los artefactos nuevos de esa etapa**, no un indicador del consumo de RAM. Esto permite reproducir exactamente el valor consultando los archivos.

| Etapa | Filas entrada → salida | Tiempo (s) | Tamaño salida (bytes) | MiB aprox. |
|---|---:|---:|---:|---:|
| 1. Ingesta | 30,000 → 30,000 | 0.039074 | 2,692,288 | 2.568 |
| 2. Diagnóstico | 30,000 → 30,000 | 0.344898 | 578,771 | 0.552 |
| 3. Limpieza + cuarentena | 30,000 → 29,956 (+44 cuarentena) | 0.066423 | 2,693,428 | 2.569 |
| 4. Análisis SQL / LAG | 29,956 → 6 corridas | 0.204604 | 1,565,437 | 1.493 |
| 5. CSV GZIP | 29,956 → 29,956 | 0.115639 | 434,089 | 0.414 |

**Control adicional de tamaños:** CSV validado `2,688,054 bytes`; CSV comprimido GZIP `434,089 bytes` (**83.85 % menos bytes**). El tiempo total de esta ejecución fue aproximadamente `0.780 s` e incluye controles, escrituras y reporte; no es la suma exacta de la columna anterior.

**Cómo medir en TU equipo:**

```bash
python3 scripts/pipeline_e5.py --modo portable
cat resultados/e5/metricas_etapas.csv
cat resultados/e5/reporte_ejecucion.json
```

No edites estos números manualmente para que aparenten otro rendimiento. Si las cifras difieren, guarda las obtenidas en tu equipo con sus condiciones de ejecución.

## 6. Reglas de calidad, decisiones y limitaciones

- `campo_modelado_G` vacío → **cuarentena** (`30` filas); nunca sustituir por `30 G`.
- `frecuencia_modelada_Hz < 0` → **cuarentena** (`14` filas); no cambiar a positivo sin respaldo.
- IDs duplicados, vacíos y estructura no compatible con 19 columnas → cuarentena si aparecieran en nuevos CSV (0 en esta muestra).
- 0 registros descartados sin constancia: validado + cuarentena = total.
- El CSV de origen conserva su SHA-256 y el CSV validado coincide exactamente con el de Evidencia 2.
- Los valores de campo diferentes de 30 G NO se clasifican automáticamente como errores de captura.
- En el código los intervalos ±1.5 Hz y ±1.5 G son exclusivamente un criterio de exploración estadística.

## 7. Archivos del repositorio

```text
README.md
requirements-e5.txt
.gitignore
data/
  cmp_muestra_30000.csv
  cmp_validos.csv                 # referencia preexistente E2
scripts/
  00_ejecutar_evidencia.sh       # GREP/AWK de Evidencia 2
  01_conteo_por_corrida.awk
  02_sumas_por_pulso.awk
  03_separar_validos_cuarentena.awk
  pipeline_e5.py                 # E5 reproducible
  ejecutar_pipeline_e5.sh
sql/
  05_consultas_window_duckdb.sql
notebooks/
  Equipo_E2_Preprocesamiento.ipynb
  Equipo_E3_Analitica.ipynb
tests/
  test_pipeline_e5.py
resultados/
  e5/                             # se genera al ejecutar; no versionar
docs/
  metricas_e5_portable.csv
  GUIA_E5_PASO_A_PASO.md
  REVISION_CRUZADA_PENDIENTE.md
  [documentos anteriores de E4]
evidencias/
  [archivos anteriores de E4]
```

## 8. Cómo verificar las pruebas y colaborar en GitHub

Ejecuta `python3 -m unittest discover -s tests -v`; deben pasar **6 pruebas**: integridad del origen, conteos de las causas, coincidencia con los válidos de E2, conservación de cuarentena, ventana SQL y comprobación de la compresión.

Para entregar E5, **actualizar este README en el repositorio real**, idealmente mediante una rama y pull request de David o Roberto. No basta con dejar el README en una copia local. Después confirmar que la página de GitHub muestra el comando de ejecución, las métricas y los archivos `scripts/pipeline_e5.py`, `requirements-e5.txt`, `tests/test_pipeline_e5.py` y `docs/metricas_e5_portable.csv`.

## 9. Revisión cruzada con otro equipo (requisito pendiente de fuente)

El profesor pide revisar **un repositorio de OTRO equipo de la clase**, con 3 fortalezas y 3 sugerencias, y entregar un PDF. No se recibió un enlace verificable de otro equipo en los materiales disponibles, por lo que **no se presenta una evaluación inventada**. Se incluye una plantilla revisable en `docs/REVISION_CRUZADA_PENDIENTE.md` y un PDF para completar cuando el otro equipo comparta su URL. Para verificar con rigor, cada comentario deberá citar el archivo, sección o commit observado.

## 10. Enlaces y entrega Classroom

- **Repositorio del equipo:** https://github.com/rocrisbu0374-design/CMP-Grandes-Volumenes-Datos
- **Entrega:** URL del repositorio actualizado + PDF de revisión cruzada verificable.
- **Archivo a nombrar:** `Hernandez-Lemus_E5_Pipeline` (para la evidencia de equipo).
- **Fecha límite mostrada:** 20 de diciembre de 2026, 23:59 h.

> Este paquete contiene una actualización **lista para subir**, no una modificación ya publicada en GitHub. Las métricas corresponden a un ensayo local real sobre el CSV sintético del equipo.
