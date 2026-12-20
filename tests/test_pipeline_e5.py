"""Tests de integridad para la Evidencia 5 CMP (Python stdlib)."""
import csv
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "pipeline_e5.py"
RAW = ROOT / "data" / "cmp_muestra_30000.csv"
REFERENCE = ROOT / "data" / "cmp_validos.csv"


def rows(path):
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class TestPipelineE5(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory(prefix="cmp_e5_tests_")
        cls.out = Path(cls._tmp.name)
        cls.hash_before = hashlib.sha256(RAW.read_bytes()).hexdigest()
        p = subprocess.run([sys.executable, str(SCRIPT), "--modo", "portable",
                            "--salida", str(cls.out)], text=True,
                           capture_output=True, check=True)
        cls.stdout = p.stdout
        cls.manifest = json.loads((cls.out / "reporte_ejecucion.json").read_text("utf-8"))

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_original_inmutable(self):
        self.assertEqual(hashlib.sha256(RAW.read_bytes()).hexdigest(), self.hash_before)
        self.assertEqual(hashlib.sha256((self.out / "01_ingesta.csv").read_bytes()).hexdigest(), self.hash_before)

    def test_numero_de_registros(self):
        self.assertEqual(self.manifest["registros_originales"], 30000)
        self.assertEqual(self.manifest["registros_validos"], 29956)
        self.assertEqual(self.manifest["registros_cuarentena"], 44)
        self.assertEqual(self.manifest["causas"]["campo_vacio"], 30)
        self.assertEqual(self.manifest["causas"]["frecuencia_negativa_o_no_finita"], 14)

    def test_validos_identicos_a_evidencia_2(self):
        self.assertEqual((self.out / "03_validos.csv").read_bytes(), REFERENCE.read_bytes())

    def test_cuarentena_conservada(self):
        cuarentena = rows(self.out / "03_cuarentena.csv")
        self.assertEqual(len(cuarentena), 44)
        self.assertEqual(len([r for r in cuarentena if "campo_vacio" in r["motivo_diagnostico"]]), 30)
        self.assertEqual(len([r for r in cuarentena if "frecuencia_negativa" in r["motivo_diagnostico"]]), 14)

    def test_sql_y_window_function(self):
        resumen = rows(self.out / "04_resumen_por_corrida.csv")
        self.assertEqual(len(resumen), 6)
        self.assertEqual(sum(int(r["lecturas"]) for r in resumen), 29956)
        self.assertEqual(sum(int(r["pulso_encendido"]) for r in resumen), 15077)
        self.assertEqual(sum(int(r["cumplen_30Hz_y_30G"]) for r in resumen), 0)
        lag = rows(self.out / "04_lag_muestra.csv")
        self.assertEqual(len(lag), 12)
        self.assertEqual(lag[0]["anterior_G"], "")
        self.assertEqual(lag[1]["anterior_G"], lag[0]["campo_G"])
        con=sqlite3.connect(str(self.out / "04_analisis_sqlite.sqlite"))
        try:
            self.assertEqual(con.execute("SELECT COUNT(*) FROM lecturas").fetchone()[0], 29956)
        finally:
            con.close()

    def test_metricas_y_compresion(self):
        metrics = rows(self.out / "metricas_etapas.csv")
        self.assertEqual(len(metrics), 5)
        self.assertTrue(all(float(m["segundos"]) >= 0 for m in metrics))
        import gzip
        with gzip.open(self.out / "05_validos.csv.gz", "rb") as f:
            self.assertEqual(f.read(), (self.out / "03_validos.csv").read_bytes())


if __name__ == "__main__":
    unittest.main(verbosity=2)
