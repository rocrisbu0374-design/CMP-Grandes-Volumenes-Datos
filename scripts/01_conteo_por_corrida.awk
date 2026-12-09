# Evidencia 2 - AWK 1: conteo agrupado por corrida_referencia.
# Fuente: cmp_muestra_30000.csv (19 columnas, sin comas internas).
BEGIN {
    FS=","; OFS=",";
    print "corrida,registros,gauss_vacio,frecuencia_negativa,registros_sin_ambos_errores"
}
NR==1 { next }
{
    corrida=$3
    total[corrida]++
    vacio=($14=="")
    negativa=($12 ~ /^-[0-9]+([.][0-9]+)?$/)
    if (vacio) falta[corrida]++
    if (negativa) frecneg[corrida]++
    if (!vacio && !negativa) util[corrida]++
}
END {
    for (i=1; i<=6; i++) {
        print i, total[i]+0, falta[i]+0, frecneg[i]+0, util[i]+0
    }
}
