# Resumen del diagnóstico de calidad | Evidencia 2

Conjunto: `data/cmp_muestra_30000.csv` (30,000 filas de datos sintéticos, 19 columnas).

| Problema / prueba | Cantidad detectada | Tratamiento |
|---|---:|---|
| Campo magnético vacío (`campo_modelado_G`) | 30 | Conservar en cuarentena; no reemplazar con cero |
| Frecuencia negativa (`frecuencia_modelada_Hz`) | 14 | Conservar en cuarentena; no sustituir por 30 Hz |
| Identificadores duplicados | 0 | Sin eliminación de duplicados |
| Estructura distinta de 19 campos | 0 | Sin corrección estructural |
| Registros utilizables con las dos reglas | 29,956 | Emplear para análisis descriptivo |
| Registros de cuarentena | 44 | Revisar independientemente |

**Alcance:** los criterios anteriores son didácticos; el conjunto no acredita validez clínica ni experimental del prototipo.
