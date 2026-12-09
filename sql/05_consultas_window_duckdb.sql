-- CONSULTA 1. Secuencia temporal por corrida
WITH enumeradas AS (
    SELECT registro_id, corrida_referencia, bloque_simulado, t_relativo_ms,
        ROW_NUMBER() OVER (
            PARTITION BY corrida_referencia
            ORDER BY bloque_simulado, t_relativo_ms, registro_id
        ) AS orden_en_corrida
    FROM cmp
)
SELECT * FROM enumeradas
WHERE orden_en_corrida <= 3
ORDER BY corrida_referencia, orden_en_corrida;

-- CONSULTA 2. Variacion entre lecturas consecutivas
WITH vecinas AS (
    SELECT registro_id, corrida_referencia, bloque_simulado, t_relativo_ms,
        campo_modelado_G,
        LAG(campo_modelado_G) OVER (
            PARTITION BY corrida_referencia, bloque_simulado
            ORDER BY t_relativo_ms, registro_id
        ) AS campo_anterior_G
    FROM cmp
)
SELECT registro_id, corrida_referencia, bloque_simulado, t_relativo_ms,
       campo_modelado_G, campo_anterior_G,
       ROUND(campo_modelado_G - campo_anterior_G, 4) AS variacion_G
FROM vecinas
ORDER BY registro_id LIMIT 12;

-- CONSULTA 3. Promedios por corrida con pulso encendido
SELECT registro_id, corrida_referencia,
    ROUND(AVG(frecuencia_modelada_Hz) OVER (
       PARTITION BY corrida_referencia
    ), 4) AS media_frecuencia_Hz,
    ROUND(AVG(campo_modelado_G) OVER (
       PARTITION BY corrida_referencia
    ), 4) AS media_campo_G
FROM cmp
WHERE pulso_on = 1
ORDER BY registro_id LIMIT 12;

-- CONSULTA 4. Cumplimiento acumulado de 30 Hz y 30 G
WITH activos AS (
   SELECT registro_id, corrida_referencia, bloque_simulado, t_relativo_ms,
      CASE WHEN ABS(frecuencia_modelada_Hz - 30) <= 1.5
                  AND ABS(campo_modelado_G - 30) <= 1.5
           THEN 1 ELSE 0 END AS cumple_ambos
   FROM cmp
   WHERE pulso_on = 1
), acumulados AS (
    SELECT *, SUM(cumple_ambos) OVER (
        PARTITION BY corrida_referencia
        ORDER BY bloque_simulado, t_relativo_ms, registro_id
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS cumplen_acumulados
    FROM activos
)
SELECT registro_id, corrida_referencia, bloque_simulado,
       t_relativo_ms, cumple_ambos, cumplen_acumulados
FROM acumulados ORDER BY registro_id LIMIT 12;

-- CONSULTA 5. Ordenamiento de las corridas por desviacion conjunta
WITH resumen AS (
   SELECT corrida_referencia, COUNT(*) AS lecturas_encendidas,
     AVG(ABS(frecuencia_modelada_Hz - 30.0) / 30.0 +
         ABS(campo_modelado_G - 30.0) / 30.0) AS error_relativo_conjunto
   FROM cmp
   WHERE pulso_on = 1
   GROUP BY corrida_referencia
)
SELECT corrida_referencia, lecturas_encendidas,
       ROUND(error_relativo_conjunto, 6) AS error_relativo_conjunto,
       DENSE_RANK() OVER (
          ORDER BY error_relativo_conjunto ASC
       ) AS rango_relativo
FROM resumen ORDER BY rango_relativo, corrida_referencia;

