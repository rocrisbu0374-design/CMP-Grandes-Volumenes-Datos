# Scripts de preprocesamiento (Evidencia 2)

Ubicarse en la raíz del repositorio y ejecutar:

```bash
bash scripts/00_ejecutar_evidencia.sh
```

El lanzador corre GREP y los dos programas AWK de agrupación, comprueba duplicados y separa 29,956 registros utilizables de 44 registros en cuarentena. Las salidas se guardan en `resultados/` sin modificar los datos originales.

El parser AWK se ha diseñado para el CSV de práctica, con 19 campos sin comas internas entrecomilladas; para CSV arbitrarios con campos quoted se recomienda un parser CSV.
