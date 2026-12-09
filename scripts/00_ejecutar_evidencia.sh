#!/usr/bin/env bash
# Evidencia 2: verificacion de CSV sintetico, GREP y AWK.
set -euo pipefail
RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$RAIZ"
ARCHIVO="data/cmp_muestra_30000.csv"
[ -f "$ARCHIVO" ] || { echo "No se encontro $ARCHIVO" >&2; exit 1; }
mkdir -p resultados
printf '=== 1. REGISTROS ===\n'
wc -l "$ARCHIVO"
printf '\n=== 2. GREP CON EXPRESIONES REGULARES ===\n'
printf 'Gauss vacio: '
grep -Ec '^([^,]*,){13},' "$ARCHIVO" || true
printf 'Frecuencia negativa: '
grep -Ec '^([^,]*,){11}-[0-9]+([.][0-9]+)?,' "$ARCHIVO" || true
printf '\n=== 3. CALIDAD ESTRUCTURAL ===\n'
awk -F, 'NR>1 && NF!=19 {mal++} END {print "Filas con numero de campos distinto de 19:", mal+0}' "$ARCHIVO"
awk -F, 'NR>1 {if ($1 in visto) rep++; visto[$1]=1} END {print "IDs duplicados:", rep+0}' "$ARCHIVO"
printf '\n=== 4. CONTEO POR CORRIDA ===\n'
awk -f scripts/01_conteo_por_corrida.awk "$ARCHIVO" | tee resultados/conteo_por_corrida.csv
printf '\n=== 5. SUMAS POR ESTADO DEL PULSO ===\n'
awk -f scripts/02_sumas_por_pulso.awk "$ARCHIVO" | tee resultados/sumas_por_pulso.csv
printf '\n=== 6. CUARENTENA REVERSIBLE ===\n'
awk -v limpios="resultados/cmp_validos.csv" -v rechazo="resultados/cmp_cuarentena.csv" -f scripts/03_separar_validos_cuarentena.awk "$ARCHIVO"
printf 'Validos: '
awk 'END {print NR-1}' resultados/cmp_validos.csv
printf 'Cuarentena: '
awk 'END {print NR-1}' resultados/cmp_cuarentena.csv
