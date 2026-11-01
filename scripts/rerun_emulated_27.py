"""
NetDiagBench-L7: Relanzador Focalizado de las 27 Corridas Emuladas (Auditoría A2)
PREPARADO PARA EJECUCIÓN (NO EJECUTADO AUTOMÁTICAMENTE).

Ejecuta únicamente la matriz emulada sobre los 3 contenedores Docker reales:
- 3 Escenarios: DNS-SRV-01, HTTP-502-01, TLS-EXP-01
- 3 Modelos: qwen3-8b, phi-4-mini-instruct, glm-4-9b-chat
- 3 Semillas: 42, 1337, 2026
Total: 27 corridas en modo 'emulado'.
Reemplaza exclusivamente las 27 filas correspondientes en data/benchmark_results/resultados.csv.
"""

import sys
import pandas as pd
from pathlib import Path
from datetime import datetime, timezone

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.core.logger import logger
from src.layer1_lab.runner import ScenarioLabRunner
from src.layer2_rag.indexer import RAGCatalogIndexer
from src.layer4_inference.engine import LocalInferenceEngine
from src.layer5_orchestrator.agent import DiagnosticOrchestratorAgent
from src.layer7_evaluator.metrics import (
    check_root_cause_correct,
    check_component_correct,
    evaluate_explanation_rubric,
    get_evaluator_version,
    classify_model
)

EMULATED_SCENARIOS = ["DNS-SRV-01", "HTTP-502-01", "TLS-EXP-01"]
MODELS = ["qwen3-8b", "phi-4-mini-instruct", "glm-4-9b-chat"]
SEEDS = [42, 1337, 2026]
CSV_PATH = PROJECT_ROOT / "data" / "benchmark_results" / "resultados.csv"

def rerun_27_emulated():
    logger.info("Iniciando relanzamiento focalizado de las 27 corridas emuladas...")
    runner = ScenarioLabRunner()
    rag = RAGCatalogIndexer()
    engine = LocalInferenceEngine()
    agent = DiagnosticOrchestratorAgent()
    eval_version = get_evaluator_version()

    if not CSV_PATH.exists():
        raise FileNotFoundError(f"No se encontró el archivo de resultados en: {CSV_PATH}")

    df = pd.read_csv(CSV_PATH)
    logger.info(f"Dataset previo cargado con {len(df)} filas.")

    updated_rows = []
    total = len(EMULATED_SCENARIOS) * len(MODELS) * len(SEEDS)
    idx = 0

    for model_id in MODELS:
        for seed in SEEDS:
            for sc_id in EMULATED_SCENARIOS:
                idx += 1
                logger.info(f"[{idx}/{total}] Ejecutando corrida emulada: {model_id} | {sc_id} | semilla={seed}")
                scenario, raw_logs, telemetry = runner.execute_scenario(sc_id, seed=seed, execution_mode="emulado")
                rag_ctx = rag.query_context(scenario.description, top_k=3)
                
                trace, diag, inf_resp = agent.run_diagnosis(
                    scenario=scenario,
                    ventana=telemetry, # VentanaLogContract adaptado
                    contexto_rag=rag_ctx,
                    model_id=model_id,
                    seed=seed,
                    execution_mode="emulado"
                )

                # Evaluación con métricas normativas actualizadas
                gt = scenario.ground_truth
                gt_rc = getattr(gt, "root_cause", "")
                gt_comp = getattr(gt, "affected_component", "")

                is_rc, partial = check_root_cause_correct(
                    predicted_root_cause=diag.root_cause,
                    ground_truth_root_cause=gt_rc,
                    fault_class=scenario.fault_class.value if hasattr(scenario.fault_class, "value") else str(scenario.fault_class),
                    predicted_component=diag.affected_component,
                    ground_truth_component=gt_comp
                )

                is_comp = check_component_correct(
                    predicted=diag.affected_component,
                    expected=gt_comp,
                    context_text=diag.root_cause,
                    scenario_id=sc_id
                )

                rubric = evaluate_explanation_rubric(
                    explanation=diag.natural_language_explanation,
                    root_cause_correct=is_rc,
                    component_correct=is_comp,
                    evidence_backed=diag.is_evidence_backed,
                    rubric_penalty=1.0 if diag.tool_blocked_penalty else 0.0
                )

                m_grp, m_fam = classify_model(model_id, reasoning_tokens=diag.reasoning_tokens)

                # Reemplazar o actualizar la fila en el DataFrame
                mask = (df["scenario_id"] == sc_id) & (df["model_id"] == model_id) & (df["seed"] == seed)
                if mask.any():
                    row_idx = df[mask].index[0]
                    df.at[row_idx, "is_root_cause_correct"] = is_rc
                    df.at[row_idx, "is_component_correct"] = is_comp
                    df.at[row_idx, "partial_match_score"] = partial
                    df.at[row_idx, "rubric_score"] = rubric
                    df.at[row_idx, "evaluator_version"] = eval_version
                    df.at[row_idx, "model_family"] = m_fam
                    df.at[row_idx, "execution_mode"] = "emulado"
                    df.at[row_idx, "model_diagnosis_text"] = diag.model_diagnosis_text
                    df.at[row_idx, "root_cause"] = diag.root_cause
                    df.at[row_idx, "ttft_final_ms"] = max(df.at[row_idx, "ttft_ms"], diag.ttft_final_ms)
                    df.at[row_idx, "reasoning_tokens"] = diag.reasoning_tokens

    # Guardar dataframe actualizado
    backup_path = CSV_PATH.parent / "backups" / f"resultados_backup_pre_rerun27_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    backup_path.parent.mkdir(parents=True, exist_ok=True)
    pd.read_csv(CSV_PATH).to_csv(backup_path, index=False)
    df.to_csv(CSV_PATH, index=False)
    logger.info(f"Relanzamiento finalizado. Filas actualizadas guardadas en {CSV_PATH} (Respaldo en {backup_path})")

if __name__ == "__main__":
    print("Script preparado. Ejecútelo manualmente cuando desee relanzar exclusivamente las 27 corridas emuladas:")
    print("python scripts/rerun_emulated_27.py")
