#!/usr/bin/env python3
"""E5 CMP: pipeline auditable y reproducible sobre 30 000 lecturas SINTETICAS.

Uso sin dependencias externas (Python >= 3.10):
    python scripts/pipeline_e5.py --modo portable

Uso con DuckDB (pip install -r requirements-e5.txt):
    python scripts/pipeline_e5.py --modo completo

Nunca modifica el CSV fuente; deja validos y cuarentena por separado.
"""
from __future__ import annotations

import argparse
import csv
from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import sqlite3
import sys
from time import perf_counter

RAIZ = Path(__file__).resolve().parent.parent
ENTRADA_DEFAULT = RAIZ / "data" / "cmp_muestra_30000.csv"
SALIDA_DEFAULT = RAIZ / "resultados" / "e5"
CAMPOS = [
    "registro_id", "origen_registro", "corrida_referencia", "bloque_simulado",
    "t_relativo_ms", "bobina_id", "espiras_reales", "diodo", "voltaje_modelado_V",
    "corriente_modelada_A", "frecuencia_set_Hz", "frecuencia_modelada_Hz",
    "gauss_referencia_G", "campo_modelado_G", "duty_modelado_pct", "pulso_on",
    "temperatura_modelada_C", "distancia_gaussimetro_cm", "calidad_fila",
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def bytes_de(*paths: Path) -> int:
    return sum(p.stat().st_size for p in paths if p.exists())


def csv_writer(path: Path, fields: list[str]):
    f = path.open("w", newline="", encoding="utf-8")
    w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    return f, w


def anomalias(row: dict, vistos: set[str]) -> list[str]:
    errs = []
    rid = (row.get("registro_id") or "").strip()
    if None in row or any(row.get(k) is None for k in CAMPOS):
        errs.append("estructura_incorrecta")
    if not rid:
        errs.append("id_vacio")
    elif rid in vistos:
        errs.append("id_duplicado")
    else:
        vistos.add(rid)
    if (row.get("campo_modelado_G") or "").strip() == "":
        errs.append("campo_vacio")
    freq_txt = (row.get("frecuencia_modelada_Hz") or "").strip()
    try:
        freq = float(freq_txt)
        if not (freq >= 0.0) or not (freq < float("inf")):
            errs.append("frecuencia_negativa_o_no_finita")
    except (ValueError, TypeError):
        errs.append("frecuencia_no_numerica")
    return errs


def append_metric(metrics: list[dict], order: int, name: str,
                  start: float, rows_in: int, rows_out: int,
                  sources: list[Path], outputs: list[Path], notes: str) -> None:
    elapsed = perf_counter() - start
    metrics.append({
        "orden": order, "etapa": name, "segundos": round(elapsed, 6),
        "filas_entrada": rows_in, "filas_salida": rows_out,
        "bytes_entrada": bytes_de(*sources), "bytes_salida": bytes_de(*outputs),
        "archivos_salida": "; ".join(p.name for p in outputs), "nota": notes,
    })


def run(input_path: Path, out_dir: Path, mode: str) -> dict:
    if not input_path.exists():
        raise FileNotFoundError(f"No se encontro el CSV: {input_path}")
    if mode == "completo":
        try:
            import duckdb  # type: ignore
        except ImportError as exc:
            raise RuntimeError(
                "Modo completo requiere DuckDB. Ejecuta: "
                "python -m pip install -r requirements-e5.txt") from exc
    else:
        duckdb = None

    out_dir.mkdir(parents=True, exist_ok=True)
    start_all = perf_counter()
    original_sha = sha256(input_path)
    metrics: list[dict] = []
    status_count: Counter = Counter()
    n_total = n_ok = n_bad = 0

    # 1) Ingesta: copia exacta del archivo y verificacion de encabezados.
    tic = perf_counter()
    ingesta = out_dir / "01_ingesta.csv"
    if ingesta.resolve() != input_path.resolve():
        with input_path.open("rb") as src, ingesta.open("wb") as dst:
            shutil.copyfileobj(src, dst)
    with ingesta.open(newline="", encoding="utf-8-sig") as f:
        r = csv.reader(f)
        header = next(r)
        if header != CAMPOS:
            raise ValueError(f"El esquema fuente NO tiene las 19 columnas esperadas: {header!r}")
        n_total = sum(1 for _ in r)
    if sha256(ingesta) != original_sha:
        raise AssertionError("La copia de ingesta no es identica al origen")
    append_metric(metrics, 1, "Ingesta y control de esquema", tic,
                  n_total, n_total, [input_path], [ingesta], "19 columnas; copia SHA-256 identica")

    # 2) Diagnostico por fila y causa (sin eliminar ni reescribir originales).
    tic = perf_counter()
    diag_path = out_dir / "02_diagnostico.csv"
    seen_ids: set[str] = set()
    estado: list[tuple[dict, list[str]]] = []
    f_diag, diag = csv_writer(diag_path, ["fila_origen", "registro_id", "estado", "motivos"])
    try:
        with ingesta.open(newline="", encoding="utf-8") as fin:
            reader = csv.DictReader(fin)
            for i, row in enumerate(reader, 2):
                errors = anomalias(row, seen_ids)
                estado.append((row, errors))
                for err in errors:
                    status_count[err] += 1
                diag.writerow({"fila_origen": i, "registro_id": row.get("registro_id", ""),
                               "estado": "CUARENTENA" if errors else "VALIDO",
                               "motivos": "+".join(errors)})
    finally:
        f_diag.close()
    n_bad = sum(bool(errors) for _, errors in estado)
    n_ok = len(estado) - n_bad
    if len(estado) != n_total:
        raise AssertionError("No coinciden las filas leidas y diagnosticadas")
    append_metric(metrics, 2, "Diagnostico de calidad", tic,
                  n_total, n_total, [ingesta], [diag_path],
                  f"Filas afectadas: {n_bad}; motivos: {dict(status_count)}")

    # 3) Limpieza reversible: NO imputar ni corregir valores modelados.
    tic = perf_counter()
    validos = out_dir / "03_validos.csv"
    cuarentena = out_dir / "03_cuarentena.csv"
    fv, wv = csv_writer(validos, CAMPOS)
    fq, wq = csv_writer(cuarentena, CAMPOS + ["motivo_diagnostico"])
    try:
        for row, errors in estado:
            if errors:
                r = {k: row.get(k, "") for k in CAMPOS}
                r["motivo_diagnostico"] = "+".join(errors)
                wq.writerow(r)
            else:
                wv.writerow(row)
    finally:
        fv.close()
        fq.close()
    if n_ok + n_bad != n_total:
        raise AssertionError("No se conservaron todos los registros")
    append_metric(metrics, 3, "Limpieza reversible y cuarentena", tic,
                  n_total, n_ok, [ingesta], [validos, cuarentena],
                  f"Validos: {n_ok}; cuarentena: {n_bad}; sin imputacion")

    # 4) Analitica SQL con window function LAG en SQLite (Python stdlib).
    tic = perf_counter()
    dbpath = out_dir / "04_analisis_sqlite.sqlite"
    if dbpath.exists():
        dbpath.unlink()
    con = sqlite3.connect(str(dbpath))
    try:
        con.execute("CREATE TABLE lecturas (registro_id INTEGER, corrida INTEGER, bloque INTEGER, ms INTEGER, frecuencia REAL, campo REAL, pulso INTEGER)")
        with validos.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            con.executemany("INSERT INTO lecturas VALUES (?,?,?,?,?,?,?)", (
                (int(r["registro_id"]), int(r["corrida_referencia"]), int(r["bloque_simulado"]),
                 int(r["t_relativo_ms"]), float(r["frecuencia_modelada_Hz"]),
                 float(r["campo_modelado_G"]), int(r["pulso_on"])) for r in reader))
        con.execute("CREATE INDEX idx_lecturas_orden ON lecturas(corrida,bloque,ms,registro_id)")
        lag_path = out_dir / "04_lag_muestra.csv"
        f_lag, w_lag = csv_writer(lag_path, ["registro_id", "corrida", "bloque", "ms", "campo_G", "anterior_G", "delta_G"])
        try:
            lag_query = """
              WITH v AS (
                SELECT registro_id, corrida, bloque, ms, campo,
                  LAG(campo) OVER (PARTITION BY corrida,bloque ORDER BY ms,registro_id) AS previo
                FROM lecturas
              )
              SELECT registro_id,corrida,bloque,ms,campo,previo,ROUND(campo-previo,4)
              FROM v ORDER BY registro_id LIMIT 12
            """
            for row in con.execute(lag_query):
                w_lag.writerow(dict(zip(w_lag.fieldnames, row)))
        finally:
            f_lag.close()

        sum_path = out_dir / "04_resumen_por_corrida.csv"
        f_sum, w_sum = csv_writer(sum_path, ["corrida", "lecturas", "pulso_encendido", "media_frecuencia_activo_Hz",
                                         "media_campo_activo_G", "cambios_abs_promedio_G", "cumplen_30Hz_y_30G"])
        try:
            q = """
                WITH ventana AS (
                  SELECT *, LAG(campo) OVER (
                    PARTITION BY corrida, bloque ORDER BY ms, registro_id
                  ) AS anterior FROM lecturas
                )
                SELECT corrida, COUNT(*), SUM(CASE WHEN pulso=1 THEN 1 ELSE 0 END),
                  ROUND(AVG(CASE WHEN pulso=1 THEN frecuencia END),4),
                  ROUND(AVG(CASE WHEN pulso=1 THEN campo END),4),
                  ROUND(AVG(CASE WHEN pulso=1 AND anterior IS NOT NULL
                    THEN ABS(campo-anterior) END),4),
                  SUM(CASE WHEN pulso=1 AND ABS(frecuencia-30.0)<=1.5
                    AND ABS(campo-30.0)<=1.5 THEN 1 ELSE 0 END)
                FROM ventana GROUP BY corrida ORDER BY corrida
            """
            group_rows = list(con.execute(q))
            for r in group_rows:
                w_sum.writerow(dict(zip(w_sum.fieldnames, r)))
        finally:
            f_sum.close()
        con.commit()
        n_sql = con.execute("SELECT COUNT(*) FROM lecturas").fetchone()[0]
        if n_sql != n_ok or len(group_rows) != 6:
            raise AssertionError("SQL no coincide con limpieza o no hay 6 corridas")
    finally:
        con.close()
    append_metric(metrics, 4, "Analitica SQL (LAG y resumen)", tic,
                  n_ok, len(group_rows), [validos], [dbpath, lag_path, sum_path],
                  f"SQLite {sqlite3.sqlite_version}; {n_sql} lecturas; 6 corridas")

    # 5) Compresion portable o Parquet DuckDB, segun el modo solicitado.
    tic = perf_counter()
    if mode == "completo":
        assert duckdb is not None
        parquet = out_dir / "05_validos.parquet"
        ventana_csv = out_dir / "05_ventana_duckdb.csv"
        cn = duckdb.connect(database=":memory:")
        try:
            cn.execute("CREATE TABLE cmp AS SELECT * FROM read_csv_auto(?, header=true)", [str(validos)])
            cn.execute("COPY cmp TO '" + str(parquet).replace("'", "''") + "' (FORMAT PARQUET, COMPRESSION ZSTD)")
            subset = cn.execute("""
                SELECT registro_id, corrida_referencia, bloque_simulado, t_relativo_ms,
                campo_modelado_G,
                LAG(campo_modelado_G) OVER (PARTITION BY corrida_referencia,bloque_simulado
                   ORDER BY t_relativo_ms,registro_id) AS campo_anterior_G
                FROM cmp ORDER BY registro_id LIMIT 12
            """).fetchall()
            f_dw, w_dw = csv_writer(ventana_csv, ["registro_id", "corrida_referencia", "bloque_simulado", "t_relativo_ms", "campo_modelado_G", "campo_anterior_G"])
            try:
                for item in subset:
                    w_dw.writerow(dict(zip(w_dw.fieldnames, item)))
            finally:
                f_dw.close()
            count_parquet = cn.execute("SELECT COUNT(*) FROM read_parquet(?)", [str(parquet)]).fetchone()[0]
            if count_parquet != n_ok:
                raise AssertionError("La conversion Parquet cambio el numero de filas")
        finally:
            cn.close()
        append_metric(metrics, 5, "Parquet ZSTD y DuckDB", tic,
                      n_ok, n_ok, [validos], [parquet, ventana_csv],
                      "Parquet de 19 columnas; verificado mediante DuckDB")
        comp_path = parquet
    else:
        compressed = out_dir / "05_validos.csv.gz"
        with validos.open("rb") as src, compressed.open("wb") as dst:
            with gzip.GzipFile(fileobj=dst, mode="wb", filename="", mtime=0, compresslevel=6) as gz:
                shutil.copyfileobj(src, gz)
        with gzip.open(compressed, "rt", encoding="utf-8", newline="") as fi:
            count = sum(1 for _ in csv.DictReader(fi))
        if count != n_ok:
            raise AssertionError("El archivo GZIP altero el numero de registros")
        append_metric(metrics, 5, "Compresion CSV GZIP (portable)", tic,
                      n_ok, n_ok, [validos], [compressed],
                      "Parquet requiere --modo completo y DuckDB")
        comp_path = compressed

    # 6) Métricas reproducibles y manifest de ejecucion.
    metrics_csv = out_dir / "metricas_etapas.csv"
    campos_metrics = ["orden", "etapa", "segundos", "filas_entrada", "filas_salida", "bytes_entrada", "bytes_salida", "archivos_salida", "nota"]
    f_m, w_m = csv_writer(metrics_csv, campos_metrics)
    try:
        w_m.writerows(metrics)
    finally:
        f_m.close()
    report = {
        "etiqueta": "CMP telemetria SINTETICA - Evidencia 5",
        "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "modo": mode,
        "version_python": sys.version.split()[0],
        "version_sqlite": sqlite3.sqlite_version,
        "plataforma": platform.platform(),
        "archivo_fuente": str(input_path),
        "sha256_origen": original_sha,
        "registros_originales": n_total,
        "registros_validos": n_ok,
        "registros_cuarentena": n_bad,
        "causas": dict(status_count),
        "total_segundos": round(perf_counter() - start_all, 6),
        "metricas": metrics,
        "artefacto_comprimido": str(comp_path),
        "criterio_aceptacion": "Frecuencia >=0 y campo no vacio, ids unicos, 19 campos. No interpolar valores."
    }
    manifest = out_dir / "reporte_ejecucion.json"
    manifest.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if sha256(input_path) != original_sha:
        raise AssertionError("El CSV original ha cambiado durante la ejecucion")
    print("PIPELINE E5 CMP TERMINADO")
    print(f"Origen {n_total} | validos {n_ok} | cuarentena {n_bad} | modo: {mode}")
    for m in metrics:
        print(f"{m['orden']}. {m['etapa']}: {m['segundos']:.4f} s | "
              f"{m['bytes_salida']:,} bytes")
    print("Metricas:", metrics_csv)
    return report


def cli():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--entrada", type=Path, default=ENTRADA_DEFAULT,
                    help="CSV fuente de 19 columnas")
    ap.add_argument("--salida", type=Path, default=SALIDA_DEFAULT,
                    help="Directorio de artefactos regenerables")
    ap.add_argument("--modo", choices=["portable", "completo"], default="portable",
                    help="completo=Parquet ZSTD con DuckDB; portable=CSV GZIP con SQLite")
    args = ap.parse_args()
    run(args.entrada.resolve(), args.salida.resolve(), args.modo)


if __name__ == "__main__":
    cli()
