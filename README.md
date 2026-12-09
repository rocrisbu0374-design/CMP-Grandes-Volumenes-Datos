# CMP | Manejo de Grandes Volúmenes de Datos

## Contexto
Repositorio académico para el diagnóstico y la preparación de telemetría **sintética** de un generador de campos magnéticos pulsantes (CMP). Se busca estudiar las desviaciones respecto a **30 Hz y 30 G**, detectar problemas de calidad y practicar el procesamiento con Linux, AWK, DuckDB y pandas.

**Materia:** Manejo de Grandes Volúmenes de Datos (Maestría en Ciencia de Datos).  
**Equipo:** Juan Roberto Lemus Millán y David Hernández Castañeda.  
**Número de equipo:** pendiente de indicar conforme a Classroom.  
**Evidencia 4:** GitHub - commits, rama, pull request integrado y conflicto resuelto.

## Estructura

```text
CMP-Grandes-Volumenes-Datos/
├── README.md
├── .gitignore
├── data/
│   ├── cmp_muestra_30000.csv         # 30,000 registros sintéticos, 19 columnas
│   └── cmp_validos.csv              # 29,956 utilizables con reglas de E2
├── scripts/
│   ├── 00_ejecutar_evidencia.sh      # Diagnóstico y agrupación AWK
│   ├── 01_conteo_por_corrida.awk
│   ├── 02_sumas_por_pulso.awk
│   └── 03_separar_validos_cuarentena.awk
├── sql/
│   └── 05_consultas_window_duckdb.sql
├── notebooks/
│   ├── Equipo_E2_Preprocesamiento.ipynb
│   └── Equipo_E3_Analitica.ipynb
├── docs/
│   ├── criterios_de_calidad.md
│   ├── diagnostico_calidad.md
│   ├── roles_equipo.md
│   └── GUIA_E4_GITHUB.md
├── evidencias/
│   └── README.md
└── resultados/
    └── README.md
```

## Resultados documentados para la muestra E2

| Control | Resultado |
|---|---:|
| Registros originales | 30,000 |
| Variables | 19 |
| Campo magnético vacío | 30 |
| Frecuencias negativas | 14 |
| ID duplicados | 0 |
| Registros utilizables | 29,956 |
| Registros en cuarentena | 44 |

Los datos son **sintéticos**. Ninguna conclusión de la simulación acredita el funcionamiento del prototipo físico. No sustituir valores medidos por los objetivos de 30 Hz / 30 G.

## Cómo ejecutar las verificaciones (Ubuntu / Bash)

Desde la carpeta raíz del repositorio:

```bash
bash scripts/00_ejecutar_evidencia.sh
```

Las salidas se escriben en `resultados/`; por diseño no se suben las salidas generadas automáticamente.

Las consultas SQL se encuentran en `sql/`; los cuadernos de las Evidencias 2 y 3 están en `notebooks/`.

## Evidencia 4: colaboración en GitHub

Consultar **[GUÍA E4](docs/GUIA_E4_GITHUB.md)**. La rama de práctica y el conflicto se crearán en GitHub por ambos colaboradores; no forman parte de este paquete inicial. La captura se obtiene **durante el conflicto real**, antes de resolverlo, y se agrega a `evidencias/` después de realizar el merge.

## Seguridad y reproducibilidad

Este repositorio usa solo datos sintéticos. No subir el CSV de más de 1 GB, bitácoras experimentales originales no autorizadas, datos de participantes, credenciales ni archivos `.env`.
