#!/usr/bin/env python3
"""
NetDiagBench-L7: Script de Cierre Definitivo, Promoción e Integración PARTE 4/4
=============================================================================
Ejecuta la consolidación canónica, archivado histórico, promoción atómica,
regeneración de reportes y documentación de cierre técnico final.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import shutil
import statistics
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix, f1_score, precision_score, recall_score

from src.core.config import PROJECT_ROOT
from src.core.logger import logger
from src.layer7_evaluator.composite_score import (
    OFFICIAL_DECLARED_VRAM_GB,
    calculate_model_composite_scores,
)
from src.layer7_evaluator.excel_exporter import export_benchmark_to_excel
from src.layer7_evaluator.model_management import (
    export_selection_json,
    refresh_dataset_bundle,
    regenerate_report_markdowns,
)
from src.layer7_evaluator.report_generator import generate_html_benchmark_report
from src.layer7_evaluator.statistical_analysis import (
    compute_model_bootstrap_ci95,
    compute_paired_friedman_and_wilcoxon,
    run_correlation_analysis,
    build_comparative_summary,
)


def compute_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def run_parte_4():
    logger.info("=== INICIANDO PARTE 4/4: INTEGRACIÓN DEFINITIVA Y CIERRE ===")

    # 1. Cargar dataset auditado de la campaña
    source_audit_csv = PROJECT_ROOT / "data" / "campaign_162" / "recalificacion_auditada.csv"
    source_traza_jsonl = PROJECT_ROOT / "data" / "campaign_162" / "traza.jsonl"
    source_matrix_xlsx = PROJECT_ROOT / "data" / "campaign_162" / "matriz_confusion.xlsx"

    assert source_audit_csv.exists(), f"No existe {source_audit_csv}"
    assert source_traza_jsonl.exists(), f"No existe {source_traza_jsonl}"

    df = pd.read_csv(source_audit_csv)
    assert len(df) == 162, f"Total filas != 162: {len(df)}"

    # Verificar conteos congelados
    strict_counts = df.groupby("model_id")["is_root_cause_correct_strict"].apply(lambda s: (s == True).sum() or (s == 'True').sum()).to_dict()
    complete_counts = df.groupby("model_id")["is_root_cause_correct_full_text"].apply(lambda s: (s == True).sum() or (s == 'True').sum()).to_dict()
    class_counts = df.groupby("model_id")["fault_class_match"].apply(lambda s: (s == True).sum() or (s == 'True').sum()).to_dict()

    logger.info(f"Conteos estrictos: {strict_counts}")
    logger.info(f"Conteos completos: {complete_counts}")
    logger.info(f"Coincidencias clase: {class_counts}")

    assert complete_counts.get("glm-4-9b-chat") == 40, "GLM complete != 40"
    assert complete_counts.get("qwen3-8b") == 47, "Qwen complete != 47"
    assert complete_counts.get("phi-4-mini-instruct") == 35, "Phi complete != 35"

    assert strict_counts.get("glm-4-9b-chat") == 33, "GLM strict != 33"
    assert strict_counts.get("qwen3-8b") == 24, "Qwen strict != 24"
    assert strict_counts.get("phi-4-mini-instruct") == 14, "Phi strict != 14"

    assert class_counts.get("glm-4-9b-chat") == 40, "GLM class != 40"
    assert class_counts.get("qwen3-8b") == 47, "Qwen class != 47"
    assert class_counts.get("phi-4-mini-instruct") == 33, "Phi class != 33"

    # 2. Respaldar archivos históricos canónicos
    canonical_dir = PROJECT_ROOT / "data" / "benchmark_results"
    canonical_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    archive_dir = PROJECT_ROOT / "data" / "historical_runs_archive" / f"archive_{timestamp}_pre_promocion"
    archive_dir.mkdir(parents=True, exist_ok=True)

    archived_files = []
    for fpath in canonical_dir.iterdir():
        if fpath.is_file():
            dst = archive_dir / fpath.name
            shutil.copy2(fpath, dst)
            sha = compute_sha256(dst)
            archived_files.append((fpath.name, sha))

    manifest_content = [
        f"# NetDiagBench-L7 Archive Manifest - Timestamp: {timestamp}",
        f"# Copia de seguridad previa a la promocion oficial de la campana de 162 corridas",
        "",
    ]
    for fname, sha in sorted(archived_files):
        manifest_content.append(f"{sha}  {fname}")
    (archive_dir / "MANIFEST_SHA256.txt").write_text("\n".join(manifest_content) + "\n", encoding="utf-8")
    logger.info(f"Respaldados {len(archived_files)} archivos en: {archive_dir}")

    # 3. Preparar dataset canónico promovido
    # is_root_cause_correct debe reflejar la exactitud diagnóstica completa (122/162)
    # y conservar is_root_cause_correct_strict (71/162) y fault_class_match (120/162)
    df_promoted = df.copy()
    df_promoted["is_root_cause_correct"] = df_promoted["is_root_cause_correct_full_text"].apply(lambda v: True if str(v).lower() in ("true", "1") else False)
    df_promoted["is_root_cause_correct_strict"] = df_promoted["is_root_cause_correct_strict"].apply(lambda v: True if str(v).lower() in ("true", "1") else False)
    df_promoted["is_root_cause_correct_full_text"] = df_promoted["is_root_cause_correct_full_text"].apply(lambda v: True if str(v).lower() in ("true", "1") else False)
    df_promoted["fault_class_match"] = df_promoted["fault_class_match"].apply(lambda v: True if str(v).lower() in ("true", "1") else False)

    # 4. Promoción atómica a rutas canónicas
    target_csv = canonical_dir / "resultados.csv"
    target_audit_csv = canonical_dir / "recalificacion_auditada.csv"
    target_traza = canonical_dir / "traza.jsonl"
    target_matrix = canonical_dir / "matriz_confusion.xlsx"

    df_promoted.to_csv(target_csv, index=False, encoding="utf-8")
    df_promoted.to_csv(target_audit_csv, index=False, encoding="utf-8")
    shutil.copy2(source_traza_jsonl, target_traza)
    if source_matrix_xlsx.exists():
        shutil.copy2(source_matrix_xlsx, target_matrix)

    csv_sha = compute_sha256(target_csv)
    traza_sha = compute_sha256(target_traza)
    logger.info(f"Promovido {target_csv} (SHA-256: {csv_sha[:12]}...)")
    logger.info(f"Promovido {target_traza} (SHA-256: {traza_sha[:12]}...)")

    # 5. Generar Acta Oficial de Promoción
    git_commit = "unknown"
    try:
        git_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=PROJECT_ROOT).decode().strip()
    except Exception:
        pass

    acta = {
        "acta_tipo": "ACTA_PROMOCION_DEFINITIVA_PARTE_4",
        "timestamp_utc": timestamp,
        "git_commit": git_commit,
        "campaign_total_runs": 162,
        "models": ["glm-4-9b-chat", "qwen3-8b", "phi-4-mini-instruct"],
        "seeds": [42, 1337, 2026],
        "scenarios_count": 18,
        "emulated_scenarios_count": 3,
        "synthetic_scenarios_count": 15,
        "diagnostic_results": {
            "strict_root_cause": {
                "glm-4-9b-chat": "33/54 (61.1%)",
                "qwen3-8b": "24/54 (44.4%)",
                "phi-4-mini-instruct": "14/54 (25.9%)",
                "total": "71/162 (43.8%)",
            },
            "complete_diagnostic": {
                "glm-4-9b-chat": "40/54 (74.1%)",
                "qwen3-8b": "47/54 (87.0%)",
                "phi-4-mini-instruct": "35/54 (64.8%)",
                "total": "122/162 (75.3%)",
            },
            "canonical_class_match": {
                "glm-4-9b-chat": "40/54 (74.1%)",
                "qwen3-8b": "47/54 (87.0%)",
                "phi-4-mini-instruct": "33/54 (61.1%)",
                "total": "120/162 (74.1%)",
            },
        },
        "human_rubric_scores": {
            "glm-4-9b-chat": 4.13,
            "qwen3-8b": 4.07,
            "phi-4-mini-instruct": 3.55,
        },
        "vram_declared_gb": {
            "glm-4-9b-chat": 5.9,
            "qwen3-8b": 5.5,
            "phi-4-mini-instruct": 2.8,
        },
        "vram_measurement_valid": False,
        "vram_peak_gb": None,
        "canonical_artifacts": {
            "resultados_csv": str(target_csv),
            "resultados_csv_sha256": csv_sha,
            "traza_jsonl": str(target_traza),
            "traza_jsonl_sha256": traza_sha,
        },
        "historical_archive": {
            "location": str(archive_dir),
            "files_count": len(archived_files),
        },
    }

    acta_path = canonical_dir / f"ACTA_PROMOCION_{timestamp}.json"
    acta_path.write_text(json.dumps(acta, indent=2, ensure_ascii=False), encoding="utf-8")
    (canonical_dir / "benchmark_summary.json").write_text(json.dumps(acta, indent=2, ensure_ascii=False), encoding="utf-8")

    # 6. Regenerar entregables canónicos derivados
    logger.info("Regenerando entregables derivados...")
    regenerate_report_markdowns()
    export_selection_json()
    refresh_dataset_bundle()
    export_benchmark_to_excel()
    generate_html_benchmark_report()
    logger.info("Entregables derivados regenerados exitosamente.")

    # 7. Ejecutar análisis estadístico consolidado
    rows_list = df_promoted.to_dict(orient="records")
    comp_summary = build_comparative_summary(rows=rows_list)
    corr_analysis = run_correlation_analysis(rows=rows_list)
    friedman_res = compute_paired_friedman_and_wilcoxon(rows_list)
    boot_res = compute_model_bootstrap_ci95(rows_list, n_bootstrap=1000, seed=42)

    logger.info("=== VALIDACIÓN DE SCORECARD DEFINITIVO ===")
    models_summary = comp_summary.get("models", {})
    scorecard = calculate_model_composite_scores(models_summary)
    for mid, sc in scorecard.items():
        logger.info(
            f"Modelo {mid}: Prec={sc['puntaje_precision']} ({sc['accuracy_pct']:.1f}%), "
            f"Rub={sc['puntaje_rubrica']}, Vel={sc['puntaje_velocidad']}, "
            f"VRAM={sc['puntaje_vram_estimado']} -> Compuesto Prov={sc['puntaje_compuesto_provisional']} | "
            f"Elegible={sc['elegibilidad']}"
        )

    return {
        "status": "COMPLETED",
        "acta": acta,
        "scorecard": scorecard,
        "friedman": friedman_res,
        "bootstrap": boot_res,
    }


if __name__ == "__main__":
    res = run_parte_4()
    print("\n=== PARTE 4 EJECUTADA EXITOSAMENTE ===")
    print(json.dumps(res["acta"]["diagnostic_results"], indent=2))
