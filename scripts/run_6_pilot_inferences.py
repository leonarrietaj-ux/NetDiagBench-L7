"""
NetDiagBench-L7: Ejecución Rigurosa de las Seis Inferencias Piloto Reales
Modelos:
- GLM-4-9B-Chat: 2 inferencias reales (TLS-EXP-01, HTTP-502-01)
- Qwen3-8B: 2 inferencias reales (TLS-EXP-01, DNS-SRV-01)
- Phi-4-mini-instruct: 2 inferencias reales (HTTP-502-01, DNS-SRV-01)

Parámetros normativos obligatorios:
- execution_mode = 'emulado' (sobre contenedores Docker netdiag-*)
- engine_mode = 'live_ollama' (vía http://localhost:11434)
- Prohibido el uso de simulador determinista
- Salida aislada en data/pilot_runs/
- Validación criptográfica estricta con trace_validator.py
"""

from datetime import datetime, UTC
import json
from pathlib import Path
import sys

from src.core.config import PROJECT_ROOT, SystemConfig
from src.core.logger import logger
from src.layer4_inference.engine import LocalInferenceEngine
from src.layer5_orchestrator.agent import DiagnosticOrchestratorAgent
from src.layer7_evaluator.harness import BenchmarkEvaluatorHarness
from src.core.trace_validator import validate_trace_file, validate_alignment_csv_jsonl

PILOT_RUNS_PLAN = [
    {"model_id": "phi-4-mini-instruct", "scenario_id": "DNS-SRV-01", "seed": 42, "rep": 1},
    {"model_id": "phi-4-mini-instruct", "scenario_id": "HTTP-502-01", "seed": 42, "rep": 1},
    {"model_id": "qwen3-8b", "scenario_id": "DNS-SRV-01", "seed": 42, "rep": 1},
    {"model_id": "qwen3-8b", "scenario_id": "TLS-EXP-01", "seed": 42, "rep": 1},
    {"model_id": "glm-4-9b-chat", "scenario_id": "TLS-EXP-01", "seed": 42, "rep": 1},
    {"model_id": "glm-4-9b-chat", "scenario_id": "HTTP-502-01", "seed": 42, "rep": 1},
]


def run_pilots():
    pilot_dir = PROJECT_ROOT / "data" / "pilot_runs"
    pilot_dir.mkdir(parents=True, exist_ok=True)

    csv_path = pilot_dir / "resultados_piloto.csv"
    jsonl_path = pilot_dir / "traza.jsonl"

    # Limpiar ejecuciones previas de prueba en directorio piloto
    if csv_path.exists():
        csv_path.unlink()
    if jsonl_path.exists():
        jsonl_path.unlink()

    print("================================================================================")
    print("NetDiagBench-L7: INICIO DE LAS SEIS INFERENCIAS PILOTO REALES")
    print("Modo de ejecución: EMULADO | Motor: LIVE_OLLAMA")
    print("================================================================================")

    # 1. Verificar Ollama
    inference_engine = LocalInferenceEngine(
        force_simulation=False,
        strict_ollama=True,
    )
    health = inference_engine.check_health()
    print(f"Estado de Ollama: {health.get('mode')} (online={health.get('ollama_online')})")
    if not health.get("ollama_online"):
        raise RuntimeError("Ollama no está en línea en http://localhost:11434. Se aborta ejecución piloto.")

    orchestrator = DiagnosticOrchestratorAgent(inference_engine=inference_engine)
    harness = BenchmarkEvaluatorHarness(
        output_dir=pilot_dir,
        orchestrator=orchestrator,
        inference_engine=inference_engine,
    )

    results = []

    for idx, plan in enumerate(PILOT_RUNS_PLAN, start=1):
        mid = plan["model_id"]
        sc_id = plan["scenario_id"]
        seed = plan["seed"]
        rep = plan["rep"]

        print(f"\n--- [{idx}/6] Ejecutando {mid} | Escenario {sc_id} (emulado) | Semilla {seed} ---")

        # Cargar escenario desde catálogo
        scenario = harness.lab_runner.get_scenario(sc_id)
        if not scenario:
            raise ValueError(f"Escenario no encontrado: {sc_id}")

        # Ejecución forzada en modo emulado y live_ollama
        res = harness._execute_single_trial(
            model_id=mid,
            scenario=scenario,
            seed=seed,
            rep_index=rep,
        )

        # Validaciones de integridad metodológica estricta
        assert res.engine_mode == "live_ollama", f"ERROR: engine_mode esperado 'live_ollama', obtenido '{res.engine_mode}'"
        assert res.execution_mode == "emulado", f"ERROR: execution_mode esperado 'emulado', obtenido '{res.execution_mode}'"

        results.append(res)
        harness.save_result(res, csv_path=csv_path)

        print(f" -> Veredicto: {'CORRECTO' if res.is_root_cause_correct else 'INCORRECTO'}")
        print(f" -> TTFT: {res.ttft_ms:.1f} ms | Velocidad: {res.tokens_per_sec:.2f} tok/s")
        print(f" -> C6 Auto: {res.factual_accuracy_c6} | Sustentado: {res.evidence_backed} | Backend: {res.inference_backend}")

    # 2. Validación Criptográfica y de Trazabilidad
    print("\n================================================================================")
    print("VALIDACIÓN CRIPTOGRÁFICA Y DE ALINEACIÓN")
    print("================================================================================")
    trace_rep = validate_trace_file(jsonl_path, verify_prompt_hash=True, strict_v4=True)
    print(f"Traza JSONL: {trace_rep['valid_lines']}/{trace_rep['total_lines']} registros válidos (is_valid={trace_rep['is_valid']})")
    print(f"SHA-256 de traza: {trace_rep['sha256']}")

    align_rep = validate_alignment_csv_jsonl(csv_path, jsonl_path)
    print(f"Alineación CSV/JSONL: {align_rep['matched_count']}/{align_rep['csv_count']} registros coincidentes (aligned={align_rep['aligned']})")

    # Guardar reporte resumen de la corrida piloto
    pilot_summary = {
        "timestamp": datetime.now(UTC).isoformat(),
        "total_runs": len(results),
        "engine_mode": "live_ollama",
        "execution_mode": "emulado",
        "trace_file_sha256": trace_rep["sha256"],
        "trace_valid": trace_rep["is_valid"],
        "alignment_valid": align_rep["aligned"],
        "runs": [
            {
                "model_id": r.model_id,
                "scenario_id": r.scenario_id,
                "seed": r.seed,
                "is_root_cause_correct": r.is_root_cause_correct,
                "ttft_ms": r.ttft_ms,
                "tokens_per_sec": r.tokens_per_sec,
                "inference_backend": r.inference_backend,
                "factual_accuracy_c6": r.factual_accuracy_c6,
                "evidence_backed": r.evidence_backed,
            }
            for r in results
        ]
    }
    with open(pilot_dir / "resumen_piloto.json", "w", encoding="utf-8") as f:
        json.dump(pilot_summary, f, indent=2, ensure_ascii=False)

    print("\nSEIS INFERENCIAS PILOTO REALES COMPLETADAS EXITOSAMENTE.")


if __name__ == "__main__":
    run_pilots()
