# Evidencia 2 - AWK 2: suma y promedio de campo, agrupados por pulso_on.
# Excluye filas con campo vacio y frecuencia negativa solo del promedio.
# Frecuencia y campo observados son SINTETICOS; no implica causalidad.
BEGIN {
    FS=","; OFS=",";
    print "pulso_on,registros_totales,registros_validos,suma_campo_G,promedio_campo_G,promedio_frecuencia_Hz"
}
NR==1 { next }
{
    grupo=$16
    total[grupo]++
    valido=($14!="" && $12 ~ /^[0-9]+([.][0-9]+)?$/)
    if (valido) {
        n[grupo]++
        sumaG[grupo]+=$14+0
        sumaHz[grupo]+=$12+0
    }
}
END {
    for (i=0;i<=1;i++) {
        if (n[i]>0) {
            printf "%d,%d,%d,%.4f,%.4f,%.4f\n", i,total[i]+0,n[i]+0,sumaG[i],sumaG[i]/n[i],sumaHz[i]/n[i]
        } else {
            printf "%d,%d,0,0.0000,NA,NA\n",i,total[i]+0
        }
    }
}
