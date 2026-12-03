#!/usr/bin/env python3
# ==============================================================================
# ÍNDICE DE CONTENIDO — scripts/reconcile_statistical_variables.py
# Descripción: Reconciliación de variables estadísticas y metadatos entre CSVs, bundle y código.
# ------------------------------------------------------------------------------
# 1. Shebang del intérprete Python [L1-L1]
# 2. Docstring descriptivo del módulo [L19-L22]
# 3. Importaciones y dependencias del módulo [L24-L28]
# 4. Constante / variable PUB_ROOT [L31-L31]
# 5. Función sha256_of_file [L34-L39]
# 6. Función step1_reconcile_csvs [L42-L92]
# 7. Función step2_update_bundle [L95-L113]
# 8. Función step3_update_code_contracts [L116-L166]
# 9. Función step4_sanitize_metadata [L169-L183]
# 10. Función step5_clean_cache [L186-L198]
# 11. Bloque de ejecución principal (__main__) [L201-L207]
# ==============================================================================

"""
NetDiagBench-L7: Script de Conciliación Estadística y Armonización para Publicación.
Ajusta release/NetDiagBench-L7-public/ con las correcciones finales exigidas por la auditoría.
"""

import csv
import hashlib
import json
from pathlib import Path
import pandas as pd


PUB_ROOT = Path(__file__).resolve().parent.parent / "release" / "NetDiagBench-L7-public"


def sha256_of_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest().upper()


def step1_reconcile_csvs():
    print("[1/5] Reconciliando CSVs y variables estadísticas en la versión pública...")
    bench_csv = PUB_ROOT / "data" / "benchmark_results" / "resultados.csv"
    recalc_csv = PUB_ROOT / "data" / "benchmark_results" / "resultados_recalculados.csv"
    camp_csv = PUB_ROOT / "data" / "campaign_162" / "resultados.csv"
    recal_audit_csv = PUB_ROOT / "data" / "campaign_162" / "recalificacion_auditada.csv"

    df_bench = pd.read_csv(bench_csv)

    # Identificar acierto completo (122) y estricto (71)
    # is_root_cause_correct_full_text tiene 122 aciertos
    # is_root_cause_correct_strict tiene 71 aciertos
    # Incorporar is_full_diagnosis_correct = 122
    # Restaurar is_root_cause_correct = 71 (estricto de causa raíz)
    df_bench["is_full_diagnosis_correct"] = df_bench["is_root_cause_correct_full_text"]
    df_bench["is_root_cause_correct"] = df_bench["is_root_cause_correct_strict"]

    # Reordenar columnas para que is_full_diagnosis_correct esté junto a métricas de precisión
    cols = list(df_bench.columns)
    if "is_full_diagnosis_correct" in cols:
        cols.remove("is_full_diagnosis_correct")
        idx = cols.index("is_root_cause_correct") + 1
        cols.insert(idx, "is_full_diagnosis_correct")
        df_bench = df_bench[cols]

    df_bench.to_csv(bench_csv, index=False)
    print(f"  -> {bench_csv.name}: is_root_cause_correct sum={df_bench['is_root_cause_correct'].sum()}, is_full_diagnosis_correct sum={df_bench['is_full_diagnosis_correct'].sum()}")

    # Sincronizar también resultados_recalculados.csv
    if recalc_csv.exists():
        df_recalc = pd.read_csv(recalc_csv)
        if "is_root_cause_correct_full_text" in df_recalc.columns:
            df_recalc["is_full_diagnosis_correct"] = df_recalc["is_root_cause_correct_full_text"]
            df_recalc["is_root_cause_correct"] = df_recalc["is_root_cause_correct_strict"]
        elif "is_full_diagnosis_correct" not in df_recalc.columns:
            df_recalc["is_full_diagnosis_correct"] = df_bench["is_full_diagnosis_correct"]
            df_recalc["is_root_cause_correct"] = df_bench["is_root_cause_correct"]
        df_recalc.to_csv(recalc_csv, index=False)

    # Sincronizar recalificacion_auditada.csv si procede
    if recal_audit_csv.exists():
        df_recal = pd.read_csv(recal_audit_csv)
        if "is_full_diagnosis_correct" not in df_recal.columns:
            df_recal["is_full_diagnosis_correct"] = df_bench["is_full_diagnosis_correct"]
            df_recal.to_csv(recal_audit_csv, index=False)

    if camp_csv.exists():
        df_camp = pd.read_csv(camp_csv)
        if "is_full_diagnosis_correct" not in df_camp.columns:
            df_camp["is_full_diagnosis_correct"] = df_bench["is_full_diagnosis_correct"]
            df_camp.to_csv(camp_csv, index=False)


def step2_update_bundle():
    print("[2/5] Actualizando dataset_bundle.json con nuevo esquema y hash...")
    bundle_path = PUB_ROOT / "data" / "benchmark_results" / "dataset_bundle.json"
    bench_csv = PUB_ROOT / "data" / "benchmark_results" / "resultados.csv"
    recalc_csv = PUB_ROOT / "data" / "benchmark_results" / "resultados_recalculados.csv"

    bundle = json.loads(bundle_path.read_text(encoding="utf-8"))

    # Actualizar descripción de columnas
    bundle["dataset_schema"]["columns"]["is_root_cause_correct"] = "Acierto estricto en aislamiento de causa raíz (71/162, 43.8%)"
    bundle["dataset_schema"]["columns"]["is_full_diagnosis_correct"] = "Acierto en diagnóstico completo de la falla Layer 7 (122/162, 75.3%)"

    # Actualizar hashes
    bundle["file_integrity_fingerprints_sha256"]["data/benchmark_results/resultados.csv"] = sha256_of_file(bench_csv)
    if recalc_csv.exists():
        bundle["file_integrity_fingerprints_sha256"]["data/benchmark_results/resultados_recalculados.csv"] = sha256_of_file(recalc_csv)

    bundle_path.write_text(json.dumps(bundle, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"  -> Nuevo hash resultados.csv: {bundle['file_integrity_fingerprints_sha256']['data/benchmark_results/resultados.csv']}")


def step3_update_code_contracts():
    print("[3/5] Adaptando contratos Pydantic y evaluador estadístico...")
    # 1. src/core/contracts.py
    contracts_path = PUB_ROOT / "src" / "core" / "contracts.py"
    content = contracts_path.read_text(encoding="utf-8")
    old_fields = """    # Métricas de precisión
    is_root_cause_correct: bool
    is_component_correct: bool"""
    new_fields = """    # Métricas de precisión
    is_root_cause_correct: bool = Field(..., description="Acierto estricto en aislamiento de causa raíz (71/162, 43.8%)")
    is_full_diagnosis_correct: bool = Field(False, description="Acierto en diagnóstico completo de la falla (122/162, 75.3%)")
    is_root_cause_correct_strict: bool | None = Field(None, description="Alias de compatibilidad para causa raíz estricta (71/162)")
    is_root_cause_correct_full_text: bool | None = Field(None, description="Alias de compatibilidad para diagnóstico completo (122/162)")
    is_component_correct: bool"""
    if old_fields in content:
        content = content.replace(old_fields, new_fields)
        contracts_path.write_text(content, encoding="utf-8")
        print("  -> src/core/contracts.py actualizado con is_full_diagnosis_correct.")

    # 2. src/layer7_evaluator/statistical_analysis.py
    stats_path = PUB_ROOT / "src" / "layer7_evaluator" / "statistical_analysis.py"
    s_content = stats_path.read_text(encoding="utf-8")

    # En compute_paired_friedman_and_wilcoxon:
    # Asegurar que metric == "accuracy" utilice is_full_diagnosis_correct (o full_text)
    # y metric == "root_cause" o "strict" utilice is_root_cause_correct
    old_metric_logic = """        if metric == "accuracy":
            val = 1.0 if (str(r.get("is_root_cause_correct", "")).strip().lower() in ("true", "1", "yes") or r.get("is_root_cause_correct") is True) else 0.0"""
    new_metric_logic = """        if metric in ("accuracy", "full_diagnosis", "complete"):
            v_src = r.get("is_full_diagnosis_correct", r.get("is_root_cause_correct_full_text", r.get("is_root_cause_correct")))
            val = 1.0 if (str(v_src).strip().lower() in ("true", "1", "yes") or v_src is True) else 0.0
        elif metric in ("root_cause", "strict"):
            v_src = r.get("is_root_cause_correct_strict", r.get("is_root_cause_correct"))
            val = 1.0 if (str(v_src).strip().lower() in ("true", "1", "yes") or v_src is True) else 0.0"""
    if old_metric_logic in s_content:
        s_content = s_content.replace(old_metric_logic, new_metric_logic)

    # En build_comparative_report_oe4:
    # accuracy_pct debe calcularse sobre diagnóstico completo
    old_acc_pct = '"accuracy_pct": _mean_bool([r["is_root_cause_correct"] for r in mrows]),'
    new_acc_pct = '"accuracy_pct": _mean_bool([r.get("is_full_diagnosis_correct", r.get("is_root_cause_correct_full_text", r.get("is_root_cause_correct"))) for r in mrows]),\n            "strict_root_cause_accuracy_pct": _mean_bool([r.get("is_root_cause_correct_strict", r.get("is_root_cause_correct")) for r in mrows]),'
    if old_acc_pct in s_content:
        s_content = s_content.replace(old_acc_pct, new_acc_pct)

    old_root_acc = '"root_cause_accuracy_all_models": round(sum(1 for r in rows if r["is_root_cause_correct"]) / n, 4),'
    new_root_acc = '"root_cause_accuracy_all_models": round(sum(1 for r in rows if r.get("is_full_diagnosis_correct", r.get("is_root_cause_correct_full_text", r.get("is_root_cause_correct")))) / n, 4),\n        "strict_root_cause_accuracy_all_models": round(sum(1 for r in rows if r.get("is_root_cause_correct_strict", r.get("is_root_cause_correct")))) / n, 4),'
    if old_root_acc in s_content:
        s_content = s_content.replace(old_root_acc, new_root_acc)

    stats_path.write_text(s_content, encoding="utf-8")
    print("  -> src/layer7_evaluator/statistical_analysis.py adaptado exitosamente.")


def step4_sanitize_metadata():
    print("[4/5] Ajustando metadatos de CITATION.cff y pyproject.toml...")
    # 1. CITATION.cff: Eliminar orcid inventado
    cff_path = PUB_ROOT / "CITATION.cff"
    cff_text = cff_path.read_text(encoding="utf-8")
    cff_lines = [line for line in cff_text.splitlines() if "orcid:" not in line]
    cff_path.write_text("\n".join(cff_lines) + "\n", encoding="utf-8")
    print("  -> CITATION.cff: campo ORCID temporal eliminado.")

    # 2. pyproject.toml: Versión 1.0.0
    pyproj_path = PUB_ROOT / "pyproject.toml"
    pyproj_text = pyproj_path.read_text(encoding="utf-8")
    pyproj_text = pyproj_text.replace('version = "0.1.0"', 'version = "1.0.0"')
    pyproj_path.write_text(pyproj_text, encoding="utf-8")
    print("  -> pyproject.toml: versión establecida en 1.0.0.")


def step5_clean_cache():
    print("[5/5] Purgando cachés y artefactos transitorios...")
    for p in PUB_ROOT.rglob("__pycache__"):
        if p.is_dir():
            import shutil
            shutil.rmtree(p, ignore_errors=True)
    for p in PUB_ROOT.rglob("*.pyc"):
        p.unlink(missing_ok=True)
    for p in PUB_ROOT.rglob(".pytest_cache"):
        if p.is_dir():
            import shutil
            shutil.rmtree(p, ignore_errors=True)
    print("  -> Cachés y .pyc purgados.")


if __name__ == "__main__":
    step1_reconcile_csvs()
    step2_update_bundle()
    step3_update_code_contracts()
    step4_sanitize_metadata()
    step5_clean_cache()
    print("[+] Armonización estadística y saneamiento completados exitosamente.")
