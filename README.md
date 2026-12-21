# CMP | Pipeline integrado de datos - Evidencia 5

**Maestría en Ciencia de Datos**  
**Asignatura:** Manejo de Grandes Volúmenes de Datos  
**Equipo:** David Hernández Castañeda y Juan Roberto Lemus Millán  
**Nombre de entrega:** Hernandez-Lemus_E5_Pipeline

[Repositorio del equipo](https://github.com/rocrisbu0374-design/CMP-Grandes-Volumenes-Datos)

[Versión del código verificada](https://github.com/rocrisbu0374-design/CMP-Grandes-Volumenes-Datos/tree/3d76c609e213fbbdc1fa542694f8ed811fff5068)

---

## 1. Objetivo y procedencia de los datos

Desarrollar un pipeline integrado y reproducible para la ingesta, diagnóstico, limpieza, análisis y exportación de datos de telemetría de un generador de campos magnéticos pulsantes (CMP).

El proyecto utiliza 30,000 registros sintéticos distribuidos en 19 columnas.

Los objetivos tecnológicos de referencia son:

- Frecuencia de 30 Hz.
- Campo magnético de 30 G.
- Tolerancia didáctica de ±1.5 Hz.
- Tolerancia didáctica de ±1.5 G.

**Importante:** Los datos utilizados son sintéticos y tienen fines académicos. No representan mediciones físicas ni las 90 corridas experimentales de la investigación.

## 2. Requisitos del sistema

- Python 3.10 o superior.
- SQLite mediante la biblioteca estándar de Python.
- Git para clonar el repositorio o descarga mediante ZIP.
- Windows, Linux o macOS.

El modo portable permite ejecutar las cinco etapas sin instalar paquetes externos.

## 3. Instalación y configuración

### 3.1 Clonar el repositorio

```bash
git clone https://github.com/rocrisbu0374-design/CMP-Grandes-Volumenes-Datos.git
cd CMP-Grandes-Volumenes-Datos
```

Si se descarga el repositorio en formato ZIP, descomprimirlo y abrir la terminal en la carpeta raíz del proyecto.

### 3.2 Archivos de entrada y salida

| Elemento | Ubicación |
|---|---|
| Datos originales | `data/cmp_muestra_30000.csv` |
| Referencia de Evidencia 2 | `data/cmp_validos.csv` |
| Programa principal | `scripts/pipeline_e5.py` |
| Ejecución mediante Bash | `scripts/ejecutar_pipeline_e5.sh` |
| Pruebas automatizadas | `tests/test_pipeline_e5.py` |
| Resultados generados | `resultados/e5/` |

El modo portable no requiere credenciales ni variables de entorno.

## 4. Ejecución del pipeline completo

Ejecutar los comandos correspondientes al sistema operativo desde la carpeta raíz del proyecto.

### 4.1 Windows PowerShell

```powershell
py -3 scripts/pipeline_e5.py --modo portable
py -3 -m unittest discover -s tests -v
```

### 4.2 Linux o macOS

```bash
python3 scripts/pipeline_e5.py --modo portable
python3 -m unittest discover -s tests -v
```

### 4.3 Ejecución alternativa mediante Bash

```bash
bash scripts/ejecutar_pipeline_e5.sh portable
```

### 4.4 Resultado esperado

Al finalizar correctamente se deberá mostrar:

```text
PIPELINE E5 CMP TERMINADO
Origen 30000 | validos 29956 | cuarentena 44 | modo: portable
```

Las seis pruebas automatizadas deberán finalizar con el resultado `OK`.

## 5. Arquitectura del pipeline

El procesamiento se encuentra organizado en cinco etapas.

### Etapa 1. Ingesta

- Lectura del archivo CSV original.
- Verificación del esquema de 19 columnas.
- Comprobación de integridad mediante SHA-256.
- Conservación del archivo original.

### Etapa 2. Diagnóstico

- Identificación de campos vacíos.
- Detección de frecuencias negativas o no finitas.
- Identificación de registros duplicados.
- Verificación de la estructura de los registros.

### Etapa 3. Limpieza reversible

- Separación de registros válidos.
- Identificación de registros en cuarentena.
- Conservación de los motivos de las anomalías.
- Preservación de los datos originales sin imputación.

### Etapa 4. Análisis SQL

- Procesamiento mediante SQLite.
- Aplicación de la función de ventana LAG().
- Cálculo de promedios.
- Análisis de cambios entre lecturas consecutivas.
- Agrupación de resultados por corrida.

### Etapa 5. Exportación

- Exportación de registros válidos.
- Compresión mediante GZIP.
- Verificación de integridad de los datos comprimidos.
- Generación de métricas de ejecución.

## 6. Métricas de tiempo y tamaño por etapa

### Entorno de ejecución verificado

| Parámetro | Valor |
|---|---|
| Fecha de verificación | 20 de diciembre de 2026 |
| Sistema operativo | Linux x86_64 |
| Python | 3.12.16 |
| SQLite | 3.55.0 |
| Modalidad | Portable |
| Registros originales | 30,000 |
| Columnas | 19 |

### Resultados de ejecución

| Etapa | Script / Comando | Entrada | Salida | Tiempo de ejecución | Tamaño de datos | Estado/Notas |
|---|---|---|---|---:|---:|---|
| 1. Ingesta | `scripts/pipeline_e5.py` | 30,000 filas | `01_ingesta.csv` | 0.048295 s | 2,692,288 bytes | Integridad verificada |
| 2. Diagnóstico | `scripts/pipeline_e5.py` | 30,000 filas | `02_diagnostico.csv` | 0.347507 s | 578,771 bytes | 44 anomalías |
| 3. Limpieza | `scripts/pipeline_e5.py` | 30,000 filas | `03_validos.csv` y `03_cuarentena.csv` | 0.084956 s | 2,693,428 bytes | 29,956 válidos |
| 4. Análisis SQL | `scripts/pipeline_e5.py` | 29,956 filas | SQLite, muestra LAG y resumen CSV | 0.209207 s | 1,565,437 bytes | 6 corridas |
| 5. Exportación | `scripts/pipeline_e5.py` | 29,956 filas | `05_validos.csv.gz` | 0.129308 s | 434,089 bytes | Compresión verificada |

**Tiempo total de ejecución reportado: 0.833535 segundos.**

El tiempo total incluye controles adicionales del procesamiento.

Los tamaños corresponden a la suma de los archivos generados en cada etapa. Los tiempos pueden variar dependiendo del hardware y las condiciones de ejecución.

Las etapas de análisis SQL y exportación utilizan el mismo conjunto de registros válidos.

## 7. Métricas de calidad de los datos

| Indicador | Resultado |
|---|---:|
| Registros iniciales | 30,000 |
| Registros válidos | 29,956 |
| Registros en cuarentena | 44 |
| Identificadores duplicados | 0 |
| Campos magnéticos vacíos | 30 |
| Frecuencias negativas o no finitas | 14 |
| Registros sin contabilizar | 0 |
| Porcentaje de datos limpios | 99.8533 % |
| Porcentaje de datos en cuarentena | 0.1467 % |

### Cálculo del porcentaje de datos limpios

Porcentaje limpio = (Registros válidos / Registros iniciales) × 100

Porcentaje limpio = (29,956 / 30,000) × 100

**Resultado: 99.8533 %**

### Comprobación de integridad

29,956 registros válidos + 44 registros en cuarentena = 30,000 registros originales.

Se conserva la totalidad de los registros procesados.

### Huella SHA-256 del archivo original

```text
48642142d327d69095ba11df2ddce0d6e24d9deaabe43e283fda88f73db10138
```

## 8. Archivos generados

Los resultados se almacenan en la carpeta `resultados/e5/`.

| Archivo | Descripción |
|---|---|
| `01_ingesta.csv` | Copia íntegra de los datos originales |
| `02_diagnostico.csv` | Diagnóstico de calidad |
| `03_validos.csv` | Registros válidos |
| `03_cuarentena.csv` | Registros con anomalías |
| `04_analisis_sqlite.sqlite` | Base de datos SQLite |
| `04_lag_muestra.csv` | Muestra de la función LAG |
| `04_resumen_por_corrida.csv` | Resultados agrupados |
| `05_validos.csv.gz` | Datos válidos comprimidos |
| `metricas_etapas.csv` | Tiempos y tamaños por etapa |
| `reporte_ejecucion.json` | Reporte general de ejecución |

## 9. Pruebas automatizadas

Se realizaron seis pruebas automatizadas para comprobar el funcionamiento del pipeline.

| Prueba | Resultado |
|---|---|
| Integridad del archivo original | Aprobada |
| Número de registros | Aprobada |
| Coincidencia con la Evidencia 2 | Aprobada |
| Conservación de la cuarentena | Aprobada |
| Análisis SQL y funciones de ventana | Aprobada |
| Métricas y compresión | Aprobada |

**Resultado global: 6 de 6 pruebas satisfactorias.**

## 10. Solución de problemas

### No se encuentra el archivo de entrada

Comprobar que existe el archivo `data/cmp_muestra_30000.csv` y que se está trabajando desde la carpeta raíz del repositorio.

### No se encuentran las pruebas

Verificar que existe la carpeta `tests` y que contiene el archivo `test_pipeline_e5.py`.

### Los resultados son diferentes

Comprobar la integridad del archivo original mediante SHA-256 y revisar los registros enviados a cuarentena.

### No se encuentra DuckDB

La modalidad opcional `--modo completo` requiere DuckDB para realizar la exportación en formato Parquet ZSTD.

Las métricas presentadas corresponden exclusivamente a la modalidad portable con SQLite y GZIP.

## 11. Revisión cruzada

Se realizó la revisión técnica del repositorio de los compañeros:

- Alberto Daniel Islas Chavarín.
- Guadalupe Noemí Hernández Mares.

[Repositorio evaluado](https://github.com/Mimihernandez818/Equipo-1_E4_Git)

### Fortalezas identificadas

1. Organización e identificación del flujo de datos.
2. Generación local de datos sintéticos para pruebas.
3. Documentación de tiempos y tamaños de procesamiento.

### Sugerencias de mejora

1. Diferenciar el procesamiento de ventas sintéticas del tablero de COVID-19.
2. Incorporar indicadores detallados de limpieza y validación.
3. Unificar la identificación del equipo y la evidencia correspondiente.

La revisión cruzada completa se entrega mediante un documento PDF independiente en Google Classroom.

## 12. Conclusiones

El pipeline integrado permitió procesar 30,000 registros sintéticos de telemetría CMP mediante cinco etapas de procesamiento.

Se identificaron 44 registros con anomalías y se obtuvieron 29,956 registros válidos, equivalentes al 99.8533 % del conjunto original.

La separación de registros en cuarentena permitió conservar la trazabilidad de los datos. Las seis pruebas automatizadas finalizaron satisfactoriamente.

La implementación integra procesamiento de datos con Python, consultas SQL, funciones de ventana, validación de calidad y compresión de archivos.

---

**Elaborado por:**

- David Hernández Castañeda.
- Juan Roberto Lemus Millán.

**Evidencia 5 · Pipeline integrado.**

**Manejo de Grandes Volúmenes de Datos.**
