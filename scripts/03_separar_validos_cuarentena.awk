# Opcional: NO sobreescribe el original. Separa errores bajo dos reglas.
# Uso: awk -v limpios="cmp_validos.csv" -v rechazo="cmp_cuarentena.csv" -f 03_separar_validos_cuarentena.awk cmp_muestra_30000.csv
BEGIN { FS=","; OFS=","; if(limpios=="" || rechazo=="") exit 2 }
NR==1 { print $0 > limpios; print $0 ",motivo_diagnostico" > rechazo; next }
{
    motivo=""
    if (NF!=19) motivo="numero_columnas"
    if ($14=="") motivo=motivo (motivo==""?"":"+") "campo_vacio"
    if ($12 ~ /^-[0-9]+([.][0-9]+)?$/) motivo=motivo (motivo==""?"":"+") "frecuencia_negativa"
    if (motivo=="") { print $0 > limpios; n_ok++ }
    else { print $0 "," motivo > rechazo; n_bad++ }
}
END { printf "Validados: %d | Cuarentena: %d | Total: %d\n",n_ok,n_bad,n_ok+n_bad > "/dev/stderr" }
